import bpy,pathlib,math
from mathutils import Vector
p=pathlib.Path(__file__).parent
root=p.parent
source=pathlib.Path('/workspace/scratch/f342d2f80e0f/soul-character-integration/soul-bbee9b6b58fe3fdcb21821b91e6dbb605cbd057a/references/otis-reference.jpg')
turn=root/'soul-retopo-test/otis-turnaround-derived.png';front=root/'soul-model-comparison/otis-front-original-crop.png'
main=bpy.context.scene;main.name='01 • Otis | Materials'
main.render.engine='CYCLES';main.cycles.samples=32;main.cycles.use_denoising=False;main.render.resolution_x=1100;main.render.resolution_y=1100;main.render.resolution_percentage=100
# Group model independently from studio lights and cameras.
models=bpy.data.collections.new('01 • Geometry | experimental');main.collection.children.link(models)
for ob in list(main.objects):
 if ob.type=='MESH':
  for c in list(ob.users_collection):c.objects.unlink(ob)
  models.objects.link(ob)
def aim(ob,pos,target):ob.location=pos;ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def cam(name,angle):
 data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=3.45;ob=bpy.data.objects.new(name,data);main.collection.objects.link(ob);r=math.radians(angle);aim(ob,(-.15+6*math.sin(r),-6*math.cos(r),1.5),(-.15,0,1.5));return ob
cams=[]
for i,(name,angle) in enumerate([('01 Front',0),('02 Three-quarter',45),('03 Right profile',90),('04 Rear',180),('05 Left profile',270)]):
 c=cam(name,angle);cams.append(c);m=main.timeline_markers.new(name,frame=1+i*24);m.camera=c
main.frame_start=1;main.frame_end=97;main.frame_set(25);main.camera=cams[1]
# In-file reference plane toggles. These are comparison guides, not calibrated cameras.
refs=bpy.data.collections.new('02 • Reference overlays (toggle viewport)');main.collection.children.link(refs)
front_im=bpy.data.images.load(str(front),check_existing=True);orig_im=bpy.data.images.load(str(source),check_existing=True);turn_im=bpy.data.images.load(str(turn),check_existing=True)
for im in [front_im,orig_im,turn_im]:im.pack()
for name,im,pos,rot,size in [('Original front, approximate scale',front_im,(-.28,1.45,1.43),(math.pi/2,0,0),2.85),('Original anatomical plate',orig_im,(-3,1.6,1.6),(math.pi/2,0,0),3.7),('Derived same-pose turnaround',turn_im,(0,1.7,-1.7),(math.pi/2,0,0),4.8)]:
 ob=bpy.data.objects.new(name,None);ob.empty_display_type='IMAGE';ob.data=im;ob.empty_display_size=size;ob.location=pos;ob.rotation_euler=rot;ob.empty_image_depth='BACK';ob.color=(1,1,1,.65);refs.objects.link(ob)
refs.hide_viewport=True;refs.hide_render=True
# Clay scene: same body and eyes, single material override, independent camera markers.
clay=bpy.data.scenes.new('02 • Otis | Clay geometry');clay.render.engine='CYCLES';clay.cycles.samples=32;clay.cycles.use_denoising=False;clay.render.resolution_x=1100;clay.render.resolution_y=1100;clay.render.resolution_percentage=100;clay.render.film_transparent=True;clay.world=main.world;clay.collection.children.link(models)
for o in main.objects:
 if o.type in ('LIGHT','CAMERA'):clay.collection.objects.link(o)
for i,c in enumerate(cams):m=clay.timeline_markers.new(c.name,frame=1+i*24);m.camera=c
clay.frame_start=1;clay.frame_end=97;clay.frame_set(25);clay.camera=cams[1]
neutral=bpy.data.materials.new('CLAY | geometry check');neutral.use_nodes=True;neutral.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.57,.51,.45,1);neutral.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.84;clay.view_layers[0].material_override=neutral
# Independent dedicated reference scene with packed artwork.
rs=bpy.data.scenes.new('00 • Source | Otis');rs.render.engine='BLENDER_EEVEE_NEXT';rs.render.resolution_x=1600;rs.render.resolution_y=1200;rs.render.resolution_percentage=100
for name,im,z,w in [('Original reference — authoritative',orig_im,1.55,5.3),('Derived four-view reference — approximate',turn_im,-1.65,8.7)]:
 h=w*im.size[1]/im.size[0];me=bpy.data.meshes.new(name);me.from_pydata([(-w/2,0,z-h/2),(w/2,0,z-h/2),(w/2,0,z+h/2),(-w/2,0,z+h/2)],[],[(0,1,2,3)]);me.update();uv=me.uv_layers.new();
 for li,coord in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[li].uv=coord
 ob=bpy.data.objects.new(name,me);rs.collection.objects.link(ob);mat=bpy.data.materials.new(name);mat.use_nodes=True;t=mat.node_tree;t.nodes.clear();tex=t.nodes.new('ShaderNodeTexImage');tex.image=im;em=t.nodes.new('ShaderNodeEmission');em.inputs['Strength'].default_value=1;t.links.new(tex.outputs['Color'],em.inputs['Color']);o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(em.outputs[0],o.inputs[0]);me.materials.append(mat)
cd=bpy.data.cameras.new('Reference camera');cd.type='ORTHO';cd.ortho_scale=9.6;co=bpy.data.objects.new('Reference camera',cd);rs.collection.objects.link(co);aim(co,(0,-9,0),(0,0,0));rs.camera=co
# A concise local manual, no scripts that execute on opening.
t=bpy.data.texts.new('START HERE | SOUL Otis workbench');t.write('SOUL / OTIS — RESEARCH WORKBENCH\n\nOpen scene 00 • Source for the packed original sheet and the derived same-pose turnaround. The original source remains authoritative.\nOpen 01 • Otis | Materials for the current model. Orbit using the middle mouse button, or use NumPad 0 and timeline markers (1, 25, 49, 73, 97).\nOpen 02 • Otis | Clay geometry and render F12 to inspect physical geometry without texture. The eye surfaces are separate from the body.\nThe study removes repeated face projections but is NOT production-ready: limb/sculpt detail, eye shape, material realism, topology and mobile rig still need refinement.\nNo external add-on, driver, Python script, API key or network request is required to open this file. No production files were modified.\n')
# File starts on actual model, camera mode, material view. No startup code.
bpy.context.window.scene=main
main.camera=cams[1]
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.shading.type='MATERIAL';sp.overlay.show_overlays=False
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(p/'SOUL-Otis-Workbench.blend'),compress=True)
print('SCENES',[(s.name,len(s.objects)) for s in bpy.data.scenes]);print('PACKED',[(i.name,bool(i.packed_file)) for i in [orig_im,turn_im,front_im]]);print('MESHES',[(o.name,len(o.data.vertices)) for o in models.objects])
