"""Fit the crafted bow to the existing pickup and author the matching view materials."""
assert W and not E.get_game_world()
names=['SM_Warbow','SM_StrungKit']
import_paths=[root/'Exports'/(n+'.fbx') for n in names]+sorted((root/'Builds').glob('stave_*.jpg'))
exec((root/'Tools/import_keep.py').read_text())
finishes=[]
exec((root/'Tools/keep_materials.py').read_text())
rough=u.load_asset(folder+'/stave_rough')
props(rough,srgb=False)
A.save_loaded_asset(rough)
for key,tint in [('BowHeart','1.02,.51,.235'),('BowBack','2.02,1.46,.83'),('BowHorn','.25,.17,.126'),('BowWrap','.83,.53,.34'),('BowServing','1.51,1.09,.62')]:
    name='M_Stave'+key[3:] if key in ('BowHeart','BowBack') else 'M_'+key
    if A.does_asset_exist(folder+'/'+name):continue
    mat=at.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    y=row=-990
    leather=key in ('BowWrap','BowServing')
    base=folder+('/brown_leather_' if leather else '/stave_')
    col=sample(base+('albedo' if leather else 'diff'),'COLOR')
    pigment=custom('return float3('+tint+')*pow(max(C.rgb,.001),1.28)*1.77;',3,C=col)
    if key in ('BowHeart','BowBack'):
        pigment=custom('''float2 uv=UV*float2(.33,3.7);
float coarse=Texture2DSample(G,GSampler,uv).g;
float grain=Texture2DSample(G,GSampler,uv*float2(2.3,2.7)).r;
float wear=smoothstep(.17,.25,coarse+.33*grain);
return P*(.41+.79*wear+.44*saturate((grain-.104)*8));''',3,P=pigment,UV=node('TextureCoordinate'),G=texture(base+'diff','COLOR'))
    output(pigment,'BASE_COLOR')
    output(custom('return normalize(float3(N.rg*.61,N.b));',3,N=sample(base+'nor_dx','NORMAL')),'NORMAL')
    output(custom('return .22+.36*R.r;',1,R=sample(base+'rough','LINEAR_COLOR')),'ROUGHNESS')
    output(custom('return C*.037;',3,C=pigment),'EMISSIVE_COLOR')
    M.set_base_material_usage(mat,u.MaterialUsage.MATUSAGE_SPLINE_MESH)
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    A.save_loaded_asset(mat)
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
for n in names:
    mesh=u.load_asset(folder+'/'+n)
    for i,slot in enumerate(mesh.static_materials):
        key=str(slot.material_slot_name)
        finish={'Heartwood':'ArrowAsh','BowHeart':'StaveHeart','BowBack':'StaveBack'}.get(key,key)
        mat=u.load_asset(folder+'/M_'+finish)
        assert mat,key
        mesh.set_material(i,mat)
        if n=='SM_StrungKit' and not sm.is_section_collision_enabled(mesh,0,i):
            sm.enable_section_collision(mesh,True,0,i)
    if n=='SM_StrungKit':sm.set_collision_complexity(mesh,u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    A.save_loaded_asset(mesh)
kit=u.GameplayStatics.get_all_actors_with_tag(W,'BowKit')[0]
kit.modify()
kit.static_mesh_component.modify()
kit.static_mesh_component.set_static_mesh(mesh)
