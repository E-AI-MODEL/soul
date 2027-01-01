import os, ctypes as C,json,re,io,base64,math
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from pathlib import Path
os.environ['EGL_PLATFORM']='surfaceless';os.environ['LIBGL_ALWAYS_SOFTWARE']='1'
E=C.CDLL('libEGL.so.1');G=C.CDLL('libGLESv2.so.2')
def f(lib,n,t,*args):
 fn=getattr(lib,n);fn.restype=t;fn.argtypes=args;return fn
p=C.c_void_p;i=C.c_int;u=C.c_uint;fl=C.c_float;cp=C.c_char_p
display=f(E,'eglGetDisplay',p,p)(None);major=i();minor=i();assert f(E,'eglInitialize',u,p,C.POINTER(i),C.POINTER(i))(display,C.byref(major),C.byref(minor))
assert f(E,'eglBindAPI',u,u)(0x30A0)
attrs=(i*17)(0x3033,1,0x3040,4,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,24,0x3038,0,0)
cfg=p();n=i();assert f(E,'eglChooseConfig',u,p,C.POINTER(i),C.POINTER(p),i,C.POINTER(i))(display,attrs,C.byref(cfg),1,C.byref(n)) and n.value
w,h=800,540
surface=f(E,'eglCreatePbufferSurface',p,p,p,C.POINTER(i))(display,cfg,(i*5)(0x3057,w,0x3056,h,0x3038))
context=f(E,'eglCreateContext',p,p,p,p,C.POINTER(i))(display,cfg,None,(i*3)(0x3098,2,0x3038))
assert context and surface and f(E,'eglMakeCurrent',u,p,p,p,p)(display,surface,surface,context)
print('EGL',major.value,minor.value,flush=True)
def gl(n,t,*a):return f(G,n,t,*a)
def shader(kind,s):
 sh=gl('glCreateShader',u,u)(kind);ss=cp(s.encode());gl('glShaderSource',None,u,i,C.POINTER(cp),C.POINTER(i))(sh,1,C.byref(ss),None);gl('glCompileShader',None,u)(sh);ok=i();gl('glGetShaderiv',None,u,u,C.POINTER(i))(sh,0x8B81,C.byref(ok));info=C.create_string_buffer(8192);gl('glGetShaderInfoLog',None,u,i,C.POINTER(i),p)(sh,8192,None,info)
 if not ok.value:raise RuntimeError(info.value)
 return sh
def prog(vs,fs):
 x=gl('glCreateProgram',u)()
 for sh in [shader(0x8B31,vs),shader(0x8B30,fs)]:gl('glAttachShader',None,u,u)(x,sh)
 gl('glLinkProgram',None,u)(x);ok=i();gl('glGetProgramiv',None,u,u,C.POINTER(i))(x,0x8B82,C.byref(ok));assert ok.value;return x
def buf(target,arr):
 b=u();gl('glGenBuffers',None,i,C.POINTER(u))(1,C.byref(b));gl('glBindBuffer',None,u,u)(target,b);gl('glBufferData',None,u,C.c_size_t,p,u)(target,arr.nbytes,arr.ctypes.data,0x88E4);return b
def attr(program,b,layout,stride):
 gl('glUseProgram',None,u)(program);gl('glBindBuffer',None,u,u)(0x8892,b)
 for loc in range(8):gl('glDisableVertexAttribArray',None,u)(loc)
 for name,c,off in layout:
  loc=gl('glGetAttribLocation',i,u,cp)(program,name.encode())
  if loc>=0:gl('glEnableVertexAttribArray',None,u)(loc);gl('glVertexAttribPointer',None,u,i,u,C.c_ubyte,i,p)(loc,c,0x1406,0,stride,off*4)
def uniforms(pr,rot,cam,shift,progress,world=None):
 def un(name):return gl('glGetUniformLocation',i,u,cp)(pr,name.encode())
 gl('glUniform4f',None,i,fl,fl,fl,fl)(un('rot'),*rot);gl('glUniform4f',None,i,fl,fl,fl,fl)(un('cam'),*cam);gl('glUniform2f',None,i,fl,fl)(un('shift'),*shift);gl('glUniform1f',None,i,fl)(un('progress'),progress)
 if world is not None:gl('glUniform1f',None,i,fl)(un('isWorld'),world)
html=Path('soul-v2/SOUL-wereld-v2.html').read_text()
def src(name):return re.search(r'const '+name+r'=\x60(.*?)\x60;',html,re.S).group(1)
terrain=prog(src('vs'),src('fs'));obj=prog(src('VERTEX_OBJ'),src('FRAG_OBJ'))
print('Both real shader programs compiled and linked',flush=True)
verts=np.fromfile('soul-v2/terrain.bin',np.float32);indices=np.fromfile('soul-v2/terrain-index.bin',np.uint16);objs=np.fromfile('soul-v2/world.bin',np.float32)
tb=buf(0x8892,verts);ib=buf(0x8893,indices);ob=buf(0x8892,objs)
assets=json.loads(re.search('const ASSETS=(.*?);\n',html,re.S).group(1));im=Image.open(io.BytesIO(base64.b64decode(assets['map'].split(',')[1]))).convert('RGBA');pix=np.array(im)
tex=u();gl('glGenTextures',None,i,C.POINTER(u))(1,C.byref(tex));gl('glBindTexture',None,u,u)(0x0DE1,tex);gl('glTexImage2D',None,u,i,i,i,i,i,u,u,p)(0x0DE1,0,0x1908,im.width,im.height,0,0x1908,0x1401,pix.ctypes.data)
for k,v in [(0x2802,0x812F),(0x2803,0x812F),(0x2801,0x2601),(0x2800,0x2601)]:gl('glTexParameteri',None,u,u,i)(0x0DE1,k,v)
gl('glUseProgram',None,u)(terrain);gl('glUniform1i',None,i,i)(gl('glGetUniformLocation',i,u,cp)(terrain,b'map'),0)
gl('glEnable',None,u)(0x0B71);gl('glDepthFunc',None,u)(0x0203);gl('glClearColor',None,fl,fl,fl,fl)(.055,.112,.12,1);gl('glViewport',None,i,i,i,i)(0,0,w,h)
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def snap():
 err=gl('glGetError',u)();assert err==0,hex(err);arr=np.empty((h,w,4),dtype=np.uint8);gl('glReadPixels',None,i,i,i,i,u,u,p)(0,0,w,h,0x1908,0x1401,arr.ctypes.data);return Image.fromarray(np.flipud(arr)).convert('RGB')
frames=[]
for j in range(29):
 progress=j/28;a=smooth(0,.70,progress);px=min(w/3.17,h/2.13)*(1-.22*a+.12*smooth(.65,1,progress));rot=[math.cos(-.14*a),math.sin(-.14*a),math.cos(a*.94),math.sin(a*.94)]
 cam=[2*px/w,2*px/h,a,5.2]
 gl('glClear',None,u)(0x4000|0x100);attr(terrain,tb,[('p',3,0),('uv',2,3),('grad',2,5)],28);gl('glBindBuffer',None,u,u)(0x8893,ib);uniforms(terrain,rot,cam,[0,0],progress);gl('glDrawElements',None,u,i,u,p)(4,len(indices),0x1403,None)
 if progress>.14:
  attr(obj,ob,[('p',3,0),('n',3,3),('col',3,6),('origin',4,9)],52);uniforms(obj,rot,cam,[0,0],progress,1);gl('glDrawArrays',None,u,i,i)(4,0,len(objs)//13)
 frame=snap();frames.append(frame)
 if j in [0,7,14,21,28]:frame.save('soul-v2/stage-%02d.jpg'%j,quality=91);print('Stage',j,flush=True)
# Hold the assembled world for a beat, then descend toward Kamp Otterstroom.
# Camera uses the exact location from the same world coordinates.
u0,v0=.306,.594;x0=(u0-.5)*3;z0=(v0-.5)*2
grid=verts.reshape(65,97,7);y0=float(grid[round(v0*64),round(u0*96),1])
frames.extend([frames[-1]]*3)
for j in range(1,11):
 t=smooth(0,1,j/10);angle=.94+.22*t;cy=math.cos(-.14);sy=math.sin(-.14);ct=math.cos(angle);st=math.sin(angle)
 px=min(w/3.17,h/2.13)*(.90)*(1+.95*t);cam=[2*px/w,2*px/h,1,5.2];rot=[cy,sy,ct,st];vx=cy*x0+sy*z0;qz=-sy*x0+cy*z0;vy=-ct*qz+st*y0;depth=st*qz+ct*y0;ww=1-depth/5.2
 shift=[(-vx*cam[0]/ww+.04)*t,(-vy*cam[1]/ww+.06)*t]
 gl('glClear',None,u)(0x4000|0x100);attr(terrain,tb,[('p',3,0),('uv',2,3),('grad',2,5)],28);gl('glBindBuffer',None,u,u)(0x8893,ib);uniforms(terrain,rot,cam,shift,1);gl('glDrawElements',None,u,i,u,p)(4,len(indices),0x1403,None)
 attr(obj,ob,[('p',3,0),('n',3,3),('col',3,6),('origin',4,9)],52);uniforms(obj,rot,cam,shift,1,1);gl('glDrawArrays',None,u,i,i)(4,0,len(objs)//13)
 frames.append(snap())
frames[-1].save('soul-v2/stage-flight.jpg',quality=91)
small=[x.resize((480,324),Image.Resampling.LANCZOS) for x in frames]
small[0].save('soul-v2/world-reveal.webp',save_all=True,append_images=small[1:],duration=[150]*(len(small)-1)+[5500],loop=1,quality=52,method=3)
# render actual browser mesh for each character to compare to Blender views
for name in ['stoffel','otis','uliya','lio']:
 arr=np.fromfile('soul-v2/'+name+'.bin',np.float32);b=buf(0x8892,arr);gl('glClear',None,u)(0x4000|0x100);attr(obj,b,[('p',3,0),('n',3,3),('col',3,6),('origin',4,9)],52)
 aa=-.36;t=1.40;px=min(w/3.15,h/2.95);rot=[math.cos(aa),math.sin(aa),math.cos(t),math.sin(t)];cam=[2*px/w,2*px/h,1,9];shift=[0,-2*px/h*math.sin(t)*(.74 if name=='stoffel' else 1.04)];uniforms(obj,rot,cam,shift,1,0);gl('glDrawArrays',None,u,i,i)(4,0,len(arr)//13);snap().save('soul-v2/'+name+'-webgl.jpg',quality=91);print(name,'actual browser shader geometry',flush=True)
print('Completed genuine scene and all character render checks.',flush=True)
