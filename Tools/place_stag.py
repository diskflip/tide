"""Run via live MCP in the verified Planet editor world."""
exec((root/'Tools/material_nodes.py').read_text())
import_paths=[root/'Exports/SM_MoonStag.fbx']
reimport_fbx=import_paths[0]
exec((root/'Tools/import_keep.py').read_text())
mesh=u.load_asset(folder+'/SM_MoonStag')
palette={
    'Winter':(.84,.795,.71),'Pearl':(.96,.94,.88),'Dove':(.605,.56,.49),
    'Velvet':(.26,.159,.082),'Ivory':(.54,.38,.235),'Onyx':(.012,.009,.008),
    'Lunar':(.115,.31,.7),'Amber':(.29,.105,.022),'Inner':(.41,.239,.169)}
for i,slot in enumerate(mesh.static_materials):
    key=str(slot.material_slot_name)
    if key=='Gilt':
        mesh.set_material(i,u.load_asset(folder+'/M_Gilt'))
        continue
    name='M_Hart_'+key
    if A.does_asset_exist(folder+'/'+name):
        mat=u.load_asset(folder+'/'+name)
        M.delete_all_material_expressions(mat)
    else:
        mat=at.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    assert mat
    y=row=-800
    tint=node('Constant3Vector',constant=u.LinearColor(*palette[key]))
    sample=node('TextureSample',texture=u.load_asset('/Game/Materials/T_Silt'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    output(custom('return C*(.65+.63*S.b);',3,C=tint,S=sample),'BASE_COLOR')
    shine=key in ('Onyx','Amber','Lunar')
    output(node('Constant',r=.16 if shine else .58),'ROUGHNESS')
    if key=='Lunar':
        output(custom('return C*(.034+.22*pow(1-saturate(dot(N,V)),3)+.072*abs(N.y));',3,C=tint,N=node('PixelNormalWS'),V=node('CameraVectorWS')),'EMISSIVE_COLOR')
    elif not shine:
        output(custom('return normalize(float3((S.rg-.5)*.39,1));',3,S=sample),'NORMAL')
    if key in ('Winter','Pearl','Dove'):
        output(custom('return C*(.028+.105*pow(1-saturate(dot(N,V)),3))*(.6+.6*S.b);',3,
                      C=tint,N=node('PixelNormalWS'),V=node('CameraVectorWS'),S=sample),'EMISSIVE_COLOR')
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    A.save_loaded_asset(mat)
    mesh.set_material(i,u.load_asset(folder+'/'+name))
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
for i in range(len(mesh.static_materials)):
    if not sm.is_section_collision_enabled(mesh,0,i):sm.enable_section_collision(mesh,True,0,i)
sm.set_collision_complexity(mesh,u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
A.save_loaded_asset(mesh)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
stag=next((a for a in actors.get_all_level_actors() if a.get_actor_label()=='Moon Stag'),None)
location=u.Vector(114000,10000,-5293)
if not stag:
    stag=actors.spawn_actor_from_class(u.StaticMeshActor,location)
    stag.set_actor_label('Moon Stag')
stag.modify()
stag.static_mesh_component.set_static_mesh(mesh)
stag.set_actor_location_and_rotation(location,u.Rotator(yaw=247,pitch=1.13,roll=1.52),False,True)
stag.set_actor_scale3d(u.Vector(84,84,84))
