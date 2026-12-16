#include "chain.cpp"
#include <cstdio>
#include <cstdlib>
const double gaps[][3]={{210,380,780},{780,380,210}};
int phase(Chain const& c){return (std::llround(c.a.lag())%4+4)%4;}
Chain start(int x, double alpha=.22,int nh=1){Chain c{ref,4,K,alpha,nh};c.a.q[23]=-x*pi/2;return c;}
