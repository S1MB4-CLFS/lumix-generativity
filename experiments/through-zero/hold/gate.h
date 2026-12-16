#include "experiment.h"
const int delay[]={1800,1870,1935,2000};
const int target[]={32,22,23,33};
int code(const Pair& p){return 10*phase(p[0])+phase(p[1]);}
double residual(const Pair& p){return std::max(p[0].a.residual(),p[1].a.residual());}
double near0(const Pair& p){return 90*std::max(dev(p[0]),dev(p[1]));}
double lead(Chain& c){return c.a.q[0]*180/pi;}
void match(Chain& c){
    double q=c.a.q[0];
    for(double& x:c.a.q)x-=q;
}
struct Result{int mid,last; double res;};
Result finish(Pair &p,const double *g2=R,const double *g3=R){
    common(p,1.534,g2);
    free_run(p,12000);
    int m=code(p);double r=residual(p);
    common(p,1.700,g3);
    free_run(p,12000);
    return {m,code(p),std::max(r,residual(p))};
}
