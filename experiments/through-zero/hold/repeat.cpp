#include "experiment.h"
int main(){
    const int times[]={570,965,1370,1800,1935,2100,12000};
    puts("nh,delay,cycle,pre2,pre3,pre_deg2,pre_deg3,split2,split3,final2,final3,residual");
    #pragma omp parallel for schedule(dynamic) num_threads(7)
    for(int i=0;i<21;i++){
        int n=1<<(i/7),d=times[i%7];
        Pair p=prepared(n);
        for(int j=0;j<(n==1&&d==1935?10:1);j++){
            common(p);free_run(p,d);
            Pair mid=p;
            common(p,d==570?1.528:1.534);free_run(p,12000);
            Pair split=p;
            if(d!=570){common(p,1.7);free_run(p,12000);}
            double z=0;
            for(auto& s:{split,p})for(auto& c:s)z=std::max(z,c.a.residual());
            auto e=[](const Chain& c){double x=c.a.lag();return 90*(x-std::round(x));};
            printf("%d,%d,%d,%d,%d,%.11g,%.11g,%d,%d,%d,%d,%.10g\n",n,d,j+1,phase(mid[0]),phase(mid[1]),e(mid[0]),e(mid[1]),phase(split[0]),phase(split[1]),phase(p[0]),phase(p[1]),z);
        }
    }
}
