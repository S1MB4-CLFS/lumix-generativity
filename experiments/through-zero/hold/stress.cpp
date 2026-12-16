#include "gate.h"
int main(){
    auto prep=prepared(2);
    puts("delay,block,j1,j2,j3,pre,max_error_deg,mid,last,residual");
    #pragma omp parallel for schedule(dynamic) num_threads(7)
    for(int i=0;i<4*3*27;i++){
        int block=i/27%3,d=delay[i/81],x=i/9%3-1,y=i/3%3-1,z=i%3-1;
        double g[]={780.+x,380.+y,210.+z};
        auto p=prep;
        common(p,1.534,block==0?g:R);free_run(p,d);
        int q=code(p);double e=near0(p);
        auto r=finish(p,block==1?g:R,block==2?g:R);
        printf("%d,%d,%d,%d,%d,%02d,%.12g,%02d,%d,%.10g\n",d,block+1,x,y,z,q,e,r.mid,r.last,r.res);
    }
}
