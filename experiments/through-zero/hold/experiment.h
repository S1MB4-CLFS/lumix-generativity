#include "chain.cpp"
#include <cstdio>
#include <array>
#include <vector>
#include <string>
#include <cstdlib>
using std::array;
const double F[]={210,380,780}, R[]={780,380,210};
int phase(const Chain& c){return (std::llround(c.a.lag())%4+4)%4;}
Chain prepare(int q,int n){
    Chain c{ref,4,K,.22,n};
    for(int j=0;j<5;j++){
        c.write(j==0 && q==2 ? R:F,1.700);
        c.advance(12000,0);
    }
    return c;
}
array<Chain,2> prepared(int n){return {prepare(2,n),prepare(3,n)};}
using Pair=array<Chain,2>;
void common(Pair &p,double b=1.534,const double *g=R){
    for(auto& c:p)c.write(g,b);
}
void free_run(Pair &p,int ms){for(auto& c:p)c.advance(ms,0);}
double dev(const Chain& c){return std::abs(c.a.lag()-std::round(c.a.lag()));}
