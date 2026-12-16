#include <array>
#include "protocol.h"
int main(int argc,char**argv){
 const double b=atof(argv[1]); int step=atoi(argv[2]),nh=atoi(argv[3]),rest=atoi(argv[4]);
 puts("strength,phase,write,probe,gap_ms,final,lag,residual");
 #pragma omp parallel for schedule(dynamic) num_threads(7)
 for(int i=0;i<8*3*(3000/step+1);i++){
  int t=i/24*step,x=i/2%4,k=i%2; double p=std::array<double,3>{0.,.2,.8}[i/8%3];
  Chain c=start(x,.22,nh);
  c.advance(100,p); c.advance(t,0); c.write(gaps[k],b);c.advance(rest,0);
  printf("%.5f,%d,%c,%.1f,%d,%d,%.10g,%.10g\n",b,x,"FR"[k],p,t,phase(c),c.a.lag(),c.a.residual());
 }
}
