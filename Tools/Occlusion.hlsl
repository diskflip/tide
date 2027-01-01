// Sample the moving height field towards the sun. The penumbra widens with distance.
float3 p=Position*.01;
float cover=0;
if (Tide.w>2)
{
    [unroll] for (int i=0;i<12;i++)
    {
        float distanceM=22+22*i+9*i*i;
        float3 ray=p+Sun*distanceM;
        float2 grid=(float2(clamp(min(ray.x/6,300+(ray.x-1800)/24),0,510.999),ray.y/5)+.5)/512;
        float h=Texture2DSampleLevel(OceanGrid,OceanGridSampler,grid,0).r;
        cover=max(cover,smoothstep(-.025,.045,(h-ray.z)/distanceM));
    }
}
return cover*smoothstep(2,30,Tide.w);
