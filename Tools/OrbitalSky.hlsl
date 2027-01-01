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
// Fixed celestial directions. Stereographic projection avoids seams at the zenith.
float h=saturate(ray.z);
float2 dome=ray.xy/(1+h);
float2 uvSky=float2(dot(dome,float2(.79,.61)),dot(dome,float2(-.61,.79)));
float dust=Texture2DSampleLevel(Silt,SiltSampler,uvSky*1.87,0).b;
float fine=Texture2DSampleLevel(Silt,SiltSampler,uvSky*6.8,0).b;
float band=dot(ray,float3(.45,.77,-.46))+.18*(dust-.5);
float galaxy=exp(-band*band*27)*saturate((dust+.49*fine-.39)*1.7);
float3 color=lerp(float3(.004,.009,.026),float3(.060,.105,.17),exp(-h*6));
color+=.58*galaxy*lerp(float3(.006,.025,.052),float3(.052,.022,.067),fine)*smoothstep(.01,.26,h);
float px=max(length(ddx(dome)),length(ddy(dome)));
float3 lights=0;
[unroll] for(int layer=0;layer<3;layer++)
{
    float scale=layer==0?34:(layer==1?81:167);
    float2 grid=dome*scale+layer*17.63;
    float2 cell=floor(grid);
    float3 seed=frac(float3(cell.xyx)*float3(.1031,.103,.0973));
    seed+=dot(seed,seed.yzx+33.33);
    float3 rnd=frac((seed.xxy+seed.yxx)*seed.zyx);
    float2 delta=(frac(grid)-.17-.66*rnd.xy)/scale;
    float magnitude=rnd.z*rnd.z;
    float sigma=(1+h)*(.000215+.00045*magnitude)/(1+.83*layer);
    float width=sigma*sigma+.19*px*px;
    float q=dot(delta,delta)/width;
    float twinkle=.86+.14*sin(Clock*(1.6+2*rnd.x)+cell.x*7+cell.y*11);
    float light=(exp(-q)+.053*exp(-q*.10))*sigma*sigma/width;
    float3 tint=lerp(float3(.52,.73,1),float3(1,.78,.57),rnd.y*rnd.y);
    lights+=tint*light*(.08+1.38*magnitude)*twinkle*step(.935-.14*galaxy,rnd.x);
}
// A meteor descends on a short arc, with an ion trail fading behind it.
float cycle=floor(Clock/14);
float3 random=frac((cycle-1)*float3(.618034,.414214,.754878)+float3(.24,.22,.6));
float age=Clock-14*cycle-3-6*random.z;
if(age>0 && age<1.26)
{
    float az=lerp(-.98,1.16,random.x);
    float el=.83+.41*random.y;
    float3 start=float3(cos(az)*cos(el),sin(az)*cos(el),sin(el));
    float3 lateral=float3(-sin(az),cos(az),0);
    float3 travel=normalize((random.x<.5?-.82:.82)*lateral-cross(start,lateral));
    float along=atan2(dot(ray,travel),dot(ray,start));
    float behind=.66*age-along;
    float side=dot(ray,cross(start,travel));
    float trail=exp(-max(0,behind)*13)*smoothstep(0,.012,along)*smoothstep(-.002,.001,behind);
    float pulse=smoothstep(0,.11,age)*(1-smoothstep(.62,1.24,age));
    lights+=float3(.65,.83,1)*pulse*(trail*(3*exp(-side*side*510000)+.17*exp(-side*side*24000))
        +7*exp(-(side*side+behind*behind)*110000));
}
color+=lights*smoothstep(.018,.19,h);
float separation=abs(acos(clamp(t,-1,1))-asin(radius));
color+=float3(.026,.049,.089)*exp(-separation*10);
if (t>0 && disc>-0.00065)
{
    float3 n = normalize((t-sqrt(max(disc,0)))*ray-axis);
    float lon = atan2(dot(n,east),-dot(n,axis));
    float lat = asin(clamp(dot(n,north),-1,1));
    float2 uv = float2(0.5+(lon+radians(Rotation))/6.2831853,0.5-lat/3.14159265);
    float3 rock = Texture2DSampleLevel(Regolith,RegolithSampler,uv,0).rgb;
    float3 tangent = cos(lon)*east+sin(lon)*axis;
    float3 bump = normalize(n-Relief*((rock.r-0.5)*tangent+(rock.g-0.5)*cross(tangent,n)));
    float3 full=normalize(-axis+.11*east+.09*north);
    float mu = dot(n,full);
    float lit = (.36+.64*saturate(dot(bump,full)))*(.85+.15*saturate(mu));
    float albedo = pow(max(rock.b,0.01),Contrast);
    float3 extinction = exp(-Haze*float3(0.068,0.112,0.21)/max(0.018,ray.z+0.018));
    color=lerp(color,float3(.012,.022,.043)+extinction*lit*Radiance*albedo*float3(.61,.78,1),coverage);
}
// A thin layer of wind-stretched ice cloud, in front of both sky and satellite.
float2 p = ray.xy/max(ray.z,0.035)*float2(.105,.035);
float wisps = Texture2DSampleLevel(Silt,SiltSampler,p,0).b;
wisps += .28*Texture2DSampleLevel(Silt,SiltSampler,p*3.7,0).b;
float veil = smoothstep(.75,1.06,wisps)*smoothstep(.025,.13,ray.z)*Clouds;
return lerp(color,float3(.066,.087,.135),veil);
