#include "experiment.h"
#include <algorithm>
double angle(const Chain& c){return c.a.q[0]*180/pi;}
double maxdv(const Pair& p){
    double x=0;
    for(int j=0;j<N;j++)x=std::max(x,std::abs(p[0].a.v[j]-p[1].a.v[j]));
    return x;
}
int main(){
    puts("nh,B,lag2,lag3,before2_deg,before3_deg,after2_deg,after3_deg,delta2_deg,delta3_deg,relative_error_deg,max_speed_diff,peak_after_mNm,peak_during_mNm,peak_ms,integral_deg");
    #pragma omp parallel for num_threads(6) schedule(dynamic)
    for(int i=0;i<12;i++){
        int nh=1<<(i/3);
        double b=array<double,3>{1.52925,1.530,1.534}[i%3];
        Pair p=prepared(nh);
        double x=angle(p[0]), y=angle(p[1]);
        FILE* f= i==8 ? fopen("motor.csv","w"):nullptr;
        if(f)std::fprintf(f,"ms,motor2,motor3,deg2,deg3,lag2,lag3\n");
        double prev=0,integ=0,peak=0;
        int tm=-1;
        for(int t=0;t<=13570;t++){
            double v=p[0].a.motor()-p[1].a.motor();
            if(std::abs(v)>peak){peak=std::abs(v);tm=t;}
            if(t)integ+=.0005*(prev+v);
            prev=v;
            if(f)std::fprintf(f,"%d,%.13g,%.13g,%.13g,%.13g,%.13g,%.13g\n",t,p[0].a.motor(),p[1].a.motor(),angle(p[0])-x,angle(p[1])-y,p[0].a.lag(),p[1].a.lag());
            if(t<13570)for(auto& c:p)c.advance(1,t<200||(t>=780&&t<980)||(t>=1160&&t<1360)||(t>=1370&&t<1570)?b:0);
        }
        if(f)fclose(f);
        double f2=angle(p[0]), f3=angle(p[1]);
        double err=0;
        for(int j=0;j<N;j++)err=std::max(err,std::abs((p[0].a.q[j]-p[1].a.q[j])*180/pi-(f2-f3)));
        double dv=maxdv(p),q2=p[0].a.lag(),q3=p[1].a.lag(),after=0;
        for(int t=0;t<2000;t++){
            after=std::max(after,std::abs(p[0].a.motor()-p[1].a.motor()));
            for(auto& c:p)c.advance(1,t<100?.8:0);
        }
        printf("%d,%.5f,%.14g,%.14g,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g,%.10g,%.10g,%.10g,%.10g,%d,%.12g\n",nh,b,q2,q3,x,y,f2,f3,f2-x,f3-y,err,dv,after,peak,tm,-integ*180/(pi*G*I*1000));
    }
}
