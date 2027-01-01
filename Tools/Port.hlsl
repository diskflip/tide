// Optical path only outside the glass. The ocean mesh itself stays visible.
float3 p=Position*.01;
float2 grid=(float2(p.x/6,p.y/5)+.5)/512;
float sea=Texture2DSampleLevel(OceanGrid,OceanGridSampler,grid,0).r;
float depth=sea-p.z;
float wet=smoothstep(-.04,.04,depth);
float2 uv=p.yz*float2(.014,.009)+float2(.005,.003)*FlowTime;
float3 wav=Texture2DSample(Wind,WindSampler,uv).rgb-.5;
float3 shafts=Texture2DSample(Wind,WindSampler,uv*float2(.47,.08)+wav.xy*.012).rgb;
float light=saturate(.48-.67*Eye.z+.15*wav.z+.21*shafts.g);
float3 water=lerp(float3(.001,.024,.073),float3(.022,.385,.54),pow(light,2.4));
water*=.53+.47*exp(-.033*max(depth-18,0));
// Intersect each view ray with a different migration lane beyond the ports.
// Lengths in metres, animated flukes lag the bend of the tail.
if (depth>0 && Eye.x<-.05)
{
    for(int lane=0; lane<3; lane++)
    {
        float i=lane;
        float range=17+19*i;
        float2 at=p.yz-Eye.yz*(range/Eye.x);
        float dir=lane==1 ? -1 : 1;
        float t=FlowTime*(1.45+.25*i)+4*i;
        float head=dir*(frac((FlowTime*(3.3+i)+16+21*i)/110)*110-39);
        float altitude=-29+6*i+1.2*sin(t*.51);
        float2 q=(at-float2(head,altitude))/(15+4*i);
        float u=q.x*dir;
        float a=saturate(-u*1.9);
        float v=q.y-.12*a*a*sin(t+6*u)-.04*u;
        float r=sqrt(saturate(1-pow(abs(u*2),2.0)))*(.112+.073*sin(u*6+.33));
        float body=max(abs(v)-r,abs(u)-.5);
        float fluke=max(abs(v+.32*(u+.5))-.057*sqrt(saturate(1-pow(abs((u+.54)*12),2.0))),abs(u+.54)-.084);
        float fin=max(abs(v+.089-(u-.17)*(.53+.24*cos(t*.64)))-.033*sqrt(saturate(1-pow(abs((u-.018)*5.6),2.0))),abs(u-.018)-.178);
        float dorsal=max(abs(u+.1+.51*v)-max(0,.055-.27*v),abs(v-.107)-.072);
        float d=min(min(body,fluke),min(fin,dorsal));
        float mask=1-smoothstep(-.003,.003+.002*i,d);
        water=lerp(water,water*(.09+.19*i+.13*saturate(v*7)),mask*smoothstep(altitude+3,altitude+9,sea));
    }
}
float surface=1-smoothstep(.01,.15,abs(depth));
float edge=pow(1-abs(Eye.x),3);
float opacity=lerp(.035+edge*.22,.12+.84*Fog,wet);
return float4(lerp(float3(.17,.22,.25),water,wet)+surface*.22,saturate(opacity+.29*surface));
