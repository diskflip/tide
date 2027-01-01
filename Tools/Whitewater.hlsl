// Cross seas. Each band advances at a different speed and heading.
// The longer wavelengths bend the short ripples and break up repetitions.


float depth = Position.z*.01-Bottom.x;
// Stretch the texture coordinates with the lifting water. Moving along
// the wave face should cover more surface than its footprint on the shelf.
float2 surface = p + float2(.64,.13)*max(0,Position.z*.01-Tide.x);
float2x2 R = float2x2(.817,-.577,.577,.817);
float2 current = surface + float2(4.1,1.53)*t;
float3 longSea = Texture2DSample(Waves,WavesSampler,current/347).rgb-.5;
float2 q = mul(R,surface)+float2(2.1,.62)*t;
float3 swell = Texture2DSample(Waves,WavesSampler,q/81+longSea.xy*.043).rgb-.5;
float2 drift = surface+float2(.98,.31)*t;
float3 chop = Texture2DSample(Waves,WavesSampler,drift/23.8+swell.xy*.065).rgb-.5;
float3 fine = Texture2DSample(Waves,WavesSampler,(mul(surface,R)+float2(.56,.18)*t)/6.13+chop.xy*.052).rgb-.5;
float2 slope = longSea.xy*.46+mul(swell.xy,R)*.53+chop.xy*.46+mul(R,fine.xy)*.31;
// Filter grazing reflections as subpixel ripples reach the horizon.
float distant = smoothstep(55,740,length((Position-Camera)*.01));
// Derive the large normal and the wake normal from the same two fields as physics.
float east = Texture2DSampleLevel(OceanGrid,OceanGridSampler,grid+float2(texel.x,0),0).r;
float west = Texture2DSampleLevel(OceanGrid,OceanGridSampler,grid-float2(texel.x,0),0).r;
float north = Texture2DSampleLevel(OceanGrid,OceanGridSampler,grid+float2(0,texel.y),0).r;
float south = Texture2DSampleLevel(OceanGrid,OceanGridSampler,grid-float2(0,texel.y),0).r;
float2 grad = float2((east-west)/(p.x<1800 ? 12 : 48),(north-south)/10);
if(inside>0)
{
    float2 stepUV = float2(1./192,0);
    float hx = Texture2DSampleLevel(WakeGrid,WakeGridSampler,patchUV+stepUV,0).r
             - Texture2DSampleLevel(WakeGrid,WakeGridSampler,patchUV-stepUV,0).r;
    float hy = Texture2DSampleLevel(WakeGrid,WakeGridSampler,patchUV+stepUV.yx,0).r
             - Texture2DSampleLevel(WakeGrid,WakeGridSampler,patchUV-stepUV.yx,0).r;
    grad += inside*float2(hx,hy)/.75;
}
// Rotate short waves into the local tangent plane, even on the steep face.
float3 bulk = normalize(float3(-grad,1));
float3 eastTangent = normalize(float3(1,0,grad.x));
float3 across = cross(bulk,eastTangent);
float2 ripples = slope*Weather.z*(.70-.39*distant);
float3 N = normalize(bulk-eastTangent*ripples.x-across*ripples.y);
// Thin shoreline lace only. The ridge stays smooth and unbroken.
float2 wash = drift+longSea.xy*5+chop.xy*.67;
float lace = Texture2DSample(Froth,FrothSampler,wash/7.9).r;
float surf = (1-smoothstep(.02,.78,depth+.19*chop.x))*(.14+.68*lace);
return float4(N,saturate(FoamAmount*surf));
