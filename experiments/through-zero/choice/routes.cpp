#include "model.h"
int main(){
    puts("nh,initial,lag_before,mode,strength,blocks,path,lag_after,max_settled_residual,d2,d3");
    std::vector<string> words{""};
    for(int i=0;i<15;i++) for(char w:{'F','R'}) words.push_back(words[i]+w);
    words.erase(words.begin());
    words.push_back("FFFFFFFFFFFF");
    std::vector<Chain> initial(6);
    #pragma omp parallel for num_threads(6)
    for(int i=0;i<6;i++)initial[i]=prepare(2+i%2,1<<(i/2));
    #pragma omp parallel for schedule(dynamic) num_threads(7)
    for(int idx=0;idx<6*34;idx++){
        int i=idx/34, j=idx%34;
        Chain c=initial[i];
        int q=phase(c);
        double lag=c.a.lag(), err=c.a.residual(), d2=-1, d3=-1;
        double b=(j==31 || j==32)?1.530:1.528;
        string sequence, path;
        if(j==33){
            Chain m2=start(2,.22,c.substeps),m3=start(3,.22,c.substeps);
            Trace tr=measure(c);
            d2=distance(tr,measure(m2));d3=distance(tr,measure(m3));
            sequence=d2<d3?"R":"F";
        }else if(j==31)sequence="R";
        else if(j==32)sequence="FFFFFFFFFFFF";
        else sequence=words[j];
        for(char w:sequence){
            step(c,w,b);
            path+=char('0'+phase(c));
            err=std::max(err,c.a.residual());
        }
        std::printf("%d,%d,%.13g,%s,%.3f,%s,%s,%.13g,%.12g,%.10g,%.10g\n",
           c.substeps,q,lag,j==33?"read":"fixed",b,sequence.c_str(),path.c_str(),c.a.lag(),err,d2,d3);
    }
}
