"""Run in the verified TIDE editor with root set to the workspace Path."""
exec((root/'Tools/material_nodes.py').read_text())
result=[]
for name in globals().get('targets', ['M_Ocean','M_Shelf']):
    path=folder+'/'+name
    if A.does_asset_exist(path):
        mat=u.load_asset(path)
        props(mat,shading_model=u.MaterialShadingModel.MSM_DEFAULT_LIT)
        M.delete_all_material_expressions(mat)
    else:
        mat=at.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    props(mat,tangent_space_normal=False)
    y=row=-900
    pos=node('WorldPosition')
    weather=node('VectorParameter',parameter_name='Weather',default_value=u.LinearColor(-11,0,1,-58))
    sun=node('SkyAtmosphereLightDirection')
    tide=node('VectorParameter',parameter_name='Tide',default_value=u.LinearColor(-11,0,0,0))
    if name=='M_Ocean':
        props(mat,two_sided=True,blend_mode=u.BlendMode.BLEND_MASKED)
        origin=node('VectorParameter',parameter_name='KeepOrigin',default_value=u.LinearColor(-1e7,0,0,1))
        output(custom('float3 q=P-Origin.xyz;return (q.x<=0 && q.x>=-2250 && abs(q.y)<=1220 && q.z<1450 && q.z>=-40) ? 0 : 1;',1,P=pos,Origin=origin),'OPACITY_MASK')
        profile=script('Bore.hlsl')
        fields={key:node('TextureObjectParameter',parameter_name=key,texture=u.load_asset(folder+'/T_Wind'),
                         sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
                for key in ['OceanGrid','WakeGrid']}
        fields['WakeOrigin']=node('VectorParameter',parameter_name='WakeOrigin',default_value=u.LinearColor(0,0,0,0))
        output(custom(profile+script('Displacement.hlsl'),3,Position=pos,Weather=weather,**fields),'WORLD_POSITION_OFFSET')
        water=custom(profile+script('Whitewater.hlsl'),4,Position=pos,Camera=node('CameraPositionWS'),Bottom=node('TextureCoordinate'),Weather=weather,Tide=tide,
            Waves=texture('/Game/Materials/T_Wind','LINEAR_COLOR'),
            Froth=texture('/Water/Textures/Foam/T_WaterFlow_01_Foam_Tiled','COLOR'),FoamAmount=scalar('FoamAmount'),**fields)
        output(custom('return W.xyz;',3,W=water),'NORMAL')
        output(custom(script('Transmission.hlsl'),3,W=water,Eye=node('CameraVectorWS'),Position=pos,Sun=sun,
                      Tide=tide,Weather=weather,Waves=texture('/Game/Materials/T_Wind','LINEAR_COLOR')),'EMISSIVE_COLOR')
        output(custom('return lerp(float3(.012,.13,.16),float3(.71,.79,.78),W.a);',3,W=water),'BASE_COLOR')
        output(custom('return .012+.96*W.a;',1,W=water),'OPACITY')
        output(custom('return .105+.49*W.a;',1,W=water),'ROUGHNESS')
        output(node('Constant',r=.29),'SPECULAR')
        vol=node('SingleLayerWaterMaterialOutput')
        clarity=scalar('Clarity')
        for key,rgb in [('ScatteringCoefficients','.000015,.000147,.000205'),('AbsorptionCoefficients','.0032,.00077,.00049')]:
            if key=='AbsorptionCoefficients':
                v=custom('float face=smoothstep(.5,10,P.z*.01-Tide.x)*smoothstep(1,14,Tide.w);return float3('+rgb+')*(1+face*float3(.95,3.13,1.91))/max(.1,C);',3,C=clarity,P=pos,Tide=tide)
            else:
                v=custom('return float3('+rgb+')/max(.1,C);',3,C=clarity)
            assert M.connect_material_expressions(v,'',vol,key)
        for key,val in [('PhaseG',.16),('ColorScaleBehindWater',1)]:
            assert M.connect_material_expressions(node('Constant',r=val),'',vol,key)
        props(mat,shading_model=u.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
    else:
        ocean=node('TextureObjectParameter',parameter_name='OceanGrid',texture=u.load_asset(folder+'/T_Wind'),
                   sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        shade=custom(script('Occlusion.hlsl'),1,Sun=sun,OceanGrid=ocean,Tide=tide,Position=pos)
        soil=custom(script('Sediment.hlsl'),3,Position=pos,Silt=texture('/Game/Materials/T_Silt','LINEAR_COLOR'))
        wet=custom('return 1-smoothstep(Weather.x+.2,Weather.x+1.5,Position.z*.01+Soil.z*.22);',1,Weather=weather,Position=pos,Soil=soil)
        slope=node('TextureCoordinate')
        base=custom(script('Headlands.hlsl'),3,Soil=soil,Wet=wet,Shade=shade,Slope=slope,Position=pos,
                      Silt=texture('/Game/Materials/T_Silt','LINEAR_COLOR'))
        normal=custom('return normalize(float3(Slope+Soil.rg*(1-.5*Wet),1));',3,Soil=soil,Slope=slope,Wet=wet)
        rough=custom('return lerp(lerp(.87,.28+.29*Soil.b,Wet),.64,smoothstep(.29,.79,length(Slope)))+.08*Shade;',1,Wet=wet,Soil=soil,Shade=shade,Slope=slope)
        exec((root/'Tools/track_layer.py').read_text())
        output(custom('return .37*(1-.71*Shade);',1,Shade=shade),'SPECULAR')
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    result.append(A.save_loaded_asset(mat))
