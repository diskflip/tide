"""Author the keep materials in the live TIDE editor."""
exec((root/'Tools/material_nodes.py').read_text())
folder='/Game/Keep'
result=[]
def sample(path,kind):
    return node('TextureSample',texture=u.load_asset(path),sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
for n in globals().get('finishes',['Basalt','CutStone','Paving','Bronze','Iron','Amber','Glass']):
    name='M_'+n
    path=folder+'/'+name
    if A.does_asset_exist(path):
        mat=u.load_asset(path)
        M.delete_all_material_expressions(mat)
    else: mat=at.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    y=row=-800
    if n in ['Basalt','CutStone','Paving']:
        base=folder+('/cobblestone_floor_001' if n=='Paving' else '/stone_block_wall')
        tex=sample(base+'_diff','COLOR')
        normal=sample(base+'_nor_dx','NORMAL')
        tint={'Basalt':'.68,.73,.76','CutStone':'1.07,.94,.78','Paving':'.68,.61,.54'}[n]
        output(custom('return C.rgb*float3('+tint+');',3,C=tex),'BASE_COLOR')
        output(normal,'NORMAL')
        output(node('Constant',r=.50 if n=='Paving' else .78),'ROUGHNESS')
    elif n in ['Bronze','Iron']:
        s=sample('/Game/Materials/T_Silt','LINEAR_COLOR')
        col='lerp(float3(.026,.052,.041),float3(.213,.102,.033),smoothstep(.16,.39,S.b))*(.69+.48*S.b)' if n=='Bronze' else 'float3(.071,.078,.082)*(.55+.69*S.b)'
        output(custom('return '+col+';',3,S=s),'BASE_COLOR')
        output(custom('return normalize(float3((S.rg-.5)*.41,1));',3,S=s),'NORMAL')
        output(custom('return .38+.34*S.b;',1,S=s),'ROUGHNESS')
        output(node('Constant',r=.74),'METALLIC')
    elif n in ('Wool','Hide','Linen'):
        tint={'Wool':'.142,.02,.016','Hide':'.13,.057,.024','Linen':'.41,.32,.21'}[n]
        tex=sample('/Game/Materials/T_Silt','LINEAR_COLOR')
        output(custom('return float3('+tint+')*(.49+.91*S.b);',3,S=tex),'BASE_COLOR')
        output(node('Constant',r=.76),'ROUGHNESS')
    elif n=='Runoff':
        props(mat,shading_model=u.MaterialShadingModel.MSM_UNLIT,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,two_sided=True)
        stream=custom("""float3 p=P*.01;
float2 uv=float2(p.y*1.4,(p.z+T*13)*.09);
float a=Texture2DSample(Wind,WindSampler,uv).g;
float b=Texture2DSample(Wind,WindSampler,uv*.38+T*.05).r;
return smoothstep(.38,.73,a*.61+b*.39)*smoothstep(WaterZ,WaterZ+70,P.z)*.64;""",1,
                      Wind=texture('/Game/Materials/T_Wind','LINEAR_COLOR'),T=node('Time'),P=node('WorldPosition'),WaterZ=scalar('WaterZ'))
        output(stream,'OPACITY')
        output(node('Constant3Vector',constant=u.LinearColor(.42,.63,.69)),'EMISSIVE_COLOR')
    elif n=='Amber':
        props(mat,shading_model=u.MaterialShadingModel.MSM_UNLIT)
        output(node('Constant3Vector',constant=u.LinearColor(3.9,1.38,.285)),'EMISSIVE_COLOR')
    else:
        props(mat,shading_model=u.MaterialShadingModel.MSM_UNLIT,blend_mode=u.BlendMode.BLEND_TRANSLUCENT)
        fields=node('TextureObjectParameter',parameter_name='OceanGrid',texture=u.load_asset('/Game/Materials/T_Wind'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        port=custom(script('Port.hlsl'),4,Position=node('WorldPosition'),Eye=node('CameraVectorWS'),OceanGrid=fields,
                    Wind=texture('/Game/Materials/T_Wind','LINEAR_COLOR'),FlowTime=scalar('FlowTime'),Fog=node('DepthFade',fade_distance_default=2500))
        output(custom('return V.rgb;',3,V=port),'EMISSIVE_COLOR')
        output(custom('return V.a;',1,V=port),'OPACITY')
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    result.append(A.save_loaded_asset(mat))
