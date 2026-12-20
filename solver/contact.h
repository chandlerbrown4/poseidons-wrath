#ifndef PK_DEPOSITION_CONTACT_H
#define PK_DEPOSITION_CONTACT_H
/* C99. SI units. Coordinate order is lateral, fore-aft, UP (x,z,y in flow.cpp).
 * A parcel is one persistent material quadrature point. Its volume is already
 * liquid volume, not the geometric volume of its host cell. */
#include <math.h>
typedef struct {
    double half_width, half_length, half_height, gap;
    double center_x, center_z, center_y, yaw_rad, pitch_rad, compression_m;
    double seat_bottom, seat_top, opening_x, opening_z, seat_half_x, seat_half_z;
    int seat_enabled;
} pk_target;

typedef struct {
    double volume_m3;
    int disposition; /* 0 airborne, 1 first contact claimed, 2 intercepted by seat */
} pk_parcel;

typedef struct {
    int kind, side; /* -1 invalid, 0 no event, 1 target, 2 blocked. Side is -1/+1. */
    double volume_m3, time_s, point[3], normal[3], speed_ms, approach_ms;
    double surface[3]; /* unit ellipsoid coordinates for surface-bin lookup */
    int interior_start;
} pk_contact;

static inline pk_target pk_defaults(void) {
    pk_target t={.0575,.1,.045,.05,0,0,.205,0,0,0,.14,.155,.16,.16,.18,.2,1};
    return t;
}

static inline pk_parcel pk_sample(double volume_m3) {
    pk_parcel p={volume_m3,0};
    return p;
}

static inline int pk_dimensions(const pk_target *t,double radii[3]) {
    if (!t || !(t->half_width>0 && t->half_length>0 && t->half_height>0 &&
               t->gap>=0 && t->compression_m>=0 && t->compression_m<t->half_height &&
               isfinite(t->center_x) && isfinite(t->center_y) && isfinite(t->center_z) &&
               isfinite(t->yaw_rad) && isfinite(t->pitch_rad) && isfinite(t->gap) &&
               isfinite(t->half_height) && isfinite(t->half_width) && isfinite(t->half_length)))
        return 0;
    if(t->seat_enabled &&
       !(t->seat_top>t->seat_bottom && t->opening_x>0 && t->opening_z>0 &&
         t->opening_x<=t->seat_half_x && t->opening_z<=t->seat_half_z &&
         isfinite(t->seat_bottom) && isfinite(t->seat_top) &&
         isfinite(t->seat_half_x) && isfinite(t->seat_half_z))) return 0;
    radii[2]=t->half_height-t->compression_m;
    /* Constant-volume flattening about a fixed pair of lobe centers.
       Center translated down to keep the underside clearance unchanged at zero pitch. */
    double spread=sqrt(t->half_height/radii[2]);
    radii[0]=t->half_width*spread;
    radii[1]=t->half_length*spread;
    return isfinite(radii[1]) && radii[0]<=t->half_width+t->gap/2;
}

static inline double pk_inner(const double a[3],const double b[3]) {
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
}

static inline void pk_local(const pk_target *t,const double v[3],double u[3]) {
    double c=cos(t->yaw_rad),s=sin(t->yaw_rad);
    double a=cos(t->pitch_rad),b=sin(t->pitch_rad);
    double l=v[0]-t->center_x, r=v[1]-t->center_z;
    double f=-s*l+c*r, h=v[2]-t->center_y+t->compression_m;
    u[0]=c*l+s*r;
    u[1]=a*f+b*h;
    u[2]=-b*f+a*h;
}

/* First point inside the seat slab and outside its elliptical aperture.
   The aperture is convex, so if both clipped ends are inside it, the segment is clear. */
static inline double pk_seat_fraction(const pk_target *t,const double start[3],const double delta[3]){
    if(!t->seat_enabled)return 2.;
    double lo[3]={-t->seat_half_x,-t->seat_half_z,t->seat_bottom};
    double hi[3]={t->seat_half_x,t->seat_half_z,t->seat_top};
    double enter=0,leave=1;
    for(int k=0;k<3;k++){
        if(delta[k]==0){
            if(start[k]<lo[k]||start[k]>hi[k])return 2.;
        } else {
            double x1=(lo[k]-start[k])/delta[k],x2=(hi[k]-start[k])/delta[k];
            enter=fmax(enter,fmin(x1,x2));
            leave=fmin(leave,fmax(x1,x2));
        }
    }
    if(leave<enter)return 2.;
    double a=start[0]/t->opening_x,b=start[1]/t->opening_z;
    double u=delta[0]/t->opening_x,v=delta[1]/t->opening_z;
    double p=u*u+v*v,q=a*u+b*v,r=a*a+b*b-1;
    if((p*enter+2*q)*enter+r>=0)return enter;
    if((p*leave+2*q)*leave+r<0 || p==0)return 2.;
    return fmax(enter,fmin(leave,(-q+sqrt(fmax(0.,q*q-p*r)))/p));
}

static inline pk_contact pk_trace(const pk_target *t,pk_parcel *packet,
                                   const double from[3],const double to[3],
                                   double t0,double t1){
    pk_contact ev={0,0,0,0,{0,0,0},{0,0,0},0,0,{0,0,0},0};
    double radius[3],start[3],end[3],delta[3];
    if(!pk_dimensions(t,radius)||!packet||!from||!to||
       !(packet->volume_m3>0&&isfinite(packet->volume_m3)&&isfinite(t0)&&isfinite(t1)&&t1>t0)||
       packet->disposition<0||packet->disposition>2){
        ev.kind=-1;return ev;
    }
    for(int k=0;k<3;k++){
        delta[k]=to[k]-from[k];
        if(!isfinite(delta[k])){ev.kind=-1;return ev;}
    }
    if(packet->disposition)return ev;
    pk_local(t,from,start);pk_local(t,to,end);
    double first=pk_seat_fraction(t,from,delta);
    if(first<=1)ev.kind=2;
    for(int side=-1;side<=1;side+=2){
        double a[3],d[3];
        for(int k=0;k<3;k++){
            a[k]=(start[k]-(k==0?side*(t->half_width+t->gap*.5):0.))/radius[k];
            d[k]=(end[k]-start[k])/radius[k];
        }
        double A=pk_inner(d,d),B=pk_inner(a,d),C=pk_inner(a,a)-1.;
        double w=0;
        if(C>=-1e-13){
            double disc=B*B-A*C;
            /* A tangent has zero inward crossing measure. */
            if(B>=0 || disc<=1e-14*A || A==0)continue;
            w=fmax(0.,C/(-B+sqrt(disc)));
        }
        if(w>1+1e-12 || w>=first)continue;
        ev.kind=1;ev.side=side;ev.interior_start=C< -1e-13;
        first=fmin(1.,w);
        for(int k=0;k<3;k++)ev.surface[k]=a[k]+first*d[k];
    }
    if(!ev.kind)return ev;
    packet->disposition=ev.kind;
    ev.volume_m3=packet->volume_m3;
    ev.time_s=t0+(t1-t0)*first;
    ev.speed_ms=sqrt(pk_inner(delta,delta))/(t1-t0);
    for(int k=0;k<3;k++)ev.point[k]=from[k]+delta[k]*first;
    if(ev.kind==1&&!ev.interior_start){
        double n[3];
        for(int k=0;k<3;k++)n[k]=ev.surface[k]/radius[k];
        double norm=sqrt(pk_inner(n,n));
        double c=cos(t->yaw_rad),s=sin(t->yaw_rad);
        double a=cos(t->pitch_rad),b=sin(t->pitch_rad);
        double f=a*n[1]-b*n[2];
        ev.normal[0]=(c*n[0]-s*f)/norm;
        ev.normal[1]=(s*n[0]+c*f)/norm;
        ev.normal[2]=(b*n[1]+a*n[2])/norm;
        ev.approach_ms=fmax(0.,-pk_inner(ev.normal,delta)/(t1-t0));
    }
    return ev;
}
#endif
