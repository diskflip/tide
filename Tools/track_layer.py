track=custom(script('HartTracks.hlsl'),4,Position=pos,Soil=soil)
output(custom('return Ground*(1-.76*Track.z-.27*Track.w);',3,Ground=base,Track=track),'BASE_COLOR')
output(custom('return normalize(lerp(N,float3(0,0,1),.72*Track.z)+float3(Track.xy,0));',3,N=normal,Track=track),'NORMAL')
output(custom('return lerp(R,.18,Track.z)+.12*Track.w;',1,R=rough,Track=track),'ROUGHNESS')
