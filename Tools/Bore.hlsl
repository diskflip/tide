// FWaterField grid coordinates. The ocean repeats across Y only.
// The wake grid follows the player in whole cells with absorbing edges.
float2 p = Position.xy*.01;
float t = Weather.y;
float2 texel = 1.0/float2(512,512);
float2 grid = (float2(clamp(min(p.x/6,300+(p.x-1800)/24),0,510.999),p.y/5)+.5)*texel;
float2 patchUV = (p/.375-WakeOrigin.xy+.5)/192;
float2 patchEdge = min(patchUV,1-patchUV);
float inside = smoothstep(.006,.05,min(patchEdge.x,patchEdge.y));
