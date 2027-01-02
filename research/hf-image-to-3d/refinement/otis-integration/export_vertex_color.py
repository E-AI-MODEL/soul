"""Research export only. Keep native Cycles shader; link source vertex color
directly for the portable glTF material graph, then export an intact skin.
"""
import bpy,sys
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1])
for n,attr in [('Otis fur / source palette','FurTone'),('Fine groom fiber source colors','FurTone')]:
 m=bpy.data.materials[n]; t=m.node_tree; p=t.nodes.get('Principled BSDF'); v=next(x for x in t.nodes if x.type=='VERTEX_COLOR')
 assert v.layer_name==attr
 for link in list(p.inputs['Base Color'].links): t.links.remove(link)
 t.links.new(v.outputs['Color'],p.inputs['Base Color'])
 # Geometry detail is physical fur; procedural Blender noise is not supported
 # by glTF. The original source vertex colors are retained, not made up.
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
 if o.type in {'MESH','ARMATURE'} and not o.name.startswith('Research render'):
  o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True)
