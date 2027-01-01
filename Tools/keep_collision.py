"""Export the structural masonry without bevels or decoration from Art/Keep.blend."""
import bpy,bmesh
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'Exports/SM_KeepCollision.fbx'
keep=bpy.data.objects['SM_Keep']
bpy.ops.object.select_all(action='DESELECT')
keep.select_set(True)
keep.modifiers.clear()
me=keep.data
bm=bmesh.new()
bm.from_mesh(me)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if all(me.materials[f.material_index].name not in ('Basalt','CutStone','Paving') for f in v.link_faces)],context='VERTS')
bm.to_mesh(me)
bm.free()
keep.name='SM_KeepCollision'
print('Proxy triangles',sum(len(f.vertices)-2 for f in me.polygons))
bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,object_types={'MESH'},
                        axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',bake_anim=False)
