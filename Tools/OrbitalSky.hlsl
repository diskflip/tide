// Intersect the view ray with a sphere at unit distance. No camera translation.
float3 ray = -Eye;
float2 a = radians(float2(Azimuth, Elevation));
float3 axis = float3(cos(a.x)*cos(a.y),sin(a.x)*cos(a.y),sin(a.y));
float3 east = float3(-sin(a.x),cos(a.x),0);
float3 north = cross(axis,east);
float radius = sin(radians(clamp(Diameter,1,150)*0.5));
float t = dot(ray,axis);
float disc = t*t + radius*radius - 1;
float coverage = smoothstep(-0.00065,0.00065,disc)*step(0,t);
float3 color = Air + Disk;
if (t>0 && disc>-0.00065)
{
    float3 n = normalize((t-sqrt(max(disc,0)))*ray-axis);
    float lon = atan2(dot(n,east),-dot(n,axis));
    float lat = asin(clamp(dot(n,north),-1,1));
    float2 uv = float2(0.5+(lon+radians(Rotation))/6.2831853,0.5-lat/3.14159265);
    float3 rock = Texture2DSampleLevel(Regolith,RegolithSampler,uv,0).rgb;
    float3 tangent = cos(lon)*east+sin(lon)*axis;
    float3 bump = normalize(n-Relief*((rock.r-0.5)*tangent+(rock.g-0.5)*cross(tangent,n)));
    float mu = dot(n,Sun);
    float lit = saturate(dot(bump,Sun))*smoothstep(-0.045,0.065,mu);
    float albedo = pow(max(rock.b,0.01),Contrast);
    float3 extinction = exp(-Haze*float3(0.068,0.112,0.21)/max(0.018,ray.z+0.018));
    color += coverage*extinction*lit*Radiance*albedo*float3(1,0.91,0.79);
}
// A thin layer of wind-stretched ice cloud, in front of both sky and satellite.
float2 p = ray.xy/max(ray.z,0.035)*float2(.105,.035);
float wisps = Texture2DSampleLevel(Silt,SiltSampler,p,0).b;
wisps += .28*Texture2DSampleLevel(Silt,SiltSampler,p*3.7,0).b;
float veil = smoothstep(.75,1.06,wisps)*smoothstep(.025,.13,ray.z)*Clouds;
return lerp(color,Air*.8+float3(.52,.45,.36),veil);
