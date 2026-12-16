#include "protocol.h"
#include <array>
#include <string>
#include <vector>
using Trace=std::array<double,2000>;
struct Result {
    std::string path;
    int qbefore, qafter;
    double residual=0;
    Trace tr;
};
Result follow(Chain c,double probe,int gap){
    Result r;
    c.advance(100,probe);
    c.advance(gap,0);
    r.qbefore=phase(c);
    for(char letter:std::string("FRFR")){
        c.write(gaps[letter=='R'],1.528);
        c.advance(12000,0);
        r.residual=std::max(r.residual,c.a.residual());
        r.path+=char('0'+phase(c));
    }
    for(int t=0;t<2000;t++){
        r.tr[t]=c.a.motor();
        c.advance(1,t<100?.8:0);
    }
    c.advance(10000,0);
    r.qafter=phase(c);
    return r;
}
int main(){
    puts("nh,initial,early_probe,gap_ms,A_before_tail,B_before_tail,A_path,B_path,A_after_read,B_after_read,max_residual,peak_motor_diff");
    #pragma omp parallel for schedule(dynamic) num_threads(7)
    for(int idx=0;idx<12;idx++){
        int n=1<<(idx/4), x=idx%4;
        Chain a=start(x,.22,n),b=a;
        for(char w: std::string("FRFRRFFR")){a.write(gaps[w=='R'],1.528);a.advance(12000,0);}
        for(char w: std::string("FRRFFRFR")){b.write(gaps[w=='R'],1.528);b.advance(12000,0);}
        for(int gap:{900,950,1000,1900}){
            for(double p:{0.,.2,.8}){
                auto s=follow(a,p,gap),t=follow(b,p,gap);
                double peak=0;
                for(int k=0;k<2000;k++)peak=std::max(peak,std::abs(s.tr[k]-t.tr[k]));
                printf("%d,%d,%.1f,%d,%d,%d,%s,%s,%d,%d,%.10g,%.12g\n",n,x,p,gap,s.qbefore,t.qbefore,s.path.c_str(),t.path.c_str(),s.qafter,t.qafter,std::max(s.residual,t.residual),peak);
            }
        }
    }
}
