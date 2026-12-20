// Wedge inertia is one ns-th of the full-ring units. The body is shared.
struct Stop{Run* s; double j,limit,lambda=0;};
vector<Stop> stops;
void prepareContact(double dt){
 stops.clear();
 if(!stiffness||rad<S(0).rest[120])return;
 double tip=S(0).z;
 for(auto& s:grid)for(int i=0;i<=260;i++){
    double z=(i-120)*.001;
    double d=clamp(z,tip+rad,tip+lengthBody-rad)-z;
    if(abs(d)>=rad)continue;
    double r=sqrt(rad*rad-d*d),modeValue=shapeAt(i);
    double gap=s->rest[i]-r;
    if(modeValue<1e-8){if(gap<0)throw runtime_error("solid intersection");continue;}
    if(gap+s->opening*modeValue<.003)
        stops.push_back({s.get(),-d/r/modeValue,-(s->opening+gap/modeValue)/dt});
 }
}
void constrain(double dt){
 if(stops.empty())return;
 double v=S(0).V;
 for(auto& c:stops){
    double &w=c.s->W,eff=(inertia+damping*dt+c.s->localK()*dt*dt)/ns;
    double dl=max(-c.lambda,(c.limit-w+c.j*v)/(1/eff+c.j*c.j/m));
    c.lambda+=dl;w+=dl/eff;v-=c.j*dl/m;
 }
 for(auto& s:grid)s->V=v;
}
void noOverlap(double tip){
 if(rad<S(0).rest[120])return;
 for(auto& s:grid)for(int i=0;i<=260;i++){
    double z=(i-120)*.001;
    double d=clamp(z,tip+rad,tip+lengthBody-rad)-z;
    if(abs(d)<rad&&sqrt(rad*rad-d*d)>s->table[i]+.0001)throw runtime_error("overlap");
 }
}
