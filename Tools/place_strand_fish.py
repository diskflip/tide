"""Run via MCP in the verified Planet editor world. See CREDITS for CC0 sources."""
assert W and not E.get_game_world()
exec((root/'Tools/material_nodes.py').read_text())
species=[
    ('Silverling','silver',(1.35,1.42,1.37),(.135,.117,.082)),
    ('CopperBream','bream',(3.3,2.45,.46),(.213,.096,.071)),
    ('ReefPike','river',(.94,1.08,.94),(.124,.105,.082))]
for kind,photo,balance,fin in species:
    n='SM_'+kind
    reimport_fbx=root/'Exports'/(n+'.fbx')
    import_paths=[reimport_fbx,root/'Builds'/(photo+'.jpg')]
    exec((root/'Tools/import_keep.py').read_text())
    name='M_'+kind+'Skin'
    if not A.does_asset_exist(folder+'/'+name):
        mat=at.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
        props(mat,two_sided=True)
        y=row=-840
        uv=node('TextureCoordinate')
        tex=node('TextureSample',texture=u.load_asset(folder+'/'+photo),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
        def color(rgb):
            return node('Constant3Vector',constant=u.LinearColor(*rgb))
        output(custom(script('FishScales.hlsl'),3,UV=uv,Photo=tex,Balance=color(balance),Fin=color(fin)),'BASE_COLOR')
        output(custom('return UV.x>2?.064:UV.x>1?.35:.165+.14*P.g;',1,UV=uv,P=tex),'ROUGHNESS')
        output(node('Constant',r=.52),'SPECULAR')
        output(node('Constant',r=.165),'METALLIC')
        M.set_base_material_usage(mat,u.MaterialUsage.MATUSAGE_SPLINE_MESH)
        M.layout_material_expressions(mat)
        M.recompile_material(mat)
        A.save_loaded_asset(mat)
    mesh=u.load_asset(folder+'/'+n)
    mesh.set_material(0,u.load_asset(folder+'/'+name))
    A.save_loaded_asset(mesh)
