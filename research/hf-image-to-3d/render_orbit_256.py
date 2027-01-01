import bpy, math, mathutils, pathlib
from mathutils import Vector, Matrix
D=pathlib.Path(__file__).parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(D/'otis-triposr-baseline-256.glb'))
obj=next(x for x in bpy.context.scene.objects if x.type=='MESH')
# glTF import maps original z into Blender -Y; restore source-space Z as up.
obj.matrix_world=Matrix.Rotation(-math.pi/2,4,"X")@obj.matrix_world
bpy.context.view_layer.update()
for f in obj.data.polygons: f.use_smooth=True
verts=[obj.matrix_world@Vector(v) for v in obj.bound_box];lo=Vector([min(p[i] for p in verts) for i in range(3)]);hi=Vector([max(p[i] for p in verts) for i in range(3)]);print('bounds',lo,hi, 'vertex colors',list(obj.data.color_attributes.keys()),flush=True)
center=(lo+hi)/2
bpy.ops.object.camera_add(); cam=bpy.context.object;scene=bpy.context.scene;scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.27
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100
sh=scene.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=0;sh.color_type='VERTEX';sh.show_shadows=False;sh.show_cavity=False;sh.cavity_type='BOTH';sh.curvature_ridge_factor=0.25;sh.curvature_valley_factor=0.45;sh.background_type='WORLD';scene.world.color=(0.17,0.17,0.17)
scene.view_settings.view_transform='Standard';scene.render.image_settings.file_format='PNG'
for angle in (0,45,90,135,180,225,270,315):
 a=math.radians(angle);cam.location=center+Vector((2.3*math.cos(a),2.3*math.sin(a),0.05));cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(D/f'view256-{angle:03}.png');bpy.ops.render.render(write_still=True)
