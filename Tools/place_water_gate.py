"""Apply in the verified Planet editor world, outside play."""
assert W and not E.get_game_world()
sets={'Fieldstone':'old_stone_wall_02','Limestone':'rock_face_03','Forged':'rusty_metal_03'}
meshes={'Fortress':'SM_LockVault','Barracks':'SM_LockGear','Floodgate':'SM_Sluice','Vault ribs':'SM_LockRibs','Water gate buttresses':'SM_PosternButtress'}
import_paths=[root/'Exports'/(n+'.fbx') for n in meshes.values()]
import_paths.extend(root/'Builds'/(n+'_'+k+'.jpg') for n in sets.values() for k in ('diff','nor_dx','rough'))
exec((root/'Tools/import_keep.py').read_text())
finishes=[]
exec((root/'Tools/keep_materials.py').read_text())
for key,base in sets.items():
    name='M_'+key
    if A.does_asset_exist(folder+'/'+name):
        mat=u.load_asset(folder+'/'+name)
        M.delete_all_material_expressions(mat)
    else:mat=at.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    y=row=-800
    path=folder+'/'+base+'_'
    rough=u.load_asset(path+'rough')
    props(rough,srgb=False)
    A.save_loaded_asset(rough)
    patina=custom("""float3 p=P*.01;
float2 uv=float2(p.x*.83+p.y,p.z);
float d=Texture2DSample(S,SSampler,uv*float2(.48,.084)).b;
float f=Texture2DSample(S,SSampler,uv*float2(.14,.17)).g;
float h=p.z+37.3+.46*(d-.45)+.14*f;
float damp=1-smoothstep(.28,1.08,h);
float salt=1-smoothstep(.025,.18,abs(h-.83));
return float3(damp,salt*d,saturate(.42*d+.58*f));""",3,P=node('WorldPosition'),S=texture('/Game/Materials/T_Silt','LINEAR_COLOR'))
    metal=key=='Forged'
    tint={'Fieldstone':'.73,.73,.67','Limestone':'.78,.75,.69','Forged':'.34,.40,.45'}[key]
    output(custom('return C.rgb*float3('+tint+')*(.5+.87*D.z)*(1-.49*D.x)+D.y*.056;',3,C=sample(path+'diff','COLOR'),D=patina),'BASE_COLOR')
    output(sample(path+'nor_dx','NORMAL'),'NORMAL')
    output(custom('return clamp(.12+.78*R.r-.28*D.x-.16*D.z,.19,.92);',1,R=sample(path+'rough','LINEAR_COLOR'),D=patina),'ROUGHNESS')
    if metal:output(node('Constant',r=.61),'METALLIC')
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    A.save_loaded_asset(mat)
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
keep=u.GameplayStatics.get_actor_of_class(W,u.TideKeep)
keep.modify()
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
placed={a.get_actor_label():a for a in actors.get_all_level_actors()}
parts={c.get_name():c for c in keep.get_components_by_class(u.StaticMeshComponent)}
for label in ('Vault ribs','Water gate buttresses'):
    a=placed.get(label) or actors.spawn_actor_from_class(u.StaticMeshActor,keep.get_actor_location())
    a.modify()
    a.set_actor_label(label)
    parts[label]=a.static_mesh_component
for part,n in meshes.items():
    mesh=u.load_asset(folder+'/'+n)
    for i,slot in enumerate(mesh.static_materials):
        m=u.load_asset(folder+'/M_'+str(slot.material_slot_name))
        assert m,slot.material_slot_name
        mesh.set_material(i,m)
        if not sm.is_section_collision_enabled(mesh,0,i):sm.enable_section_collision(mesh,True,0,i)
    sm.set_collision_complexity(mesh,u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    A.save_loaded_asset(mesh)
    parts[part].modify()
    parts[part].set_static_mesh(mesh)
tower=placed['High Keep']
tower.modify()
tower.set_actor_scale3d(u.Vector(1,1,2.18))
tower.set_actor_location(keep.get_actor_location()-u.Vector(0,0,3540),False,True)
for c in keep.get_components_by_class(u.PointLightComponent):
    k=c.get_name()
    if not k.startswith('Light'):continue
    c.modify()
    j=int(k[5:])
    s=-1 if j<5 else 1
    if j in (4,9):c.set_relative_location(u.Vector(-109,s*655,214),False,False)
    elif j in (0,5):
        c.set_relative_location(u.Vector(-322,s*313,223),False,False)
        c.set_intensity(27)
    elif j in (1,2,6,7,10):c.set_intensity(0)
def point(name,x,y,z,intensity,radius,color,shadows=False):
    pos=u.Vector(82000+x*100,y*100,-3730+z*100)
    a=placed.get(name) or actors.spawn_actor_from_class(u.PointLight,pos)
    a.modify()
    a.set_actor_label(name)
    a.set_actor_location(pos,False,True)
    c=a.get_component_by_class(u.PointLightComponent)
    c.modify()
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_editor_property('intensity_units',u.LightUnits.CANDELAS)
    c.set_light_color(u.LinearColor(*color))
    c.set_intensity(intensity)
    c.set_attenuation_radius(radius)
    c.set_editor_property('source_radius',9)
    c.set_cast_shadows(shadows)
point('Vault bounce',-6.8,0,3.54,12,970,(1,.51,.24))
point('Lantern bounce',-18,0,4.76,22,700,(1,.43,.13))
point('Port fill',-4,-6.8,3.31,10,640,(.14,.48,.73))
for i,y in enumerate((-7.93,7.93,0)):
    point('Sill candles '+str(i),-2.35,y,1.25,.84 if i<2 else 0,230,(1,.4,.11))
for s in (-1,1):
    for j,x in enumerate((-17.9,-10.6,-5.5)):
        point('Arcade '+str(s)+' '+str(j),x,s*8.65,2.52,6 if j==1 else 0,550,(1,.46,.17))
actors.set_selected_level_actors([])
