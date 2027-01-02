import bpy,sys,re
bpy.ops.object.select_all(action='DESELECT')
source=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name!='Vloer' and not o.name.startswith('Vacht') and not o.hide_render]
deps=bpy.context.evaluated_depsgraph_get(); copies=[]
for ob in source:
 evaluated=ob.evaluated_get(deps); mesh=bpy.data.meshes.new_from_object(evaluated,depsgraph=deps,preserve_all_data_layers=True)
 mesh.transform(ob.matrix_world)
 copy=bpy.data.objects.new(ob.name+'_web',mesh);bpy.context.scene.collection.objects.link(copy)
 for i,m in enumerate(mesh.materials):
  if m: mesh.materials[i]=bpy.data.materials.get(re.sub(r'\.\d+$','',m.name)) or m
 n=len(mesh.polygons);name=ob.name.split('.')[0];target=(9000 if name in ('Kop','Lichaam') else 500 if name=='Vacht' else 150 if name not in ('Iris','Oogwit','Pupil','Neus') else 500)
 if n>target:
  bpy.context.view_layer.objects.active=copy;copy.select_set(True);mod=copy.modifiers.new('Browser preview','DECIMATE');mod.ratio=min(1,target/n);bpy.ops.object.modifier_apply(modifier=mod.name);copy.select_set(False)
 copies.append(copy)
for o in copies:o.select_set(True)
bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();o=bpy.context.object
bpy.ops.export_scene.gltf(filepath=sys.argv[-1],export_format='GLB',use_selection=True,export_animations=False,export_cameras=False,export_lights=False)
print('RENDER_MESHES',len(copies),'POLYGONS',len(o.data.polygons))
