// A dispersed ring does not fill its entire receiving cell. Restrict
// incompressibility above the probe to resolved liquid. Keep all ring
// mass and momentum on the grid (including the pressure-free spray).
void phase(){
    if(!fraction)return;
    int first=offset+int(ceil(probe/h));
    fill(volume.begin()+first*N,volume.end(),0.);
    for(const auto& p:a){
        int j=int(p.z/h+offset), k=int(p.r/h+2);
        if(j>=first)volume[j*N+k]+=p.w;
    }
    for(int j=first;j<M-1;j++)for(int k=2;k<N-1;k++){
        int i=j*N+k;
        if(f[i]==wet&&volume[i]<fraction*2*pi*(k-1.5)*h*h*h)f[i]=air;
    }
}
// Optional meridional frames for viewing only. 2 mm square pixels,
// radial coordinate from 0 to 176 mm, heights from -140 to +210 mm.
void snapshot(){
    if(!frames||t+1.e-10<nextFrame)return;
    vector<unsigned char> pixels(88*175);
    for(const auto &p:a){
        int k=int(p.r*500),j=int((p.z+.14)*500);
        if(p.z<-.14||j>=175||k>=88)continue;
        auto &v=pixels[j*88+k];
        v=max(v,(unsigned char)clamp(100.+70.*p.v,1.,255.));
    }
    frames<<setprecision(10)<<t<<" "<<z<<" ";
    for(auto c:pixels)frames.put((char)c);
    nextFrame+=.004;
}
