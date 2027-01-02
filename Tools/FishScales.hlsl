// Remove source lighting casts before applying the sky and wet specular response.
float3 base = min(.86,Photo.rgb*Balance);
if(UV.x>2) return base*.58;
if(UV.x>1) {
    float rib=.5+.5*cos((UV.x-1.01)*115.4);
    return Fin*(.39+.64*rib)*(.78+.22*UV.y);
}
float2 tile=UV*float2(104,77);
tile.x+=.5*fmod(floor(tile.y),2);
float radius=length(frac(tile)-float2(.25,.5));
float gleam=smoothstep(.50,.57,radius)*(1-smoothstep(.57,.65,radius));
float detail=1-smoothstep(.25,.61,length(fwidth(tile)));
return base*(1+detail*(.21*gleam-.09*radius));
