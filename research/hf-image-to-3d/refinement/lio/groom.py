"""Lio research: quad cage + subdiv, actual 3D eye caps, deterministic surface-rooted fur.
No external assets; source reference texture. Unapproved prototype."""
import bpy,math,random,bisect,json,os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).parent.resolve()
bpy.ops.wm.open_mainfile(filepath=str(D/'lio-quad.blend'))
o=next(x for x in bpy.context.scene.objects if x.type=='MESH');deps=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(deps);me=ev.to_mesh();me.calc_loop_triangles()
tree=BVHTree.FromObject(o,deps);source=bpy.data.images.load(str(D.parent.parent/'duo/lio-input.png'),check_existing=True);source.pack()
# Exact clean source projection extents used in the front control (pixel coordinate, source space).
min_y,max_y=-.44175848,.37188244;min_z,max_z=-.49333149,.46741176
def yz(px,py):return min_y+(px-65)/319*(max_y-min_y),min_z+(418-py)/363*(max_z-min_z)
def pixel(p):return 65+(p.y-min_y)/(max_y-min_y)*319,418-(p.z-min_z)/(max_z-min_z)*363
def hit(y,z):
 p,n,idx,d=tree.ray_cast(Vector((1,y,z)),Vector((-1,0,0)),2);return p.x if p else None
def mat(name,warna,rough=.8):
 m=bpy.data.materials.new(name);m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*warna,1);s.inputs['Metallic'].default_value=0;s.inputs['Roughness'].default_value=rough;return m
eye=mat('Eyes - source-mapped curved surface',(.4,.2,.04),.27);nt=eye.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=source;nt.links.new(tex.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
# Source contour follows the visible eyelids; outline is hand-marked, not inferred hidden anatomy.
eye_pts=[
 [(136,164),(138,155),(144,150),(151,148),(159,148),(166,152),(171,158),(173,169),(171,179),(162,183),(151,183),(142,181),(136,175)],
 [(226,159),(229,151),(235,145),(244,143),(253,144),(260,149),(264,156),(265,166),(263,173),(255,179),(244,180),(234,176),(228,169)],
 [(180,188),(187,183),(200,181),(214,183),(218,187),(214,193),(209,195),(205,201),(200,204),(194,201),(190,195),(182,193)],
 [(173,212),(181,215),(193,215),(202,215),(213,215),(223,211),(232,205),(229,216),(225,227),(216,238),(204,243),(193,242),(183,234),(176,222)]
]
eyes=[]
for k,outline in enumerate(eye_pts):
 cx=sum(a for a,b in outline)/len(outline);cy=sum(b for a,b in outline)/len(outline);y0,z0=yz(cx,cy);x0=hit(y0,z0);assert x0 is not None
 # Curve the actual source patch over the existing 3D eye while leaving the source pose and eye contour intact.
 verts=[];uvs=[];rings=9;N=len(outline)
 for r in range(rings+1):
  frac=.02+(r/rings)*.98
  for px,py in outline:
   xx=cx+frac*(px-cx);yy=cy+frac*(py-cy);y,z=yz(xx,yy);sx=hit(y,z)
   dep=(sx if sx is not None else x0)+.0018+.0025*(1-frac*frac)
   verts.append((dep,y,z));uvs.append((xx/455,1-yy/455))
 faces=[]
 for r in range(rings):
  for j in range(N):a=r*N+j;b=r*N+(j+1)%N;faces.append((a,b,b+N,a+N))
 faces.append(tuple(range(N-1,-1,-1)))
 mesh=bpy.data.meshes.new(f'eye-{k}');mesh.from_pydata(verts,[],faces);mesh.update();ob=bpy.data.objects.new(f'eye cap {k}',mesh);bpy.context.collection.objects.link(ob);ob.data.materials.append(eye);uv=mesh.uv_layers.new(name='SourceEyeUV')
 for lp in mesh.loops:uv.data[lp.index].uv=uvs[lp.vertex_index]
 for f in mesh.polygons:f.use_smooth=True
 if k>=2:
  m=eye.copy();m.name=('Nose' if k==2 else 'Mouth')+' - mapped sculpt';m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.57;ob.data.materials.clear();ob.data.materials.append(m)
 eyes.append(ob)
# Groom materials in linear RGB matched approximately to the palette; fibers are real curve geometry.
coats=[mat('gold short fur',(.52,.20,.027)),mat('honey highlight',(.72,.37,.075)),mat('cream chest',(.75,.51,.26)),mat('warm dark mane',(.31,.10,.018))]
curves=[];groom=[]
for i,m in enumerate(coats):
 c=bpy.data.curves.new('Groom '+str(i),'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=.00033;c.bevel_resolution=0;c.materials.append(m);ob=bpy.data.objects.new('Fur curves '+str(i),c);bpy.context.collection.objects.link(ob);curves.append(c);groom.append(ob)
rng=random.Random(619);triangles=list(me.loop_triangles);cum=[];tot=0
for tr in triangles:tot+=tr.area;cum.append(tot)
nRoots=42000; counts=[0]*4
def strand(p,n):
 px,py=pixel(p);face=n.x>.20 and p.x>.035
 if p.z<-.40:return None
 # Keep eye, nose and open mouth clear. Cheeks and upper head remain furred.
 if face and (((px-155)/30)**2+((py-165)/29)**2<1 or ((px-244)/30)**2+((py-160)/29)**2<1 or ((px-200)/28)**2+((py-196)/18)**2<1 or ((px-200)/33)**2+((py-223)/24)**2<1):return None
 cream=face and (p.z<-.095 and p.z>-.37 and abs(p.y+.08)<.11 or ((px-199)/54)**2+((py-237)/22)**2<1)
 mane=p.z>.34;tail=p.y>.25 and p.z<-.28
 if mane:direction=Vector((.12,.13,1));length=.032;ci=3 if rng.random()<.30 else 1
 elif tail:direction=Vector((-.20,1,-.10));length=.032;ci=3 if rng.random()<.35 else 0
 elif cream:direction=Vector((0,.12,-1));length=.014;ci=2
 elif face and p.z>-.10:direction=Vector((0,p.y+.08,-.24));length=.008;ci=1 if rng.random()<.25 else 0
 else:direction=Vector((-.16,0,-1));length=.013;ci=1 if rng.random()<.22 else 0
 tan=direction-n*direction.dot(n)
 if tan.length<.05:tan=n.cross(Vector((0,1,0)))
 if tan.length<.01:return None
 tan.normalize();tan=(tan+Vector((rng.uniform(-.11,.11),rng.uniform(-.11,.11),rng.uniform(-.11,.11)))).normalized();length*=rng.uniform(.68,1.25)
 return ci,[p-n*.0002,p+tan*length*.14+n*length*.07,p+tan*length*.70+n*length*.14,p+tan*length+n*length*.16]
for q in range(nRoots):
 tr=triangles[min(len(triangles)-1,bisect.bisect_left(cum,rng.random()*tot))];a,b,c=[me.vertices[i] for i in tr.vertices];r1=math.sqrt(rng.random());r2=rng.random();w=(1-r1,r1*(1-r2),r1*r2);p=a.co*w[0]+b.co*w[1]+c.co*w[2];n=(a.normal*w[0]+b.normal*w[1]+c.normal*w[2]).normalized();result=strand(p,n)
 if result is None:continue
 ci,points=result;s=curves[ci].splines.new('POLY');s.points.add(3)
 for i,pt in enumerate(points):s.points[i].co=(*pt,1);s.points[i].radius=(1.0,.83,.5,.04)[i]
 counts[ci]+=1
ev.to_mesh_clear()
# Preserve the editable authoring model, curves and all quad faces.
scene=bpy.context.scene
bpy.ops.wm.save_as_mainfile(filepath=str(D/'lio-groom-v2.blend'))
# Actual render in PBR with physical lighting (not a screenshot of the drawing).
scene.render.engine='CYCLES';scene.cycles.samples=40;scene.cycles.use_denoising=False
scene.render.resolution_x=560;scene.render.resolution_y=560;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.world.color=(.24,.24,.24);scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.45
def area(name,pos,watts,size,col):
 data=bpy.data.lights.new(name,'AREA');data.energy=watts;data.shape='DISK';data.size=size;data.color=col;ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(-ob.location).to_track_quat('-Z','Y').to_euler()
area('Soft warm key',(2.4,-2.1,2.4),155,2.6,(1,.82,.62));area('Sky fill',(1.4,2.5,1.3),100,3.2,(.75,.87,1));area('Rim',(-1.7,-.5,2.0),115,2.0,(1,.72,.42))
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.27;center=Vector((.07,-.03,0))
for a in (0,90,180):
 r=math.radians(a);cam.location=center+Vector((2.3*math.cos(r),2.3*math.sin(r),.05));cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(D/f'lio-groom-v2-{a:03}.png');bpy.ops.render.render(write_still=True)
(D/'groom-v2-report.json').write_text(json.dumps({'native_curve_strands':counts,'total_curves':sum(counts),'face_caps':len(eyes),'source_texture':'lio-input.png; owner source','status':'research; not approved'},indent=2))
# Export actual body + eye caps + reduced sample of curve strands; native dense groom remains in .blend.
for ob in groom:
 c=ob.data
 # Select a deterministic subset (approximately 1 in 4) and convert to mesh; preserve tapered fiber geometry.
 for i in range(len(c.splines)-1,-1,-1):
  if i%4:c.splines.remove(c.splines[i])
bpy.ops.object.select_all(action='DESELECT')
for ob in groom:ob.select_set(True)
bpy.context.view_layer.objects.active=groom[0];bpy.ops.object.convert(target='MESH')
for ob in eyes+[o]:ob.select_set(True)
bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.gltf(filepath=str(D/'lio-groom-v2.glb'),export_format='GLB',use_selection=True,export_apply=True)
print('GROOM',counts,flush=True)
