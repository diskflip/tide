// Mesh UVs store a shared phase and the measured distance to the surface.
float seed=frac(UV.x);
float bead=floor(UV.x*.5);
float height=max(.1,UV.y);
float flight=sqrt(height/4.905);
float period=flight+.33+2.4*seed;
float t=frac(T/period+frac(seed*63.13))*period;
float after=t-flight;
float a=seed*38+bead*2.86;
float kick=.73+seed*1.16;
if(bead<.5){
    // Hang under the lip before detaching.
    return float3(0,0,t<flight ? -490.5*t*t : (t<period-.23 ? 12 : (period-t)*24));
}
if(after<0 || after>kick/4.905) return float3(0,0,12);
return 100*float3(float2(cos(a),sin(a))*after*(.36+.67*seed),-height+(kick-4.905*after)*after);
