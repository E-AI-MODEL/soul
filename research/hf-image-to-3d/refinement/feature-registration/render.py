import bpy,numpy as np,math,pathlib
from mathutils import Vector
p=pathlib.Path(__file__).parent;a=np.load(p/'otis-feature-fit-v5.npz')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def material(name,rough,emit):
 m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();v=t.nodes.new('ShaderNodeVertexColor');v.layer_name='SourceColor';bs=t.nodes.new('ShaderNodeBsdfPrincipled');bs.inputs['Roughness'].default_value=rough;t.links.new(v.outputs['Color'],bs.inputs['Base Color']);t.links.new(v.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=emit;o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(bs.outputs['BSDF'],o.inputs['Surface']);return m
skin=material('Fur color projected',.86,.52);eye=material('Eye / glossy core',.25,.40);eye_edge=material('Eye surrounding fur',.82,.52)
def add(name,v,f,colors,mats):
 me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],f.tolist());me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 for poly in me.polygons:poly.use_smooth=True
 c=np.where(colors<=.04045,colors/12.92,((colors+.055)/1.055)**2.4);attr=me.color_attributes.new(name='SourceColor',type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f4').ravel())
 for m in mats:me.materials.append(m)
 if len(mats)>1:
  for face in me.polygons:
   # Gloss only on the rounded central eye; peripheral fur stays matte.
   idx=np.array(face.vertices);radi=np.max(np.maximum(0,(idx-1)//120+1)/44);face.material_index=0 if radi<.75 else 1
 return ob
body=add('Otis body, four-view geometry',a['v'],a['f'],a['c'],[skin]);eyes=[add('Anatomical eye '+str(i),a[f'eye{i}v'],a[f'eye{i}f'],a[f'eye{i}c'],[eye,eye_edge]) for i in [0,1]]
def aim(ob,pos,target):ob.location=pos;ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA',location=(-3,-4,6));l=bpy.context.object;l.data.energy=100;l.data.size=5;aim(l,(-3,-4,6),(0,0,1.4));bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=3.45
s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.resolution_x=720;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.film_transparent=True;s.world.color=(.15,.15,.15);s.view_settings.view_transform='Standard';s.view_settings.look='None'
def view(d,label):
 r=math.radians(d);aim(cam,(-.15+6*math.sin(r),-6*math.cos(r),1.5),(-.15,0,1.5));s.render.filepath=str(p/f'{label}-{d}.png');bpy.ops.render.render(write_still=True)
for d in [0,30,45,60,90,135,180,270]: view(d,'v5')
bpy.ops.wm.save_as_mainfile(filepath=str(p/'otis-feature-fit-v5.blend'))
# Export true glTF geometry and surface materials.
bpy.ops.object.select_all(action='DESELECT');body.select_set(True)
for o in eyes:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(p/'otis-feature-fit-v5-pbr.glb'),export_format='GLB',use_selection=True)
# Neutral clay reveals geometry separate from projection quality.
clay=bpy.data.materials.new('Neutral clay');clay.diffuse_color=(.54,.48,.42,1);clay.use_nodes=True;clay.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.54,.48,.42,1)
for obj in [body]+eyes:
 for i in range(len(obj.data.materials)):obj.data.materials[i]=clay
for d in [45,135,90]:view(d,'clay-v5')
