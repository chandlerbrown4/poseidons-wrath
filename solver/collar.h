double param(const char*k,double def){auto p=getenv(k);return p?stod(p):def;}
const double stiffness=param("SPRING",0),damping=param("DAMP",2),inertia=param("MASS",.015);
const double nozzle=param("NOZZLE",0)*.001,width=0,mouth=.018,trip=param("TRIP",0);
const bool jet=nozzle>0;
const double detent=param("DETENT",0),stroke=param("STROKE",.4)*.001;
const double depth=param("DEPTH",0)*.001;
const double flex=param("FLEX",1),spread=param("SPREAD",0);
vector<double> modulation;
double mode(double z){
    if(!jet)return 0;
    double a=clamp(120.+1000*z,0.,260.);int i=min(259,int(a));
    return modulation[i]+(modulation[i+1]-modulation[i])*(a-i);
}
double shapeAt(double index){return mode((index-120)*.001);}
// The per-wedge state uses equivalent full-ring units, as do the FLIP particles.
struct Petal{
    double opening=0,largest=0,peakLoad=0,fired=-1,loss=0,ratio=1,freeW=0;
    double localK()const{return ratio*(stiffness+(opening<stroke&&fired<0?detent:0));}
    double stored(double x)const{return .5*ratio*(stiffness*x*x+(fired<0?detent:0)*pow(min(stroke,x),2));}
    double predict(double dt,double w){
        return freeW=(inertia*w-localK()*opening*dt)/(inertia+damping*dt+localK()*dt*dt);
    }
    void stepLip(double t,double dt,double &w,double tip){
        if(fired<0){
            double load=(w-freeW)*(inertia+damping*dt+localK()*dt*dt)/dt;
            peakLoad=max(peakLoad,load);
            if((depth>0?-tip>=depth:(trip>0&&peakLoad>1&&load<=peakLoad*trip))||opening>=stroke){
                loss=stored(opening)-.5*ratio*stiffness*opening*opening;
                fired=t;
            }
        }
        opening+=dt*w;
        if(opening<0){opening=0;w=0;}
        largest=max(largest,opening);
        if(opening>.03)throw runtime_error("travel");
    }
};
