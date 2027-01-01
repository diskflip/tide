"""Run in the verified Planet editor world, outside PIE."""
exec((root/'Tools/material_nodes.py').read_text())
names=['SM_'+k+str(i) for k in ('Oak','Ash','Willow') for i in (1,2)]
import_paths=[root/'Exports'/(n+'.fbx') for n in names+['SM_HighKeep']]
exec((root/'Tools/import_keep.py').read_text())
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
def sample(path,kind):
    return node('TextureSample',texture=u.load_asset(path),sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
for n,tint,rough in [('Bark',(.61,.52,.44),.55),('Heartwood',(.98,.81,.62),.57),('TideMark',(.235,.24,.157),.225)]:
    if A.does_asset_exist(folder+'/M_'+n):continue
    mat=at.create_asset('M_'+n,folder,u.Material,u.MaterialFactoryNew())
    y=row=-800
    col=node('Constant3Vector',constant=u.LinearColor(*tint))
    grain=sample(folder+'/rough_wood_diff','COLOR')
    noise=sample('/Game/Materials/T_Silt','LINEAR_COLOR')
    output(custom('return C*lerp(D.rgb,dot(D.rgb,float3(.3,.6,.1)),.52)*(.44+1.14*S.b);',3,C=col,D=grain,S=noise),'BASE_COLOR')
    output(custom('return normalize(float3(D.xy*1.24+(S.rg-.5)*.31,D.z));',3,D=sample(folder+'/rough_wood_nor_dx','NORMAL'),S=noise),'NORMAL')
    output(custom('return '+str(rough)+'+.26*(S.b-.5);',1,S=noise),'ROUGHNESS')
    M.set_base_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    A.save_loaded_asset(mat)
trees=[]
for n in names+['SM_HighKeep']:
    mesh=u.load_asset(folder+'/'+n)
    assert mesh,n
    for i,slot in enumerate(mesh.static_materials):
        material=u.load_asset(folder+'/M_'+str(slot.material_slot_name))
        assert material,slot.material_slot_name
        mesh.set_material(i,material)
    if n in names:
        trees.append(mesh)
        if not sm.get_simple_collision_count(mesh):
            # Interchange may omit UCX on combined imports. Only the trunk blocks walking.
            radius={"SM_Oak":96,"SM_Ash":52,"SM_Willow":76}[n[:-1]]
            capsule=props(u.KSphylElem(),center=u.Vector(0,0,135),radius=radius,length=340)
            body=mesh.get_editor_property("body_setup")
            body.modify()
            body.set_editor_property("agg_geom",props(u.KAggregateGeom(),sphyl_elems=[capsule]))
        assert sm.get_simple_collision_count(mesh)>0,n
    else:
        sm.set_collision_complexity(mesh,u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    A.save_loaded_asset(mesh)
basin=u.GameplayStatics.get_actor_of_class(W,u.TidalBasin)
basin.modify()
basin.set_editor_property('woodland',trees)
keep=u.GameplayStatics.get_actor_of_class(W,u.TideKeep)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
tower=next((a for a in actors.get_all_level_actors() if a.get_actor_label()=='High Keep'),None)
if not tower:
    tower=actors.spawn_actor_from_class(u.StaticMeshActor,keep.get_actor_location())
    tower.set_actor_label('High Keep')
tower.modify()
tower.static_mesh_component.set_static_mesh(mesh)
actors.set_selected_level_actors([])
