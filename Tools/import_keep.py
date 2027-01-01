"""Run with Unreal Editor Python via MCP, with root set to the verified workspace."""
at=u.AssetToolsHelpers.get_asset_tools()
folder='/Game/Keep'
result=[]
paths=globals().get("import_paths")
if paths is None:
    paths=list((root/'Exports').glob('SM_*.fbx'))+list((root/'Builds').glob('stone_block_wall_*.jpg'))+list((root/'Builds').glob('cobblestone_floor_001_*.jpg'))
    paths+=list((root/'Builds').glob('rough_wood_*.jpg'))
for path in paths:
    replace=path==globals().get("reimport_fbx")
    if not replace and u.EditorAssetLibrary.does_asset_exist(folder+'/'+path.stem): continue
    task=u.AssetImportTask()
    task.filename=str(path)
    task.destination_path=folder
    task.automated=True
    task.replace_existing=replace
    if path.suffix=='.fbx':
        opt=u.FbxImportUI()
        opt.set_editor_property('import_materials',False)
        opt.set_editor_property('import_textures',False)
        opt.set_editor_property('import_as_skeletal',False)
        data=opt.get_editor_property('static_mesh_import_data')
        data.set_editor_property('auto_generate_collision',False)
        data.set_editor_property('generate_lightmap_u_vs',False)
        data.set_editor_property('combine_meshes',True)
        task.options=opt
    at.import_asset_tasks([task])
    for obj in task.get_objects():
        result.append(obj.get_path_name())
        if 'nor_dx' in path.name:
            obj.set_editor_property('srgb',False)
            obj.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
        u.EditorAssetLibrary.save_loaded_asset(obj)
