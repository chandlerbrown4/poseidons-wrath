// Sample persistent liquid markers. Coordinates in quarter mm, speed in cm/s.
void snapshot(double t){
 static double next=0;
 static ofstream out("slices",ios::binary);
 if(t<next && abs(t-.216)>1e-10 && !(getenv("FOLLOW")&&t>=.216&&S(0).z+lengthBody<=-.12))return;
 next+=.003;
 double target=0;
 for(auto&s:grid)target+=s->meter.contact;
 double a[]={t,S(0).z,S(0).opening,target,S(0).fired,S(0).V};
 out.write((char*)a,sizeof(a));
 vector<array<uint16_t,4>> data;
 for(auto&s:grid)for(auto&p:s->a){
    if(p.z<-.12||p.z>.21)continue;
    unsigned key=unsigned(p.id)*2654435761u;
    if(p.z<0 && (key>>24)>(jet?49:6))continue;
    data.push_back({uint16_t(round(p.r*4000)),uint16_t(round((p.z+.12)*4000)),uint16_t(round(min(65535.,hypot(p.u,p.v)*100))),uint16_t(key>>8)});
 }
 uint32_t n=data.size();out.write((char*)&n,4);out.write((char*)data.data(),8*n);
}
