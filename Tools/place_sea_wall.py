"""Apply the new seaward ward in a verified, idle Planet editor."""
assert W and not E.get_game_world()
meshes={'Citadel':'SM_CurtainWard','Fortress':'SM_SallySteps','High Keep':'SM_HillWard',
        'Water gate buttresses':'SM_OuterGallery','Runoff':'SM_Eaves','Floodgate':'SM_SeaHatch'}
import_paths=[root/'Exports'/(n+'.fbx') for n in meshes.values()]
exec((root/'Tools/import_keep.py').read_text())
finishes=[]
exec((root/'Tools/keep_materials.py').read_text())
for key in ('SeaWall','Dress','Slate','Rushlight','Recess','Drops','WetFloor','WetStep','WetBlock','Bark','Heartwood'):
    name='M_'+key
    if A.does_asset_exist(folder+'/'+name):
        mat=u.load_asset(folder+'/'+name)
        M.delete_all_material_expressions(mat)
    else:mat=at.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    y=row=-900
    if key=='Drops':
        props(mat,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT)
        output(custom(script('Drips.hlsl'),3,UV=node('TextureCoordinate'),T=node('Time')),'WORLD_POSITION_OFFSET')
        output(custom('return .84*smoothstep(WaterZ,WaterZ+12,P.z);',1,WaterZ=scalar('WaterZ'),P=node('WorldPosition')),'OPACITY')
        output(custom('return float3(.51,.68,.82)*(.48+2.4*pow(1-saturate(abs(dot(N,V))),2));',3,N=node('PixelNormalWS'),V=node('CameraVectorWS')),'EMISSIVE_COLOR')
    elif key in ('Recess','Rushlight'):
        output(node('Constant3Vector',constant=u.LinearColor(.006,.009,.011)),'BASE_COLOR')
        if key=='Rushlight':output(node('Constant3Vector',constant=u.LinearColor(1.46,.56,.128)),'EMISSIVE_COLOR')
    else:
        bark=key in ('Bark','Heartwood')
        base={'WetFloor':'cobblestone_floor_001','WetStep':'rock_face_03','Dress':'rock_face_03','Slate':'rusty_metal_03'}.get(key,'rough_wood' if bark else 'old_stone_wall_02')
        path=folder+'/'+base+'_'
        noise=custom("""float3 p=P*.01;
float2 q=float2(p.x*.84+p.y,p.z);
float a=Texture2DSample(S,SSampler,q*float2(.43,.046)).b;
float b=Texture2DSample(S,SSampler,q*float2(.069,.051)).r;
float c=Texture2DSample(S,SSampler,p.xy*.31+q*.12).b;
float wet=saturate(.31+.92*a+.51*c-.41*b);
float tide=1-smoothstep(-38,-17,p.z+a*3+b*7);
return float3(wet,tide,b);""",3,P=node('WorldPosition'),S=texture('/Game/Materials/T_Silt','LINEAR_COLOR'))
        tint={'Dress':'.57,.55,.49','Slate':'.12,.18,.21','Bark':'.45,.41,.35','Heartwood':'.72,.64,.52','WetStep':'.66,.64,.59','WetFloor':'.57,.54,.47'}.get(key,'.68,.67,.62')
        col=custom('return D.rgb*float3('+tint+')*(.75+.56*A.z-.38*A.x)*lerp(float3(1,1,1),float3(.48,.59,.49),A.y);',3,D=sample(path+'diff','COLOR'),A=noise)
        norm=sample(path+'nor_dx','NORMAL')
        rough=custom('return clamp(.57-.41*A.x+.18*G.b-.08*A.y,.115,.77);',1,A=noise,G=sample('/Game/Materials/T_Silt','LINEAR_COLOR'))
        output(col,'BASE_COLOR')
        output(norm,'NORMAL')
        output(custom('return .18+.79*R;',1,R=rough) if bark else rough,'ROUGHNESS')
        if bark:M.set_base_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    A.save_loaded_asset(mat)
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
keep=u.GameplayStatics.get_actor_of_class(W,u.TideKeep)
keep.modify()
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
placed={a.get_actor_label():a for a in actors.get_all_level_actors()}
parts={c.get_name():c for c in keep.get_components_by_class(u.StaticMeshComponent)}
for label in ('High Keep','Water gate buttresses'):
    a=placed[label]
    a.modify()
    a.set_actor_scale3d(u.Vector(1,1,1))
    a.set_actor_location(keep.get_actor_location(),False,True)
    parts[label]=a.static_mesh_component
for part,n in meshes.items():
    mesh=u.load_asset(folder+'/'+n)
    for i,slot in enumerate(mesh.static_materials):
        m=u.load_asset(folder+'/M_'+str(slot.material_slot_name))
        assert m,slot.material_slot_name
        mesh.set_material(i,m)
        if part!='Runoff' and not sm.is_section_collision_enabled(mesh,0,i):sm.enable_section_collision(mesh,True,0,i)
    if part!='Runoff':sm.set_collision_complexity(mesh,u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    A.save_loaded_asset(mesh)
    parts[part].modify()
    parts[part].set_static_mesh(mesh)
kelp=placed['Stranded kelp']
kelp.modify()
# Preserve the along-stair fall: flatten each clump only across the tread.
kelp.set_actor_scale3d(u.Vector(1,.416,1))
kelp.set_actor_location(u.Vector(82000,0,-67),False,True)
for c in keep.get_components_by_class(u.PointLightComponent):
    if c.get_name() in ('Light3','Light8'):
        c.modify()
        c.set_intensity(17)
actors.set_selected_level_actors([])
