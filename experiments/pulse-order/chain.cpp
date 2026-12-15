// LUMIX pulse order. Adapted from the research kit's rotating-frame chain.cpp.
// All arrays belong to one trial. The only link with an optional correction is 23–24.
#include <algorithm>
#include <cmath>

constexpr int N = 24;
constexpr double pi = 3.141592653589793, ref = 443*pi/30;
constexpr double I = .001, K = 400., G = 40.;

struct State {
    double q[N], v[N];   // unwrapped angles (rad) and speed errors (rad/s)
    double lag() const { return (q[N-2] - q[N-1]) / (pi/2); }
    double motor() const { return -G*I*v[0]*1000; }  // mN m

    double residual() const {
        double err = 0;
        for (int i=0; i<N; ++i) {
            err = std::max(err, std::abs(v[i]));
            if (i+1<N) {
                const double n = (q[i]-q[i+1]) / (pi/2);
                err = std::max(err, std::abs(n-std::round(n)));
            }
        }
        return err;
    }

    // Used only on the original chain after brake release.
    double energy(double stiffness) const {
        double e = 0;
        for (int i=0; i<N; ++i) {
            e += .5*I*v[i]*v[i];
            if (i+1<N) e += .25*I*stiffness*(1-std::cos(4*(q[i]-q[i+1])));
        }
        return e;
    }
};

// Derivative of the extra potential. This term is fixed before the first pulse.
double correction(double d) {
    constexpr double low=.02, high=.35, norm=16/(3*1.73205080756887729353);
    const double u=.5*(1-std::cos(4*d));
    if (u<=low || u>=high) return 0;
    const double x=pi*(u-low)/(high-low), sn=std::sin(x), cube=sn*sn*sn;
    const double h=(high-low)*norm/(4*pi)*cube*sn, hp=norm*cube*std::cos(x);
    return std::sin(4*d)*hp*std::cos(d-pi/6) - .5*h*std::sin(d-pi/6);
}

struct Chain {
    double omega, drag, stiffness, alpha;
    int substeps;  // per millisecond
    State a{};

    void rhs(const State &s, State &b, double brake) const {
        b.v[0] = -G*s.v[0];
        for (int j=0; j<N-1; ++j) {
            const double d=s.q[j]-s.q[j+1];
            double torque=stiffness*std::sin(4*d)+drag*(s.v[j]-s.v[j+1]);
            if (j==N-2 && alpha!=0) torque+=stiffness*alpha*correction(d);
            b.v[j]-=torque;
            b.v[j+1]=torque;
            b.q[j]=s.v[j];
        }
        b.q[N-1]=s.v[N-1];
        b.v[N-1]-=brake*(omega+s.v[N-1]);
    }

    void advance(int ms, double load, double *metrics = nullptr) {
        State y, k1, k2, k3, k4;
        const double dt=.001/substeps, brake=load*K/ref;
        auto stage=[&](const State &k, State &out, double h) {
            for (int j=0; j<N; ++j) {
                y.q[j]=a.q[j]+h*k.q[j];
                y.v[j]=a.v[j]+h*k.v[j];
            }
            rhs(y,out,brake);
        };
        for (int i=0; i<ms*substeps; ++i) {
            rhs(a,k1,brake);
            stage(k1,k2,dt/2);
            stage(k2,k3,dt/2);
            stage(k3,k4,dt);
            for (int j=0; j<N; ++j) {
                a.q[j]+=dt/6*(k1.q[j]+2*k2.q[j]+2*k3.q[j]+k4.q[j]);
                a.v[j]+=dt/6*(k1.v[j]+2*k2.v[j]+2*k3.v[j]+k4.v[j]);
            }
            if (metrics) {
                const double u=.5*(1-std::cos(4*(a.q[N-2]-a.q[N-1])));
                metrics[2]=std::max(metrics[2],u);
                metrics[3]=std::max(metrics[3],std::abs(a.lag()-std::round(metrics[0])));
            }
        }
    }

    void write(const double *gaps, double load) {
        for (int j=0; j<3; ++j) {
            advance(200,load);
            advance(int(gaps[j])-200,0);
        }
        advance(200,load);
    }
};

// Input rows contain three onset intervals, strength, RPM, drag and stiffness scale.
// Grid rows record a sufficient stopping condition and verify it at four seconds.
extern "C" void grid(const double *input, int count, double *output, int nh) {
    #pragma omp parallel for schedule(dynamic,6) num_threads(7)
    for (int i=0; i<count; ++i) {
        const double *p=input+7*i;
        double *r=output+7*i;
        Chain chain{p[4]*pi/30,p[5],K*p[6],0,nh};
        chain.write(p,p[3]);
        r[0]=-1;
        for (int t=0; t<=4000; t+=10) {
            const double energy=chain.a.energy(chain.stiffness);
            if (energy<.475*I*chain.stiffness && r[0]<0) {
                r[0]=t;
                r[1]=chain.a.lag();
                r[2]=energy;
            }
            if (t==1000) r[3]=chain.a.lag();
            if (t==2000) r[4]=chain.a.lag();
            if (t==4000) {
                r[5]=chain.a.lag();
                r[6]=energy;
                break;
            }
            chain.advance(10,0);
        }
    }
}

// Three intervals, strength, initial quadrant. Zero strength creates a template.
// The decoder only sees traces. Measurements record independent state checks.
extern "C" void stream(const double *input, int count, double *measurements, double *traces,
                       double alpha, double probe, int nh, int quiet_ms) {
    #pragma omp parallel for schedule(dynamic,4) num_threads(7)
    for (int i=0; i<count; ++i) {
        const double *p=input+5*i;
        double *r=measurements+6*i;
        Chain chain{ref,4,K,alpha,nh};
        State &a=chain.a;
        a.q[N-1]=-p[4]*(pi/2);
        if (p[3]>0) {
            chain.write(p,p[3]);
            chain.advance(quiet_ms,0);
        }
        r[0]=a.lag();
        r[1]=a.residual();
        if (probe==0) continue;   // initial search only
        for (int t=0; t<2000; ++t) {
            traces[2000*i+t]=a.motor();
            chain.advance(1,t<100 ? probe : 0,r);
        }
        chain.advance(10000,0);
        r[4]=a.lag();
        r[5]=a.residual();
    }
}
