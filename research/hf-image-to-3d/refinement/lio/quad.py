import bpy,bmesh,math,os,json,time
from pathlib import Path
from mathutils import Matrix,Vector,kdtree
D=Path(__file__).parent.resolve()
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(D.parent.parent/'duo/lio-candidate.glb'))
o=next(x for x in bpy.context.scene.objects if x.type=='MESH');o.matrix_world=Matrix.Rotation(-math.pi/2,4,'X')@o.matrix_world
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
# Source colors preserved on a separate nearest-point field.
v=o.data.vertices; attr=o.data.color_attributes[0];col=[None]*len(v)
for loop in o.data.loops:
 if col[loop.vertex_index] is None:col[loop.vertex_index]=tuple(attr.data[loop.index].color)
tree=kdtree.KDTree(len(v))
for i,vv in enumerate(v):tree.insert(vv.co,i)
tree.balance()
# Remove only small detached pieces (no change to main component).
bm=bmesh.new();bm.from_mesh(o.data);unseen=set(bm.verts);groups=[]
while unseen:
 q=[unseen.pop()];g=[]
 while q:
  a=q.pop();g.append(a)
  for e in a.link_edges:
   b=e.other_vert(a)
   if b in unseen:unseen.remove(b);q.append(b)
 groups.append(g)
largest=max(groups,key=len);removed=sum(len(g) for g in groups if g is not largest)
bmesh.ops.delete(bm,geom=[v for g in groups if g is not largest for v in g],context='VERTS');bm.to_mesh(o.data);bm.free()
o.data.remesh_voxel_size=.0073;bpy.ops.object.voxel_remesh()
m=o.modifiers.new('Smooth surface','SMOOTH');m.factor=.42;m.iterations=18;bpy.ops.object.modifier_apply(modifier=m.name)
print('voxel',len(o.data.vertices),len(o.data.polygons),flush=True)
# Quad topology, Catmull-Clark subdivision later for smooth rendering.
start=time.monotonic();bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=False,use_preserve_sharp=False,use_preserve_boundary=False,target_faces=7500,seed=12)
print('quad seconds',time.monotonic()-start,flush=True)
q=len([f for f in o.data.polygons if len(f.vertices)==4]); # assign raw colors using 8 nearest samples
for a in list(o.data.color_attributes):o.data.color_attributes.remove(a)
c=o.data.color_attributes.new(name='SourceCoat',type='BYTE_COLOR',domain='POINT')
for i,vv in enumerate(o.data.vertices):
 around=tree.find_n(vv.co,8);weights=[1/(d+.001)**2 for _,_,d in around];s=sum(weights);rgb=[sum((col[j] or (.4,.2,.08,1))[k]*w for (_,j,_),w in zip(around,weights))/s for k in range(3)]
 # Warm golden fur, very mild global correction; preserve darker feature colors.
 sat=max(rgb)-min(rgb); lum=sum(rgb)/3
 if sat>.045 and rgb[0]>rgb[1]>rgb[2] and lum>.14:
  rgb=[min(1,rgb[0]*1.09),rgb[1]*.92,rgb[2]*.74]
 c.data[i].color=(*rgb,1)
o.data.materials.clear();mat=bpy.data.materials.new('Lio - matte coat');mat.use_nodes=True;nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.82;bs.inputs['Metallic'].default_value=0;bs.inputs['Specular IOR Level'].default_value=.23
vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='SourceCoat';nt.links.new(vc.outputs['Color'],bs.inputs['Base Color']);o.data.materials.append(mat)
for f in o.data.polygons:f.use_smooth=True
sub=o.modifiers.new('Smooth quad subdivision','SUBSURF');sub.levels=1;sub.render_levels=1
o.name='Lio quad base - UNAPPROVED';bpy.ops.wm.save_as_mainfile(filepath=str(D/'lio-quad.blend'))
# Export a portable GLB with subdiv evaluated on export.
bpy.ops.export_scene.gltf(filepath=str(D/'lio-quad.glb'),export_format='GLB',use_selection=True,export_apply=True)
report={'raw_disconnected_vertices_removed':removed,'quad_base_faces':len(o.data.polygons),'quad_faces':q,'vertices':len(o.data.vertices),'subdivision_level':1,'status':'research, not source-approved'}
(D/'quad-report.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
