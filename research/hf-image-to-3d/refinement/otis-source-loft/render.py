import bpy, numpy as np, pathlib, math
from mathutils import Vector
root=pathlib.Path(__file__).parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
a=np.load(root/'mesh.npz')
material=bpy.data.materials.new('Original source illustration projection — research');material.use_nodes=True;t=material.node_tree;t.nodes.clear()
v=t.nodes.new('ShaderNodeVertexColor');v.layer_name='SourceColor';p=t.nodes.new('ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=.84
t.links.new(v.outputs['Color'],p.inputs['Base Color'])
t.links.new(v.outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.80
o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(p.outputs['BSDF'],o.inputs['Surface'])
for key in a.files:
 if not key.endswith('_0'):continue
 name=key[:-2];verts,faces,col,caps=[a[f'{name}_{i}'] for i in range(4)]
 me=bpy.data.meshes.new(name);me.from_pydata(verts.tolist(),[],faces.tolist()+caps.tolist());me.update()
 obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj)
 ca=me.color_attributes.new(name='SourceColor',type='FLOAT_COLOR',domain='POINT');ca.data.foreach_set('color',np.concatenate([col,np.ones((len(col),1))],axis=1).astype('f4').ravel())
 me.materials.append(material)
 for poly in me.polygons:poly.use_smooth=True
# Clear old normals from inverted sections by recomputing in edit mode per object.
for ob in list(bpy.context.scene.objects):
 if ob.type=='MESH':
  bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT');ob.select_set(False)
# Neutral lighting against pre-lit source colors. Current study tests identity and physical volume, not final PBR.
def point(ob,pos,aim):ob.location=pos;ob.rotation_euler=(Vector(aim)-ob.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA',location=(-3,-4,6));l=bpy.context.object;l.data.energy=55;l.data.shape='DISK';l.data.size=5;point(l,(-3,-4,6),(0,0,1.5))
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=3.65
scene=bpy.context.scene;scene.camera=cam;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.render.resolution_x=720;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.render.film_transparent=True
scene.world.color=(.15,.15,.15);scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
for d,name in [(0,'front'),(45,'threequarter'),(90,'side'),(180,'back')]:
 r=math.radians(d);point(cam,(-.30+6*math.sin(r),-6*math.cos(r),1.55),(-.30,0,1.55))
 scene.render.filepath=str(root/(name+'.png'));bpy.ops.render.render(write_still=True)
point(cam,(-.30,-6,1.55),(-.30,0,1.55))
bpy.ops.wm.save_as_mainfile(filepath=str(root/'otis-source-loft.blend'))
bpy.ops.object.select_all(action='DESELECT')
for ob in scene.objects:
 if ob.type=='MESH':ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(root/'otis-source-loft.glb'),export_format='GLB',use_selection=True)
