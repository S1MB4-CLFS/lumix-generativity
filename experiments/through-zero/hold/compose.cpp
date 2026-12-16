#include "gate.h"
#include <cmath>
using Trace=array<double,2000>;
Trace readout(Chain c){
    Trace t;
    for(int j=0;j<2000;++j){t[j]=c.a.motor();c.advance(1,j<100?.8:0);}
    return t;
}
double dist(const Trace& a,const Trace& b){
    double s=0;
    for(int j=0;j<2000;j++)s+=(a[j]-b[j])*(a[j]-b[j]);
    return std::sqrt(s);
}
int main(){
    auto initial=prepared(2);
    Trace tm[2];
    for(int j=0;j<2;j++){
        Chain c{ref,4,K,.22,2};
        c.a.q[N-1]=-(j+2)*pi/2;
        tm[j]=readout(c);
    }
    puts("d1,d2,d3,initial,expected,path,decoded,dist2,dist3,residual,zero_error_deg");
    #pragma omp parallel for schedule(dynamic) num_threads(7)
    for(int i=0;i<64;i++){
        auto p=initial;
        std::string pred[2],real[2];
        double err=0,tilt=0;
        for(int op:{i/16,i/4%4,i%4}){
            common(p);free_run(p,delay[op]);
            tilt=std::max(tilt,near0(p));
            if(code(p)!=0)std::abort();
            auto v=finish(p);
            err=std::max(err,v.res);
            for(int k=0;k<2;k++){
                int q=pred[k].empty()?2+k:pred[k].back()-'0';
                pred[k]+=char('0'+(q==2?target[op]/10:target[op]%10));
                real[k]+=char('0'+phase(p[k]));
            }
        }
        for(int k=0;k<2;k++){
            Trace t=readout(p[k]);
            double a=dist(t,tm[0]),b=dist(t,tm[1]);
            printf("%d,%d,%d,%d,%s,%s,%d,%.10g,%.10g,%.10g,%.10g\n",delay[i/16],delay[i/4%4],delay[i%4],2+k,pred[k].c_str(),real[k].c_str(),a<b?2:3,a,b,err,tilt);
        }
    }
}
