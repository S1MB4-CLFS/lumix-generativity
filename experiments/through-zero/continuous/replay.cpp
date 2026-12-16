#include "protocol.h"
#include <array>
#include <string>
#include <vector>
#include <sstream>
#include <iostream>

using Trace=std::array<double,2000>;
Trace probe(Chain &c, double p) {
    Trace a;
    for(int t=0;t<2000;t++){
        a[t]=c.a.motor();
        c.advance(1,t<100?p:0);
    }
    c.advance(10000,0);
    return a;
}
struct Trial {int id, x, nh, rest, j1, j2, j3; double b, alpha, p; std::string word;};
int main(int argc, char**argv){
    std::vector<Trial> jobs; Trial u;
    while(std::cin>>u.id>>u.x>>u.nh>>u.rest>>u.j1>>u.j2>>u.j3>>u.b>>u.alpha>>u.p>>u.word)jobs.push_back(u);
    FILE* out=fopen(argv[1],"wb");
    if(!out || jobs.empty()) return 1;
    puts("id,initial,nh,quiet_ms,j1,j2,j3,strength,alpha,probe,word,path,lag,max_residual,after_probe,probe_residual");
    #pragma omp parallel for ordered schedule(dynamic) num_threads(7)
    for(int i=0;i<int(jobs.size());++i){
        auto r=jobs[i];
        Chain c=start(r.x,r.alpha,r.nh);
        double f[3]={210.+r.j1,380.+r.j2,780.+r.j3}, rev[3]={f[2],f[1],f[0]};
        std::string path; double err=0;
        if(r.word!="-") for(char k:r.word){
            c.write(k=='F'?f:rev,r.b);
            c.advance(r.rest,0);
            err=std::max(err,c.a.residual());
            path+=char('0'+phase(c));
        }
        double lag=c.a.lag();
        Trace tr=probe(c,r.p);
        #pragma omp ordered
        {
            printf("%d,%d,%d,%d,%d,%d,%d,%.12g,%.4g,%.4g,%s,%s,%.14g,%.10g,%d,%.10g\n",r.id,r.x,r.nh,r.rest,r.j1,r.j2,r.j3,r.b,r.alpha,r.p,r.word.c_str(),path.c_str(),lag,err,phase(c),c.a.residual());
            fwrite(tr.data(),sizeof(double),tr.size(),out);
        }
    }
    return fclose(out);
}
