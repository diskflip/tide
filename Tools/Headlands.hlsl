// Interbedded limestone and dark shale, visible where the sand has slipped away.
float3 p = Position*.01;
float fault = Texture2DSample(Silt,SiltSampler,float2(p.x+p.y*.65,p.z)*.046).b;
float z = p.z + .053*p.x - .028*p.y + 1.14*Soil.b+4*fault;
float2 beds = float2((p.x+.71*p.y)*.095,z*.19);
float strata = Texture2DSample(Silt,SiltSampler,beds).b;
float split = Texture2DSample(Silt,SiltSampler,float2((p.y-p.x*.43)*.32,z*.099)).b;
float fissure = Texture2DSample(Silt,SiltSampler,float2(p.x*.78+p.y*.54,p.z)*.56).b;
float rock = smoothstep(.29,.79,length(Slope)+.32*(Soil.b-.5));
float ledge = smoothstep(.26,.69,.31*strata+.32*split+.37*fault);
float3 stone = lerp(float3(.038,.039,.042),float3(.245,.212,.165),ledge)*(.28+.63*Soil.b+.52*fissure);
float3 sand = lerp(float3(.056,.047,.041),float3(.32,.26,.19),saturate(1.9*Soil.b-.38));
sand *= lerp(float3(1,1,1),float3(.36,.43,.51),Wet);
return lerp(sand,stone,rock)*lerp(float3(1,1,1),float3(.14,.23,.32),Shade);
