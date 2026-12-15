"""Kök dizinde Blender 5.3 ile üretim
blender -b --factory-startup -P art/blender/diyar.py -- kanyon kul buz firtina
Ara kareler .qa/sahne/render, kaynaklar art/blender, oyun katmanları img/sahne.
Kamera sabit, eğimi 11 derece. Kamera uzayında 1600 x 900 oyun birimi ve
çevresinde açılış için geniş pay. Birimler sahnede 1/50 ölçeğe dönüştürülür.
"""
from math import sin, cos, pi, exp, sqrt, atan2
from pathlib import Path
import bpy, random, sys
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'art'/'blender'
TMP=ROOT/'.qa'/'sahne'/'render'
TMP.mkdir(parents=True,exist_ok=True)
OUT=ROOT/'img'/'sahne'
OUT.mkdir(parents=True,exist_ok=True)
theta=.19
C,S=cos(theta),sin(theta)
rng=random.Random()
U=rng.uniform
pick=rng.choice
# ışık rengi, gölge, kaya, patina, çıkıntı, gökyüzü yansıması
maps={
 'kanyon':('ffb55a','8bb3de','714137','313039','d68649','544153'),
 'kul':('ff712d','b99acb','4d3035','24212e','b54928','452137'),
 'buz':('85d7ff','90aaf0','496391','263957','b2e5fc','274675'),
 'firtina':('dcc1ff','7eacff','504762','28233e','a694ab','423966')}
def rgb(hexcode):
 return tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in (0,2,4))
def pt(x,y,z): return ((x-800)/50,y/50,z/50)
def z_at(level,y):return (772-level-S*y)/C
def group(name):
 global current
 current=bpy.data.collections.new(name);sc.collection.children.link(current)
 layers[name]=current
def mat(color,glow=0,grain=0):
 k=(color,glow,grain)
 if k in colors:return colors[k]
 m=bpy.data.materials.new(color);m.use_nodes=True
 col=rgb(color);m.diffuse_color=(*col,1)
 nt=m.node_tree;nodes=nt.nodes;link=nt.links.new
 bs=nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*col,1)
 bs.inputs['Roughness'].default_value=.84
 bs.inputs['Specular IOR Level'].default_value=.17
 if glow:
  bs.inputs['Emission Color'].default_value=(*col,1)
  bs.inputs['Emission Strength'].default_value=glow
 if grain:
  n=nodes.new('ShaderNodeTexNoise');n.location=(-640,300)
  n.inputs['Scale'].default_value=grain;n.inputs['Detail'].default_value=4
  pos=nodes.new('ShaderNodeNewGeometry');pos.location=(-890,300)
  link(pos.outputs['Position'],n.inputs[0])
  ramp=nodes.new('ShaderNodeValToRGB');ramp.location=(-370,300)
  a,b=ramp.color_ramp.elements
  a.position=.26;b.position=.71
  a.color=tuple(.27*v for v in col)+(1,);b.color=tuple(1.36*v for v in col)+(1,)
  link(n.outputs['Fac'],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs['Base Color'])
 colors[k]=len(mats);mats.append(m);return colors[k]
def emit(name):
 if not verts:return
 me=bpy.data.meshes.new(name)
 me.from_pydata(verts,[],faces)
 for m in mats:me.materials.append(m)
 me.polygons.foreach_set('material_index',indices)
 me.update()
 obj=bpy.data.objects.new(name,me)
 current.objects.link(obj)
 verts.clear();faces.clear();indices.clear()
 return obj
def face(seq,m):
 faces.append(tuple(seq));indices.append(m)
def solid(rows,m,tri=False):
 n=len(rows[0]);base=len(verts)
 for row in rows:verts.extend(pt(*p) for p in row)
 face(range(base+n-1,base-1,-1),m)
 for j in range(len(rows)-1):
  for i in range(n):
   a=base+j*n+i;b=base+j*n+(i+1)%n
   if tri:face((a,b,b+n),m);face((a,b+n,a+n),m)
   else:face((a,b,b+n,a+n),m)
 face(range(len(verts)-n,len(verts)),m)
def box(x,y,z,w,d,h,m,top=1,dx=0,dy=0):
 solid([[(x+a*w*t+ox,y+b*d*t+oy,zz) for a,b in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))] for zz,t,ox,oy in [(z,1,0,0),(z+h,top,dx,dy)]],m)
def poly(x,y,z,r,h,m,n=8,top=1,dx=0,dy=0):
 solid([[(x+r*t*cos((i+.5)*2*pi/n)+ox,y+r*t*sin((i+.5)*2*pi/n)+oy,zz) for i in range(n)] for zz,t,ox,oy in [(z,1,0,0),(z+h,top,dx,dy)]],m)
def stone(x,y,z,w,d,h,m,dx=0,dy=0,sharp=False):
 n=pick((5,6,7));r0=U(0,1)
 corners=[(cos(i*2*pi/n+r0)*U(.68,1.26),sin(i*2*pi/n+r0)*U(.73,1.2)) for i in range(n)]
 solid([[(x+w*a*r+dx*k+U(-.055,.055)*w,y+d*b*r+dy*k,z+h*(k+U(-.08,.06))) for a,b in corners] for k,r in [(0,1),(.69,.89),(.98,.07 if sharp else .65)]],m,True)
def bar(a,b,r,m,n=5):
 a,b=Vector(a),Vector(b);v=(b-a).normalized()
 u=v.orthogonal().normalized();w=v.cross(u)
 solid([[p+r*(u*cos(i*2*pi/n)+w*sin(i*2*pi/n)) for i in range(n)] for p in (a,b)],m)
def arc(x,y,z,rx,rz,r,m,start=0,end=2*pi,lean=0,N=18):
 last=None
 for j in range(N+1):
  t=start+(end-start)*j/N;p=(x+rx*cos(t)+lean*rz*sin(t),y,z+rz*sin(t))
  if last:bar(last,p,r,m)
  last=p
def sun(name,col,power,direction):
 l=bpy.data.lights.new(name,'SUN');l.energy=power;l.angle=.09;l.color=rgb(col)
 o=bpy.data.objects.new(name,l);sc.collection.objects.link(o)
 o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
def init(key):
 global sc,layers,colors,mats,verts,faces,indices,cam,mk,rock,edge,slate,trim,ember,night,ice,snow
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;mk=key;sc.name=key
 layers={};colors={};mats=[];verts=[];faces=[];indices=[]
 rng.seed('duel-'+key)
 sc.render.engine='CYCLES';sc.cycles.samples=4;sc.cycles.use_denoising=False
 sc.cycles.max_bounces=1;sc.cycles.diffuse_bounces=0;sc.cycles.use_adaptive_sampling=False
 sc.render.film_transparent=True;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 sc.render.threads_mode='FIXED';sc.render.threads=10
 bpy.context.preferences.filepaths.save_version=0
 data=bpy.data.cameras.new('Ortak kamera');data.type='ORTHO';data.ortho_scale=44.8;data.clip_end=300
 cam=bpy.data.objects.new('Kamera • 11°',data)
 sc.collection.objects.link(cam);sc.camera=cam
 cam.location=pt(800,-4500*C,z_at(390,0)+4500*S)
 cam.rotation_euler=(pi/2-theta,0,0)
 keylight,fill,st,shadow,rim,amb=maps[key]
 sc.world=bpy.data.worlds.new('Gökyüzü');sc.world.color=tuple(1.8*a for a in rgb(amb))
 sun('Gün ışığı',keylight,6.9,(.82,-.22,-.67))
 sun('Gökyüzü',fill,3.35,(-.38,.87,-.75))
 sun('Kontur',keylight,4.1,(-.7,-.55,-.29))
 rock=mat(st,0,2.6);slate=mat(shadow,0,3.7);edge=mat(rim,0,4.7)
 night=mat('151625',0,5);trim=mat('ae7746',0,6);ember=mat('ff9137',3.6)
 snow=mat('bee7fe',.16,5);ice=mat('4cbce4',.27,3.4)
def horizon():
 group('01 Ufuk')
 m=bpy.data.materials.new('Boyalı gökyüzü');m.use_nodes=True
 nd=m.node_tree.nodes;ln=m.node_tree.links.new
 im=nd.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(ART/'ufuk'/(mk+'.png')))
 im.location=(-550,0)
 shader=nd.new('ShaderNodeEmission');shader.location=(-120,0)
 ln(im.outputs[0],shader.inputs[0]);ln(shader.outputs[0],nd.get('Material Output').inputs[0])
 mats.append(m)
 depth=1800
 verts.extend(pt(x,depth,z_at(v,depth)) for x,v in [(-320,1020),(1920,1020),(1920,-240),(-320,-240)])
 face((0,1,2,3),len(mats)-1)
 ob=emit('Ufuk • panoramik tuval')
 uv=ob.data.uv_layers.new()
 for i,co in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=co
def pine(x,y,z,h):
 bark=mat('201b28');leaf=mat('163139' if mk!='firtina' else '25233d',0,3)
 poly(x,y,z,.032*h,h,bark,5,.1)
 for j in range(5):
  a=h*(.16+j*.16);r=h*(.175-j*.021)
  poly(x,y,z+a,r,h*.34,leaf,7,.04)
  if mk=='buz':poly(x,y,z+a+.058*h,r*.82,h*.29,snow,6,.06)
def bridge(a,b,lev,dep,n):
 z=z_at(lev,dep);w=(b-a)/n
 for i in range(n+1):
  x=a+i*w
  box(x,dep,z-370,w*.24,39,370,slate,.66)
  box(x,dep,z-32,w*.245,44,6,rock)
  box(x,dep,z-12,w*.31,49,13,rock)
  if i<n:
   box(x+w/2,dep,z-12,w,36,12,slate)
   arc(x+w/2,dep,z-w*.46,w*.428,w*.391,6,rock,0,pi)
   arc(x+w/2,dep-7,z-w*.46,w*.41,w*.361,2,edge,0,pi)
  if i%2==0:
   box(x,dep,z,16,22,16,slate,.8)
   poly(x,dep,z+16,10,28,trim,5,.01)
def valley():
 group('02 Sırt ve geçit')
 # Asimetrik, birbirinin önünden geçen kaya burunları
 for side in (0,1):
  for i in range(27):
   a=U(-340,535+side*50);x=1600-a if side else a
   y=U(500,835);height=440+.46*a+U(-65,79)+(-40 if side else 0)
   z=z_at(height,y)
   stone(x,y,z-560,U(55,124),80,560,pick((slate,rock,slate)),U(-72,72))
   for j in range(5):
    ox=U(-78,78)
    stone(x+ox,y-74,z-U(365,410),U(12,32),U(12,33),U(115,407),pick((slate,rock)),U(-40,40))
   for j in range(7):
    stone(x+U(-52,52),y-48,z-49,U(8,37),31,U(14,66),pick((slate,rock,rock)))
   if mk=='buz':
    stone(x,y,z-70,60,50,U(105,211),pick((ice,snow,rock)),U(-80,80),sharp=True)
   if mk in ('buz','firtina'):
    for j in range(4):pine(x+U(-51,51),y-46,z-38,U(22,88))
   if mk=='kul':
    for j in range(3):
     stone(x+U(-44,44),y-27,z-118,U(15,46),38,U(115,211),night,45-90*side,sharp=True)
    if i%5==0:box(x,y-68,z-232,3,3,220,mat('ff4008',2))
  emit('Vadinin '+('doğu' if side else 'batı')+' yüzü')
 if mk=='kanyon':
  bridge(272,683,622,429,4)
  bridge(1218,1598,514,439,4)
  for x in [700,945,1030,1095]:
   stone(x,785,z_at(U(680,795),785)-530,63,72,530,rock)
 elif mk=='kul':
  bridge(764,1340,690,568,6)
  for x in (304,416,1247,1510):
   z=z_at(U(474,624),340)
   poly(x,340,z-245,33,245,slate,8,.49)
   for a in (-28,-14,0):poly(x,340,z+a,19,5,trim)
   poly(x,340,z+4,16,4,mat('ff3909',4))
 elif mk=='buz':
  bridge(425,1035,689,510,6)
  for x in [328,451,1105,1180,1340]:
   for j in range(6):
    stone(x+j*13,362,z_at(863,362),34,36,U(148,338),pick((snow,ice,rock)),80*(1-x/800),sharp=True)
 else:
  for x,y in [(326,412),(1180,336),(1398,390),(991,560)]:
   z=z_at(y,400);r=U(29,68)
   poly(x,400,z-r*1.65,1,r*1.65,slate,7,r)
   stone(x,400,z-18,r,r,29,rock)
   for j in range(5):poly(x+U(-r*.6,r*.6),410,z,7,U(10,62),slate,7,.34)
   for j in range(7):
    a=U(-r,r);stone(x+a,383,z-U(36,143),7,6,12,slate)
 emit('Geri plandaki geçitler')
def ground(x):
 if x<430 or x>1170:return 0
 a=(x-430)/740
 return -(38*sin(pi*a)+7*sin(14*a))/C
def platform():
 group('04 Savaş sırtı')
 # Oyunun gerçek gy eğrisi boyunca kesintisiz kayalık
 for x in range(-370,2000,23):
  z=ground(x)
  box(x,-9,z-296,26,85,293,slate)
  for i in range(3):
   stone(x+U(-15,15),U(-49,18),z-U(48,64),U(12,37),U(12,30),U(46,60),pick((slate,slate,rock)))
  for j in range(4):
   stone(x+U(-12,12),U(-44,16),z-6,U(3,13),U(6,18),U(3,12),pick((edge if mk!='kul' else rock,slate,rock,snow if mk=='buz' else slate)))
  if mk=='kul' and rng.random()<.25:
   box(x,-53,z-111,2,2,108,mat('fa4714',1.5))
 emit('Schiste • savaş düzlemi')
 for side in (0,1):
  x=1492.5 if side else 107.5
  for i in range(27):
   u=x+U(-125,125);y=U(-72,15)
   stone(u,y,-230,34,41,U(188,229),pick((rock,slate)))
  for j in range(4):
   w=18-j*1.55
   for i in range(11):
    box(x+(i-5)*w,-58+j*3,-49+12*j,w-.62,45,11.3,pick((slate,rock,slate)))
  for z,w,m in [(-22,202,slate),(-15,193,trim),(-13,188,rock),(-6,182,slate)]:
   box(x,-9,z,w,113,6,m)
  for k in (-1,1):
   for j in range(3):
    box(x+k*(89+j*12),-21,-26-4*j,14,48,26-j,slate)
  emit('Mur de soutènement '+str(side))
 group('05 Ön kaya ve bitki')
 for i in range(330):
  x=U(-345,1950);y=U(-164,-65);z=ground(x)
  castle=min(abs(x-107),abs(x-1493))<72
  h=U(9,34)*(1 if not castle else .48)
  stone(x,y,z-49,U(13,47),33,h+35,pick((night,slate,rock)))
  if i%5==0 and not castle:
   if mk=='buz':stone(x,y-23,z-30,18,15,U(29,72),ice,U(-21,21),sharp=True)
   elif mk=='kul':stone(x,y-32,z-24,21,9,U(8,25),mat('db4311',1))
   else:
    for j in range(6):
     poly(x+U(-7,7),y,z-9,1.9,U(14,39),pick((slate,edge,night)),4,.06,U(-17,18))
 for side in (0,1):
  for i in range(37):
   a=U(-362,26);x=1600-a if side else a
   stone(x,-205,-380,U(31,77),68,390-a*.78+U(-47,46),pick((slate,night,rock)),U(-65,65))
 emit('Kırık uçlar')
def stage(key):
 init(key);horizon();valley();platform()
def frame(name,w,h,visible,samples=4):
 for key,g in layers.items():g.hide_render=key not in visible
 sc.cycles.samples=samples;sc.render.resolution_x=w;sc.render.resolution_y=h
 sc.render.filepath=str(TMP/(mk+'_'+name+'.png'))
 print('KARE',mk,name,w,h,flush=True)
 bpy.ops.render.render(write_still=True)
def save():
 for g in layers.values():g.hide_render=False
 sc.render.resolution_x=2688;sc.render.resolution_y=1512
 sc.render.filepath='//../../.qa/sahne/render/'+mk+'_genel.png'
 bpy.ops.wm.save_as_mainfile(filepath=str(ART/(mk+'.blend')),compress=True,relative_remap=True)
exec((ART/'krallik.py').read_text(encoding='utf8'))
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for key in [k for k in args if k in maps]:
  stage(key)
  if 'atlas' not in args:
   for layer,k in zip(list(layers),['ufuk','vadi','zemin','on']):
    frame(k,2688,1512,[layer],1 if k=='ufuk' else 4)
  kingdoms()
  atlas('kent',-260,-193,1520,1040,1,'03 Konutlar')
  atlas('sur',0,-202,832,1080,2,'06 Kaleler')
  layout()
  save()
