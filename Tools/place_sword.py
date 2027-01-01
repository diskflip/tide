"""With Planet verified in the editor, import the blade and set its display."""
exec((root/'Tools/import_keep.py').read_text())
exec((root/'Tools/material_nodes.py').read_text())
folder='/Game/Keep'
def sample(path,kind):
    return node('TextureSample',texture=u.load_asset(path),sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
for n,tint,metal,rough in [
    ('Steel',(.38,.42,.46),.91,.235),('BlueSteel',(.086,.112,.141),.78,.37),
    ('Hone',(.64,.68,.72),.94,.17),('Gilt',(.73,.405,.115),.82,.29),
    ('Cord',(.102,.032,.018),.02,.6),('Oak',(.66,.445,.32),0,.52),('Felt',(.19,.017,.012),0,.79)]:
    if globals().get('metal_only') and metal<.5: continue
    name='M_'+n
    path=folder+'/'+name
    if A.does_asset_exist(path):
        mat=u.load_asset(path)
        M.delete_all_material_expressions(mat)
    else: mat=at.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    y=row=-800
    s=sample('/Game/Materials/T_Silt','LINEAR_COLOR')
    col=node('Constant3Vector',constant=u.LinearColor(*tint))
    if n=='Oak':
        output(custom('return C*D.rgb;',3,C=col,D=sample(folder+'/rough_wood_diff','COLOR')),'BASE_COLOR')
        output(sample(folder+'/rough_wood_nor_dx','NORMAL'),'NORMAL')
    else:
        output(custom('return C*(.56+.8*S.b);',3,C=col,S=s),'BASE_COLOR')
        if metal<.5: output(custom('return normalize(float3((S.rg-.5)*'+('.091' if metal>.5 else '.48')+',1));',3,S=s),'NORMAL')
    if metal>.5:
        grain=custom("""float2 uv=UV*float2(.47,8.5);
float2 g=Texture2DSample(Noise,NoiseSampler,uv).rg;
return float3(g-.5,smoothstep(.52,.84,g.x));""",3,
                   UV=node('TextureCoordinate'),Noise=texture('/Game/Materials/T_Silt','LINEAR_COLOR'))
        output(custom('return normalize(float3((S.rg-.5)*.056+G.xy*float2(.024,.105),1));',3,S=s,G=grain),'NORMAL')
        # A cold sky and low amber light reflected in the ground blade, even with SSR off.
        output(custom("""float3 r=reflect(-V,N);
float band=smoothstep(-.24,.31,r.z+.19*r.y);
float strip=pow(saturate(1-abs(r.y+.27*r.x)),22);
float rim=pow(1-saturate(dot(V,N)),4);
return C*(lerp(float3(.039,.03,.025),float3(.25,.33,.43),band)+strip*.69+rim*.25)*(.88+.21*S.b);""",3,
                    V=node('CameraVectorWS'),N=node('PixelNormalWS'),C=col,S=s),'EMISSIVE_COLOR')
    output(node('Constant',r=metal),'METALLIC')
    if metal>.5:
        output(custom('return clamp('+str(rough)+'+.16*(S.b-.5)+.15*G.b,.11,.63);',1,S=s,G=grain),'ROUGHNESS')
    else:
        output(custom('return '+str(rough)+'+.21*(S.b-.5);',1,S=s),'ROUGHNESS')
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    A.save_loaded_asset(mat)
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
keep=u.GameplayStatics.get_actor_of_class(E.get_editor_world(),u.TideKeep)
keep.modify()
for c in keep.get_components_by_class(u.StaticMeshComponent):
    n=c.get_name()
    if n not in ['Table','Sword']:continue
    mesh=u.load_asset('/Game/Keep/SM_'+n)
    for i,slot in enumerate(mesh.static_materials):
        material=u.load_asset('/Game/Keep/M_'+str(slot.material_slot_name))
        assert material,slot.material_slot_name
        mesh.set_material(i,material)
        if not sm.is_section_collision_enabled(mesh,0,i): sm.enable_section_collision(mesh,True,0,i)
    sm.set_collision_complexity(mesh,u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    A.save_loaded_asset(mesh)
    c.modify()
    c.set_static_mesh(mesh)
    sword=n=='Sword'
    c.set_relative_location_and_rotation(u.Vector(-445,-474,91.32) if sword else u.Vector(-428,-501,0),u.Rotator(yaw=-57,pitch=-1.19 if sword else 0),False,True)
    result.append((n,str(c.get_world_location()),str(c.get_collision_enabled())))
result.append(L.save_current_level())
