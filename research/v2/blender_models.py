import bpy, math, json, os
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(os.getcwd())/'soul-v2'
data=json.loads((P/'models.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
# Transform from WebGL x,y,z (y up, z front) to Blender x,-z,y.
basis=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
materials={}
def mat(h):
 if h not in materials:
  rgb=[int(h[i:i+2],16)/255 for i in [1,3,5]]
  m=bpy.data.materials.new(h);m.diffuse_color=(*rgb,1);m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*[(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in rgb],1);bs.inputs['Roughness'].default_value=.68
  materials[h]=m
 return materials[h]
def make(part,collection):
 k=part['k'];sx,sy,sz=part['s'];rx,ry,rz=part['r']
 if k=='sphere':bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16)
 elif k in ('cylinder','cone'):bpy.ops.mesh.primitive_cone_add(vertices=18,radius1=1,radius2=0 if k=='cone' else 1,depth=2);bpy.context.object.data.transform(Matrix.Rotation(-math.pi/2,4,'X'))
 elif k=='torus':
  bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.10,major_segments=32,minor_segments=10);bpy.context.object.data.transform(Matrix.Rotation(-math.pi/2,4,'X'));sy=.88*part['s'][0]
 obj=bpy.context.object;obj.name=part['label'];obj.matrix_world=basis @ Matrix.Translation(Vector(part['p'])) @ Matrix.Rotation(rz,4,'Z') @ Matrix.Rotation(ry,4,'Y') @ Matrix.Rotation(rx,4,'X') @ Matrix.Diagonal((sx,sy,sz,1))
 obj.data.materials.append(mat(part['c']))
 for poly in obj.data.polygons:poly.use_smooth=True
 for old in list(obj.users_collection):old.objects.unlink(obj)
 collection.objects.link(obj)
for index,(name,parts) in enumerate(data.items()):
 coll=bpy.data.collections.new(name);scene.collection.children.link(coll)
 for part in parts:make(part,coll)
 # park each in a different collection, set render visibility per preview
 print(name,len(parts),flush=True)
camera_data=bpy.data.cameras.new('Portrait');camera=bpy.data.objects.new('Portrait',camera_data);scene.collection.objects.link(camera);scene.camera=camera
camera.location=(3.1,-6.2,3.0);look=Vector((0,0,1.05));camera.rotation_euler=(look-camera.location).to_track_quat('-Z','Y').to_euler();camera_data.type='ORTHO';camera_data.ortho_scale=3.0
scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.light='STUDIO';scene.display.shading.studio_light='paint.sl';scene.display.shading.color_type='MATERIAL';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='BOTH';scene.display.shading.curvature_ridge_factor=1.1;scene.display.shading.curvature_valley_factor=.8;scene.display.shading.show_specular_highlight=True;scene.display.shading.background_type='WORLD';scene.world.color=(.10,.14,.12)
scene.view_settings.view_transform='Standard'
scene.render.resolution_x=660;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.film_transparent=True
for name in data:
 for c in data:
  coll=bpy.data.collections[c];coll.hide_render=c!=name
 scene.render.filepath=str(P/(name+'-3D.png'));bpy.ops.render.render(write_still=True)
print('All four Blender renders complete',flush=True)
# Source project keeps models in individual collections, only Stoffel visible on opening.
for name in data:
 coll=bpy.data.collections[name];coll.hide_render=name!='stoffel';coll.hide_viewport=name!='stoffel'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'SOUL-karakters.blend'))
