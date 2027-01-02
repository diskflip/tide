"""Fit the barracks shell to the existing keep in the verified Planet world."""
import_paths=[root/'Exports/SM_Guardroom.fbx']
exec((root/'Tools/import_keep.py').read_text())
finishes=['Bronze','Iron','Amber','Glass']
exec((root/'Tools/keep_materials.py').read_text())
for key,tint in [('Chalk',(.265,.231,.199)),('Ashlar',(.162,.137,.119)),('Wax',(.72,.48,.21))]:
    name='M_'+key
    if A.does_asset_exist(folder+'/'+name):
        mat=u.load_asset(folder+'/'+name)
        M.delete_all_material_expressions(mat)
    else:mat=at.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    y=row=-800
    col=node('Constant3Vector',constant=u.LinearColor(*tint))
    s=sample('/Game/Materials/T_Silt','LINEAR_COLOR')
    if key=='Wax':
        output(col,'BASE_COLOR')
        output(custom('return C*.27;',3,C=col),'EMISSIVE_COLOR')
    else:
        stain=custom("""float3 p=P*.01;
float2 q=float2(p.x*.81+p.y,p.z);
float dirt=Texture2DSample(S,SSampler,q*float2(.55,.11)).b;
float grain=Texture2DSample(S,SSampler,q*float2(2.4,2.9)).b;
float base=1-smoothstep(-37.15,-36.05,p.z+.24*grain);
return float3(dirt,grain,base);""",3,P=node('WorldPosition'),S=texture('/Game/Materials/T_Silt','LINEAR_COLOR'))
        rock=sample(folder+'/stone_block_wall_diff','COLOR')
        output(custom('return C*(.18+.45*D.x+.43*D.y+.42*S.b)*(1-.55*D.z)*(.43+1.74*R.rgb);',3,D=stain,S=s,C=col,R=rock),'BASE_COLOR')
        output(custom('return normalize(float3(.72*(S.rg-.5)+.41*R.rg,1));',3,S=s,R=sample(folder+'/stone_block_wall_nor_dx','NORMAL')),'NORMAL')
    output(custom('return .54+.38*S.b;',1,S=s),'ROUGHNESS')
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    A.save_loaded_asset(mat)
mesh=u.load_asset(folder+'/SM_Guardroom')
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
for i,slot in enumerate(mesh.static_materials):
    m=u.load_asset(folder+'/M_'+str(slot.material_slot_name))
    assert m,slot.material_slot_name
    mesh.set_material(i,m)
    if not sm.is_section_collision_enabled(mesh,0,i):sm.enable_section_collision(mesh,True,0,i)
sm.set_collision_complexity(mesh,u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
A.save_loaded_asset(mesh)
keep=u.GameplayStatics.get_actor_of_class(W,u.TideKeep)
room=next(c for c in keep.get_components_by_class(u.StaticMeshComponent) if c.get_name()=='Barracks')
keep.modify()
room.modify()
room.set_static_mesh(mesh)
room.set_relative_scale3d(u.Vector(1,-1,1))
start=u.GameplayStatics.get_actor_of_class(W,u.PlayerStart)
start.modify()
start.set_actor_rotation(u.Rotator(yaw=26,pitch=-3),False)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
placed={a.get_actor_label():a for a in actors.get_all_level_actors()}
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
for i,y in enumerate((-8.96,9.09,-5.28)):
    point('Sill candles '+str(i),-2.34,y,1.17,1.26,235,(1,.39,.094),True)
point('Vault bounce',-6.3,0,7.37,68,1320,(1,.55,.26))
point('Lantern bounce',-15.3,0,4.64,63,980,(1,.49,.18))
point('Port fill',-3.8,-7.6,3.4,18,655,(.11,.49,.77))
for sign in (-1,1):
    for j,x in enumerate((-17.9,-10.6,-5.5)):
        point('Arcade '+str(sign)+' '+str(j),x,sign*9.33,3.92,34,580,(1,.41,.126))
actors.set_selected_level_actors([])
