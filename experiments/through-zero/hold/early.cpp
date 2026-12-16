#include "gate.h"
int main(){
    Pair p=prepared(1);
    std::vector<Pair> cases;
    common(p);free_run(p,400);
    for(int j=400;j<=1700;j+=5){cases.push_back(p);free_run(p,5);}
    puts("ms,j2,pre,mid,max_error_deg");
    #pragma omp parallel for schedule(dynamic) num_threads(7)
    for(int i=0;i<3*int(cases.size());i++){
        int j=i/3,k=i%3-1;
        auto a=cases[j];
        double g[]={780.,380.+k,210.};
        common(a,1.534,g);free_run(a,3000);
        printf("%d,%d,%02d,%02d,%.10g\n",400+5*j,k,code(cases[j]),code(a),near0(cases[j]));
    }
}
