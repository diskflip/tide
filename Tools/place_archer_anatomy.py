"""Run only in the verified Planet editor world."""
assert W and not E.get_game_world()
names=['SM_ArcherHold','SM_ArcherPull']
import_paths=[root/'Exports'/(n+'.fbx') for n in names]+sorted((root/'Builds').glob('T_Huntress_*.png'))
exec((root/'Tools/import_keep.py').read_text())
finishes=[]
exec((root/'Tools/keep_materials.py').read_text())
name='M_ArcherSkinSoft'
if not A.does_asset_exist(folder+'/'+name):
    mat=at.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    y=row=-850
    tone=sample(folder+'/T_Huntress_diff','COLOR')
    # Compress dark speckles while preserving the broad tone and nail beds.
    skin=custom('''float3 soft=Texture2DSampleLevel(Map,MapSampler,UV,2.3).rgb;
float3 albedo=soft+.19*clamp(C.rgb-soft,-.048,.048);
return lerp(float3(.42,.201,.122),albedo*float3(.73,.66,.61),.46);''',3,
                C=tone,Map=texture(folder+'/T_Huntress_diff','COLOR'),UV=node('TextureCoordinate'))
    output(skin,'BASE_COLOR')
    output(custom('return normalize(float3(N.xy*.38+(F.rg-.5)*.034,N.z));',3,N=sample(folder+'/T_Huntress_nor_dx','NORMAL'),F=sample('/Game/Materials/T_Silt','LINEAR_COLOR')),'NORMAL')
    output(custom('return .49+.12*D.g;',1,D=tone),'ROUGHNESS')
    output(node('Constant',r=.29),'SPECULAR')
    output(custom('return S*float3(.052,.036,.029);',3,S=skin),'EMISSIVE_COLOR')
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    A.save_loaded_asset(mat)
for n in names:
    mesh=u.load_asset(folder+'/'+n)
    mesh.set_material(0,u.load_asset(folder+'/'+name))
    A.save_loaded_asset(mesh)
