"""Import in the verified Planet editor session before compiling the bow code."""
assert W and not E.get_game_world()
names=['SM_BowGlove','SM_StringGlove','SM_Vambrace']
import_paths=[root/'Exports'/(name+'.fbx') for name in names]
import_paths.extend(sorted((root/'Builds').glob('brown_leather_*.jpg')))
exec((root/'Tools/import_keep.py').read_text())
finishes=[]
exec((root/'Tools/keep_materials.py').read_text())
path=folder+'/brown_leather_'
rough=u.load_asset(path+'rough')
props(rough,srgb=False)
A.save_loaded_asset(rough)
for key,tint in [('Buckskin','1.48,1.26,1.07'),('Oxblood','.86,.59,.48'),('Bootblack','.19,.18,.19')]:
    name='M_Archer'+key
    if A.does_asset_exist(folder+'/'+name):
        continue
    else:mat=at.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    y=row=-800
    diffuse=sample(path+'albedo','COLOR')
    normal=sample(path+'nor_dx','NORMAL')
    leather=custom('return D.rgb*float3('+tint+')+.019;',3,D=diffuse)
    output(leather,'BASE_COLOR')
    output(custom('return C*(.048+.095*pow(1-abs(dot(N,V)),3));',3,C=leather,N=node('PixelNormalWS'),V=node('CameraVectorWS')),'EMISSIVE_COLOR')
    output(custom('return normalize(float3(.62*N.xy,N.z));',3,N=normal),'NORMAL')
    output(custom('return .23+.48*R.r;',1,R=sample(path+'rough','LINEAR_COLOR')),'ROUGHNESS')
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    A.save_loaded_asset(mat)
for n in names:
    mesh=u.load_asset(folder+'/'+n)
    for i,slot in enumerate(mesh.static_materials):
        key=str(slot.material_slot_name)
        mat=u.load_asset(folder+'/M_'+('Archer' if key in ('Buckskin','Oxblood','Bootblack') else '')+key)
        assert mat,slot.material_slot_name
        mesh.set_material(i,mat)
    A.save_loaded_asset(mesh)

# Golden ash shaft with a fine longitudinal grain, independent of forest bark.
name='M_ArrowAsh'
if A.does_asset_exist(folder+'/'+name):
    mat=u.load_asset(folder+'/'+name)
else:
    mat=at.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    y=row=-900
    grain=custom('return Texture2DSample(S,SSampler,UV*float2(.8,11)).b;',1,UV=node('TextureCoordinate'),S=texture('/Game/Materials/T_Silt','LINEAR_COLOR'))
    output(custom('return float3(.41,.215,.084)*(.64+.58*G);',3,G=grain),'BASE_COLOR')
    output(node('Constant',r=.49),'ROUGHNESS')
    output(node('Constant3Vector',constant=u.LinearColor(.018,.009,.004)),'EMISSIVE_COLOR')
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    A.save_loaded_asset(mat)
for n in ('SM_Bodkin','SM_BowKit'):
    mesh=u.load_asset(folder+'/'+n)
    for i,slot in enumerate(mesh.static_materials):
        if str(slot.material_slot_name)=='Heartwood':mesh.set_material(i,mat)
    A.save_loaded_asset(mesh)
