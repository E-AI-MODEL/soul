import json, math, random
from pathlib import Path
PI=math.pi
models={}
def init(name):
    global parts
    parts=[];models[name]=parts
def add(label, pos, scale, color, shape='sphere', rot=(0,0,0), stage=0):
    parts.append(dict(label=label,p=list(pos),s=list(scale),c=color,k=shape,r=list(rot),d=stage))
def ball(label,x,y,z,sx,sy,sz,c,r=(0,0,0)):add(label,(x,y,z),(sx,sy,sz),c,rot=r)
def rod(label,a,b,r,c,kind='cylinder'):
    x,y,z=[b[i]-a[i] for i in range(3)];L=math.sqrt(x*x+y*y+z*z);mid=[(a[i]+b[i])/2 for i in range(3)]
    # rotate local Y onto vector; Z then X convention; Rx about X, Rz about Z
    rx=math.atan2(z, math.sqrt(x*x+y*y));rz=math.atan2(-x,y)
    # recipes specify rotation order Z after X (Rz*Rx)
    add(label,mid,(r,L/2,r),c,kind,(rx,0,rz))
def smile(cx,y,z,w,c='#573323',depth=.025):
    pts=[(cx+w*t,y+.055*t*t,z-depth*t*t) for t in [-1,-.75,-.5,-.25,0,.25,.5,.75,1]]
    for i in range(len(pts)-1):rod('smile',pts[i],pts[i+1],.012,c)
def eyes(x,y,z,scale=1,iris='#7c4c22',rim='#c79560',lid=None):
    for sign in [-1,1]:
        X=sign*x
        ball('eye socket',X,y,z-.045,.202*scale,.23*scale,.075*scale,rim)
        ball('warm eye white',X,y,z+.005,.173*scale,.198*scale,.080*scale,'#fff3db')
        ball('amber iris',X-sign*.015*scale,y-.008*scale,z+.070*scale,.116*scale,.143*scale,.035*scale,iris)
        ball('pupil',X-sign*.015*scale,y-.005*scale,z+.099*scale,.082*scale,.112*scale,.018*scale,'#25160e')
        ball('catchlight',X-sign*.045*scale-.024*scale,y+.058*scale,z+.113*scale,.029*scale,.032*scale,.009*scale,'#fffdf1')
        ball('small gleam',X+.028*scale,y-.044*scale,z+.116*scale,.012*scale,.012*scale,.007*scale,'#ffe9bd')
        if lid:ball('brow',X,y+.205*scale,z-.035,.13*scale,.025*scale,.033*scale,lid,(0,0,sign*.15))
# STOFFEL: four legs, shell with central sun and exactly eight embossed planets
init('stoffel')
ball('body',0,.66,-.16,.71,.44,.89,'#94b743')
ball('golden plastron',0,.48,-.17,.73,.265,.88,'#e0ad3f')
ball('shell lower rim',0,.78,-.21,.85,.27,1.01,'#ca6e27')
ball('shell',0,.99,-.22,.81,.55,.99,'#955025')
# shell edge scales
for i in range(24):
 a=i*2*PI/24
 ball('shell edging',.79*math.cos(a),.83,-.22+.97*math.sin(a),.097,.08,.105,'#df8634')
# radiating shell plates, traced on the curved surface
for j in range(10):
 a=j*2*PI/10
 pts=[]
 for i in range(6):
  r=.38+.56*i/5;x=.80*r*math.cos(a);z=-.22+.98*r*math.sin(a);y=.99+.55*math.sqrt(max(.01,1-r*r))+.006
  pts.append((x,y,z))
 for i in range(5):rod('shell plate seam',pts[i],pts[i+1],.008,'#723d23')
# raised sun and rings, eight planets-follow actual shell surface
for n,r in enumerate([.17,.235,.30]):
 add('orbital ring',(0,1.55-.025*n,-.22),(r,.018,r),'#b6712e','torus')
ball('sun medallion',0,1.53,-.22,.18,.065,.18,'#ffb835')
for i in range(8):
 a=i*2*PI/8; x=.53*math.cos(a);z=-.22+.69*math.sin(a)
 y=.99+.55*math.sqrt(max(.05,1-(x/.77)**2-((z+.22)/.95)**2))
 ball('planet '+str(i+1),x,y+.035,z,.107,.064,.107,['#e8a147','#f4bd45','#d98a2d','#ffbf48','#e49a30','#eab952','#d98d2f','#f7a43c'][i])
 for j in [1]:
  ball('planet center',x,y+.085,z,.067,.022,.067,'#ffc056')
for sx in [-1,1]:
 for z in [-.63,.37]:
  ball('leg',sx*.55,.36,z,.235,.32,.26,'#86ac38',(0,0,-sx*.15))
  ball('foot',sx*.57,.17,z+.1,.255,.17,.28,'#b3c74e')
  for j in [-1,0,1]:ball('three toes',sx*.57+j*.125,.105,z+.32,.070,.080,.067,'#edd19a')
ball('neck',0,.86,.54,.31,.38,.37,'#a3bc40')
ball('head',0,1.19,.88,.47,.46,.44,'#a8c746')
ball('face',0,1.12,1.12,.36,.25,.27,'#bad454')
eyes(.213,1.31,1.205,.99,'#804819','#b7ce4d','#809a34')
ball('snout',0,1.085,1.323,.185,.10,.063,'#a8c846')
for side in [-1,1]:ball('nostril',side*.054,1.11,1.378,.015,.013,.008,'#6f8d31')
smile(0,1.00,1.345,.19,'#755530')
ball('tail',0,.48,-1.12,.13,.12,.27,'#8eaf3c',(0,0,0))
# OTIS: upright, compact, stone and tapered tail
init('otis')
ball('lower body',0,.63,-.04,.47,.55,.37,'#976145')
ball('body',0,.99,0,.43,.65,.36,'#a66e4b')
ball('cream belly',0,.83,.293,.312,.51,.145,'#e6c19a')
ball('head',0,1.64,.13,.49,.45,.43,'#a86d46')
for sg in [-1,1]:
 ball('round ear',sg*.43,1.96,.10,.14,.15,.11,'#885337')
 ball('inner ear',sg*.43,1.958,.192,.086,.092,.032,'#cb9271')
 ball('cheek',sg*.235,1.52,.40,.22,.20,.18,'#dab18a')
 ball('muzzle',sg*.125,1.45,.53,.19,.15,.11,'#f1d5b2')
 # upper/lower arms hug the stone
 ball('shoulder',sg*.36,1.07,.15,.18,.30,.18,'#976044',(0,0,sg*.31))
 ball('forearm',sg*.27,.93,.47,.23,.12,.15,'#976145',(0,sg*.52,sg*.06))
 ball('paw',sg*.14,.87,.61,.16,.135,.13,'#ac7651')
 for j in [-1,0,1]:ball('finger',sg*.14+j*.055,.81,.69,.031,.047,.034,'#8f5b40')
 ball('back foot',sg*.29,.16,.24,.21,.16,.29,'#885138')
 for j in range(5):ball('five toes',sg*.29+(j-2)*.064,.075,.46,.039,.057,.058,'#996046')
 for j in range(3):
  rod('whisker',(sg*.21,1.48+(j-1)*.025,.60),(sg*(.45+.03*j),1.46+(j-1)*.07,.62),.009,'#d7c3a9')
eyes(.208,1.70,.47,.80,'#8a5020','#b77f54','#825137')
ball('small nose',0,1.48,.65,.105,.065,.06,'#593824');smile(0,1.392,.62,.15,'#623d2b')
ball('favorite stone',0,.97,.65,.16,.125,.11,'#938b7e',(0,0,-.35));ball('stone fleck',-.04,1.03,.732,.019,.012,.007,'#b7b0a1')
# long powerful tail tapered, curved along floor
for i in range(18):
 t=i/17;x=-.13-.92*t;z=-.31-.33*math.sin(t*PI*.74);y=.18-.065*t;r=.17*(1-.65*t)
 ball('tail segment',x,y,z,r*1.65,r,r*1.5,'#8d593c',(0,.30,0))
# ULIYA, distinctive ear tufts, pink flower, feathered wings
init('uliya')
ball('owl body',0,.76,0,.46,.69,.37,'#ae6a3c')
ball('cream chest',0,.70,.30,.34,.51,.15,'#e8c79e')
ball('large head',0,1.49,.045,.58,.52,.45,'#bc7a46')
for sign in [-1,1]:
 # feathered horns
 for i in range(3):
  ball('ear plume',sign*(.39+i*.045),1.88+i*.045,-.06,.105,.24-i*.03,.10,'#b16c3e',(0,0,-sign*(.37+i*.08)))
 ball('cheek disk',sign*.235,1.49,.37,.31,.36,.14,'#f3d9b7',(0,0,sign*.23))
# feathered layered wings with individual overlapping feathers
for sign in [-1,1]:
 ball('wing base',sign*.435,.83,-.035,.195,.51,.29,'#8f512f',(0,0,-sign*.17))
 for row in range(4):
  for col in range(3):
   y=1.02-row*.165; x=sign*(.40+col*.068+row*.014);z=.23-col*.09
   ball('wing feather',x,y,z,.087,.19,.075,['#af6737','#c17b44','#8c4f30'][(row+col)%3],(0,0,sign*.25))
 for i in range(4):
  ball('toe',sign*.26+(i-1.6)*.080,.072,.25+(i==3)*-.19,.063,.071,.15 if i<3 else .10,'#e8a83d')
 for row in range(3):
  for col in range(4):
   x=(col-1.5)*.13;y=.99-row*.20
   if x*sign>0:ball('breast feather',x,y,.408,.076,.13,.02,'#dfb184',(0,0,sign*.085))
 # small belly spots
 for j in range(4):
  ball('chest speckle',sign*(.07+j*.056),.79-(j%2)*.14,.443,.026,.037,.014,'#ae7244')
eyes(.225,1.55,.47,1.06,'#8b4e21','#ead0ac','#a9653a')
# little golden hooked beak
ball('upper beak',0,1.37,.632,.112,.12,.10,'#efaa38',(0,0,0))
ball('lower beak',0,1.285,.626,.08,.06,.08,'#d6902e')
# eyelashes
for sg in [-1,1]:
 for j in range(3):
  a=(sg*.34,1.70+j*.017,.60);b=(sg*(.406+j*.008),1.75+j*.014,.555)
  rod('eyelash',a,b,.012,'#60351e')
# flower right ear
for i in range(6):
 a=i*PI/3
 ball('pink petal',.49+.095*math.cos(a),1.82+.095*math.sin(a),.32,.095,.075,.04,'#e94183',(0,0,a))
ball('flower heart',.49,1.82,.375,.047,.045,.034,'#ffd56a')
# tail feather tuft
for i in [-1,0,1]:ball('tail feather',i*.11,.43,-.29,.108,.27,.12,'#8a4d2c',(.35,0,0))
# LIO
init('lio')
ball('sitting haunches',0,.56,-.07,.55,.52,.46,'#d88b34')
ball('upright body',0,.91,.025,.43,.64,.36,'#e7a14a')
ball('cream chest',0,.84,.295,.29,.47,.15,'#f2cd91')
ball('neck fluff',0,1.16,.10,.43,.32,.38,'#e9a443')
ball('head',0,1.57,.14,.56,.52,.46,'#eaa343')
for sg in [-1,1]:
 ball('round ear',sg*.475,1.98,.12,.205,.215,.13,'#e8a443')
 ball('inner ear',sg*.477,1.98,.224,.128,.145,.05,'#c27856')
 ball('cheek fluff',sg*.30,1.43,.34,.27,.24,.19,'#eeb35e')
 ball('muzzle',sg*.145,1.37,.51,.20,.15,.14,'#f4d396')
 ball('foreleg',sg*.255,.56,.28,.18,.42,.18,'#e1a34b')
 ball('front paw',sg*.255,.15,.39,.255,.16,.27,'#edb75f')
 ball('hind paw',sg*.43,.18,-.045,.23,.17,.25,'#dca049')
 for i in range(4):
  ball('four front toes',sg*.255+(i-1.5)*.088,.083,.57,.056,.06,.085,'#f0ca88')
  ball('four rear toes',sg*.43+(i-1.5)*.080,.106,.155,.05,.058,.072,'#e9b86c')
eyes(.229,1.65,.50,.88,'#8e572b','#efb96b','#b46e2d')
ball('nose',0,1.423,.661,.112,.070,.056,'#8e4a37')
smile(0,1.299,.623,.19,'#7c3f29')
ball('chin',0,1.25,.515,.14,.07,.07,'#efd099')
for sg in [-1,1]:
 for j in range(3):ball('cheek fur tuft',sg*(.45-.022*j),1.44-j*.058,.25,.085,.12,.08,'#e4a048',(0,0,-sg*.45))
for sg in [-1,1]:
 for j in range(3):ball('muzzle freckle',sg*(.147+j*.035),1.39-.025*(j%2),.646,.011,.011,.008,'#9b6240')
for i in range(7):
 x=(i-3)*.058
 ball('mane tuft',x,2.028+.03*(3-abs(i-3)),.13,.085,.20-abs(i-3)*.020,.11,'#d58b32',(0,0,-.33+i*.15))
# tail curved to one side with furry tuft
for i in range(20):
 a=i/19;x=.23+.73*a;z=-.34+.32*a;y=.22+.15*a*a
 ball('curved tail',x,y,z,.082,.075,.075,'#d48d39')
ball('tail plume',1.04,.39,-.02,.185,.125,.145,'#ad6329',(0,0,-.30))
for j in range(3):ball('tail plume fur',1.08+j*.03,.40+.03*(j-1),-.02,.11,.08,.10,'#be7730')
# Save compact and document dimensions. Actual model parts each distinct.
Path('soul-v2/models.json').write_text(json.dumps(models,separators=(',',':')))
print({k:len(v) for k,v in models.items()})
