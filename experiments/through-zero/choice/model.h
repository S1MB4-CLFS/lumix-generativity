#include "protocol.h"
#include <array>
#include <string>
#include <vector>

using Trace=std::array<double,2000>;
using std::string;
void step(Chain& c, char w, double B) {
    c.write(gaps[w=='R'], B);
    c.advance(12000,0);
}
Chain prepare(int q,int nh) {
    Chain c=start(0,.22,nh);
    step(c, q==2?'R':'F', 1.7);
    for(int i=0;i<4;i++)step(c,'F',1.7);
    return c;
}
Trace measure(Chain& c) {
    Trace t;
    for(int i=0;i<2000;i++) {
        t[i]=c.a.motor();
        c.advance(1,i<100?.8:0);
    }
    return t;
}
double distance(const Trace& a, const Trace& b) {
    double s=0;
    for(int i=0;i<2000;i++)s+=(a[i]-b[i])*(a[i]-b[i]);
    return std::sqrt(s);
}
