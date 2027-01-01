"""SOUL Stoffel research sculpt. Blender 4.3; standalone deterministic model, not a traced image plane."""
import bpy, math, os, json, random
from mathutils import Vector, noise
from pathlib import Path
from math import sin,cos,pi,sqrt,exp
OUT=Path(os.environ.get('STOFFEL_OUT','/tmp/stoffel-pilot'));OUT.mkdir(parents=True,exist_ok=True)
random.seed(77)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for data in bpy.data.materials:
 if data.users==0:bpy.data.materials.remove(data)
scene=bpy.context.scene
# Coordinates: x left/right, +y forward, z up; units scaled to source proportions.
def linear(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def rgb(hex):return tuple(linear(int(hex[i:i+2],16)/255) for i in (0,2,4))
def rgba(h):return (*rgb(h),1)
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def clamp(x,a=0,b=1):return max(a,min(b,x))
def mat(name,c,rough=.45,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgba(c);n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=rgba(c);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal;return m

def texture_mat(name,base,shade,scale=35,bump=.012,rough=.58,attribute=None,sub=0):
 m=mat(name,base,rough);n=m.node_tree.nodes;L=m.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Subsurface Weight'].default_value=sub;bs.inputs['Specular IOR Level'].default_value=.30 if attribute else .30
 tex=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale*.36;noise.inputs['Detail'].default_value=3.0;coord=tex.outputs['Object'] if attribute else tex.outputs['Generated'];L.new(coord,noise.inputs['Vector'])
 warp=n.new('ShaderNodeVectorMath');warp.operation='MULTIPLY_ADD';warp.inputs[1].default_value=(.018,.018,.018);L.new(noise.outputs['Color'],warp.inputs[0]);L.new(coord,warp.inputs[2])
 vor=n.new('ShaderNodeTexVoronoi');vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=scale;L.new(warp.outputs['Vector'],vor.inputs['Vector']);distance=vor.outputs['Distance']
 if attribute:
  fine=n.new('ShaderNodeTexVoronoi');fine.feature='DISTANCE_TO_EDGE';fine.inputs['Scale'].default_value=39;L.new(warp.outputs['Vector'],fine.inputs['Vector']);mask=n.new('ShaderNodeVertexColor');mask.layer_name='FaceDetail';blend=n.new('ShaderNodeMixRGB');L.new(mask.outputs['Color'],blend.inputs[0]);L.new(distance,blend.inputs[1]);L.new(fine.outputs['Distance'],blend.inputs[2]);distance=blend.outputs['Color']
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.015;ramp.color_ramp.elements[0].color=rgba(shade);ramp.color_ramp.elements[1].position=.105;ramp.color_ramp.elements[1].color=(1,1,1,1);L.new(distance,ramp.inputs['Fac'])
 mult=n.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=.28 if attribute else .36;mult.inputs[1].default_value=rgba(base);L.new(ramp.outputs['Color'],mult.inputs[2]);
 if attribute:
  intensity=n.new('ShaderNodeMapRange');intensity.inputs['From Min'].default_value=0;intensity.inputs['From Max'].default_value=1;intensity.inputs['To Min'].default_value=.52;intensity.inputs['To Max'].default_value=.20;L.new(mask.outputs['Color'],intensity.inputs['Value']);L.new(intensity.outputs['Result'],mult.inputs[0]);
  attr=n.new('ShaderNodeVertexColor');attr.layer_name=attribute;L.new(attr.outputs['Color'],mult.inputs[1])
 L.new(mult.outputs['Color'],bs.inputs['Base Color'])
 bumpn=n.new('ShaderNodeBump');bumpn.inputs['Strength'].default_value=.13 if attribute else .25;bumpn.inputs['Distance'].default_value=bump;L.new(distance,bumpn.inputs['Height']);L.new(bumpn.outputs['Normal'],bs.inputs['Normal'])
 if attribute:
  intensity2=n.new('ShaderNodeMapRange');intensity2.inputs['From Min'].default_value=0;intensity2.inputs['From Max'].default_value=1;intensity2.inputs['To Min'].default_value=.28;intensity2.inputs['To Max'].default_value=.09;L.new(mask.outputs['Color'],intensity2.inputs['Value']);L.new(intensity2.outputs['Result'],bumpn.inputs['Strength'])
 return m
skinmat=texture_mat('Lime skin • organic cellular scales','8CA925','E0E7B8',19,.012,.58,'SkinBase',.07)
shellmat=texture_mat('Toasted umber carapace • scale relief','623016','AD9475',32,.012,.59)
orange=mat('Carved amber rim • smooth orange plates','D2690A',.50)
planet=mat('Amber embossed medallions','EE8510',.43)
planet_hi=mat('Golden raised circular line','FFA92E',.42)
planet_dark=mat('Deep orange groove','B85E16',.54)
orbit=mat('Warm engraved orbit','B76D15',.46)
bellymat=mat('Golden plastron • smooth plates','E0A31E',.57);bn=bellymat.node_tree.nodes;bl=bellymat.node_tree.links;nt=bn.new('ShaderNodeTexNoise');nt.inputs['Scale'].default_value=75;nt.inputs['Detail'].default_value=2;nb=bn.new('ShaderNodeBump');nb.inputs['Strength'].default_value=.10;nb.inputs['Distance'].default_value=.004;bl.new(nt.outputs['Fac'],nb.inputs['Height']);bl.new(nb.outputs['Normal'],bn.get('Principled BSDF').inputs['Normal'])
bellyseam=mat('Ochre plastron engraved lines','A36F21',.65)
toe=mat('Warm ivory toe tips','E6B75A',.48);toe.node_tree.nodes.get('Principled BSDF').inputs['Subsurface Weight'].default_value=.06
white=mat('Warm eye sclera','FFF7E5',.34);white.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.22;pupil=mat('Obsidian pupil','160F0D',.10);iris=mat('Copper brown iris','9A4B18',.19)
attr=iris.node_tree.nodes.new('ShaderNodeVertexColor');attr.layer_name='IrisColor';iris.node_tree.links.new(attr.outputs['Color'],iris.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
crease=mat('Fine warm eyelid crease','4D3912',.78);crease.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.10;lidmat=mat('Soft lime eyelid','A1AF24',.72);lidmat.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.12;mouthmat=mat('Deep warm mouth interior','39140E',.58);tonguemat=mat('Rose tongue','E47D63',.56);nostrilmat=mat('Small nostril shadow','5D4A18',.63);glint=mat('Eye catchlight','FFF9EE',.18)

# Custom lofts and parametric surfaces rather than final primitive overlays.
def mesh(name,verts,faces,material=None):
 data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update();ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob)
 if material:ob.data.materials.append(material)
 for p in data.polygons:p.use_smooth=True
 return ob

def ellipsoid(name,c,r,material=None,nu=64,nv=40,deform=None,basis=None):
 verts=[];faces=[]
 def point(phi,t):
  p=Vector((r[0]*sin(phi)*cos(t),r[1]*sin(phi)*sin(t),r[2]*cos(phi)))
  if deform:p=Vector(deform(p))
  if basis:p=basis(p)
  return tuple(Vector(c)+p)
 verts.append(point(0,0))
 for j in range(1,nv):
  for i in range(nu):verts.append(point(pi*j/nv,2*pi*i/nu))
 verts.append(point(pi,0));bottom=len(verts)-1
 for i in range(nu):faces.append((0,1+i,1+(i+1)%nu))
 for j in range(nv-2):
  for i in range(nu):a=1+j*nu+i;b=1+j*nu+(i+1)%nu;faces.append((a,a+nu,b+nu,b))
 off=1+(nv-2)*nu
 for i in range(nu):faces.append((off+i,bottom,off+(i+1)%nu))
 ob=mesh(name,verts,faces,material);recalc(ob);return ob

def recalc(ob):
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')

def loft(name,rings,material=None,n=56):
 # Catmull–Rom interpolation between anatomical cross-sections removes hard joints.
 original=rings;rings=[]
 for j in range(len(original)-1):
  a=original[max(0,j-1)];b=original[j];c=original[j+1];d=original[min(len(original)-1,j+2)]
  for k in range(5):
   t=k/5;t2=t*t;t3=t2*t;r=[.5*((2*b[i])+(-a[i]+c[i])*t+(2*a[i]-5*b[i]+4*c[i]-d[i])*t2+(-a[i]+3*b[i]-3*c[i]+d[i])*t3) for i in range(5)];r[3]=max(0,r[3]);r[4]=max(0,r[4]);rings.append(r)
 rings.append(original[-1]);verts=[];faces=[]
 verts.append(tuple(rings[0][:3]));
 for cx,cy,z,rx,ry in rings[1:-1]:
  for i in range(n):t=2*pi*i/n;verts.append((cx+rx*cos(t),cy+ry*sin(t),z))
 verts.append(tuple(rings[-1][:3]));last=len(verts)-1
 for i in range(n):faces.append((0,1+(i+1)%n,1+i))
 for j in range(len(rings)-3):
  for i in range(n):a=1+j*n+i;b=1+j*n+(i+1)%n;faces.append((a,b,b+n,a+n))
 off=1+(len(rings)-3)*n
 for i in range(n):faces.append((off+i,off+(i+1)%n,last))
 ob=mesh(name,verts,faces,material);recalc(ob);return ob

def tube(name,points,radius,material,closed=False,sides=8):
 verts=[];faces=[];pts=[Vector(p) for p in points];N=len(pts)
 for i,p in enumerate(pts):
  tang=(pts[(i+1)%N]-pts[(i-1)%N] if closed else pts[min(i+1,N-1)]-pts[max(i-1,0)]).normalized();up=Vector((0,0,1))
  if abs(tang.dot(up))>.9:up=Vector((1,0,0))
  u=tang.cross(up).normalized();v=tang.cross(u).normalized();r=radius[i] if isinstance(radius,list) else radius
  for j in range(sides):a=2*pi*j/sides;verts.append(tuple(p+r*(u*cos(a)+v*sin(a))))
 for i in range(N if closed else N-1):
  for j in range(sides):a=i*sides+j;b=i*sides+(j+1)%sides;c=((i+1)%N)*sides+(j+1)%sides;d=((i+1)%N)*sides+j;faces.append((a,b,c,d))
 if not closed:faces.extend([tuple(reversed(range(sides))),tuple(range((N-1)*sides,N*sides))])
 return mesh(name,verts,faces,material)

def smooth_apply(ob,it=8,factor=.4):
 bpy.context.view_layer.objects.active=ob;m=ob.modifiers.new('Sculpt smoothing','SMOOTH');m.factor=factor;m.iterations=it;bpy.ops.object.modifier_apply(modifier=m.name)

# Single skin mesh: head, neck, torso, four feet/legs and tapered tail.
def head_deform(p):
 x,y,z=p;f=clamp(y/.53)
 # broad cheek pads and subtly projecting soft muzzle, not a separate attached lump
 y+=f*f*(.185*exp(-((z+.12)/.21)**2- (x/.39)**2)+.060*exp(-((z+.24)/.25)**2-((abs(x)-.35)/.19)**2))
 y+=f*.040*exp(-((abs(x)-.32)/.20)**2-((z-.27)/.10)**2);x*=1+.09*exp(-((z+.19)/.19)**2)+.08*exp(-((z+.35)/.18)**2)-.03*exp(-((z-.17)/.23)**2)
 return (x,y,z)
parts=[ellipsoid('Head sculpt volume',(0,1.12,1.58),(.56,.53,.58),deform=head_deform),ellipsoid('Torso sculpt volume',(0,-.28,.73),(.75,.99,.37))]
parts.append(loft('Neck sculpt volume',[(0,.49,.50,0,0),(0,.57,.60,.25,.26),(0,.67,.78,.28,.25),(0,.79,.96,.29,.26),(0,.93,1.15,.30,.27),(0,1.03,1.31,.32,.28),(0,1.11,1.47,.36,.33),(0,1.12,1.58,0,0)]))
leg_specs=[]
for side in [-1,1]:
 for front in [True,False]:
  name=('front' if front else 'hind')+('.L' if side>0 else '.R')
  x=side*(.62 if front else .56);y=.49 if front else -.93;shoulderx=side*.40;top=1.04 if front else .84
  rings=[(x,y+.16,.018,0,0),(x,y+.11,.055,.23,.31),(x,y+.09,.125,.29,.37),(x,y+.07,.205,.286,.337),(x-side*.013,y+.055,.27,.287,.342),(x-side*.045,y+.01,.39,.27,.30),(x-side*.09,y-.02,.57,.255,.27),(shoulderx,y-.025,top-.12,.235,.23),(shoulderx,y-.03,top,0,0)]
  parts.append(loft(name+' sculpted limb',rings));leg_specs.append((name,side,front,x,y,top))
parts.append(loft('Tail volume',[(0,-1.34,.34,0,0),(0,-1.37,.37,.09,.13),(0,-1.31,.45,.17,.22),(0,-1.18,.54,.20,.25),(0,-1.05,.64,.17,.19),(0,-.95,.72,0,0)]))
bpy.ops.object.select_all(action='DESELECT')
for ob in parts:ob.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();skin=bpy.context.object;skin.name='Stoffel • continuous sculpted skin'
skin.data.remesh_voxel_size=.018;skin.data.remesh_voxel_adaptivity=0;print('STAGE remesh start',flush=True);bpy.ops.object.voxel_remesh();smooth_apply(skin,10,.42);print('STAGE skin remeshed',flush=True)
# Carve a real concave smile into the continuous face. The front opening follows the reference's downturned lower arc.
outline=[]
for j in range(65):
 x=-.265+.53*j/64;k=max(0,1-(x/.265)**2);outline.append((x,1.410-.040*k))
for j in range(64,-1,-1):
 x=-.265+.53*j/64;k=max(0,1-(x/.265)**2);outline.append((x,1.410-.186*k**.72))
# eliminate duplicated corner vertices
outline=outline[:65]+outline[66:-1]
M=len(outline);v=[(x,y,z) for y in (1.42,1.96) for x,z in outline];f=[tuple(reversed(range(M))),tuple(range(M,2*M))]+[(i,(i+1)%M,(i+1)%M+M,i+M) for i in range(M)]
cutter=mesh('Smile carving volume',v,f);recalc(cutter);bpy.context.view_layer.objects.active=skin;m=skin.modifiers.new('Carved smile pocket','BOOLEAN');m.operation='DIFFERENCE';m.object=cutter;m.solver='EXACT';bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(cutter,do_unlink=True);print('STAGE mouth carved',flush=True)
# Socket cavities are cut into the same continuous head, with a deeper opening
# towards the face. The sclera sits inside the eye aperture rather than on a sphere.
for side in [-1,1]:
 C=Vector((side*.303,1.447,1.675));forward=Vector((side*.43,.902,.025)).normalized();horizontal=Vector((forward.y,-forward.x,0)).normalized();vertical=horizontal.cross(forward).normalized()
 def socket_basis(p):return horizontal*p.x+forward*p.y+vertical*p.z
 socket=ellipsoid('Eye aperture carving',C+forward*.103,(.223,.240,.225),basis=socket_basis,nu=64,nv=40)
 bpy.context.view_layer.objects.active=skin;m=skin.modifiers.new('Sculpted eye aperture','BOOLEAN');m.operation='DIFFERENCE';m.object=socket;m.solver='EXACT';bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(socket,do_unlink=True);print('STAGE eye socket carved',side,flush=True)
# Softened cavity edge, retaining sculpted surface.
bpy.context.view_layer.objects.active=skin;m=skin.modifiers.new('Soft carved lip edges','BEVEL');m.width=.010;m.segments=2;m.limit_method='ANGLE';m.angle_limit=.9;bpy.ops.object.modifier_apply(modifier=m.name);print('STAGE cavity edges smoothed',flush=True)
# Fine actual geometric scute relief on the legs. Face stays nearly smooth.
# The generated scale is deterministic, small relative to the voxel size and never a separate shell of spheres.
scale_values={};scale_geometry=[(v.index,v.co.copy(),v.normal.copy()) for v in skin.data.vertices]
for index,co,normal in scale_geometry:
 x,y,z=co;limb=clamp((abs(x)-.27)/.19)*clamp((.98-z)/.20)*clamp((z-.045)/.09)
 if limb>0:
  ds,_=noise.voronoi(Vector((x*18,y*18,z*18)));plate=clamp((ds[1]-ds[0])*2.4);skin.data.vertices[index].co=co+normal*(.009*limb*plate**.7);scale_values[index]=(limb,plate)
skin.data.update();print('STAGE skin scale sculpt done',flush=True)
skin.data.materials.clear();skin.data.materials.append(skinmat);skin.data.materials.append(mouthmat)
for poly in skin.data.polygons:
 poly.use_smooth=True;c=poly.center
 if abs(c.x)<.275 and 1.215<c.z<1.412 and 1.415<c.y<1.49:poly.material_index=1
color=skin.data.color_attributes.new(name='SkinBase',type='FLOAT_COLOR',domain='POINT');detail=skin.data.color_attributes.new(name='FaceDetail',type='FLOAT_COLOR',domain='POINT')
for vert in skin.data.vertices:
 x,y,z=vert.co;front=clamp((y-.9)/.65);lower=exp(-((z-1.36)/.27)**2)*front
 green=mix(rgba('8BA51B'),rgba('B2C82E'),clamp((z-.4)/1.75));yellow=rgba('E8CB22');c=mix(green,yellow,clamp(lower*.78))
 blush=exp(-((abs(x)-.37)/.12)**2-((z-1.36)/.10)**2)*front*.46;c=mix(c,rgba('E6A14D'),clamp(blush));limb,plate=scale_values.get(vert.index,(0,1));c=mix(c,rgba('68850E'),limb*(1-plate)*.14);color.data[vert.index].color=c;face=clamp((y-.85)/.38)*clamp((z-.92)/.40);detail.data[vert.index].color=(face,face,face,1)
# Warm shadow inside cavity and rounded tongue, attached to head rig.
face_parts=[]
backshape=mesh('Smile cavity shadow',[(x,1.438,z) for x,z in outline],[tuple(range(M))],mouthmat);face_parts.append(backshape)
face_parts.append(ellipsoid('Tongue in hollow smile',(0,1.550,1.252),(.137,.069,.043),tonguemat,48,28))
# Eye patches are curved against the same sclera geometry.
for side in [-1,1]:
 label='L' if side>0 else 'R';C=Vector((side*.303,1.447,1.675));forward=Vector((side*.43,.902,.025)).normalized();horizontal=Vector((forward.y,-forward.x,0)).normalized();vertical=horizontal.cross(forward).normalized()
 def basis(p):return horizontal*p.x+forward*p.y+vertical*p.z
 eye=ellipsoid('Eye '+label+' • embedded sclera',C,(.215,.125,.215),white,72,48,basis=basis);face_parts.append(eye)
 def eye_patch(name,rx,rz,material,offset,iris_color=False):
  N=96;R=30;verts=[];faces=[];cols=[]
  for j in range(R+1):
   rr=j/R
   for k in range(N):
    a=2*pi*k/N;u=rx*rr*cos(a);v=rz*rr*sin(a)-.004;depth=.125*sqrt(max(.02,1-(u/.215)**2-(v/.215)**2))+offset;verts.append(tuple(C+horizontal*u+vertical*v+forward*depth))
    if iris_color:
     blend=.5+.24*sin(19*a+.6*sin(27*a)+rr*7)+.13*sin(43*a+rr*10);edge=clamp((rr-.84)/.16);rad=clamp((rr-.35)/.55);c=mix(rgba('57240E'),rgba('A85D23'),clamp(blend*.75+rad*.20));c=mix(c,rgba('3A1D0D'),edge*.85);cols.append(c)
  for j in range(R):
   for k in range(N):faces.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
  ob=mesh(name,verts,faces,material)
  if iris_color:
   ca=ob.data.color_attributes.new(name='IrisColor',type='FLOAT_COLOR',domain='POINT')
   for i,c in enumerate(cols):ca.data[i].color=c
  face_parts.append(ob);return ob
 eye_patch('Eye '+label+' • copper radial iris',.159,.163,iris,.004,True);eye_patch('Eye '+label+' • domed pupil',.108,.112,pupil,.008)
 # Skin aperture surface: exact elliptic inner boundary lies on the sclera;
 # outer edge is sampled from the actual sculpt by raycasting, not a floating ring.
 NV=96;NR=9;verts=[];faces=[];colors=[];mask_values=[]
 for j in range(NR+1):
  t=j/NR;tt=t*t*(3-2*t)
  for k in range(NV):
   a=2*pi*k/NV;ui=.204*cos(a);vi=.203*sin(a) if sin(a)>=0 else -.193*abs(sin(a))**.72;uo=.255*cos(a);vo=.268*sin(a)
   u=ui+(uo-ui)*t;v=vi+(vo-vi)*t
   di=.125*sqrt(max(.005,1-(ui/.215)**2-(vi/.215)**2))+.017
   outer=C+horizontal*uo+vertical*vo
   hit,where,no,idx=skin.ray_cast(outer+forward*.70,-forward,distance=1.4)
   do=(where-outer).dot(forward)-.004 if hit else .014
   dep=di+(do-di)*tt+.007*sin(pi*t)
   pos=C+horizontal*u+vertical*v+forward*dep;verts.append(tuple(pos))
   base=mix(rgba('9FB726'),rgba('D3BA1E'),clamp((.04-pos.z+1.67)/.35)*.70)
   # Very soft shadow on the upper edge is integrated into the skin surface.
   base=mix(base,rgba('35450D'),(.65 if sin(a)>0 else .11)*exp(-(t/.23)**2));colors.append(base);mask_values.append((1,1,1,1))
 for j in range(NR):
  for k in range(NV):faces.append((j*NV+k,j*NV+(k+1)%NV,(j+1)*NV+(k+1)%NV,(j+1)*NV+k))
 eyelid=mesh('Eye '+label+' • conformal sculpted skin aperture',verts,faces,skinmat);ca=eyelid.data.color_attributes.new(name='SkinBase',type='FLOAT_COLOR',domain='POINT');ma=eyelid.data.color_attributes.new(name='FaceDetail',type='FLOAT_COLOR',domain='POINT')
 for k,c in enumerate(colors):ca.data[k].color=c;ma.data[k].color=mask_values[k]
 face_parts.append(eyelid)
 lash_points=[Vector(verts[k])+forward*.002 for k in range(0,NV//2+1)];face_parts.append(tube('Eye '+label+' • integrated upper aperture crease',lash_points,.005,crease,sides=8))
 # Small surface catchlight, shaped as original warm animated eye.
 u=-.057;v=.075;d=.125*sqrt(1-(u/.215)**2-(v/.215)**2)+.012
 face_parts.append(ellipsoid('Eye '+label+' catchlight',C+horizontal*u+vertical*v+forward*d,(.021,.009,.023),glint,32,20,basis=basis))
for side in [-1,1]:face_parts.append(ellipsoid('Tiny nostril '+str(side),(side*.078,1.813,1.488),(.021,.012,.015),nostrilmat,32,20))
print('STAGE face and lids done',flush=True)
# True hard shell dome, non-planar ornament placement by surface parameterization.
A=.86;B=1.17;CY=-.31;BASE=.63;H=1.06
def rim_lift(u,v):return .55*max(0,v)**1.5*exp(-((abs(u)-.36)/.55)**2)

def dome(u,v,offset=0):
 r=min(.9999,sqrt(u*u+v*v));z=BASE+H*max(0,1-r*r)**.53+rim_lift(u,v)*r**4
 # Normal from parametric derivatives; robust near shallow rim.
 den=max(.003,1-r*r);dzdu=-H*1.06*u*den**(-.47);dzdv=-H*1.06*v*den**(-.47)
 n=Vector((-dzdu/A,-dzdv/B,1)).normalized();notch=.42*max(0,v)**2*exp(-(u/.43)**2);return Vector((A*u,CY+B*v-notch,z))+offset*n
N=160;R=66;verts=[tuple(dome(0,0))];faces=[]
for j in range(1,R+1):
 r=.998*j/R
 for i in range(N):a=2*pi*i/N;verts.append(tuple(dome(r*cos(a),r*sin(a))))
for i in range(N):faces.append((0,1+i,1+(i+1)%N))
for j in range(R-1):
 for i in range(N):a=1+j*N+i;b=1+j*N+(i+1)%N;faces.append((a,a+N,b+N,b))
# close underside of dome into one solid
verts.append((0,CY,.58));center=len(verts)-1;off=1+(R-1)*N
for i in range(N):faces.append((center,off+(i+1)%N,off+i))
carapace=mesh('Sculpted continuous carapace',verts,faces,shellmat);recalc(carapace)
# Wide segmented orange perimeter: continuous swept ribbon, subtle sculpted joints.
verts=[];faces=[];rim_n=384;cross=14;segments=32
for i in range(rim_n):
 a=2*pi*i/rim_n;seam=exp(-((sin(segments*a/2))/.14)**2);radius=1.00-.014*seam
 for k in range(cross):
  q=2*pi*k/cross;u=(radius+.068*cos(q))*cos(a);v=(radius+.068*cos(q))*sin(a);z=.645+.091*sin(q)-.012*seam+rim_lift(cos(a),sin(a));notch=.42*max(0,v)**2*exp(-(u/.43)**2);verts.append((A*u,CY+B*v-notch,z))
for i in range(rim_n):
 for k in range(cross):faces.append((i*cross+k,i*cross+(k+1)%cross,((i+1)%rim_n)*cross+(k+1)%cross,((i+1)%rim_n)*cross+k))
rim=mesh('Carapace • fused segmented orange rim',verts,faces,orange);recalc(rim)
# Four engraved concentric orbits. Sun and planets are sculpted conformal medallions, not sprites.
for k,radius in enumerate([.38,.50,.66,.85]):
 pts=[dome(radius*cos(2*pi*i/160),radius*sin(2*pi*i/160),.008) for i in range(160)]
 tube('Engraved orbit '+str(k+1),pts,.011 if k<3 else .014,orbit,True,10)

def medallion(name,u0,v0,radius,height):
 N=100;R=26;verts=[];faces=[];indices=[]
 for j in range(R+1):
  r=j/R;lift=.012+height*(.18+.82*(1-r*r)**.55)
  # Rings are part of the continuous molded relief, not stacked detached spheres.
  lift+=.009*exp(-((r-.60)/.045)**2)+.007*exp(-((r-.85)/.035)**2)-.005*exp(-((r-.70)/.026)**2)
  for i in range(N):
   a=2*pi*i/N;u=u0+radius*r*cos(a);v=v0+radius*r*sin(a);verts.append(tuple(dome(u,v,lift)))
 for j in range(R):
  for i in range(N):faces.append((j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N));rr=(j+.5)/R;indices.append(1 if .57<rr<.65 or .81<rr<.87 else (2 if .68<rr<.73 else 0))
 # wall connects raised motif to the shell surface
 off=len(verts)
 for i in range(N):a=2*pi*i/N;verts.append(tuple(dome(u0+radius*cos(a),v0+radius*sin(a),-.004)))
 for i in range(N):faces.append((R*N+i,off+i,off+(i+1)%N,R*N+(i+1)%N));indices.append(2)
 ob=mesh(name,verts,faces,planet);ob.data.materials.append(planet_hi);ob.data.materials.append(planet_dark)
 for i,p in enumerate(ob.data.polygons):p.material_index=indices[i]
 return ob
sun=medallion('Sun • central sculpted disk',0,0,.305,.048)
planets=[]
for i in range(8):
 angle=pi/2+i*2*pi/8;rad=.71;radius=[.127,.135,.13,.124,.138,.124,.13,.133][i];planets.append(medallion(f'Planet {i+1:02d} • sculpted orbit medallion',rad*cos(angle),rad*sin(angle),radius,.039))
# Lower plastron, with arched chest and engraved plates.
def chest_projection(y,z,x=0):return .32*exp(-((z-.20)/.18)**2)*sqrt(max(0,y/1.05))*exp(-(x/.35)**4)
def plastron_shape(p):x,y,z=p;return (x,y+chest_projection(y,z,x),z)
plastron=ellipsoid('Continuous golden plastron',(0,-.21,.665),(.76,1.05,.435),bellymat,96,60,deform=plastron_shape)
# Chest-facing seam curves lie on its ellipsoid; true seams read clearly in front view.
for z in [.53,.72,.91]:
 points=[];rz=(z-.665)/.435;limit=.76*sqrt(max(.0,1-rz*rz))*.94
 for i in range(65):x=-limit+2*limit*i/64;zz=z-.032*(1-(x/max(.01,limit))**2);raw=1.05*sqrt(max(.0,1-(x/.76)**2-((zz-.665)/.435)**2));y=-.21+raw+chest_projection(raw,zz-.665,x)+.003;points.append((x,y,zz))
 tube('Plastron horizontal plate seam '+str(z),points,.012,bellyseam,sides=8)
pts=[]
for j in range(65):z=.25+.77*j/64;raw=1.05*sqrt(max(.0,1-((z-.665)/.435)**2));y=-.21+raw+chest_projection(raw,z-.665)+.006;pts.append((0,y,z))
tube('Plastron central plate seam',pts,.010,bellyseam,sides=8)
# Toes: exactly three local toe caps per foot, from matching source.
toe_objs={}
for name,side,front,x,y,top in leg_specs:
 toe_objs[name]=[]
 for j in range(3):
  off=(j-1)*.142;rr=[.087,.093,.087][j];ob=ellipsoid(f'{name} toe {j+1}',(x+off,y+.375-(.023 if j!=1 else 0),.103),(rr,.113,.093),toe,40,28);toe_objs[name].append(ob)
print('STAGE shell and toes done',flush=True)
# Armature with independent articulated neck/head, legs and tail. Skin weights are continuous.
arm=bpy.data.armatures.new('Stoffel anatomical rig');rig=bpy.data.objects.new('Stoffel • armature',arm);scene.collection.objects.link(rig);rig.show_in_front=True;bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bones={}
def bone(name,head,tail,parent=None):
 b=arm.edit_bones.new(name);b.head=head;b.tail=tail
 if parent:b.parent=bones[parent]
 bones[name]=b
bone('Body',(0,-.45,.62),(0,.35,.73));bone('Neck',(0,.52,.70),(0,.99,1.32),'Body');bone('Head',(0,1.02,1.32),(0,1.40,1.85),'Neck');bone('Tail',(0,-1.0,.59),(0,-1.40,.37),'Body')
for name,side,front,x,y,top in leg_specs:bone(name,(side*.46,y,top-.1),(x,y+.08,.13),'Body')
bpy.ops.object.mode_set(mode='OBJECT')
weights={b.name:skin.vertex_groups.new(name=b.name) for b in arm.bones}
for v in skin.data.vertices:
 x,y,z=v.co;W={'Body':1.0};head=clamp((y-.74)/.40)*clamp((z-.98)/.33);neck=clamp((y-.45)/.42)*clamp((z-.55)/.50)*(1-head);tail=clamp((-y-1.0)/.32)*clamp((.69-z)/.20)
 W['Head']=head*1.7;W['Neck']=neck*1.8;W['Tail']=tail*3
 for name,side,front,lx,ly,top in leg_specs:
  # keep opposite and separate legs disjoint while blending into shoulder
  influence=exp(-((x-lx)/.32)**4-((y-ly-.06)/.43)**4)*clamp((top+.02-z)/.42)
  W[name]=influence*(4+16*clamp((.36-z)/.20))
 if head>.85:W={'Head':1.0}
 total=sum(W.values());
 for name,value in W.items():
  if value>1e-4:weights[name].add([v.index],value/total,'REPLACE')
mod=skin.modifiers.new('Continuous skin deformation','ARMATURE');mod.object=rig;skin.parent=rig
# Bone-parent facial details and toes, preserving rest transforms.
def parent_bone(ob,name):
 matrix=ob.matrix_world.copy();ob.parent=rig;ob.parent_type='BONE';ob.parent_bone=name;ob.matrix_world=matrix
for ob in face_parts:parent_bone(ob,'Head')
for name,objs in toe_objs.items():
 for ob in objs:parent_bone(ob,name)
# Non-deforming shell, medallions and belly follow body root.
for ob in list(scene.objects):
 if ob.type=='MESH' and ob not in [skin]+face_parts+sum(toe_objs.values(),[]) and ob.parent is None:parent_bone(ob,'Body')
print('STAGE rig done',flush=True)
# Warm studio lighting and a real floor; no reference planes or projected textures.
background=mat('Warm studio floor','E4C1A1',.84);background.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value=rgba('CDA78A');background.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.26;bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,.005));floor=bpy.context.object;floor.name='Studio floor';floor.data.materials.append(background)
world=scene.world;world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(*rgb('D5C8B2'),1);world.node_tree.nodes.get('Background').inputs[1].default_value=.31

def light(name,position,power,color,size,target=(0,0,1)):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=tuple(int(color[i:i+2],16)/255 for i in (0,2,4));d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=position;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
light('Large soft frontal key',(-3,4,6),480,'FFF1D8',4.2);light('Gentle fill',(4,1.5,3.8),150,'FFE8BD',4.5);light('Warm rear rim',(1,-4,5),320,'FFC988',3.5);light('Eye reflection',(-1,4,3),35,'FFFFFF',1.5)
camd=bpy.data.cameras.new('Reference camera');cam=bpy.data.objects.new('Reference camera',camd);scene.collection.objects.link(cam);scene.camera=cam;camd.type='ORTHO';scene.render.engine='CYCLES';scene.cycles.samples=int(os.environ.get('STOFFEL_SAMPLES','24'));scene.cycles.use_denoising=False;scene.render.resolution_x=int(os.environ.get('STOFFEL_RES','720'));scene.render.resolution_y=scene.render.resolution_x;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.10
scene.render.film_transparent=False
# Reference cameras: front and side are near orthographic, 3/4 is a genuine rotation.
views={
 'front':((0,7,1.42),(0,.10,1.07),3.12),
 'side':((7,1.2,4.2),(0,.08,1.07),3.85),
 'quarter':((4.8,6.6,3.2),(0,.07,1.01),3.65),
 'top':((0,.03,8),(0,.10,0),3.70),
}
if os.environ.get('STOFFEL_FAST_PREVIEW')=='1':
 for name in os.environ.get('STOFFEL_VIEWS','front,quarter').split(','):
  pos,target,scale=views[name];cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=scale;scene.render.filepath=str(OUT/('stoffel-'+name+'.png'));bpy.ops.render.render(write_still=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'stoffel-preview.blend'),compress=True);raise SystemExit(0)
# Independent geometric evidence; the source is never used as a texture or plane.
import hashlib,bmesh
from bpy_extras.object_utils import world_to_camera_view

def set_view(name):
 pos,target,scale=views[name];cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=scale;bpy.context.view_layer.update()

def coords(ob):
 eo=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());data=eo.to_mesh();a=[eo.matrix_world@v.co for v in data.vertices];eo.to_mesh_clear();return a

def bbox(points):
 p=[world_to_camera_view(scene,cam,q) for q in points];return [min(q.x for q in p),min(q.y for q in p),max(q.x for q in p),max(q.y for q in p)]

def center(ob):
 p=coords(ob);return sum(p,Vector())/len(p)

def project(q):
 w=world_to_camera_view(scene,cam,q);return [float(w.x),float(1-w.y)]

character=[o for o in scene.objects if o.type=='MESH' and o!=floor];points=[p for o in character for p in coords(o)];head_points=[p for p in coords(skin) if p.y>1.0 and p.z>.96];shell_points=[p for o in [carapace,rim,sun]+planets for p in coords(o)]
landmarks={}
for name in ['front','side','quarter','top']:
 set_view(name);sub=bbox(points);he=bbox(head_points);sh=bbox(shell_points);w=sub[2]-sub[0];h=sub[3]-sub[1]
 eyes=[project(center(bpy.data.objects['Eye '+label+' • copper radial iris'])) for label in ('L','R')]
 landmarks[name]={'subject_bbox_camera_normalized':sub,'head_bbox_camera_normalized':he,'shell_bbox_camera_normalized':sh,'subject_width_height':w/h,'head_width_subject_height':(he[2]-he[0])/h,'head_height_subject_height':(he[3]-he[1])/h,'shell_width_subject_width':(sh[2]-sh[0])/w,'shell_crown_below_head_top_subject_height':(he[3]-sh[3])/h,'eye_centers_top_left_normalized':eyes,'eye_span_head_width':abs(eyes[0][0]-eyes[1][0])/(he[2]-he[0]),'mouth_center_top_left_normalized':project(Vector((0,1.73,1.32))),'sun_center_top_left_normalized':project(center(sun)),'planet_centers_top_left_normalized':[project(center(o)) for o in planets]}
# Measurements are hand-landmarked in the owner sheet at its 1536x1024 native grid.
# Approximate source coordinates; do not pretend its stylised independently drawn views are calibrated photographs.
ref={'front':{'bbox':[109,95,408,446],'head_bbox':[162,95,354,286],'eye_centers':[[204,171],[314,171]],'mouth_center':[258,227]},'side':{'bbox':[543,94,1106,446],'head_bbox':[885,94,1106,288],'shell_bbox':[543,153,937,365]},'source_note':'manual points on original 1536x1024 reference, approximate ±5 px; side view includes artist elevation/perspective'}
rf=ref['front'];rs=ref['side'];fw=rf['bbox'][2]-rf['bbox'][0];fh=rf['bbox'][3]-rf['bbox'][1];hw=rf['head_bbox'][2]-rf['head_bbox'][0];sw=rs['bbox'][2]-rs['bbox'][0];shh=rs['bbox'][3]-rs['bbox'][1];refmetrics={'front':{'subject_width_height':fw/fh,'head_width_subject_height':hw/fh,'head_height_subject_height':(rf['head_bbox'][3]-rf['head_bbox'][1])/fh,'eye_span_head_width':(rf['eye_centers'][1][0]-rf['eye_centers'][0][0])/hw},'side':{'subject_width_height':sw/shh,'shell_width_subject_width':(rs['shell_bbox'][2]-rs['shell_bbox'][0])/sw,'shell_crown_below_head_top_subject_height':(rs['shell_bbox'][1]-rs['head_bbox'][1])/shh}}
comp={name:{metric:{'source':v,'render':landmarks[name][metric],'relative_error':(landmarks[name][metric]-v)/v} for metric,v in ms.items()} for name,ms in refmetrics.items()}
reference_hashes={}
refdir=os.environ.get('STOFFEL_REFERENCE_DIR')
if refdir:
 for name in ['stoffel-reference.jpg','four-friends-landscape.jpg','all-four-cave.jpg']:
  q=Path(refdir)/name;reference_hashes[name]=hashlib.sha256(q.read_bytes()).hexdigest()
(OUT/'landmarks.json').write_text(json.dumps({'reference':ref,'reference_sha256':reference_hashes,'render_landmarks':landmarks,'comparison':comp},indent=2))
# Skin connectivity and actual manifold checks.
parent=list(range(len(skin.data.vertices)))
def root(i):
 while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
 return i
for edge in skin.data.edges:
 a,b=edge.vertices;ra,rb=root(a),root(b)
 if ra!=rb:parent[rb]=ra
counts={}
for i in range(len(parent)):r=root(i);counts[r]=counts.get(r,0)+1

def topo(ob):
 bm=bmesh.new();bm.from_mesh(ob.data);result={'vertices':len(bm.verts),'faces':len(bm.faces),'edges':len(bm.edges),'boundary_edges':sum(e.is_boundary for e in bm.edges),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges)};bm.free();return result

def triangles(ob):ob.data.calc_loop_triangles();return len(ob.data.loop_triangles)
neutral=coords(skin);neutral_toe=center(toe_objs['front.L'][1]);neutral_eye=center(bpy.data.objects['Eye L • copper radial iris'])
for pb in rig.pose.bones:pb.rotation_mode='XYZ'
def pose(active):
 for pb in rig.pose.bones:pb.rotation_euler=(0,0,0)
 if active:
  rig.pose.bones['Head'].rotation_euler=(math.radians(-7),0,math.radians(4));rig.pose.bones['front.L'].rotation_euler=(math.radians(12),0,0);rig.pose.bones['hind.R'].rotation_euler=(math.radians(-7),0,0)
 bpy.context.view_layer.update()
pose(True);posed=coords(skin);posed_toe=center(toe_objs['front.L'][1]);posed_eye=center(bpy.data.objects['Eye L • copper radial iris']);motion={'max_skin_vertex_displacement':max((a-b).length for a,b in zip(neutral,posed)),'affected_skin_vertices_over_0_01':sum((a-b).length>.01 for a,b in zip(neutral,posed)),'front_left_middle_toe_displacement':(neutral_toe-posed_toe).length,'left_iris_displacement':(neutral_eye-posed_eye).length};pose(False)
report={'skin':topo(skin),'skin_connected_components':sorted(counts.values(),reverse=True),'carapace':topo(carapace),'legs':len(leg_specs),'toes_per_foot':{k:len(v) for k,v in toe_objs.items()},'central_sun':1,'planets':len(planets),'rig_bones':[b.name for b in arm.bones],'mesh_count':len(character),'triangles':sum(triangles(o) for o in character),'reference_planes':0,'procedural_textured_materials':6,'pose_test':motion,'views':views,'render':{'resolution':[scene.render.resolution_x,scene.render.resolution_y],'cycles_samples':scene.cycles.samples,'denoise':False,'color_transform':scene.view_settings.view_transform}}
(OUT/'geometry.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
# Save neutral canonical sculpt before rendering. The editable file contains actual rig, geometry and shader graph.
set_view('quarter');bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'stoffel-pilot.blend'),compress=True)
selected=os.environ.get('STOFFEL_VIEWS','front,side,quarter,top,rear,pose').split(',')
for name in selected:
 pose(name=='pose');set_view('quarter' if name=='pose' else name);scene.render.filepath=str(OUT/('stoffel-'+name+'.png'));bpy.ops.render.render(write_still=True)
pose(False)
