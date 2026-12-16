#include "model.h"
int main(){
    puts("nh,initial,command,strength,j1,j2,j3,phase,path,residual");
    std::vector<Chain> seeds(8);
    #pragma omp parallel for num_threads(7)
    for(int i=0;i<8;i++)seeds[i]=prepare(2+i%2,1<<(i/2));
    #pragma omp parallel for schedule(dynamic) num_threads(7)
    for(int x=0;x<16+7*54;x++){
        const bool narrow=x<16;
        int i=narrow?x/2:2+(x-16)%2;
        int w=narrow?x%2:1;
        double strength=narrow?1.52925:(1530+(x-16)/54*2)/1000.;
        int jitter=narrow?13:(x-16)/2%27;
        int j1=jitter/9-1,j2=(jitter/3)%3-1,j3=jitter%3-1;
        double g[]={gaps[w][0]+j1,gaps[w][1]+j2,gaps[w][2]+j3};
        Chain c=seeds[i];
        string path;
        double err=0;
        for(int j=0;j<(narrow && w==0?12:1);j++){
            c.write(g,strength);c.advance(12000,0);
            err=std::max(err,c.a.residual());
            path+=char('0'+phase(c));
        }
        printf("%d,%d,%c,%.5f,%d,%d,%d,%c,%s,%.10g\n",c.substeps,2+i%2,"FR"[w],strength,j1,j2,j3,path[0],path.c_str(),err);
    }
}
