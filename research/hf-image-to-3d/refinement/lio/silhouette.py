import bpy,math,pathlib
from mathutils import Vector,Matrix
D=pathlib.Path(__file__).parent.resolve()
for k in ('raw','quad'):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 if k=='raw':
  bpy.ops.import_scene.gltf(filepath=str(D.parent.parent/'duo/lio-candidate.glb'))
  obj=next(x for x in bpy.context.scene.objects if x.type=='MESH');obj.matrix_world=Matrix.Rotation(-math.pi/2,4,'X')@obj.matrix_world;bpy.context.view_layer.update()
 else:
  bpy.ops.wm.open_mainfile(filepath=str(D/'lio-quad.blend'))
 obj=next(x for x in bpy.context.scene.objects if x.type=='MESH')
 scene=bpy.context.scene;bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.27
 scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.render.film_transparent=True;scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.file_format='PNG';scene.display.shading.light='FLAT';scene.display.shading.color_type='SINGLE';scene.display.shading.single_color=(1,1,1)
 center=Vector((.07,-.03,0))
 for angle in (0,90,180):
  a=math.radians(angle);cam.location=center+Vector((2.3*math.cos(a),2.3*math.sin(a),.05));cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(D/f'{k}-mask-{angle:03}.png');bpy.ops.render.render(write_still=True)
