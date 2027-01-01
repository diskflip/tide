// Absolute centimetres. Rotate successive octaves to break the pattern.
float2 q = Position.xy/350;
float2x2 turn = float2x2(.8,-.6,.6,.8);
float3 a = Texture2DSample(Silt,SiltSampler,q).rgb;
float3 b = Texture2DSample(Silt,SiltSampler,mul(turn,q)*.217).rgb;
float c = Texture2DSample(Silt,SiltSampler,q*.022).b;
float3 fine = Texture2DSample(Silt,SiltSampler,mul(turn,q)*5.87).rgb;
float2 slope = (a.rg-.5)*1.15+mul((b.rg-.5)*.48+(fine.rg-.5)*.63,turn);
float shade = saturate(.48*a.b+.24*b.b+.18*c+.10*fine.b);
return float3(slope,shade);
