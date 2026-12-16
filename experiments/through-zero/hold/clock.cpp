#include "gate.h"
int main(){
    auto init=prepared(2);
    // Midpoint of the two nominal net shifts from the matched-clock audit.
    constexpr double threshold=-392.4795;
    puts("strength,j1,j2,j3,initial,zero,phase_shift_deg,decision,final,controlF,controlR,residual");
    #pragma omp parallel for schedule(dynamic) num_threads(7)
    for(int i=0;i<81;i++){
        int x=i/9%3-1,y=i/3%3-1,z=i%3-1;
        double g[]={780.+x,380.+y,210.+z};
        double b=(1532+2*(i/27))/1000.;
        auto p=init;
        for(auto& c:p)match(c);
        common(p,b,g);free_run(p,12000);
        for(int k=0;k<2;k++){
            auto c=p[k],f=c,r=c;
            double shift=lead(c);
            int decision=shift>threshold?2:3;
            f.write(F,1.7);r.write(R,1.7);
            f.advance(12000,0);r.advance(12000,0);
            const auto& selected=decision==2?r:f;
            printf("%.3f,%d,%d,%d,%d,%d,%.12g,%d,%d,%d,%d,%.9g\n",b,x,y,z,k+2,phase(c),shift,decision,phase(selected),phase(f),phase(r),std::max({c.a.residual(),f.a.residual(),r.a.residual()}));
        }
    }
}
