#include "contact.h"
#include <memory>
double da;
int ns;
struct Receiver {
 pk_target target=pk_defaults();
 double via=0,contact=0,first=1,blocked=0;
 void track(Particle& p,double z,double r,double t,double dt,double start){
    if(max(p.z,z)<.14)return;
    int n=ns==1?24:96/ns;
    for(int j=0;j<n;j++){
       if(p.stopped&(1ull<<j))continue;
       double off=ns==1?(j+.5)*pi/48-pi:((j+.5)/n-.5)*da;
       double a[]={r*cos(start+off),r*sin(start+off),z},b[]={p.r*cos(p.theta+off),p.r*sin(p.theta+off),p.z};
       auto sample=pk_sample(p.w/(n*ns));
       auto hit=pk_trace(&target,&sample,a,b,t-dt,t);
       if(hit.kind<0)throw runtime_error("contact");
       if(hit.kind){
          p.stopped|=1ull<<j;
          if(hit.kind==1&&hit.point[2]<=.205&&!hit.interior_start){
              if(getenv("CAPTURE")){static ofstream hits("hits.csv");hits<<setprecision(14)<<hit.time_s<<","<<hit.point[0]<<","<<hit.point[1]<<","<<hit.point[2]<<","<<hit.volume_m3*1e6<<"\n";}
              first=min(first,hit.time_s);contact+=hit.volume_m3*1e6;if(p.via)via+=hit.volume_m3*1e6;
          }
       }
    }
 }
};
