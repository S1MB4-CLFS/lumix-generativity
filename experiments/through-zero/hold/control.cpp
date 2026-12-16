#include "gate.h"
int main(){
    std::vector<Pair> states(4);
    #pragma omp parallel for num_threads(4)
    for(int i=0;i<4;i++)states[i]=prepared(1<<i);
    puts("nh,ms,intervention,pre,max_error_deg,mid,last,residual");
    const char* what[]={"intact","match_origin","zero_speed_errors","flatten_link_angles","exact_last_link","swap_speed_errors","swap_link_angles","fully_relax","swap_last_link","match_motor_only"};
    #pragma omp parallel for num_threads(7) schedule(dynamic)
    for(int i=0;i<4*4*10;i++){
        int nh=i/40,d=delay[i/10%4],m=i%10;
        auto p=states[nh];
        if(m==1)for(auto& c:p)match(c);
        common(p);free_run(p,d);
        if(m==2||m==7)for(auto& c:p)for(double& v:c.a.v)v=0;
        if(m==3||m==7)for(auto& c:p){
            double base=c.a.q[0];
            for(double& a:c.a.q)a=base+std::round((a-base)/(pi/2))*(pi/2);
        }
        if(m==4)for(auto& c:p)c.a.q[23]=c.a.q[22]-std::round(c.a.lag())*(pi/2);
        if(m==5)std::swap(p[0].a.v,p[1].a.v);
        if(m==6){
            double offset=p[0].a.q[0]-p[1].a.q[0];
            for(int j=0;j<N;j++){
                std::swap(p[0].a.q[j],p[1].a.q[j]);
                p[0].a.q[j]+=offset;p[1].a.q[j]-=offset;
            }
        }
        if(m==8){
            auto orig=p;
            for(int j=0;j<2;j++){
                p[j].a.q[23]=orig[j].a.q[22]-orig[1-j].a.lag()*pi/2;
                p[j].a.v[23]=orig[j].a.v[22]-(orig[1-j].a.v[22]-orig[1-j].a.v[23]);
            }
        }
        if(m==9)for(auto& c:p)c.a.v[0]=0;
        double tilt=near0(p); int start=code(p);
        auto r=finish(p);
        printf("%d,%d,%s,%02d,%.9g,%02d,%d,%.9g\n",1<<nh,d,what[m],start,tilt,r.mid,r.last,r.res);
    }
}
