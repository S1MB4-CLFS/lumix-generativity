#include "model.h"
int main() {
    puts("nh,initial,command,strength,j1,j2,j3,phase,lag,residual");
    std::vector<Chain> initial(4);
    #pragma omp parallel for num_threads(4)
    for(int i=0;i<4;i++)initial[i]=prepare(2+i%2,1<<(i/2));
    constexpr int count=201+54;
    #pragma omp parallel for schedule(dynamic) num_threads(7)
    for(int idx=0;idx<count*8;idx++){
        int i=idx/(count*2), k=idx/2%count, w=idx%2;
        auto c=initial[i];
        int offset=k<201?13:(k-201)%27;
        int a=offset/9-1,b=offset/3%3-1,d=offset%3-1;
        if(k>=201 && offset==13) continue;
        double g[]={gaps[w][0]+a,gaps[w][1]+b,gaps[w][2]+d};
        double strength=k<201?(152800+k)/1e5:(k<228?1.528:1.530);
        c.write(g,strength);
        c.advance(12000,0);
        std::printf("%d,%d,%c,%.5f,%d,%d,%d,%d,%.13g,%.10g\n",c.substeps,2+i%2,"FR"[w],strength,a,b,d,phase(c),c.a.lag(),c.a.residual());
    }
}
