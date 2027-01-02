"""SOUL: static GLB inspection and mobile LOD trials; run Blender --background --python ... -- input.glb output-dir.
Never writes input or replaces live assets. Compare exported meshes on exactly the same cameras.
"""
import argparse, bpy, math, sys, json, pathlib, hashlib, time
from mathutils import Vector
p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('out');p.add_argument('--budgets',type=int,nargs='+',default=[40000,80000]);p.add_argument('--size',type=int,default=384);p.add_argument('--existing',nargs='*',default=[]);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);src=pathlib.Path(a.source).resolve();out=pathlib.Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True)
if not src.is_file() or src.suffix.lower() not in ('.glb','.gltf'):raise SystemExit('Provide a GLB/glTF file')
if any(x<1000 for x in a.budgets):raise SystemExit('Invalid budget')
if (out/'report.json').exists():raise SystemExit('Use a new empty run directory')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def import_model(f):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(f));objects=[o for o in bpy.context.scene.objects if o.type=='MESH'];
 if not objects or any(o.type=='ARMATURE' for o in bpy.context.scene.objects) or any(o.data.shape_keys or o.animation_data for o in objects):raise RuntimeError('No static meshes or animated asset: refusing automatic decimation')
 return objects
def ntri(o):o.data.calc_loop_triangles();return len(o.data.loop_triangles)
def geometry(os):return {'objects':len(os),'vertices':sum(len(o.data.vertices) for o in os),'triangles':sum(ntri(o) for o in os),'material_slots':sum(len(o.material_slots) for o in os)}
def bounds(os):
 v=[o.matrix_world@Vector(c) for o in os for c in o.bound_box];lo=Vector([min(x[i] for x in v) for i in range(3)]);hi=Vector([max(x[i] for x in v) for i in range(3)]);return (lo+hi)/2,max(hi-lo)
def render(os,tag,centre,span):
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.cycles.device='CPU';s.render.resolution_x=a.size;s.render.resolution_y=a.size;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True;s.view_settings.view_transform='Standard';s.view_settings.look='None'
 w=bpy.data.worlds.new('Studio');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.60,.60,.60,1);w.node_tree.nodes['Background'].inputs[1].default_value=.35
 def aim(o,target):o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
 for name,offset,power in [('Key',(3,-4,5),180),('Fill',(-4,-2,3),75),('Rim',(1,4,4),120)]:
  d=bpy.data.lights.new(name,'AREA');d.energy=power*span*span;d.shape='DISK';d.size=span*2;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=centre+Vector(offset)*span;aim(o,centre)
 d=bpy.data.cameras.new('Fixed orbit');d.type='ORTHO';d.ortho_scale=span*1.35;o=bpy.data.objects.new('Fixed orbit',d);s.collection.objects.link(o);s.camera=o
 for angle in [0,45,90,180]:
  rad=math.radians(angle);o.location=centre+span*Vector((4*math.sin(rad),-4*math.cos(rad),0.20));aim(o,centre);s.render.filepath=str(out/f'{tag}-{angle:03d}.png');bpy.ops.render.render(write_still=True)
 return [f'{tag}-{x:03d}.png' for x in [0,45,90,180]]
start=time.monotonic();os=import_model(src);c,span=bounds(os);base=geometry(os);base.update({'bytes':src.stat().st_size,'sha256':sha(src),'renders':render(os,'original',c,span)});report={'source':src.name,'baseline':base,'candidate':[],'note':'Tests reduction fidelity to supplied mesh; not artistic likeness to source illustration. No rigging or mobile device claims.'}
for budget in ([] if a.existing else sorted(set(a.budgets))):
 os=import_model(src);counts=[ntri(o) for o in os];total=sum(counts)
 if total>budget:
  # Retain small isolated parts (eyes, etc.) where possible; reduce larger surfaces proportionally.
  protected=[n<=1500 for n in counts];fixed=sum(n for n,protect in zip(counts,protected) if protect);ratio=max(.001,min(1,(budget-fixed)/max(1,total-fixed))) if fixed<budget*.4 else budget/total
  for o,n,protect in zip(os,counts,protected):
   if protect and fixed<budget*.4:continue
   bpy.context.view_layer.objects.active=o;mod=o.modifiers.new('Mobile LOD','DECIMATE');mod.decimate_type='COLLAPSE';mod.ratio=ratio;mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name)
 resultfile=out/f'lod-{budget}.glb';bpy.ops.object.select_all(action='DESELECT');
 for o in os:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(resultfile),export_format='GLB',use_selection=True,export_animations=False)
 os=import_model(resultfile);candidate=geometry(os);candidate.update({'budget':budget,'within_budget':candidate['triangles']<=budget,'bytes':resultfile.stat().st_size,'sha256':sha(resultfile),'file':resultfile.name,'renders':render(os,f'lod-{budget}',c,span)});report['candidate'].append(candidate)
for i,path in enumerate(a.existing):
 f=pathlib.Path(path).resolve();os=import_model(f);candidate=geometry(os);candidate.update({'budget':candidate['triangles'],'within_budget':None,'bytes':f.stat().st_size,'sha256':sha(f),'file':f.name,'renders':render(os,f'existing-{i}',c,span)});report['candidate'].append(candidate)
report['runtime_s']=round(time.monotonic()-start,2);(out/'report.json').write_text(json.dumps(report,indent=2));print('SOUL LOD report:',out/'report.json')
