// Build as a separate executable. Reuse the exact solver particle and receiver.
#define main solver_main
#include "solver.cpp"
#undef main
#include <cassert>
int main(){
 ns=1;
 auto check=[](double actual,double expected){assert(abs(actual-expected)<1e-9);};
 Receiver middle;
 Particle p{0,.19,0,0,1e-6,0};
 middle.track(p,.15,0,.01,.01,0);
 check(middle.inclusive[0],1);
 check(middle.inclusive[1],0);
 p.z=.209;
 middle.track(p,.19,0,.02,.01,0);
 middle.track(p,.15,0,.03,.01,0);
 check(middle.contact,0);
 for(int i=0;i<3;i++){
  check(middle.inclusive[i],1);
  check(middle.center[i],1);
 }
 // Move the same water sideways into a cheek after crossing the patch.
 p.z=.198;p.r=.085;
 middle.track(p,.198,0,.04,.01,0);
 assert(middle.contact>0);
 for(double v:middle.inclusive)check(v,1);
 Receiver blocked;
 Particle b{.17,.158,0,0,1e-6,1};
 blocked.track(b,.135,.17,.01,.01,0);
 b.z=.209;b.r=0;
 blocked.track(b,.158,0,.02,.01,0);
 for(double v:blocked.inclusive)check(v,0);
 Receiver cheek;
 Particle c{.08,.2,0,0,1e-6,2};
 cheek.track(c,.156,.08,.01,.01,0);
 assert(cheek.contact>0);
 for(double v:cheek.inclusive)check(v,cheek.contact);
}
