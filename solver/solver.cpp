// Axisymmetric FLIP/PIC diagnostic. SI, z positive upwards. Unit pressure = rho*h/dt Pa.
#include <vector>
#include <cmath>
#include <iostream>
#include <fstream>
#include <iomanip>
#include <algorithm>
#include <string>
#include <stdexcept>
#include <chrono>
#include <sstream>
using namespace std;
constexpr double pi=3.141592653589793, rho=998, g=9.81; double rad=.0127;
double lengthBody=.100, m=.049627;
constexpr double base=-.42, catcher=.21, probe=.005;
struct Particle { double r,z,u,v,w; int id; bool via=false; bool probed=false; double theta=0, vt=0; unsigned long long stopped=0,midline[3]={}; }; // w = persistent water volume in m^3
struct Face { double a,b,old; };
enum Flag:unsigned char{ air, wet, wall, solid };
struct Row { int i; double left,right,b,c,body,dw,inv; bool L,R,B,T; bool vent; double freeV,freeU,contact=0,lip=0,impulse=0; };
#include "collar.h"
struct Config {
 double h,U,blend,cfl; int shape,its; string name,profile;
};
#include "observer.h"
struct Run : Petal{
 int max97=0;
 Receiver meter;
    double fraction=getenv("PHASE")?stod(getenv("PHASE")):.25;
    vector<double> volume;
    double nextFrame=0;
    ofstream frames;
    #include "phase.hpp"

 Config cfg;
 int nextId=0;
 double cavity=0,core=0,axisUp=0;
 double h,t=0,z=0,V,prevdt=0,init=0,pot=0,removed=0,extracted=0,peak=0,reached=0,coast=0;
 double maxBudget=0,maxDrift=0,maxDivergence=0,firstImpact=-1,bodyImpulse=0,particleImpulse=0,bottomLoss=0,bottomImpulse=0,support=0;
 int N,M,K,offset,step=0,events=0;
 vector<Particle> a;
 vector<Face> x,y;
 vector<Flag> fixed,f;
 vector<Row> rows;
 vector<double> pressure,cap,zc,table;
 ofstream launch,hist,probeLog;

 vector<double> swirl,wt,flux,initialFlux,thetaDiv,backup;
 int sector=0;
 double W=0; vector<double> rest;
 bool port=true; double discharged=0;
 bool duct(double z,double r)const{
    return jet && port && abs(z)<mouth && r>=nozzle && r<=nozzle+width;
 }
 bool inside(double z,double r)const{
    if(!jet)return r<=radius(z);
    if(abs(z)<mouth)return r<=radius(z)||duct(z,r);
    return r<=radius(z);
 }
 double radius(double y) const {
    if(!table.empty()){
        double ii=clamp(120.+y*1000.,0.,260.);
        int k=min(259,int(ii));
        if(jet&&abs(y)<mouth){
           double a=k==102?.043:table[k],b=k==137?.043:table[k+1];
           return a+(ii-k)*(b-a);
        }
        return table[k]+(ii-k)*(table[k+1]-table[k]);
    }
    if(y>=0)return sqrt(.09*.09+(.17*.17-.09*.09)*min(y/.14,1.));
    double q=clamp((y+.12)/.12,0.,1.);
    if(cfg.shape==1)q=q*q;
    if(cfg.shape==2)q=q*(2-q);
    return .045+.045*q;
 }
 double slope(double y)const{
    if(!table.empty()){
       if(y<=-.12)return 0;
       int k=min(259,int(120.+y*1000.));
       if(jet&&abs(y)<mouth)return 1000*((k==137?.043:table[k+1])-(k==102?.043:table[k]));
       return 1000*(table[k+1]-table[k]);
    }
    if(y>=0)return (.17*.17-.09*.09)/(.28*radius(y));
    if(y<=-.12)return 0;
    double q=(y+.12)/.12;
    return .375*(cfg.shape==1?2*q:cfg.shape==2?2-2*q:1);
 }
 Run(Config c):cfg(c),h(c.h),V(-c.U),
     N(ceil(.210/h)+6),M(ceil((.24-base)/h)+8),K(N*M),offset(ceil(-base/h)+3),
     x(K),y(K),fixed(K,wall),f(K),pressure(K),cap(M),zc(M),
     launch(cfg.name+"_launch.csv"),hist(cfg.name+"_history.csv"),probeLog(cfg.name+"_probe.csv"){
    volume.resize(K);if(getenv("FRAMES")) frames.open(getenv("FRAMES"),ios::binary);
    port=stoi(cfg.name)<param("PORTS",ns);
    if(!cfg.profile.empty()){
       ifstream src(cfg.profile);string line;
       if(!src)throw runtime_error("missing profile");
       while(getline(src,line)){
          replace(line.begin(),line.end(),',',' ');
          istringstream row(line);
          double y,r;
          if(!(row>>y>>r)||!isfinite(y+r)||abs(y+120.-table.size())>1.e-5||r<9||r>206)
            throw runtime_error("profile format or range");
          row>>ws; if(!row.eof())throw runtime_error("expected exactly two columns");
          table.push_back(r*.001);
       }
       if(table.size()!=261||abs(table.front()-.045)>1.e-7)throw runtime_error("profile extent");
    }
    for(int j=1;j<M-1;++j){
      double zz=zc[j]=(j-offset+.5)*h;
      cap[j]=radius(zz);
      if(zz<base||zz>catcher+h*4)continue;
      for(int k=2;k<N-1;++k){
        double r=(k-1.5)*h;
        if(!inside(zz,r))continue;
        int i=j*N+k;fixed[i]=air;
        if(zz>=0)continue;
        for(int l=0;l<4;l++){
          double rp=r+((l&1)?.25:-.25)*h,zp=zz+((l&2)?.25:-.25)*h;
          if(zp<base||!inside(zp,rp))continue;
          double weight=2*pi*rp*h*h*.25;
          a.push_back({rp,zp,0,0,weight,int(a.size())});
          init+=weight;
          pot+=rho*weight*g*zp;
        }
      }
    }
    rest=table;nextId=a.size();
    for(auto field:{&swirl,&wt,&flux,&initialFlux,&thetaDiv,&backup})field->resize(K);
    for(auto target : {&launch,&probeLog}) *target<<setprecision(15)<<"time_s,r_m,z_m,radial_ms,up_ms,water_ml,kinetic_J,apex_m,ideal_steered_m,body_tip_m,id,advect_radial_ms,advect_up_ms\n";
    hist<<setprecision(13)<<"time_s,tip_m,body_velocity_ms,liquid_ml,extracted_ml,crest_m,liquid_ke_J,liquid_delta_pe_J,body_ke_J,body_gravity_J,exported_J,bottom_loss_J,net_energy_change_J,pressure_impulse_Ns,exclusion_impulse_Ns,residual_s-1,cfl,rows,bottom_impulse_Ns,pre_step_grid_ml,pre_step_markers_ml,axis_air_m,mouth_radius_m,axis_up_ms\n";
 }
 template<bool gather> inline double kernel(vector<Face>& field,int i,double r,double s,double q,double v,double& vel){
    Face *p=&field[i];
    const double a=(1-r)*(1-s),b=r*(1-s),c=(1-r)*s,d=r*s;
    if constexpr(gather){
        double pic=p[0].a*a+p[1].a*b+p[N].a*c+p[N+1].a*d;
        double old=p[0].old*a+p[1].old*b+p[N].old*c+p[N+1].old*d;
        vel=pic;
        return pic+cfg.blend*(v-old);
    }else{
        p[0].a+=a*q*v;p[1].a+=b*q*v;p[N].a+=c*q*v;p[N+1].a+=d*q*v;
        p[0].b+=a*q;p[1].b+=b*q;p[N].b+=c*q;p[N+1].b+=d*q;
        return v;
    }
 }
 template<bool gather> inline void transfer(Particle& p,double& u,double& v){
     double r=p.r/h+2,z=p.z/h+offset;
     int k=int(r),j=int(z),k0=int(r-.5),j0=int(z-.5);
     if constexpr(!gather){
        int i=k+j*N;
        if(f[i]==air)f[i]=wet;
     }
     p.u=kernel<gather>(x,k+j0*N,r-k,z-.5-j0,p.w,p.u,u);
     p.v=kernel<gather>(y,k0+j*N,r-.5-k0,z-j,p.w,p.v,v);
 }
 void setup(double dt){
    if(stiffness){
       for(int j=97;j<=148;j++)table[j]=rest[j]+opening*shapeAt(j);
       for(int j=1;j<M-1;j++)if(abs(zc[j])<.030){
          double lim=radius(zc[j]);
          for(int k=2;k<N-1;k++)fixed[j*N+k]=(inside(zc[j],(k-1.5)*h)?air:wall);
       }
    }
    f=fixed;
    for(int j=1;j<M-1;j++){
      double dz=max({0.,z+rad-zc[j],zc[j]-(z+lengthBody-rad)});
      if(dz>=rad)continue;
      for(int k=2;(k-1.5)*(k-1.5)*h*h+dz*dz<rad*rad;++k)f[j*N+k]=solid;
    }
    fill(x.begin(),x.end(),Face{});fill(y.begin(),y.end(),Face{});
    double u=0,v=0;
    for(auto& p:a)transfer<false>(p,u,v);
    // Repair isolated single-cell marker voids surrounded by liquid.
    for(int j=1;j<M-1;++j)for(int k=2;k<N-1;k++){
       int i=j*N+k;
       if(f[i]==air && f[i+1]==wet && (k==2||f[i-1]==wet) && f[i-N]==wet && f[i+N]==wet)f[i]=wet;
    }
    phase();
    support=0;
    rows.clear();
    for(int j=1;j<M-1;++j){
      // Reflect the even axial velocity at the r = 0 axis.
      int axis=j*N+2;
      y[axis].a+=y[axis-1].a;y[axis].b+=y[axis-1].b;
      for(int k=2;k<N-1;++k){
        int i=j*N+k;
        if(f[i]!=wet){pressure[i]=0;continue;}
        double r=k-1.5, l=(r-.5)/r,higher=(r+.5)/r;
        support+=2*pi*r*h*h*h;
        bool L=f[i-1]<wall,R=f[i+1]<wall,B=f[i-N]<wall,T=f[i+N]<wall;
        // The same integrated body-face flux enters div and the body update.
        // For an impulse d = pressure*dt/(rho*h), body change is
        // d*area*h*rho/m with the signed +/- area of this surface element.
        double b=(f[i+N]==solid)-(f[i-N]==solid);
        double dw=b*(2*pi*r*h*h*h*rho/m);
        bool vent=f[i-1]==solid;
        double denom=l*L+higher*R+B+T+b*dw;
        double lip=f[i+1]==wall&&(!jet||r*h<nozzle)?higher*mode(zc[j]):0.;
        double impulse=lip*2*pi*r*h*h*h*rho/(inertia+damping*dt+localK()*dt*dt);
        denom+=lip*impulse;
        if(denom>1.e-8){
          rows.push_back({i,l,higher,1.*B,1.*T,b,dw,(vent||b<0?1.2:1.82)/denom,L,R,B,T,vent,y[i].b?y[i].a/y[i].b-g*dt:0,x[i].b?x[i].a/x[i].b:0});
          rows.back().lip=lip;rows.back().impulse=impulse;
          if(prevdt)pressure[i]*=dt/prevdt;
          else pressure[i]=dt*g*(-zc[j])/h;
        }else pressure[i]=0;
      }
    }
    for(int i=N+1;i<K-N;++i){
       auto& u=x[i];auto& v=y[i];
       u.old=u.b?u.a/u.b:0;
       v.old=v.b?v.a/v.b:0;
       u.a= f[i]>=wall||f[i-1]>=wall ? 0 : u.old;
       v.a= f[i]>=wall||f[i-N]>=wall ? 0 : v.old-dt*g;
    }
    prevdt=dt;
 }
 inline double div(const Row& q)const{
    int i=q.i;
    return q.right*x[i+1].a-q.left*x[i].a+y[i+N].a-y[i].a+V*q.body+thetaDiv[i]+W*q.lip;
 }
 inline void push(Row& q,double d){
    int i=q.i;
    if(q.vent)x[i].a=max(0.,q.freeU-(pressure[i]+d));

    x[i].a-=d*q.L;x[i+1].a+=d*q.R;
    y[i].a-=d*q.b;y[i+N].a+=d*q.c;
    // Rear face can recede into atmospheric gas. Solve the nonnegative
    // contact impulse and the body speed together. An open face has
    // free velocity minus liquid pressure, a closed one moves with V.
    if(q.body<0){
        const double baseV=V-q.dw*q.contact, free=q.freeV-pressure[i]-d;
        q.contact=max(0.,(baseV-free)/(1-q.dw));
        V=baseV+q.dw*q.contact;
        y[i].a=max(0.,free-V);
    }
    else V+=q.dw*d;W+=d*q.impulse;
 }
 void warm(){

    // Apply the previous pressure as a warm start, then perform SOR on
    // the coupled projection, including the rank-one body contribution.
    for(auto&q:rows){double d=pressure[q.i];pressure[q.i]=0;push(q,d);pressure[q.i]=d;}
 }
 void sweep(){
      for(auto&q:rows){
        double d=-q.inv*div(q); if(q.vent||q.body<0)d=-div(q)/(q.left*q.L+q.right*q.R+q.b+q.c+q.body*q.dw+q.lip*q.impulse+q.left*q.vent+(q.body<0));
        
        if(thetaDiv[q.i]!=0){
            double c=1./((q.i%N-1.5)*da);
            d/=1.+4*c*c*q.inv;
        }
        push(q,d);
        pressure[q.i]+=d;
      }
 }
 double finish(double old){
    double dv=0;
    for(auto&q:rows){double d=div(q);dv+=d*d;}
    double rms=sqrt(dv/rows.size())/h;
    maxDivergence=max(rms,maxDivergence);
    for(int i=N;i<K-N;++i)
      if(f[i]==solid&&f[i-N]==wet)y[i].a=V;
      else if(f[i-N]==solid&&f[i]==wet)y[i].a+=V;
    // Axial velocity in the first ghost column continues tangential slip.
    for(int j=1;j<M-1;j++){
        int i=j*N+2;
        while(f[i]==solid&&f[i-N]==solid)++i;
        if(i>j*N+2)y[i-1].a=y[i].a;
    }
    for(int j=1;j<M-1;++j)y[j*N+1]=y[j*N+2];
    if(stiffness)for(auto&q:rows)if(q.lip)x[q.i+1].a=W*q.lip/q.right;
    bodyImpulse+=(V-old)*m;
    // Contiguous axis gas from still water to the first liquid or solid.
    int j=offset-1;
    while(j>0&&f[j*N+2]==air)--j;
    cavity=(offset-1-j)*h;
    core=0;
    if(f[(offset-1)*N+2]==air){
        int k=2;while(f[(offset-1)*N+k]==air)++k;
        core=(k-2)*h;
    }
    axisUp=0;
    for(int i=offset;i<M-1;i++)if(f[i*N+2]==wet)axisUp=max(axisUp,y[i*N+2].a);
    if(step%25==0 && getenv("DEBUG")){
      cerr<<t*1000<<" "<<z*1000<<"  ";
      for(int j=offset;j>offset-.120/h&&j>0;j--){
         int i=j*N+2;
         int k=0;while(f[i+k]==air)k++;
         cerr<<(f[i]==solid?'X':k?char(min(k,25)+64):'.');
      }
      cerr<<endl;
    }
    return rms;
 }
 // Store first crossings by immutable ring id. PIC advects the markers, while
 // their persistent velocities carry the FLIP momentum and kinetic energy.
 void record(ostream& out, const Particle& p, double level,double oldZ,double oldR,
             double u,double v,double oldBody,double energy,double dt)const{
    double theta=(level-oldZ)/(p.z-oldZ);
    double apex=level+pow(max(0.,p.v),2)/(2*g);
    double ideal=level+(p.u*p.u+p.v*p.v)/(2*g);
    out<<t-dt+theta*dt<<','<<oldR+theta*(p.r-oldR)<<','<<level<<','
       <<p.u<<','<<p.v<<','<<p.w*1e6<<','<<energy<<','<<apex<<','<<ideal<<','
       <<oldBody+theta*(z-oldBody)<<','<<p.id<<','<<u<<','<<v<<'\n';
 }
 double move(double dt,double rms){
    double oldBody=z;
    z+=dt*V;
    if(z<base+h){
       if(firstImpact<0)firstImpact=t;
       bottomLoss+=.5*m*V*V;
       bottomImpulse-=m*V;
       z=base+h;V=0;
    }
    double kin=0,pe=0,liq=0,high=-10,maxSpeed=abs(V),reaction=0;
    double before=init-extracted;
    size_t n=0;int count97=0;
    for(auto& p:a){
       double u,v;transfer<true>(p,u,v);
       double oldR=p.r, oldZ=p.z;
       p.r+=u*dt; p.z+=v*dt;
       if(p.r<0){p.r=-p.r;p.u=-p.u;}
       if(p.z<base){p.z=base+1.e-10;p.v=max(0.,p.v);}
       if(p.r<rad&&p.z>z&&p.z<z+lengthBody){
          double h0=p.z-clamp(p.z,z+rad,z+lengthBody-rad),r2=p.r*p.r+h0*h0;
          if(r2<rad*rad&&r2>0){
             double s=sqrt(r2),nr=p.r/s,nz=h0/s;
             double delta=max(0.,-(p.u*nr+(p.v-V)*nz))/(1+rho*p.w*nz*nz/m);
             p.r=rad*nr;p.z+=(rad-s)*nz;
             p.u+=nr*delta;p.v+=nz*delta;
             reaction-=rho*p.w*nz*delta;
          }
       }
       // A stationary annular baffle separates the elastic inner surface
       // from the vertical outer slot. Close the two horizontal end faces.
       if(jet&&abs(p.z)<mouth){
          if(abs(oldZ)>=mouth && !inside(p.z,p.r)){
             p.z=copysign(mouth+1.e-10,oldZ);
             if(p.v*oldZ<0)p.v=0;
          }else if((abs(oldZ)<mouth?oldR:p.r)>=nozzle){
             if(p.r<nozzle){p.r=nozzle+1e-10;p.u=max(0.,p.u);}
             if(p.r>nozzle+width){p.r=nozzle+width-1e-10;p.u=min(0.,p.u);}
          }
       }
       if(p.r>.0089&&!duct(p.z,p.r)){
          double rr=radius(p.z);
          if(p.r>=rr){
             double d=slope(p.z);
             double proj=max(0.,p.u-p.v*d-W*mode(p.z))/(1+d*d);
             p.u-=proj;p.v+=proj*d;p.r=rr-1.e-10;
          }
       }
       double beforeAngle=p.theta;
       int gi=int(oldR/h+2)+int(oldZ/h+offset)*N;
       double picTheta=swirl[gi];
       p.vt=picTheta+cfg.blend*(p.vt-backup[gi]);
       if(picTheta || p.vt){
          double sideways=picTheta*dt, angle=atan2(sideways,p.r);
          p.theta+=angle;
          double co=cos(angle),si=sin(angle);
          double ur=p.u*co+p.vt*si;
          p.vt=p.vt*co-p.u*si;p.u=ur;
          p.r=min(hypot(p.r,sideways),(duct(p.z,p.r)?nozzle+width:radius(p.z))-1e-10);
          if(abs(angle)>da)throw runtime_error("angular CFL");
       }
       if(jet&&port&&!p.via&&oldZ<mouth&&p.z>=mouth&&oldR>=nozzle){
          p.via=true;discharged+=p.w*1e6;
       }
       if(!inside(p.z,p.r))throw runtime_error("baffle");
       if(p.z>.097)count97++;
       meter.track(p,oldZ,oldR,t,dt,beforeAngle);
       double v2=p.u*p.u+p.v*p.v+p.vt*p.vt;
       maxSpeed=max(maxSpeed,sqrt(v2));
       if(!(dt*sqrt(u*u+v*v)<h))throw runtime_error("advection CFL >=1");
       double energy=.5*rho*p.w*v2;
       if(!(v2<625&&isfinite(p.r)&&isfinite(p.z)))throw runtime_error("unbounded speed");
       if(!p.probed && p.z>=probe){
          if(!(oldZ<probe))throw runtime_error("missed first passage");
          record(probeLog,p,probe,oldZ,oldR,u,v,oldBody,energy,dt);
          p.probed=true;
       }
       if(p.z>=catcher){
          if(!(p.z>oldZ&&oldZ<catcher))throw runtime_error("invalid crossing");
          events++;extracted+=p.w;removed+=energy+rho*p.w*catcher*g;
          if(p.v>0&&catcher+v2/(2*g)>=.16)coast+=p.w;
          if(p.v>0&&catcher+p.v*p.v/(2*g)>=.16)reached+=p.w;
          record(launch,p,catcher,oldZ,oldR,u,v,oldBody,energy,dt);
          continue;
       }
       high=max(high,p.z);liq+=p.w;kin+=energy;pe+=rho*p.w*g*p.z;
       a[n++]=p;
    }
    max97=max(max97,count97);
    a.resize(n);
    // A meridional cell near the axis has less volume. Split excess ring
    // weights into equal daughters along the axis or the radial direction.
    for(size_t i=0;i<n;i++){
       auto& p=a[i];
       if((jet&&abs(abs(p.z)-mouth)<h) ||p.r>2*rad || p.w<=pi*h*h*.65*max(p.r,h*.5))continue;
       const double d=.24*h;
       if(p.z<base+d||p.z>catcher-d||p.probed||p.z>probe-d||p.r+d>=radius(p.z-d)||p.r+d>=radius(p.z+d))continue;
       double dz=p.z-clamp(p.z,z+rad,z+lengthBody-rad);
       if(p.r*p.r+dz*dz<(rad+d)*(rad+d)||p.r+d>=radius(p.z))continue;
       Particle q=p;
       p.w*=.5;q.w=p.w;q.id=nextId++;
       if(p.r>d && p.id%2){q.r-=d;p.r+=d;}
       else{q.z-=d;p.z+=d;}
       a.push_back(q);
    }
    particleImpulse+=reaction;V+=reaction/m;
    double bodyke=.5*m*V*V,gravity=-m*g*z;
    double drive=.5*m*cfg.U*cfg.U+gravity;
    waterE=kin+pe-pot+removed;
    liquid=liq;crest=max(crest,high);
    double balance=waterE+bodyke+bottomLoss-drive;
    maxBudget=max(maxBudget,balance);
    maxDrift=max(maxDrift,abs(extracted+liq-init));
    peak=max(peak,high);
    hist<<meter.contact<<','<<meter.blocked<<','<<meter.first<<',';
    hist<<t<<','<<z<<','<<V<<','<<liq*1e6<<','<<extracted*1e6<<','<<high<<','<<kin<<','<<pe-pot<<','<<bodyke<<','<<gravity<<','<<removed<<','<<bottomLoss<<','<<balance<<','<<bodyImpulse<<','<<particleImpulse<<','<<rms<<','<<maxSpeed*dt/h<<','<<rows.size()<<','<<bottomImpulse<<','<<support*1e6<<','<<before*1e6<<','<<cavity<<','<<core<<','<<axisUp<<'\n';
    
    return maxSpeed;
 }
 double waterE=0,liquid=0,crest=0;
};
#include "multi.h"
