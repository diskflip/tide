"""Run in the verified Planet editor world, outside PIE."""
assert W and not E.get_game_world()
exec((root/'Tools/material_nodes.py').read_text())
names=['SM_'+k+str(i) for k in ('Oak','Ash','Willow') for i in (1,2)]
names+=['SM_'+k+'3' for k in ('Oak','Ash','Willow')]
import_paths=sorted((root/'Builds').glob('bark_*.jpg'))
exec((root/'Tools/import_keep.py').read_text())
for n in names:
    reimport_fbx=root/'Exports'/(n+'.fbx')
    import_paths=[reimport_fbx]
    exec((root/'Tools/import_keep.py').read_text())
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
def sample(path,kind):
    return node('TextureSample',texture=u.load_asset(path),sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
for n,scan in [('Furrowed','bark_brown_01'),('Pollard','bark_willow')]:
    if A.does_asset_exist(folder+'/M_'+n):continue
    mat=at.create_asset('M_'+n,folder,u.Material,u.MaterialFactoryNew())
    y=row=-800
    base=folder+'/'+scan
    rough=u.load_asset(base+'_rough')
    props(rough,srgb=False)
    A.save_loaded_asset(rough)
    grain=sample(base+'_diff','COLOR')
    noise=sample('/Game/Materials/T_Silt','LINEAR_COLOR')
    # Damp, algae-stained root flare and paler salt-scoured ridges above it.
    damp=custom('return 1-smoothstep(.35,3.8,(P.z-O.z)*.01+S.b*1.3-.55);',1,
                P=node('WorldPosition'),O=node('ActorPositionWS'),S=noise)
    tint='float3(.83,.92,.97)' if n=='Furrowed' else 'float3(1.54,1.61,1.52)'
    output(custom('float3 c=lerp(D.rgb,dot(D.rgb,float3(.29,.59,.12)),.46)*'+tint+''';
return c*(.81+.44*S.b)*lerp(float3(1,1,1),float3(.43,.55,.47),W);''',3,D=grain,S=noise,W=damp),'BASE_COLOR')
    output(custom('return normalize(float3(N.xy*1.34,N.z));',3,N=sample(base+'_nor_dx','NORMAL')),'NORMAL')
    output(custom('return lerp(.31+.42*R.r,.14+.29*R.r,W);',1,R=sample(base+'_rough','LINEAR_COLOR'),W=damp),'ROUGHNESS')
    M.set_base_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    A.save_loaded_asset(mat)
trees=[]
for n in names:
    mesh=u.load_asset(folder+'/'+n)
    scan='Pollard' if n.startswith('SM_Willow') or n=='SM_Ash2' else 'Furrowed'
    for i,slot in enumerate(mesh.static_materials):
        finish='Heartwood' if str(slot.material_slot_name)=='Heartwood' else scan
        mesh.set_material(i,u.load_asset(folder+'/M_'+finish))
    settings=sm.get_nanite_settings(mesh)
    if not settings.enabled:
        settings.enabled=True
        sm.set_nanite_settings(mesh,settings)
    if sm.get_simple_collision_count(mesh)<1:
        radius={'SM_Oak':108,'SM_Ash':58,'SM_Willow':89}[n[:-1]]
        capsule=props(u.KSphylElem(),center=u.Vector(0,0,150),radius=radius*(.78 if n[-1]=='2' else 1),length=350)
        body=mesh.get_editor_property('body_setup')
        body.modify()
        props(body,agg_geom=props(u.KAggregateGeom(),sphyl_elems=[capsule]))
    assert sm.get_simple_collision_count(mesh)>0,n
    trees.append(mesh)
    A.save_loaded_asset(mesh)
basin=u.GameplayStatics.get_actor_of_class(W,u.TidalBasin)
basin.modify()
basin.set_editor_property('woodland',trees)

# Keep the original high keep placement available on initial map setup.
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
if not any(a.get_actor_label()=='High Keep' for a in actors.get_all_level_actors()):
    keep=u.GameplayStatics.get_actor_of_class(W,u.TideKeep)
    tower=actors.spawn_actor_from_class(u.StaticMeshActor,keep.get_actor_location())
    tower.set_actor_label('High Keep')
    tower.static_mesh_component.set_static_mesh(u.load_asset(folder+'/SM_HighKeep'))
    actors.set_selected_level_actors([])
