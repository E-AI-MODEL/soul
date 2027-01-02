import sys,bpy,json,time,pathlib,traceback
p=pathlib.Path(__file__).parent
sys.path.insert(0,str(p))
import curiomesh
curiomesh.register()
from curiomesh import agentcmd
ctx=bpy.context
ob=bpy.data.objects['head'];bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);ctx.view_layer.objects.active=ob
# Work on isolated head from previous study. Source geometry remains untouched.
log={}
def run(cmd,args={}):
 r=agentcmd.run(cmd,args,ctx); print(cmd,json.dumps(r,default=str)[:3000],flush=True);log[cmd]=r;return r
run('session.info')
r=run('auto.start',{'object':'head','use':'ANIMATION','detail':15.0})
if r.get('ok'):
 for i in range(10):
  q=run('job.wait',{'seconds':20})
  if not q.get('ok') or not q.get('result',{}).get('running'):break
 n=run('result.numbers');report=run('result.report',{'worst':4})
 if n.get('ok'):
  applied=run('apply',{'mode':'NEW','bake':'OFF','uvs':False})
  if applied.get('ok'):bpy.ops.wm.save_as_mainfile(filepath=str(p/'curio-head-test.blend'))
(p/'curio-result.json').write_text(json.dumps(log,indent=2,default=str))
