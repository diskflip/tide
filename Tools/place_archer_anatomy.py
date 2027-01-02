"""Run only in the verified Planet editor world."""
assert W and not E.get_game_world()
names=['SM_ArcherHold','SM_ArcherPull']
import_paths=[root/'Exports'/(n+'.fbx') for n in names]+sorted((root/'Builds').glob('T_Huntress_*.png'))
exec((root/'Tools/import_keep.py').read_text())
finishes=[]
exec((root/'Tools/keep_materials.py').read_text())
name='M_ArcherDermis'
if not A.does_asset_exist(folder+'/'+name):
    mat=at.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    props(mat,shading_model=u.MaterialShadingModel.MSM_SUBSURFACE)
    y=row=-850
    tone=sample(folder+'/T_Huntress_diff','COLOR')
    # Preserve broad colour changes and a small amount of fine skin detail.
    skin=custom("""float3 soft=Texture2DSampleLevel(Map,MapSampler,UV,1.65).rgb;
    float3 albedo=soft+.24*clamp(C.rgb-soft,-.042,.042);
    return lerp(float3(.43,.212,.145),albedo*float3(.8,.74,.73),.72);""",3,
                C=tone,Map=texture(folder+'/T_Huntress_diff','COLOR'),UV=node('TextureCoordinate'))
    output(skin,'BASE_COLOR')
    output(custom('return normalize(float3(N.xy*.88,N.z));',3,N=sample(folder+'/T_Huntress_nor_dx','NORMAL')),'NORMAL')
    output(custom('return clamp(.59-.28*D.g,.4,.58);',1,D=tone),'ROUGHNESS')
    output(node('Constant',r=.32),'SPECULAR')
    output(custom('return S*float3(.51,.21,.13);',3,S=skin),'SUBSURFACE_COLOR')
    output(node('Constant',r=.86),'OPACITY')
    M.layout_material_expressions(mat)
    M.recompile_material(mat)
    A.save_loaded_asset(mat)
for n in names:
    mesh=u.load_asset(folder+'/'+n)
    mesh.set_material(0,u.load_asset(folder+'/'+name))
    A.save_loaded_asset(mesh)
