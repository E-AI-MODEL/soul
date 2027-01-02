"""Research physical micro-fur and whiskers on the source-traced mesh.
No generator or external input upload. Native geometry, offline quality study.
"""
import bpy,numpy as np, pathlib, math, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=pathlib.Path(__file__).parent
rng=np.random.default_rng(20270102)
vlist=[];clist=[];faces=[]
nstrand=0
# A few short tapered ribbons per surface, with downward tangent and a little variation.
# Skip projected eyes, muzzle nose and eyebrow area; don't obscure identity.
for name,count,length in [('head',12500,.023),('body',13500,.028),('tail',4500,.028),('earL',1200,.015),('earR',1200,.015),('armL',1800,.019),('armR',1800,.019),('pawL',800,.011),('pawR',800,.011)]:
 ob=bpy.data.objects[name];me=ob.data
 co=np.array([v.co[:] for v in me.vertices]);no=np.array([v.normal[:] for v in me.vertices]);ca=me.color_attributes['SourceColor'];col=np.array([x.color[:3] for x in ca.data])
 choice=rng.integers(0,len(co),size=count)
 for i in choice:
  p=co[i];n=no[i];x,y,z=p
  if name=='head' and y<-.10:
   px=x*100+180;py=334-z*100
   if ((px-137.5)/22)**2+((py-104)/21)**2<1.6 or ((px-205.3)/26)**2+((py-83.4)/22)**2<1.6 or ((px-171.3)/23)**2+((py-120)/18)**2<1.3: continue
  norm=np.linalg.norm(n)
  if norm<.1:continue
  n=n/norm;down=np.array([0.,0.,-1.]) if name!='tail' else np.array([-1.,0.,0.]);ta=down-n*np.dot(down,n)
  if np.linalg.norm(ta)<.1:ta=np.cross(n,[1,0,0])
  if np.linalg.norm(ta)<.1:continue
  ta/=np.linalg.norm(ta);side=np.cross(n,ta);l=length*rng.uniform(.65,1.3)
  ta=ta+rng.uniform(-.23,.23)*side; ta/=np.linalg.norm(ta)
  r=max(.00065,l*.047);base=p+n*.001;mid=base+n*l*.42+ta*l*.45;tip=base+n*l*.56+ta*l*.95
  b=len(vlist);vlist.extend((base+side*r,base-side*r,mid+side*r*.55,mid-side*r*.55,tip))
  c=np.clip(col[i]*rng.uniform(.7,1.07),0,1);clist.extend([c*.75,c*.75,c,c,c*1.03])
  faces.extend([(b,b+1,b+3,b+2),(b+2,b+3,b+4)]);nstrand+=1
me=bpy.data.meshes.new('source fur tapered micro ribbons');me.from_pydata(np.array(vlist).tolist(),[],faces);me.update()
ob=bpy.data.objects.new('Actual short fur geometry',me);bpy.context.collection.objects.link(ob)
ca=me.color_attributes.new(name='SourceColor',type='FLOAT_COLOR',domain='POINT');ca.data.foreach_set('color',np.concatenate([np.clip(clist,0,1),np.ones((len(clist),1))],axis=1).astype('f4').ravel())
me.materials.append(bpy.data.materials['Original source illustration projection — research'])
print('FUR_STRANDS',nstrand,'vertices',len(vlist),'faces',len(faces))
# Real whiskers with tapered rounded curves: endpoints read from front reference; outward
# depth bends toward the camera. The original drawing already includes whiskers, so
# these are evaluated as an additional geometric layer rather than a replacement.
m=bpy.data.materials.new('warm dark whiskers');m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.24,.13,.075,1);p.inputs['Roughness'].default_value=.65
tree=BVHTree.FromObject(bpy.data.objects['head'],bpy.context.evaluated_depsgraph_get())
for sign,base in [(-1,(151,132)),(1,(198,125))]:
 for j in range(6):
  bx,by=base;bx+=sign*(j%2)*2;by+=j*1.7
  ex=bx+sign*(35+j*3);ey=by-(4-j*3)
  curve=bpy.data.curves.new('Whisker',type='CURVE');curve.dimensions='3D';curve.resolution_u=16;curve.bevel_depth=.0018;curve.bevel_resolution=2;curve.use_fill_caps=True
  spl=curve.splines.new('BEZIER');spl.bezier_points.add(2)
  hit,normal,idx,dist=tree.ray_cast(Vector(((bx-180)/100,-5,(334-by)/100)),Vector((0,1,0)))
  if hit is None: continue
  base_depth=hit.y-.002
  for k,(px,py,dep,rad) in enumerate([(bx,by,base_depth,1),(bx+(ex-bx)*.58,by+(ey-by)*.45,base_depth-.025,.68),(ex,ey,base_depth+.065,.07)]):
   q=spl.bezier_points[k];q.co=((px-180)/100,dep,(334-py)/100);q.handle_left_type='AUTO';q.handle_right_type='AUTO';q.radius=rad
  ob=bpy.data.objects.new('Real whisker',curve);bpy.context.collection.objects.link(ob);curve.materials.append(m)
from mathutils import Vector
scene=bpy.context.scene;c=scene.camera
for angle,name in [(0,'groom-front'),(45,'groom-threequarter')]:
 r=math.radians(angle);c.location=(-.30+6*math.sin(r),-6*math.cos(r),1.55);c.rotation_euler=(Vector((-.30,0,1.55))-c.location).to_track_quat('-Z','Y').to_euler()
 scene.cycles.samples=32;scene.render.filepath=str(root/(name+'.png'));bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'otis-source-groom.blend'))
