"""Add the wet track layer to the native shelf without rebuilding its graph."""
assert W and not E.get_game_world()
exec((root/'Tools/material_nodes.py').read_text())
mat=u.load_asset('/Game/Materials/M_Shelf')
base=M.get_material_property_input_node(mat,u.MaterialProperty.MP_BASE_COLOR)
if 'Track.z' in base.get_editor_property('code'):
    track=M.get_inputs_for_material_expression(mat,base)[1]
    assert 'footfall' in track.get_editor_property('code')
    track.modify()
    track.set_editor_property('code',script('HartTracks.hlsl'))
else:
    assert base.get_editor_property('code')==script('Headlands.hlsl')
    soil,wet,shade,slope,pos,silt=M.get_inputs_for_material_expression(mat,base)
    normal=M.get_material_property_input_node(mat,u.MaterialProperty.MP_NORMAL)
    rough=M.get_material_property_input_node(mat,u.MaterialProperty.MP_ROUGHNESS)
    y=row=900
    exec((root/'Tools/track_layer.py').read_text())
M.layout_material_expressions(mat)
M.recompile_material(mat)
A.save_loaded_asset(mat)
