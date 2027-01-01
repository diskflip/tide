// Thin, backlit crest over deep water. Resolve reflections in view space.
float3 p = Position*.01;
float t = Weather.y;
float weight = smoothstep(1,14,Tide.w)*smoothstep(1,13,p.z-Tide.x);
float3 r = reflect(-Eye,W.xyz);
float fresnel = .02+.98*pow(1-saturate(dot(W.xyz,Eye)),5);
float3 sky = lerp(float3(.62,.69,.76),float3(.09,.20,.35),smoothstep(0,.74,r.z));
float2 uv = float2(p.y,p.z+.38*(p.x-Tide.y))+float2(1.2,-3.5)*t;
float3 eddy = Texture2DSample(Waves,WavesSampler,uv/527).rgb-.5;
float3 column = Texture2DSample(Waves,WavesSampler,uv/float2(92,310)+eddy.xy*.034).rgb-.5;
float3 fine = Texture2DSample(Waves,WavesSampler,uv/float2(24,48)+column.xy*.046).rgb-.5;
float streak = saturate(.47+.65*column.g+.42*eddy.z+.32*fine.b);
float depth = max(0,Weather.x+Tide.w-p.z);
float light = saturate(dot(-W.xyz,Sun)*.65+.42+.34*eddy.x);
float path = exp(-depth/max(8, .16*Tide.w)*(1.19-.71*streak));
float3 glow = float3(.016,.242,.201)*light*path;
float3 shafts = float3(.002,.039,.049)*streak*streak*(.26+path);
float3 reflected = smoothstep(-.07,.16,r.z)*sky*fresnel*.24;
return weight*(glow+shafts+reflected);
