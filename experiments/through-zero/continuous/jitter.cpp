#include "protocol.h"
#include <array>
#include <string>
#include <iostream>
using Intervals=std::array<double,3>;
using Block=std::array<Intervals,8>;
using Trace=std::array<double,2000>;
void run(Chain& c,const Intervals &g, std::string& log,double& residual){
    c.write(g.data(),1.528);
    c.advance(12000,0);
    log+=char('0'+phase(c));
    residual=std::max(residual,c.a.residual());
}
Trace probe_copy(Chain c){
    Trace t;
    for(int i=0;i<2000;i++){
        t[i]=c.a.motor();
        c.advance(1,i<100?.8:0);
    }
    return t;
}
Intervals reverse(Intervals g){
    std::reverse(g.begin(),g.end());
    return g;
}
int main(int argc,char**argv){
    // Each history and its reverse have identical spectra, including after jitter.
    // The two tails swap the same middle blocks. Both members of each pair get the same tail.
    int nh=std::atoi(argv[1]);
    std::string a="FRFRRFFR",tail="FRFR";
    puts("id,nh,initial,jitter_ms,branch,A_path,B_path,peak_motor_diff,max_residual");
    #pragma omp parallel for schedule(dynamic) num_threads(7)
    for(int id=0;id<256;id++){
        int bound=id<128?1:5;
        unsigned seed=0x319266u+id;
        auto jitter=[&](char letter){
            Intervals k{};
            for(int i=0;i<3;i++){
                // SplitMix-style integer scrambler, separate seed for each paired trial
                unsigned z=(seed+=0x9e3779b9u);
                z=(z^(z>>16))*0x7feb352du; z=(z^(z>>15))*0x846ca68bu; z^=z>>16;
                k[i]=gaps[letter=='R'][i]+int(z%(2*bound+1))-bound;
            }
            return k;
        };
        Block g;
        for(int j=0;j<8;j++)g[j]=jitter(a[j]);
        std::array<Intervals,4> e;
        for(int j=0;j<4;j++)e[j]=jitter(tail[j]);
        Chain A=start(id%4,.22,nh),B=A;
        std::string pa,pb;
        double err=0;
        for(int j=0;j<8;j++){
            run(A,g[j],pa,err);
            run(B,reverse(g[7-j]),pb,err);
        }
        for(int br=0;br<3;br++){
            auto C=A,D=B;
            auto p=pa,q=pb;
            double mx=err;
            if(br>0)for(int j=0;j<4;j++){
                auto h=e[br==2 && (j==1 || j==2)?3-j:j];
                run(C,h,p,mx);run(D,h,q,mx);
            }
            auto s=probe_copy(C),t=probe_copy(D);
            double peak=0;
            for(int k=0;k<2000;k++)peak=std::max(peak,std::abs(s[k]-t[k]));
            printf("%d,%d,%d,%d,%s,%s,%s,%.12g,%.10g\n",id,nh,id%4,bound,br==0?"before":(br==1?"FRFR":"FFRR"),p.c_str(),q.c_str(),peak,mx);
        }
    }
}
