"""SOUL Otis v1 continuous-surface research sculpt. No publication assets.

Authoritative input: owner-provided Otis reference sheet, SHA-256 verified.
Geometry: anatomical profiles/lofted joints, unified voxel sculpt surface,
source-bound palette, separate anatomical eyes and pebble, short groom mesh.
This is a research candidate, not an accepted source-identical model.
Run with: blender -b --factory-startup --python research/otis/blender_otis.py
"""
import bpy, math, json, os, sys, random, hashlib
from pathlib import Path
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
from collections import defaultdict, deque

ROOT=Path.cwd()
SOURCE=ROOT/'references'/'otis-reference.jpg'
EXPECTED='41ec9adfa80027a0b9ae3eb2a0511be1fc42cc36cf7822a97d9d7037b564b9c4'
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==EXPECTED
OUT=ROOT/'otis-research-output'
CHECK_ONLY=os.getenv('SOUL_OTIS_CHECK_ONLY')=='1'
if not CHECK_ONLY: OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
random.seed(831)
V=Vector
def clamp(x,a=0,b=1):return min(b,max(a,x))
def smooth(a,b,x):
 t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def srgb(h):
 h=h.lstrip('#'); assert len(h)==6, h
 rgb=[int(h[i:i+2],16)/255 for i in [0,2,4]]
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in rgb)
assert srgb('#814d34')==srgb('814d34') and srgb('814d34')[0]>srgb('814d34')[1]>srgb('814d34')[2]
assert srgb('a66d53')[0]>srgb('a66d53')[1]>srgb('a66d53')[2]
COLORS={k:srgb(v) for k,v in {'base':'#995431','dark':'#522a16','light':'#e6b082','chest':'#fce8d0','muzzle':'#fde4c7','nose':'#814d34','iris':'#5c1f03','pupil':'#190601','paw':'#532812','stone':'#95847a','inner_ear':'#a66d53'}.items()}
def blend(a,b,t):return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def mat_simple(name,hexcolor,rough=.55):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*srgb(hexcolor),1)
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color
 bs.inputs['Roughness'].default_value=rough
 bs.inputs['Metallic'].default_value=0
 return m
def color_material(name,attribute,rough=.68,noise_scale=90,bump=.12):
 m=bpy.data.materials.new(name);m.use_nodes=True
 nd=m.node_tree.nodes;lk=m.node_tree.links;bs=nd.get('Principled BSDF')
 attr=nd.new('ShaderNodeVertexColor');attr.layer_name=attribute
 noise=nd.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=noise_scale;noise.inputs['Detail'].default_value=3
 ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.58,.58,.58,1);ramp.color_ramp.elements[1].color=(1.1,1.1,1.1,1)
 lk.new(noise.outputs['Fac'],ramp.inputs['Fac'])
 mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.21
 lk.new(attr.outputs['Color'],mix.inputs[1]);lk.new(ramp.outputs['Color'],mix.inputs[2]);lk.new(mix.outputs[0],bs.inputs['Base Color'])
 bs.inputs['Roughness'].default_value=rough
 bs.inputs['Metallic'].default_value=0
 if 'Anisotropic IOR Level' in bs.inputs:bs.inputs['Anisotropic IOR Level'].default_value=.32 if 'fiber' in name else .12
 if 'Coat Weight' in bs.inputs:bs.inputs['Coat Weight'].default_value=0
 if 'Sheen Weight' in bs.inputs:bs.inputs['Sheen Weight'].default_value=.23
 if bump:
  node=nd.new('ShaderNodeBump');node.inputs['Strength'].default_value=bump;node.inputs['Distance'].default_value=.024
  lk.new(noise.outputs['Fac'],node.inputs['Height']);lk.new(node.outputs['Normal'],bs.inputs['Normal'])
 return m
def mesh_obj(name,verts,faces):
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
 ob=bpy.data.objects.new(name,m);scene.collection.objects.link(ob)
 for p in m.polygons:p.use_smooth=True
 return ob
def catmull(a,b,c,d,t):
 return tuple(.5*((2*q)+(-p+r)*t+(2*p-5*q+4*r-s)*t*t+(-p+3*q-3*r+s)*t*t*t) for p,q,r,s in zip(a,b,c,d))
def interpolated(rows,steps=5):
 out=[]
 for i in range(len(rows)-1):
  p=rows[max(0,i-1)];a=rows[i];b=rows[i+1];q=rows[min(len(rows)-1,i+2)]
  for j in range(steps):out.append(catmull(p,a,b,q,j/steps))
 out.append(rows[-1]);return out
# Anatomical trunk/neck/head. Row: cx,cy,z,rx,ry. This is a true surface
# of smoothly changing cross-sections, not interlocking displayed spheres.
def axial_loft(name,rows,segments=72,steps=5):
 data=interpolated(rows,steps);verts=[];faces=[]
 for cx,cy,z,rx,ry in data:
  for i in range(segments):
   th=2*math.pi*i/segments;verts.append((cx+max(.012,rx)*math.cos(th),cy+max(.012,ry)*math.sin(th),z))
 for j in range(len(data)-1):
  for i in range(segments):
   a=j*segments+i;b=j*segments+(i+1)%segments;faces.append((a,b,b+segments,a+segments))
 faces.append(tuple(reversed(range(segments))));faces.append(tuple(range((len(data)-1)*segments,len(data)*segments)))
 return mesh_obj(name,verts,faces)
# Anatomical curved limb, neck accessory and tail tubes with transported frames.
# Each knot specifies center + two cross-section radii. All are unified into
# the continuous sculpt surface below; nothing is left as disconnected balls.
def tube(name,rows,segments=36,steps=5):
 data=interpolated(rows,steps);verts=[];faces=[]
 for j,row in enumerate(data):
  center=V(row[:3]);prev=V(data[max(0,j-1)][:3]);nxt=V(data[min(len(data)-1,j+1)][:3]);tan=(nxt-prev).normalized()
  ref=V((0,0,1))
  if abs(tan.dot(ref))>.90:ref=V((1,0,0))
  u=tan.cross(ref).normalized();v=tan.cross(u).normalized()
  for i in range(segments):
   th=2*math.pi*i/segments;co=center+u*(max(.010,row[3])*math.cos(th))+v*(max(.010,row[4])*math.sin(th));verts.append(tuple(co))
 for j in range(len(data)-1):
  for i in range(segments):
   a=j*segments+i;b=j*segments+(i+1)%segments;faces.append((a,a+segments,b+segments,b))
 faces.append(tuple(range(segments)));faces.append(tuple(reversed(range((len(data)-1)*segments,len(data)*segments))))
 return mesh_obj(name,verts,faces)
def uv_ellipsoid(name,c,s,segments=32,rings=20):
 # Anatomically separate nose/eyes, or joining surface volumes. The joining
 # volumes are never the final displayed geometry; voxel remesh unifies them.
 bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=rings,location=(0,0,0))
 ob=bpy.context.object;ob.name=name
 for v in ob.data.vertices:v.co=V(c)+V((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
 for f in ob.data.polygons:f.use_smooth=True
 return ob
parts=[]
def add(o):parts.append(o);return o
trunk=[
 (0,.055,.10,.10,.11),(0,.055,.20,.38,.30),(0,.04,.39,.49,.35),
 (0,.015,.61,.43,.34),(0,-.01,.80,.35,.30),(0,-.02,1.02,.30,.275),
 (0,-.015,1.18,.31,.255),(0,-.02,1.32,.305,.25),
 (0,-.05,1.43,.425,.34),(0,-.060,1.59,.49,.395),
 (0,-.04,1.77,.515,.405),(0,-.015,1.93,.46,.34),
 (0,.00,2.035,.34,.245),(0,.01,2.12,.15,.13),(0,.01,2.15,.025,.025)
]
add(axial_loft('continuous axial head neck trunk',trunk))
# Muzzle pads/cheek soft tissue overlap the underlying head. The final seam is
# eliminated by a unified voxel remesh, then low-pass sculpt smoothing.
for side in [-1,1]:
 add(uv_ellipsoid('muzzle soft tissue',(.145*side,-.370,1.565),(.235,.180,.145)))
 add(uv_ellipsoid('cheek soft tissue',(.33*side,-.23,1.56),(.22,.19,.175)))
 # Small close-fitting round ears, not exaggerated external teddy spheres.
 add(uv_ellipsoid('ear outer',(.475*side,.035,1.93),(.135,.105,.13)))
 # Upper and lower arm follows the source pose around the lucky pebble.
 add(tube('curved shoulder to paw',[
  (.24*side,-.025,1.12,.12,.115),(.31*side,-.12,.99,.125,.11),
  (.32*side,-.28,.815,.117,.105),(.25*side,-.44,.76,.105,.092),
  (.18*side,-.535,.79,.095,.082),(.11*side,-.54,.83,.052,.045)
 ]))
 # Five front paw digits are sculpted lobes merged into each paw.
 for i in range(5):
  ang=(i-2)*.35;cx=side*(.139+.027*abs(i-2));z=.805+(i-2)*.041
  add(tube('front paw digit '+str(i+1),[(side*.215,-.485,z,.040,.038),(cx,-.566,z+.012,.039,.037),(cx-side*.03,-.575,z+.010,.023,.023)],segments=20,steps=3))
 # Hind leg and plantar foot follow the upright reference. Four limbs remain
 # distinct anatomically even though their skin is a connected body surface.
 add(tube('haunch to ankle',[
  (.29*side,.08,.41,.224,.19),(.35*side,.02,.26,.205,.17),
  (.36*side,-.08,.15,.16,.13),(.36*side,-.18,.105,.13,.09),(.36*side,-.24,.09,.11,.07)
 ]))
 add(uv_ellipsoid('foot sole',(.36*side,-.185,.095),(.175,.18,.09)))
 for i in range(5):
  cx=side*.36+(i-2)*.065
  add(tube('hind paw digit '+str(i+1),[(cx,-.22,.087,.045,.045),(cx,-.31,.074,.042,.042),(cx,-.36,.066,.029,.029)],segments=20,steps=3))
# Long powerful taper: continuous tail with a low wave, not a short stump.
tail_knots=[(0,.29,.35,.175,.17),(-.20,.44,.28,.195,.16),(-.44,.51,.21,.19,.15),
 (-.67,.53,.16,.17,.13),(-.90,.50,.14,.145,.12),(-1.10,.41,.13,.10,.10),(-1.21,.26,.13,.065,.067),(-1.25,.17,.13,.015,.015)]
add(tube('long tapering tail',tail_knots,segments=48))
# Join the sculpt inputs and remesh a SINGLE continuous skin. This is the only
# body surface exported. Anatomical hard parts (stone, eyeballs, nose) remain separate.
bpy.ops.object.select_all(action='DESELECT')
for ob in parts:ob.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
body=bpy.context.object;body.name='Otis | unified sculpt skin';body.data.remesh_voxel_size=.014
body.data.remesh_voxel_adaptivity=0.0
bpy.ops.object.voxel_remesh()
sm=body.modifiers.new('sculpt smoothing','SMOOTH');sm.factor=.65;sm.iterations=4
bpy.ops.object.modifier_apply(modifier=sm.name)
for f in body.data.polygons:f.use_smooth=True

def topology(ob):
 m=ob.data;adj=[[] for _ in m.vertices]
 for e in m.edges:
  a,b=e.vertices;adj[a].append(b);adj[b].append(a)
 seen=set();sizes=[]
 for i in range(len(adj)):
  if i in seen:continue
  q=[i];seen.add(i);n=0
  while q:
   v=q.pop();n+=1
   for w in adj[v]:
    if w not in seen:seen.add(w);q.append(w)
  sizes.append(n)
 counts=defaultdict(int)
 for f in m.polygons:
  for key in f.edge_keys:counts[tuple(sorted(key))]+=1
 return {'vertices':len(m.vertices),'faces':len(m.polygons),'components':len(sizes),'component_sizes':sorted(sizes,reverse=True),'nonmanifold_edges':sum(x!=2 for x in counts.values())}
topo=topology(body)
print('OTIS_SURFACE',json.dumps(topo),flush=True)
assert topo['components']==1 and topo['nonmanifold_edges']==0,topo

# Source palette colors applied continuously, with anatomy-aligned masks.
def fur_tone(co):
 x,y,z=co
 t=smooth(.03,.31,y)
 base=blend(COLORS['base'],COLORS['dark'],t*.42)
 # Rich dark paws/rim/tail, warmer head/cheek. Masks are on continuous skin.
 if z<.22:
  base=blend(base,COLORS['paw'],(1-smooth(.10,.29,z))*.62)
 if y<-.35 and .68<z<.96 and abs(x)>.08:
  base=blend(base,COLORS['paw'],.78)
 front=smooth(.09,.30,-y)
 belly=math.exp(-((x/.33)**2+((z-.68)/.62)**2))
 cream_belly=smooth(.29,.80,belly)*front*(1-smooth(1.16,1.35,z))
 muzzle=math.exp(-((x/.45)**2+((z-1.57)/.245)**2))
 cream_muzzle=smooth(.26,.66,muzzle)*smooth(.22,.40,-y)*smooth(1.24,1.45,z)
 c=blend(base,COLORS['chest'],cream_belly*.96)
 c=blend(c,COLORS['muzzle'],cream_muzzle*.97)
 return c
def point_colors(ob,name,fn):
 a=ob.data.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT')
 for i,v in enumerate(ob.data.vertices):a.data[i].color=(*fn(v.co),1)
point_colors(body,'FurTone',fur_tone)
skin_mat=color_material('Otis fur / source palette','FurTone',.68,105,.17);body.data.materials.append(skin_mat)

# Explicit anatomical rig. All skin vertices match the rest mesh; weights are
# calculated on bones (smooth normalized influence), not object-parented balls.
bones=[
 ('pelvis',(0,.04,.27),(0,.04,.58),None,.37),
 ('spine',(0,.04,.58),(0,-.015,.96),'pelvis',.36),
 ('chest',(0,-.015,.96),(0,-.02,1.28),'spine',.28),
 ('neck',(0,-.02,1.28),(0,-.035,1.45),'chest',.23),
 ('head',(0,-.035,1.45),(0,-.02,2.03),'neck',.50)
]
for side,tag in [(-1,'L'),(1,'R')]:
 bones.extend([
 (f'upper_arm.{tag}',(.255*side,-.04,1.11),(.37*side,-.29,.89),'chest',.15),
 (f'forearm.{tag}',(.37*side,-.29,.89),(.19*side,-.53,.84),f'upper_arm.{tag}',.12),
 (f'paw.{tag}',(.19*side,-.53,.84),(.11*side,-.57,.86),f'forearm.{tag}',.09),
 (f'haunch.{tag}',(.26*side,.08,.43),(.31*side,-.08,.16),'pelvis',.20),
 (f'foot.{tag}',(.31*side,-.08,.16),(.31*side,-.32,.074),f'haunch.{tag}',.15)
 ])
for i in range(1,len(tail_knots)):
 p=tail_knots[i-1];q=tail_knots[i];parent='pelvis' if i==1 else f'tail.{i-1}'
 bones.append((f'tail.{i}',tuple(p[:3]),tuple(q[:3]),parent,max(.04,p[3])))
arm_data=bpy.data.armatures.new('Otis source skeleton')
arm=bpy.data.objects.new('Otis | articulated anatomical skeleton',arm_data);scene.collection.objects.link(arm)
bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode='EDIT')
for name,a,b,parent,r in bones:
 eb=arm_data.edit_bones.new(name);eb.head=a;eb.tail=b
 if parent:eb.parent=arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
B=[(n,V(a),V(b),r) for n,a,b,p,r in bones]
def influence(co):
 if co.z>=1.47:return {'head':1.}
 scores=[]
 for n,a,b,r in B:
  ab=b-a;u=clamp((co-a).dot(ab)/(ab.length_squared or 1))
  d=(co-(a+ab*u)).length/max(.045,r)
  score=math.exp(-d*d*1.6)+1e-12
  if co.z>1.25 and n not in ('neck','head','chest'):score*=.03
  if co.z<.35 and co.x<-.55 and not n.startswith('tail'):score*=.04
  if co.y<-.34 and .60<co.z<1.17 and (n.startswith('forearm') or n.startswith('paw')):score*=1.8
  scores.append((score,n))
 take=sorted(scores,reverse=True)[:4];summ=sum(v for v,n in take)
 return {n:v/summ for v,n in take}
def skin(ob,forced=None):
 groups={name:ob.vertex_groups.new(name=name) for name,*_ in bones}
 for v in ob.data.vertices:
  ws={forced:1.} if forced else influence(v.co)
  for n,w in ws.items():groups[n].add([v.index],w,'REPLACE')
 mod=ob.modifiers.new('Otis skin deformation','ARMATURE');mod.object=arm;mod.use_deform_preserve_volume=True
 return ob
skin(body)
# Ears have an integrated outer rim and a separate inset soft cartilage patch.
inner=mat_simple('Warm inner ear','a66d53',.76)
for side in [-1,1]:
 ob=uv_ellipsoid('inside of small rounded ear',(.49*side,-.052,1.94),(.079,.020,.079));ob.data.materials.append(inner);skin(ob,'head')

# True curved eyeball, one surface with radial iris fibers and glossy pupil.
eye_mat=bpy.data.materials.new('Wet expressive eye, source brown');eye_mat.use_nodes=True
nd=eye_mat.node_tree.nodes;lk=eye_mat.node_tree.links;bs=nd.get('Principled BSDF')
vc=nd.new('ShaderNodeVertexColor');vc.layer_name='EyeTone';lk.new(vc.outputs['Color'],bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value=.20
if 'Coat Weight' in bs.inputs:bs.inputs['Coat Weight'].default_value=.40
def eyeball(cx):
 c=V((cx,-.296,1.770));sx,sy,sz=.157,.158,.162;verts=[];faces=[];tones=[]
 rings=52;segments=96
 for j in range(rings+1):
  th=math.pi*j/rings
  for i in range(segments):
   phi=2*math.pi*i/segments
   # pupil is large and warm, surrounded by a thin amber-brown iris.
   pos=c+V((sx*math.sin(th)*math.cos(phi),-sy*math.cos(th),sz*math.sin(th)*math.sin(phi)))
   verts.append(tuple(pos))
   amber=.42+.10*math.sin(phi*39+.7*math.sin(phi*9))+.05*math.cos(phi*71+th*13)
   iris=blend(srgb('#331309'),srgb('#9d5622'),clamp(amber)*.55)
   color=blend(COLORS['pupil'],iris,smooth(.59,.65,th))
   color=blend(color,srgb('#ead8bf'),smooth(1.02,1.16,th))
   tones.append(color)
 for j in range(rings):
  for i in range(segments):
   a=j*segments+i;b=j*segments+(i+1)%segments;faces.append((a,a+segments,b+segments,b))
 ob=mesh_obj('Anatomical curved iris and pupil',verts,faces)
 a=ob.data.color_attributes.new(name='EyeTone',type='FLOAT_COLOR',domain='POINT')
 for i,t in enumerate(tones):a.data[i].color=(*t,1)
 ob.data.materials.append(eye_mat);skin(ob,'head')
 return ob
for side in [-1,1]:eyeball(.255*side)

def stroke(name,points,r,material,bone='head'):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=r;cu.bevel_resolution=3
 spl=cu.splines.new('POLY');spl.points.add(len(points)-1)
 for i,(pt,rad) in enumerate(points):spl.points[i].co=(*pt,1);spl.points[i].radius=rad
 ob=bpy.data.objects.new(name,cu);scene.collection.objects.link(ob);ob.data.materials.append(material)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.convert(target='MESH')
 ob=bpy.context.object;skin(ob,bone);return ob
lid_mat=mat_simple('Brown eye rim and lids','63351e',.60)
brow_mat=mat_simple('Dark warm brow','674020',.72)
for side in [-1,1]:
 cx=.255*side
 # Upper and lower lid are real narrow curved edges, not painted white eyediscs.
 for arc,thick in [(range(0,181,9),.023),(range(180,361,9),.009)]:
  pts=[]
  for deg in arc:
   t=math.radians(deg);pts.append(((cx+.141*math.cos(t),-.406-.017*math.sin(t),1.77+.140*math.sin(t)),.9))
  stroke('fine natural eyelid',pts,thick,lid_mat)
 pts=[((cx+.125*math.cos(t),-.365,1.970+.043*math.sin(t)),.7+.3*math.sin(t)) for t in [math.pi*i/20 for i in range(21)]]
 stroke('soft eyebrow',pts,.017,brow_mat)
nosemat=mat_simple('Otis soft brown nose','814d34',.38)
nose=uv_ellipsoid('small rounded triangular otter nose',(0,-.525,1.607),(.14,.095,.075))
for v in nose.data.vertices:
 z=(v.co.z-1.607)/.075;v.co.x*=.84+.16*clamp((z+1)/2)
nose.data.materials.append(nosemat);skin(nose,'head')
nostril=mat_simple('Nostril shadow','3c2417',.47)
for side in [-1,1]:
 ob=uv_ellipsoid('subtle nostril',(.070*side,-.606,1.605),(.030,.010,.014));ob.data.materials.append(nostril);skin(ob,'head')
mouth=mat_simple('Smile crease, source warm brown','532d1b',.65)
pts=[((x,-.548-.007*(1-(x/.18)**2),1.49+.041*(x/.18)**2),.9) for x in [-.18+i*.36/32 for i in range(33)]]
stroke('small gentle smile',pts,.012,mouth)
stroke('nose to smile', [((0,-.580,1.558),.55),((0,-.55,1.530),.8),((0,-.536,1.495),.55)],.009,mouth)
whisker=mat_simple('Short fine ivory whiskers','e2c7af',.70)
for side in [-1,1]:
 for j in range(5):
  z=1.55+(j-2)*.041;x=.24*side;length=.15+.025*(j%3);pts=[]
  for u in [0,.28,.65,1]:
   pts.append(((x+side*length*u,-.492-.022*u, z+.04*(j-2)*u+.012*u*u),1-u*.85))
  stroke('short muzzle whisker',pts,.0032,whisker)
# Source stone: smooth irregular grey pebble, with natural microtexture and
# no invented symbol. A separate mesh is physically supported by the palms.
stone=uv_ellipsoid('Otis lucky stone | grey speckled pebble',(0,-.598,.85),(.137,.086,.117),48,32)
for v in stone.data.vertices:
 c=V((0,-.598,.85));d=v.co-c
 amp=1+.055*math.sin(d.x*17+d.z*31)*math.sin(d.y*21-d.z*19)+.02*math.sin(d.x*87+d.z*46)*math.sin(d.y*91-d.z*53)
 v.co=c+d*amp
peb=mat_simple('Grey stone source','95847a',.91);nd=peb.node_tree.nodes;lk=peb.node_tree.links;bs=nd.get('Principled BSDF')
noi=nd.new('ShaderNodeTexNoise');noi.inputs['Scale'].default_value=15;noi.inputs['Detail'].default_value=4
ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.39;ramp.color_ramp.elements[0].color=(*srgb('#5f524a'),1);ramp.color_ramp.elements[1].position=.57;ramp.color_ramp.elements[1].color=(*srgb('#b7ada4'),1)
lk.new(noi.outputs['Fac'],ramp.inputs['Fac']);lk.new(ramp.outputs['Color'],bs.inputs['Base Color'])
bump=nd.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.012;lk.new(noi.outputs['Fac'],bump.inputs['Height']);lk.new(bump.outputs['Normal'],bs.inputs['Normal'])
stone.data.materials.append(peb);skin(stone,'paw.R')

# Fur is actual short tapered strand geometry with skinned weights, not a
# surface photo or decorative balls. Use a deterministic area-weighted groom.
def groom(count=42000):
 body.data.calc_loop_triangles()
 tri=list(body.data.loop_triangles);areas=[t.area for t in tri];total=sum(areas)
 cumulative=[];acc=0
 for a in areas:acc+=a;cumulative.append(acc)
 import bisect
 rng=random.Random(3017);verts=[];faces=[];colors=[]
 for _ in range(count):
  idx=min(len(tri)-1,bisect.bisect_left(cumulative,rng.random()*total));t=tri[idx];vs=[body.data.vertices[i] for i in t.vertices]
  r1=rng.random();r2=rng.random()
  if r1+r2>1:r1=1-r1;r2=1-r2
  p=vs[0].co*(1-r1-r2)+vs[1].co*r1+vs[2].co*r2
  normal=(vs[0].normal*(1-r1-r2)+vs[1].normal*r1+vs[2].normal*r2).normalized()
  if p.z<.15 or (p.z>1.49 and p.y<-.30 and abs(p.x)<.45):continue
  down=V((0,0,-1));tangent=(down-normal*down.dot(normal)).normalized()
  direction=(normal*.48+tangent*.88).normalized()
  length=(.017+rng.random()*.023)*(1.15 if .3<p.z<1.2 else .83)
  side=direction.cross(V((0,1,0)))
  if side.length<.05:side=direction.cross(V((1,0,0)))
  side.normalize();radius=.00075+rng.random()*.0004
  base=p-normal*.001;q=p+direction*length*.55;tip=p+direction*length
  j=len(verts)
  verts.extend([tuple(base-side*radius),tuple(base+side*radius),tuple(q-side*radius*.55),tuple(q+side*radius*.55),tuple(tip)])
  faces.extend([(j,j+1,j+3,j+2),(j+2,j+3,j+4)])
  tone=fur_tone(p);shade=.87+rng.random()*.22;colors.extend([tuple(clamp(c*shade) for c in tone)]*5)
 ob=mesh_obj('Otis short physically present fur strands',verts,faces)
 a=ob.data.color_attributes.new(name='FurTone',type='FLOAT_COLOR',domain='POINT')
 for i,c in enumerate(colors):a.data[i].color=(*c,1)
 ob.data.materials.append(color_material('Fine groom fiber source colors','FurTone',.73,100,0));skin(ob)
 return ob,len(verts)//5
groom_ob,strands=groom()
print('OTIS_GROOM',strands,flush=True)

# Render setup. Warm neutral studio for comparison; true Cycles path-traced
# light on real surfaces; no original raster projected into any material.
scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.adaptive_threshold=.015
scene.cycles.use_denoising=True;scene.render.resolution_x=960;scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=True
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
world=bpy.data.worlds.new('Warm neutral ambient');scene.world=world;world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.24,.20,.16,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=.42
def light(name,position,power,size,color,target=(0,0,1.05)):
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=color
 ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob);ob.location=position
 ob.rotation_euler=(V(target)-ob.location).to_track_quat('-Z','Y').to_euler()
light('Broad soft warm key',(-3.3,-4.5,5.1),580,4.0,(1,.89,.76))
light('Quiet fill',(3.7,-3.0,2.8),290,3.8,(.78,.85,1))
light('Warm rim',(1.8,2.8,4.4),380,2.7,(1,.78,.58))
cam_data=bpy.data.cameras.new('Measured Otis camera');cam=bpy.data.objects.new('Measured Otis camera',cam_data);scene.collection.objects.link(cam);scene.camera=cam
cam_data.type='ORTHO';cam_data.ortho_scale=2.95
# Shadow catcher provides actual natural contact shadows on the comparison
# background without turning the source sheet into a texture or flat card.
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.013))
floor=bpy.context.object;floor.name='Research render shadow catcher';floor.is_shadow_catcher=True
floor.data.materials.append(mat_simple('Warm studio floor','d5a984',.87))
def camera(pos,target=( -.10,0,1.06)):
 cam.location=pos;cam.rotation_euler=(V(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 bpy.context.view_layer.update()
# Match reference front's gentle head cant, using actual bone articulation.
def world_rotate_bone(name,angle,axis='Y'):
 pb=arm.pose.bones[name];rest=pb.bone.matrix_local.copy();pivot=rest.translation
 pb.matrix=Matrix.Translation(pivot)@Matrix.Rotation(angle,4,axis)@Matrix.Translation(-pivot)@rest
 bpy.context.view_layer.update()
world_rotate_bone('head',math.radians(-15),'Y')
# Compare exact surface before and after a real head/tail articulated pose.
deps=bpy.context.evaluated_depsgraph_get()
rest_eval=body.evaluated_get(deps)
rest_co=[v.co.copy() for v in rest_eval.data.vertices]
world_rotate_bone('head',math.radians(8),'Y')
arm.pose.bones['tail.3'].rotation_mode='XYZ';arm.pose.bones['tail.3'].rotation_euler.z=.22
bpy.context.view_layer.update();posed=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
dist=[(a-b.co).length for a,b in zip(rest_co,posed.data.vertices)]
deform={'vertices_compared':len(dist),'moving_vertices_gt_0.005':sum(v>.005 for v in dist),'max_displacement':max(dist)}
print('OTIS_ARTICULATION',json.dumps(deform),flush=True)
assert deform['moving_vertices_gt_0.005']>100 and deform['max_displacement']>.04
arm.pose.bones['tail.3'].rotation_euler.z=0;world_rotate_bone('head',math.radians(-10),'Y')
# Landmark anchors in world-space rest coordinates. Head-controlled landmarks
# are transformed by the actual head pose, not a hand-tuned 2D screen warp.
anchors={
 'head_top':((0,.01,2.15),'head'),'left_eye':((-.255,-.454,1.770),'head'),'right_eye':((.255,-.454,1.770),'head'),
 'nose':((0,-.620,1.607),'head'),'mouth':((0,-.535,1.49),'head'),
 'left_ear':((-.52,-.082,1.94),'head'),'right_ear':((.52,-.082,1.94),'head'),
 'stone':((0,-.684,.85),'paw.R'),'left_foot':((-.31,-.36,.07),'foot.L'),'right_foot':((.31,-.36,.07),'foot.R'),
 'tail_tip':((-1.25,.17,.13),'tail.7')
}
def project_anchors():
 out={}
 for name,(pt,bone) in anchors.items():
  b=arm.pose.bones[bone];pp=b.matrix@b.bone.matrix_local.inverted()@V(pt);ndc=world_to_camera_view(scene,cam,pp)
  out[name]=[float(ndc.x*scene.render.resolution_x),float((1-ndc.y)*scene.render.resolution_y)]
 return out
report={'source_sha256':EXPECTED,'source_file':'references/otis-reference.jpg','blender':bpy.app.version_string,'body_topology':topo,
 'bone_count':len(bones),'fur_strands':strands,'articulation':deform,'render_resolution':[960,960],'cycles_samples':48,'lookdev':{'fur':'short skinned geometry + anisotropic matte material','skin_metallic':0,'stone_roughness':.91,'eye_roughness':.20,'area_lights':'warm broad key, cool fill, warm rim, diffuse ambient','shadow_catcher':True},'landmarks':{},'units':'normalized sculpt; source scale nominal 0.085m/BU only, not a measured real animal',
 'limitations':['source front pose only; side source is quadrupedal and needs a separate pose calibration',
 'reference illustration appearance and surface likeness require human review; no identity claim','procedural fur shader is Blender-native; GLB export material transfer is a prototype, not yet browser-validated']}
if not CHECK_ONLY:
 for name,pos in [('front',(0,-6,1.12)),('three-quarter',(3.8,-5.7,2.1)),('rotated-back',(-4.3,4.8,2.2))]:
  camera(pos);report['landmarks'][name]=project_anchors()
  scene.render.filepath=str(OUT/(name+'.png'));bpy.ops.render.render(write_still=True)
 # Posed independent capture proves meaningful deformation of a skinned shape.
 world_rotate_bone('head',math.radians(8),'Y');arm.pose.bones['tail.3'].rotation_euler.z=.22
 camera((3.8,-5.7,2.1));report['landmarks']['articulated']=project_anchors()
 scene.render.filepath=str(OUT/'articulated.png');bpy.ops.render.render(write_still=True)
 arm.pose.bones['tail.3'].rotation_euler.z=0;world_rotate_bone('head',math.radians(-10),'Y')
 camera((0,-6,1.12))
 (OUT/'geometry-report.json').write_text(json.dumps(report,indent=2))
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'otis-source-sculpt.blend'))
 # Prototype integration payload: real skinned mesh and geometry, not yet a
 # certified browser visual equivalent. Exclude lights/camera.
 bpy.ops.object.select_all(action='DESELECT')
 for ob in scene.objects:
  if ob.type in ('MESH','ARMATURE') and ob != floor:ob.select_set(True)
 bpy.context.view_layer.objects.active=arm
 bpy.ops.export_scene.gltf(filepath=str(OUT/'otis-source-sculpt.glb'),export_format='GLB',use_selection=True,export_skins=True,export_materials='EXPORT')
else:print('OTIS_CHECK_ONLY',json.dumps(report),flush=True)
