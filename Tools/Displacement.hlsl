float sea = Texture2DSampleLevel(OceanGrid,OceanGridSampler,grid,0).r;
float wake = Texture2DSampleLevel(WakeGrid,WakeGridSampler,patchUV,0).r;
return float3(0,0,100*(sea+inside*wake));
