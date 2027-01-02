import bpy,numpy as np,math,pathlib
from mathutils import Vector
p=pathlib.Path(__file__).parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
a=np.load(p/'derived-hull.npz');me=bpy.data.meshes.new('Derived four-view visual hull');me.from_pydata(a['v'].tolist(),[],a['f'].tolist());me.update();ob=bpy.data.objects.new('Otis visual hull (research)',me);bpy.context.collection.objects.link(ob)
for poly in me.polygons:poly.use_smooth=True
col=a['c'];col=np.where(col<=.04045,col/12.92,((col+.055)/1.055)**2.4);attr=me.color_attributes.new(name='SourceColor',type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype('f4').ravel())
mat=bpy.data.materials.new('View projected color, not PBR');mat.use_nodes=True;t=mat.node_tree;t.nodes.clear();v=t.nodes.new('ShaderNodeVertexColor');v.layer_name='SourceColor';bs=t.nodes.new('ShaderNodeBsdfPrincipled');bs.inputs['Roughness'].default_value=.85;t.links.new(v.outputs['Color'],bs.inputs['Base Color']);t.links.new(v.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.65;out=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(bs.outputs['BSDF'],out.inputs['Surface']);me.materials.append(mat)
def aim(o,pos,target):o.location=pos;o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA',location=(-3,-4,6));l=bpy.context.object;l.data.energy=100;l.data.size=5;aim(l,(-3,-4,6),(0,0,1.4));bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=3.45
s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=560;s.render.resolution_y=560;s.render.resolution_percentage=100;s.render.film_transparent=True;s.world.color=(.15,.15,.15);s.view_settings.view_transform='Standard';s.view_settings.look='None'
for d in [0,45,90,180]:
 r=math.radians(d);aim(cam,(-.15+6*math.sin(r),-6*math.cos(r),1.5),(-.15,0,1.5));s.render.filepath=str(p/f'hull-{d}.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(p/'derived-hull.blend'))
