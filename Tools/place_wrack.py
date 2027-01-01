"""Install marine deposits in the verified Planet editor world."""
exec((root/'Tools/material_nodes.py').read_text())
names=['SM_Wrack0','SM_Wrack1','SM_Wrack2','SM_HighWaterLine']
import_paths=[root/'Exports'/(n+'.fbx') for n in names]
exec((root/'Tools/import_keep.py').read_text())
def sample(path,kind):
    return node('TextureSample',texture=u.load_asset(path),sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
for n,tint,rough in [('Wrack',(.134,.099,.024),.27),('Dulse',(.266,.037,.015),.24),
                     ('Mussel',(.017,.023,.047),.18),('Lime',(.46,.387,.303),.52),
                     ('Shingle',(.104,.108,.092),.39)]:
    if A.does_asset_exist(folder+'/M_'+n):continue
    mat=at.create_asset('M_'+n,folder,u.Material,u.MaterialFactoryNew())
    y=row=-800
    props(mat,two_sided=n in ('Wrack','Dulse'))
    col=node('Constant3Vector',constant=u.LinearColor(*tint))
    s=sample('/Game/Materials/T_Silt','LINEAR_COLOR')
    output(custom('return C*(.43+1.07*S.b);',3,C=col,S=s),'BASE_COLOR')
    output(custom('return normalize(float3(.42*(S.rg-.5),1));',3,S=s),'NORMAL')
    output(custom('return '+str(rough)+'+.16*(S.b-.5);',1,S=s),'ROUGHNESS')
    M.set_base_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    A.save_loaded_asset(mat)
meshes=[]
for n in names:
    mesh=u.load_asset(folder+'/'+n)
    for i,slot in enumerate(mesh.static_materials):
        m=u.load_asset(folder+'/M_'+str(slot.material_slot_name))
        assert m,slot.material_slot_name
        mesh.set_material(i,m)
    A.save_loaded_asset(mesh)
    meshes.append(mesh)
basin=u.GameplayStatics.get_actor_of_class(W,u.TidalBasin)
basin.modify()
basin.set_editor_property('wrack',meshes[:3])
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
line=next((a for a in actors.get_all_level_actors() if a.get_actor_label()=='Stranded kelp'),None)
if not line:
    line=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(82000,0,0))
    line.set_actor_label('Stranded kelp')
line.modify()
line.static_mesh_component.set_static_mesh(meshes[3])
line.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
actors.set_selected_level_actors([])
# Reduce branch geometry at distance in the denser stands.
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
lods=[props(u.StaticMeshReductionSettings(),percent_triangles=f,screen_size=s) for f,s in
      [(1.,1.),(.45,.46),(.18,.21),(.075,.088)]]
opts=props(u.StaticMeshReductionOptions(),auto_compute_lod_screen_size=False,reduction_settings=lods)
for mesh in basin.get_editor_property('woodland'):
    if sm.get_lod_count(mesh)==1:
        sm.set_lods(mesh,opts)
        A.save_loaded_asset(mesh)
