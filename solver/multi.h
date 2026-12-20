// Periodic finite volumes. Each wedge stores quantities scaled to a full ring.
// All extensive quantities are averaged over wedges, except the receiver.
vector<unique_ptr<Run>> grid;
Run& S(int i){return *grid[(i+ns)%ns];}
double commonSpeed(){
 if(ns==1)return S(0).V; double v=0;
 for(auto& s:grid)v+=s->V/ns;
 for(auto& s:grid)s->V=v;
 return v;
}
#include "contact11.h"
void angularSetup(){
 for(auto& ptr:grid){
    auto& s=*ptr;
    fill(s.swirl.begin(),s.swirl.end(),0.);
    fill(s.wt.begin(),s.wt.end(),0.);
    for(auto& p:s.a){
       int i=int(p.r/s.h+2)+int(p.z/s.h+s.offset)*s.N;
       s.swirl[i]+=p.vt*p.w;s.wt[i]+=p.w;
    }
    for(int i=0;i<s.K;i++)if(s.wt[i])s.swirl[i]/=s.wt[i];
    s.backup=s.swirl;
 }
 for(int j=0;j<ns;j++){
    auto& s=S(j);auto& b=S(j+1);
    for(int i=0;i<s.K;i++){
       s.initialFlux[i]=s.f[i]>=wall||b.f[i]>=wall?0:.5*(s.swirl[i]+b.swirl[i]);
       s.flux[i]=s.initialFlux[i];
    }
 }
}
void angular(bool last){
 // Azimuthal pressure differences are evaluated from the same sweep for all wedges.
 for(int j=0;j<ns;j++){
    auto& s=S(j);auto& b=S(j+1);auto& a=S(j-1);
    for(auto& row:s.rows){
       int i=row.i;double c=1./((i%s.N-1.5)*da);
       double l=a.f[i]<wall?a.initialFlux[i]+c*(a.pressure[i]-s.pressure[i]):0;
       double r=b.f[i]<wall?s.initialFlux[i]+c*(s.pressure[i]-b.pressure[i]):0;
       s.thetaDiv[i]=c*(r-l);
       if(last)s.swirl[i]=.5*(l+r);
    }
 }
}
#include "frames.h"
int main(int argc,char**argv){
 try{
 if(argc!=9)throw runtime_error("wedges h speed steps duration diameter length grams");
 ns=stoi(argv[1]);if(ns<1||96%ns)throw runtime_error("invalid sectors");
 da=2*pi/ns;
 double h=stod(argv[2])*.001,U=stod(argv[3]),end=stod(argv[5]);
 int its=stoi(argv[4]);
 rad=stod(argv[6])*.0005;lengthBody=stod(argv[7])*.001;m=stod(argv[8])*.001;
 for(int i=0;i<ns;i++){
    string id=to_string(i);
    grid.emplace_back(new Run(Config{h,U,.99,.42,0,its,id,"wall"+id}));
    S(i).sector=i;S(i).ratio=1+spread*cos(i*da);
    for(auto& p:S(i).a)p.theta=(i+.5)*da;
 }
 if(jet)for(int i=0;i<=260;i++){
    double r=S(0).rest[i];
    modulation.push_back(abs(i-120)<18?pow(clamp((.043-r)/(.043-S(0).rest[120]),0.,1.),flex):0.);
 }
 double time=0,speed=U,err=0,res=0,gain=0,cfl=0,gap=0,peak=0,spin=0;
 double passage=-1,clear=-1,benchmark=0;
 bool follow=getenv("FOLLOW");

 while(time<end-1e-10){
    double dt=min({end-time,.001,h*param("COURANT",.42)/(speed+.02)});
    if(getenv("VERIFY216")&&time<.216-1e-10)dt=min(dt,.216-time);
    if(dt<1e-6&&end-time>1e-6&&abs(time+dt-.216)>1e-10)throw runtime_error("step");
    time+=dt;

    double support=0,volume=0;
    for(auto& s:grid){
       s->W=s->predict(dt,s->W);s->t=time;s->V-=g*dt;s->setup(dt);s->warm();
       support+=s->support;volume+=s->init-s->extracted;
    }
    gap=max(gap,abs(support-volume)/volume);
    commonSpeed();prepareContact(dt);if(ns>1)angularSetup();
    for(int it=0;it<its;it++){
       if(ns>1)angular(false);
       for(auto& s:grid)s->sweep();
       commonSpeed();constrain(dt);
    }
    if(ns>1)angular(true);
    if(stiffness)for(auto& s:grid){
       s->stepLip(time,dt,s->W,s->z);
       for(int j=97;j<=148;j++)s->table[j]=s->rest[j]+s->opening*shapeAt(j);
    }
    noOverlap(S(0).z+dt*S(0).V);
    double energy=0,drift=0;speed=0;
    vector<vector<Particle>> cross(ns);
    for(auto& ptr:grid){
       auto& s=*ptr;
       double rms=s.finish(s.V);res=max(res,rms*dt);
       speed=max(speed,s.move(dt,rms));
       energy+=s.waterE/ns;drift+=(s.liquid+s.extracted-s.init)/ns;
       peak=max(peak,s.crest);
       if(s.firstImpact>=0)throw runtime_error("floor");
       if(ns==1){s.step++;continue;} int count=0;
       for(auto& p:s.a){
          spin=max(spin,abs(p.vt));
          int dest=(int(floor(p.theta/da))%ns+ns)%ns;
          if(dest==s.sector){if(&p!=&s.a[count])s.a[count]=p;count++;}
          else {
             if(!S(dest).inside(p.z,p.r)){p.theta=(s.sector+.5)*da;p.vt=0;s.a[count++]=p;}
             else cross[dest].push_back(p);
          }
       }
       s.a.resize(count);s.step++;
    }
    for(int i=0;i<ns;i++)S(i).a.insert(S(i).a.end(),cross[i].begin(),cross[i].end());
    double V=commonSpeed(),z=S(0).z;
    if(clear<0&&z+lengthBody<=0)clear=time;
    if(passage<0&&z+lengthBody<=-.12)passage=time;
    double drive=m*(.5*U*U-g*z);
    for(auto& s:grid)energy+=(s->loss+s->stored(s->opening)+.5*inertia*s->W*s->W)/ns;
    gain=max(gain,(energy+.5*m*V*V-drive)/drive);
    err=max(err,abs(drift)*1e6);cfl=max(cfl,speed*dt/h);

    if(!isfinite(gain+speed+res+energy+V)||gain>.05)throw runtime_error("energy");
    if(abs(time-.216)<1e-10)for(auto& s:grid)benchmark+=s->meter.contact;
    if(getenv("CLEFT") && time<=.216+1e-10){
       static ofstream out("cleft");
       if(ns!=1)throw runtime_error("cleft output requires one sector");
       out<<setprecision(16)<<time;
       for(double v:S(0).meter.inclusive)out<<" "<<v;
       for(double v:S(0).meter.center)out<<" "<<v;
       out<<"\n";
    }
    if(getenv("CAPTURE"))snapshot(time);
    if(time>=.216-1e-10&&follow&&passage>0)break;
 }
 double outlet=0,through=0;
 for(auto& s:grid){outlet+=s->discharged/ns;through+=s->meter.via;}
 double dose=0,first=1;
 for(auto&s:grid){dose+=s->meter.contact;first=min(first,s->meter.first);}
 double largest=0,least=1,peakLoad=0,fired=-1,late=-1,work=0;
 for(auto& s:grid){
   largest=max(largest,s->largest);least=min(least,s->largest);peakLoad=max(peakLoad,s->peakLoad);
   work+=s->stored(s->largest)/ns;
   if(s->fired>=0){fired=fired<0?s->fired:min(fired,s->fired);late=max(late,s->fired);}
 }
 cout<<setprecision(12)<<dose<<" "<<first<<" "<<gain<<" "<<err<<" "<<gap<<" "<<cfl<<" "<<res<<" "<<peak*1000<<" "<<spin<<" "<<clear<<" "<<passage<<" "<<S(0).z*1000<<" "<<S(0).V<<" "<<largest*1000<<" "<<work<<" "<<time<<" "<<benchmark<<" "<<outlet<<" "<<through<<" "<<fired<<" "<<peakLoad<<" "<<least*1000<<" "<<late<<" "<<S(0).max97<<" "<<S(0).init*1e6<<endl;
 return 0;
 }catch(exception&e){cerr<<e.what()<<endl;return 2;}
}
