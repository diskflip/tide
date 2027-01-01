"""Run in Planet via Unreal Python after importing Watch meshes and Horizon.wav."""
finishes=['Wool','Hide','Linen','Runoff','Glass']
exec((root/'Tools/keep_materials.py').read_text())
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
keep=u.GameplayStatics.get_actor_of_class(E.get_editor_world(),u.TideKeep)
keep.modify()

for c in keep.get_components_by_class(u.StaticMeshComponent):
    n=c.get_name()
    if n not in ['Citadel','Barracks','Kit','Runoff']:continue
    mesh=u.load_asset('/Game/Keep/SM_'+n)
    for i,slot in enumerate(mesh.static_materials):
        material=u.load_asset('/Game/Keep/M_'+str(slot.material_slot_name))
        assert material,slot.material_slot_name
        mesh.set_material(i,material)
    if n in ['Citadel','Barracks']:
        sm.set_collision_complexity(mesh,u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        for i in range(len(mesh.static_materials)):
            if not sm.is_section_collision_enabled(mesh,0,i): sm.enable_section_collision(mesh,True,0,i)
    A.save_loaded_asset(mesh)
    c.modify()
    c.set_static_mesh(mesh)
    if n in ["Kit","Barracks"]: c.set_relative_scale3d(u.Vector(1,-1,1))
    result.append((n,str(mesh.get_bounds().origin)))
mi=u.load_asset('/Game/Materials/MI_OrbitalSky')
for k,v in dict(Diameter=79,Elevation=13,Azimuth=7,Haze=.59,Radiance=3.05,Contrast=2.14).items():
    assert M.set_material_instance_scalar_parameter_value(mi,k,v)
M.update_material_instance(mi)
A.save_loaded_asset(mi)
start=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='Landfall')
start.modify()
start.set_actor_location(u.Vector(81436,-600,-3624),False,True)
start.set_actor_rotation(u.Rotator(pitch=10,yaw=18),False)
actors.set_selected_level_actors([])
result.append(L.save_current_level())
