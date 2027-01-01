"""Experimental browser LOD from the canonical Blender sculpt; preserve the high source.
Run inside Blender: blender -b /path/stoffel-pilot.blend -P build_lod.py
The four main surfaces are UV baked; smaller details keep solid or vertex-color PBR.
"""
import bpy, math, os, json, shutil
from pathlib import Path
from mathutils import Vector
OUT=Path(os.environ.get('STOFFEL_LOD_OUT','/tmp/stoffel-lod'));OUT.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
floor=bpy.data.objects.get('Studio floor');camera=scene.camera
high=[o for o in scene.objects if o.type=='MESH' and o!=floor]
low=[];pairs=[];maps=[]

def count(ob):ob.data.calc_loop_triangles();return len(ob.data.loop_triangles)
def budget(name):
 if 'continuous sculpted skin' in name:return 11200
 if 'continuous carapace' in name:return 2200
 if 'segmented orange rim' in name:return 1450
 if 'golden plastron' in name:return 1350
 if 'Engraved orbit' in name:return 360
 if 'Sun ' in name:return 680
 if 'Planet ' in name:return 420
 if 'embedded sclera' in name:return 700
 if 'copper radial iris' in name:return 420
 if 'domed pupil' in name:return 260
 if 'skin aperture' in name:return 550
 if 'toe ' in name:return 160
 if 'seam' in name:return 220
 if 'catchlight' in name or 'nostril' in name:return 100
 if 'Tongue' in name:return 210
 return 150

def select_only(ob):
 bpy.ops.object.select_all(action='DESELECT');ob.hide_set(False);ob.select_set(True);bpy.context.view_layer.objects.active=ob

def decimate(src):
 ob=src.copy();ob.data=src.data.copy();ob.name='LOD • '+src.name;scene.collection.objects.link(ob);select_only(ob)
 initial=count(ob);target=budget(src.name)
 if initial>target:
  m=ob.modifiers.new('Conservative silhouette LOD','DECIMATE');m.ratio=target/initial;m.use_collapse_triangulate=True
  # Keep original armature deform modifier after topology simplification.
  while ob.modifiers.find(m.name)>0:bpy.ops.object.modifier_move_up(modifier=m.name)
  bpy.ops.object.modifier_apply(modifier=m.name)
 return ob,initial,count(ob)

for src in high:
 ob,n0,n1=decimate(src);low.append(ob);pairs.append((src,ob,n0,n1))
# Preserve original camera and lights. Render a real transparent silhouette for both mesh versions.
res=int(os.environ.get('STOFFEL_LOD_RES','1024'));samples=int(os.environ.get('STOFFEL_LOD_SAMPLES','96'))
scene.render.resolution_x=res;scene.render.resolution_y=res;scene.render.resolution_percentage=100

def visibility(show):
 for o in high+low:o.hide_render=o not in show
 floor.hide_render=False

def render_mask(name,show):
 visibility(show);floor.hide_render=True;engine=scene.render.engine;transparent=scene.render.film_transparent;fmt=scene.render.image_settings.color_mode;rx=scene.render.resolution_x;ry=scene.render.resolution_y
 scene.render.engine='BLENDER_WORKBENCH';scene.render.film_transparent=True;scene.render.image_settings.color_mode='RGBA';scene.render.resolution_x=512;scene.render.resolution_y=512
 scene.display.shading.light='FLAT';scene.display.shading.color_type='SINGLE';scene.display.shading.single_color=(1,1,1);scene.display.shading.show_shadows=False;scene.display.shading.show_cavity=False
 scene.render.filepath=str(OUT/name);bpy.ops.render.render(write_still=True)
 scene.render.engine=engine;scene.render.film_transparent=transparent;scene.render.image_settings.color_mode=fmt;scene.render.resolution_x=rx;scene.render.resolution_y=ry;floor.hide_render=False
render_mask('high-mask.png',high);render_mask('low-mask.png',low)
# Bake only the four primary surfaces where actual generated texture relief matters.
major={
 'continuous sculpted skin':('skin',1536,.64),
 'continuous carapace':('shell',1024,.59),
 'segmented orange rim':('rim',1024,.47),
 'golden plastron':('plastron',1024,.57),
}

def make_image(name,size,color_space):
 im=bpy.data.images.new(name,width=size,height=size,alpha=False,float_buffer=False);im.colorspace_settings.name=color_space;im.generated_color=(0,0,0,1);return im

def save_image(im):
 p=OUT/(im.name+'.png');im.filepath_raw=str(p);im.file_format='PNG';im.save();im.pack();return str(p)

def unwrap(ob):
 select_only(ob);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(65),island_margin=.025,area_weight=0,correct_aspect=True,scale_to_bounds=True);bpy.ops.object.mode_set(mode='OBJECT')

def occlusion_node(material,ao_node):
 group=bpy.data.node_groups.get('glTF Material Output')
 if not group:
  group=bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree');group.interface.new_socket(name='Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
 n=material.node_tree.nodes.new('ShaderNodeGroup');n.node_tree=group;material.node_tree.links.new(ao_node.outputs['Color'],n.inputs['Occlusion'])

def bake_surface(src,ob,label,size,rough):
 unwrap(ob);mat=bpy.data.materials.new('Baked PBR '+label);mat.use_nodes=True;nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=0;bs.inputs['Roughness'].default_value=rough
 ob.data.materials.clear();ob.data.materials.append(mat)
 for p in ob.data.polygons:p.material_index=0
 images={};nodes={};size=int(os.environ.get('STOFFEL_BAKE_SIZE',str(size)))
 for kind,sz,cs in [('basecolor',size,'sRGB'),('normal',size,'Non-Color'),('roughness',min(512,size),'Non-Color'),('ao',min(512,size),'Non-Color')]:
  im=make_image(label+'-'+kind,sz,cs);node=nt.nodes.new('ShaderNodeTexImage');node.image=im;node.label=kind;images[kind]=im;nodes[kind]=node
 scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=False;scene.render.bake.margin=12;scene.render.bake.use_clear=True;scene.render.bake.use_selected_to_active=True;scene.render.bake.cage_extrusion=.022;scene.render.bake.max_ray_distance=.065
 for o in high+low:o.hide_render=o not in (src,ob);o.hide_set(o not in (src,ob))
 floor.hide_render=True
 for kind,btype in [('basecolor','DIFFUSE'),('normal','NORMAL'),('roughness','ROUGHNESS')]:
  select_only(ob);src.hide_set(False);src.select_set(True);nt.nodes.active=nodes[kind];nodes[kind].select=True
  if kind=='basecolor':bpy.ops.object.bake(type=btype,pass_filter={'COLOR'})
  else:bpy.ops.object.bake(type=btype)
  save_image(images[kind]);print('BAKED',label,kind,flush=True)
 # AO computed on the isolated retopology to avoid high/low overlapping shadow rays.
 src.hide_set(True);src.hide_render=True;select_only(ob);scene.render.bake.use_selected_to_active=False;nt.nodes.active=nodes['ao'];bpy.ops.object.bake(type='AO');save_image(images['ao']);print('BAKED',label,'ao',flush=True)
 nt.links.new(nodes['basecolor'].outputs['Color'],bs.inputs['Base Color']);normal=nt.nodes.new('ShaderNodeNormalMap');normal.space='TANGENT';nt.links.new(nodes['normal'].outputs['Color'],normal.inputs['Color']);nt.links.new(normal.outputs['Normal'],bs.inputs['Normal']);nt.links.new(nodes['roughness'].outputs['Color'],bs.inputs['Roughness']);occlusion_node(mat,nodes['ao'])
 maps.extend([{'surface':label,'kind':k,'file':im.name+'.png','width':im.size[0],'height':im.size[1],'colorspace':im.colorspace_settings.name} for k,im in images.items()])
 # AO not multiplied into basecolor: browser uses its dedicated occlusion slot.
 floor.hide_render=False

# Simple compatible glTF PBR for the surviving small geometric details.
solid={}
def compatible_material(orig,ob):
 attr='IrisColor' if 'copper radial iris' in ob.name else 'SkinBase' if 'skin aperture' in ob.name else None
 key=(orig.name,attr)
 if key not in solid:
  m=bpy.data.materials.new('LOD PBR '+orig.name+(' vertex' if attr else ''));m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=orig.diffuse_color;bs.inputs['Metallic'].default_value=0
  old=orig.node_tree.nodes.get('Principled BSDF') if orig.use_nodes else None;bs.inputs['Roughness'].default_value=old.inputs['Roughness'].default_value if old else .5
  if attr:
   n=m.node_tree.nodes.new('ShaderNodeVertexColor');n.layer_name=attr;m.node_tree.links.new(n.outputs['Color'],bs.inputs['Base Color'])
  solid[key]=m
 return solid[key]
for src,ob,n0,n1 in pairs:
 match=next((v for k,v in major.items() if k in src.name),None)
 if match:bake_surface(src,ob,*match)
 else:
  for i,m in enumerate(list(ob.data.materials)):
   if m:ob.data.materials[i]=compatible_material(m,ob)
for o in high+low:o.hide_set(False)
visibility(low);scene.render.engine='CYCLES';scene.cycles.samples=samples;scene.cycles.use_denoising=False;scene.render.filepath=str(OUT/'stoffel-low-quarter.png');bpy.ops.render.render(write_still=True)
# Keep LOD separate; never overwrite canonical high source.
for o in high:bpy.data.objects.remove(o,do_unlink=True)
for o in low:o.hide_render=False;o.hide_set(False)
scene.render.filepath=str(OUT/'stoffel-low-quarter.png');bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'stoffel-low.blend'),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for o in low+[rig]:o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(OUT/'stoffel-low.glb'),export_format='GLB',use_selection=True,export_animations=False,export_skins=True,export_materials='EXPORT')
report={'high_triangles':sum(v[2] for v in pairs),'low_triangles':sum(v[3] for v in pairs),'surfaces':[{'name':srcname,'high_triangles':a,'low_triangles':b} for srcname,a,b in [(ob.name,n0,n1) for _,ob,n0,n1 in pairs]],'maps':maps,'glb_bytes':(OUT/'stoffel-low.glb').stat().st_size,'notes':['experimental decimation, not hand retopology','UV islands individually unwrapped for each primary surface','AO isolated self-occlusion, not baked room lighting','solid/vertex-color PBR on smaller details']}
(OUT/'lod-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
