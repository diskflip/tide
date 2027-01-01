// Blend three offset samples on a triangular lattice. Neighbours share the
// same hashed offsets along each edge, without visible square tile boundaries.
float2 p = Position.xy*.01;
float2x2 R = float2x2(.8,-.6,.6,.8);
float3 banks = Texture2DSample(Silt,SiltSampler,mul(R,p)/256).rgb-.5;
float3 bars = Texture2DSample(Silt,SiltSampler,p/46+banks.xy*.035).rgb-.5;
float2 q = p/4.25+bars.xy*.13;
float2 cell = mul(float2x2(1,-.57735,0,1.1547),q*1.26);
float2 base = floor(cell), f = frac(cell);
float upper = step(1,f.x+f.y);
float2 v = lerp(f,1-f,upper);
float3 weights = pow(saturate(float3(1-v.x-v.y,v)),2);
weights /= max(.001,dot(weights,float3(1,1,1)));
float3 soil = 0;
[unroll] for(int i=0;i<3;i++)
{
    float2 id = base+(i==0 ? float2(upper,upper) : (i==1 ? float2(1-upper,upper) : float2(upper,1-upper)));
    float3 h = frac(float3(id.xyx)*float3(.1031,.103,.0973));
    h += dot(h,h.yzx+33.33);
    float2 offset = frac((h.xx+h.yz)*h.zy);
    soil += weights[i]*(Texture2DSampleGrad(Silt,SiltSampler,q+offset,ddx(q),ddy(q)).rgb-.5);
}
float3 grain = Texture2DSample(Silt,SiltSampler,mul(R,p)*1.63+soil.xy*.027).rgb-.5;
float shade = .46+.33*banks.b+.36*bars.b+.44*soil.b+.16*grain.b;
return float3(soil.xy*1.04+bars.xy*.36+mul(grain.xy,R)*.65,shade);
