"""Run via verified Planet editor, outside PIE."""
assert W and not E.get_game_world()
names=['SM_Yew','SM_Bodkin','SM_String','SM_BowKit']
import_paths=[root/'Exports'/(name+'.fbx') for name in names]
exec((root/'Tools/import_keep.py').read_text())
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
for n in names:
    mesh=u.load_asset(folder+'/'+n)
    for i,slot in enumerate(mesh.static_materials):
        mat=u.load_asset(folder+'/M_'+str(slot.material_slot_name))
        assert mat,slot.material_slot_name
        mesh.set_material(i,mat)
        if n=='SM_Yew':
            u.MaterialEditingLibrary.set_base_material_usage(mat,u.MaterialUsage.MATUSAGE_SPLINE_MESH)
            u.EditorAssetLibrary.save_loaded_asset(mat)
        if n=='SM_BowKit' and not sm.is_section_collision_enabled(mesh,0,i):
            sm.enable_section_collision(mesh,True,0,i)
    if n=='SM_BowKit':sm.set_collision_complexity(mesh,u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    u.EditorAssetLibrary.save_loaded_asset(mesh)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
placed={a.get_actor_label():a for a in actors.get_all_level_actors()}
keep=u.GameplayStatics.get_actor_of_class(W,u.TideKeep)
for label,name,z in [('Bow trestle','SM_Table',0),('Yew bow and arrows','SM_BowKit',89.4)]:
    pos=keep.get_actor_location()+u.Vector(-432,-708,z)
    obj=placed.get(label) or actors.spawn_actor_from_class(u.StaticMeshActor,pos)
    obj.modify()
    obj.set_actor_label(label)
    obj.set_actor_location_and_rotation(pos,u.Rotator(yaw=90),False,True)
    c=obj.static_mesh_component
    c.modify()
    c.set_static_mesh(u.load_asset(folder+'/'+name))
    if z:
        obj.set_editor_property('tags',['BowKit'])
        c.set_collision_profile_name('BlockAll')
actors.set_selected_level_actors([])
