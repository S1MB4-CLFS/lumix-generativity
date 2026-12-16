#include "protocol.h"
int main(int argc,char**argv){
int first=atoi(argv[1]),last=atoi(argv[2]),step=atoi(argv[3]),rest=atoi(argv[4]),nh=atoi(argv[5]);
double alpha=atof(argv[6]);
puts("strength_milli,initial,command,final,lag,residual");
#pragma omp parallel for schedule(dynamic) num_threads(7)
for(int i=0;i<8*((last-first)/step+1);i++){
 int b=first+i/8*step,x=i/2%4,k=i%2;
 Chain c=start(x,alpha,nh);
 c.write(gaps[k],b/1000.);
 c.advance(rest,0);
 printf("%d,%d,%c,%d,%.12g,%.10g\n",b,x,"FR"[k],phase(c),c.a.lag(),c.a.residual());
}
return 0;
}
