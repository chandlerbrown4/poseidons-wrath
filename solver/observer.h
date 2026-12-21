#include "contact.h"
#include <memory>
double da;
int ns;
struct Receiver {
 double inclusive[3]={},center[3]={};
 pk_target target=pk_defaults();
 double via=0,contact=0,first=1,blocked=0;
 // Same quadrant weights as the score. Coordinates in mm, time in seconds.
 void record(double t,double x,double y,double ml,int centerHit){
    if(!getenv("CONTACT_MAP") || t>.2160000001)return;
    static ofstream mapFile("landing.csv");
    mapFile<<setprecision(15)<<t<<","<<x*1000<<","<<y*1000<<","<<ml<<","<<centerHit<<"\n";
 }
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
       // Independent first-contact counters. A patch hit must not suppress
       // a later cheek hit in the archived score or the other depth trials.
       for(int h=0;h<3;h++){
          if(p.midline[h]&(1ull<<j))continue;
          double height=.185+.010*h;
          if(a[2]<height && b[2]>=height){
             double f=(height-a[2])/(b[2]-a[2]);
             double x=(a[0]+f*(b[0]-a[0]))/.040;
             double y=(a[1]+f*(b[1]-a[1]))/.080;
             if(x*x+y*y<=1 && (!hit.kind || t-dt+f*dt<hit.time_s)){
                p.midline[h]|=1ull<<j;
                inclusive[h]+=sample.volume_m3*1e6;
                center[h]+=sample.volume_m3*1e6;
                if(h==1)record(t-dt+f*dt,x*.040,y*.080,sample.volume_m3*1e6,1);
                continue;
             }
          }
          if(hit.kind==1&&hit.point[2]<=.205&&!hit.interior_start){
             inclusive[h]+=hit.volume_m3*1e6;
             if(h==1)record(hit.time_s,hit.point[0],hit.point[1],hit.volume_m3*1e6,0);
          }
       }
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
