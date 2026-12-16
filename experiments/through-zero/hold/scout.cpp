#include "experiment.h"
int main(){
    Pair p=prepared(1);
    for(auto& c:p)std::fprintf(stderr,"Before %.10g residual %.3g\n",c.a.lag(),c.a.residual());
    common(p);
    std::vector<Pair> cases;
    FILE* t=fopen("free.csv","w");
    std::fprintf(t,"ms,lag2,lag3,motor2,motor3,residual2,residual3\n");
    for(int j=0;j<=12000;j++){
        std::fprintf(t,"%d,%.14g,%.14g,%.12g,%.12g,%.10g,%.10g\n",j,p[0].a.lag(),p[1].a.lag(),p[0].a.motor(),p[1].a.motor(),p[0].a.residual(),p[1].a.residual());
        if((j<=4000 && j%10==0)||j==12000)cases.push_back(p);
        if(j<12000)free_run(p,1);
    }
    fclose(t);
    for(int i=0;i<24;i++)std::fprintf(stderr,"%d %.14g %.14g\n",i,(p[0].a.q[i]-p[1].a.q[i])/(pi/2),p[0].a.v[i]-p[1].a.v[i]);
    puts("delay,pre2,pre3,dev2,dev3,command,strength,end2,end3,lag2,lag3");
    double b[]={1.534,1.7,1.528};
    #pragma omp parallel for schedule(dynamic) num_threads(7)
    for(int idx=0;idx<(int)cases.size()*6;idx++){
        int j=idx/6,w=idx%2;
        double strength=b[idx%6/2];
        auto orig=cases[j], cp=orig;
        common(cp,strength,w?R:F);free_run(cp,3000);
        printf("%d,%d,%d,%.8g,%.8g,%c,%.3f,%d,%d,%.10g,%.10g\n",j==401?12000:j*10,phase(orig[0]),phase(orig[1]),dev(orig[0]),dev(orig[1]),"FR"[w],strength,phase(cp[0]),phase(cp[1]),cp[0].a.lag(),cp[1].a.lag());
    }
}
