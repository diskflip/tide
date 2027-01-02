// Local metres along the ridge. Each offset is a footfall, not a spline
// painted onto the terrain. Beyond the bend the trail disappears in a wash.
float2 p = Position.xy*.01 - float2(820,0);
if (p.x < 9 || p.x > 308 || abs(p.y) > 114) return 0;
const float4 steps[] = {
    float4(26,1,.23,.96),float4(52,10,-.08,.92),
    float4(84,-5,-.43,1.04),float4(121,-10,.32,.95),
    float4(153,9,.55,1),float4(192,29,.12,.94),
    float4(230,39,.36,1),float4(266,61,.64,.98),
    float4(299,82,.48,1.02)
};
float4 foot=steps[clamp(int((p.x-2)/35),0,8)];
float2 axis=float2(cos(foot.z),sin(foot.z));
float2 side=float2(-axis.y,axis.x);
float2 delta=p-foot.xy;
float2 q=float2(dot(delta,axis),dot(delta,side))/foot.w;
if (any(abs(q)>9)) return 0;
float s=q.y<0 ? -1 : 1;
float x=q.x/6.55;
float width=2.16-.42*x;
float y=(abs(q.y)-2.55+.38*x)/width;
float r=length(float2(x,y))+.42*(Soil.b-.46)+.094*Soil.x
    +.036*sin(3.3*q.x+q.y)*sin(2.7*q.y)+.023*sin(7*q.y+4*q.x);
float bowl=1-smoothstep(.82,1.01,r);
float lip=saturate(1.65-2*Soil.b)*smoothstep(.91,1.04,r)*(1-smoothstep(1.06,1.29,r));
float2 facing=normalize(axis*(x/6.55)+side*(s*y/width)+float2(.00001,0));
float bank=smoothstep(.69,.92,r)*(1-smoothstep(.92,1.06,r));
return float4(facing*(.31*lip-.64*bank),bowl,lip);
