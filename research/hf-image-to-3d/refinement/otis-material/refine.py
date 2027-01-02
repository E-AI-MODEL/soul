"""Palette correction using exact original source image, no new geometry."""
import bpy, json, pathlib, hashlib, sys
from mathutils import Vector
root=pathlib.Path(__file__).resolve().parent
palette=json.loads((root/'palette.json').read_text())
def linear(c): 
    c=c/255
    return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def color(n): return (*map(linear,palette[n]['rgb']),1)
def assign(material,n):
    m=bpy.data.materials[material]; c=color(n)
    m.diffuse_color=c; m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=c
for material, swatch in {
    'Brown eye rim and lids':'eye_rim',
    'Dark warm brow':'dark',
    'Nostril shadow':'nostril',
    'Otis soft brown nose':'nose',
    'Short fine ivory whiskers':'whisker',
    'Smile crease, source warm brown':'crease',
    'Warm inner ear':'ear',
    'Warm studio floor':'background',
    'Grey stone source':'stone',
}.items(): assign(material,swatch)
# Stone's original procedural noise remains, but both gradient ends use the reference stone.
m=bpy.data.materials['Grey stone source']
for n in m.node_tree.nodes:
 if n.type=='VALTORGB':
    n.color_ramp.elements[0].color=(*[x*.55 for x in color('stone')[:3]],1)
    n.color_ramp.elements[1].color=(*[min(1,x*1.6) for x in color('stone')[:3]],1)
# Preserve source-derived fur vertex colour and anatomical structure.
scene=bpy.context.scene
scene.render.resolution_x=560;scene.render.resolution_y=560;scene.render.resolution_percentage=100
scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(root/'otis-palette-front.png')
bpy.ops.wm.save_as_mainfile(filepath=str(root/'otis-palette.blend'))
bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in {'MESH','ARMATURE'} and not o.name.startswith('Research render'):
        o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(root/'otis-palette.glb'),export_format='GLB',use_selection=True,export_yup=True)
