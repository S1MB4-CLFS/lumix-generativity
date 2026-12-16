#include "gate.h"
int main(int argc, char**argv){
    std::vector<Pair> all;
    Pair p=prepared(argc>1?atoi(argv[1]):1);common(p);free_run(p,1700);
    for(int t=1700;t<=2150;t++){
        all.push_back(p);free_run(p,1);
    }
    puts("ms,pre,pre_max_deg,mid,last,residual");
    #pragma omp parallel for num_threads(7) schedule(dynamic)
    for(int i=0;i<int(all.size());i++){
        Pair b=all[i]; auto r=finish(b);
        printf("%d,%02d,%.10g,%02d,%d,%.9g\n",1700+i,code(all[i]),near0(all[i]),r.mid,r.last,r.res);
    }
}
