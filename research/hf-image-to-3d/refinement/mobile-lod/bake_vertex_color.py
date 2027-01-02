"""Experimental vertex-colour-to-UV bake for known static opaque meshes. No production writes."""
import argparse,bpy,math,sys,json,pathlib,hashlib,time
from mathutils import Vector
p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('out');p.add_argument('--budget',type=int,default=40000);p.add_argument('--texture',type=int,default=1024);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);src=pathlib.Path(a.source).resolve();out=pathlib.Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True)
if (out/'baked.glb').exists():raise RuntimeError('output exists');
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(src));s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=1;s.cycles.device='CPU';s.cycles.use_denoising=False
high=[o for o in s.objects if o.type=='MESH'];assert high and not any(o.type=='ARMATURE' for o in s.objects)
def tri(o):o.data.calc_loop_triangles();return len(o.data.loop_triangles)
counts=[tri(o) for o in high];ratio=min(1,a.budget/sum(counts));lods=[];results=[]
for i,h in enumerate(high):
 if not h.data.color_attributes or h.data.shape_keys or h.animation_data:raise RuntimeError('expected static vertex-colour mesh')
 # Each object receives its own UV atlas; preserve original per-face material assignments.
 low=h.copy();low.data=h.data.copy();s.collection.objects.link(low);low.name=f'{h.name} mobile'
 bpy.ops.object.select_all(action='DESELECT');low.select_set(True);bpy.context.view_layer.objects.active=low
 mod=low.modifiers.new('Mobile LOD','DECIMATE');mod.ratio=ratio;mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name)
 # UV seams generated on the low mesh only.
 uv=low.data.uv_layers.new(name='SOUL_BakedUV');low.data.uv_layers.active=uv;uv.active_render=True
 bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(75),island_margin=.008);bpy.ops.object.mode_set(mode='OBJECT')
 size=a.texture if i==0 else max(256,a.texture//2);im=bpy.data.images.new(f'SOUL_Baked_{i}',width=size,height=size,alpha=False);im.colorspace_settings.name='sRGB';nodes=[]
 for slot in low.material_slots:
  m=slot.material.copy();slot.material=m;m.use_nodes=True;nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.name='SOUL_BAKE_TARGET';nt.nodes.active=t;nodes.append((nt,t))
 # Selected-to-active bake. Small ray distance limits cross-surface bleeding.
 h.select_set(True);low.select_set(True);bpy.context.view_layer.objects.active=low
 dim=max(low.dimensions);bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},use_selected_to_active=True,cage_extrusion=.006*dim,max_ray_distance=.035*dim,use_clear=True,margin=8)
 for nt,t in nodes:
  bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');
  for link in list(bs.inputs['Base Color'].links):nt.links.remove(link)
  nt.links.new(t.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Emission Strength'].default_value=0
 # GLTF should use the baked texture, NOT multiply it by the inherited vertex colours.
 for attr in list(low.data.color_attributes):low.data.color_attributes.remove(attr)
 im.filepath_raw=str(out/f'color-{i}.png');im.file_format='PNG';im.save();im.pack();lods.append(low);results.append({'mesh':h.name,'source_triangles':counts[i],'result_triangles':tri(low),'texture':size})
 bpy.ops.object.select_all(action='DESELECT')
# Export only baked meshes.
for h in high:h.hide_render=True;h.hide_set(True)
for low in lods:low.select_set(True)
bpy.context.view_layer.objects.active=lods[0]
f=out/'baked.glb';bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',use_selection=True,export_animations=False)
(out/'bake.json').write_text(json.dumps({'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'result_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size,'parts':results},indent=2));print('Baked',f)
