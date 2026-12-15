# Bu dosya diyar.py içindeki kamera, ışık ve geometri işlevlerini kullanır.
from mathutils import Matrix
realms={
 'fire':('342432','80402e','dd8943','ff4108','ffb62e'),
 'water':('174065','3985ab','a4d3e8','32ddff','81faff'),
 'earth':('303833','746342','c29144','1cd663','c6ff73'),
 'air':('342747','744e86','dcaf62','a76aff','b4b8ff')}
def enamel(el):
 global e,wall,cap,gold,gem,glass,leaf,bark
 e=el;a,b,c,d,f=realms[e]
 wall=mat(a,.105,7);cap=mat(b,.12,6);gold=mat(c,.21,8)
 gem=mat(d,1.7);glass=mat(f,2.85);leaf=mat('336633',.13,4);bark=mat('493527',0,3)
def drop(x,y,z,r,h,m):
 poly(x,y,z-h*.51,.12,h*.5,m,5,r/.12)
 poly(x,y,z-h*.01,r,h*.52,m,5,.015)
def lancet(x,y,z,w,h,m):
 box(x,y,z,w,2,h*.64,m)
 box(x,y,z+h*.64,w,2,h*.36,m,.04)
def roof(x,y,z,r,h):
 if e=='fire':
  poly(x,y,z,r,h*.58,wall,8,.49)
  poly(x,y,z+h*.58,r*.55,h*.09,gold)
  poly(x,y,z+h*.67,r*.58,h*.16,cap,8,1.37)
  poly(x,y,z+h*.84,r*.82,h*.08,night)
  poly(x,y,z+h*.92,r*.73,2,gem)
  for i in range(4):
   a=i*pi/2+.48
   poly(x+cos(a)*r*.74,y+sin(a)*r*.74,z+h*.65,r*.21,h*.46,wall,5,.025,cos(a)*r*.31)
 elif e=='earth':
  poly(x,y,z,r*1.14,h*.31,wall,8,.87)
  poly(x,y,z+h*.31,r*1.1,h*.09,gold)
  for i in range(8):
   a=i*pi/4;box(x+r*.85*cos(a),y+r*.85*sin(a),z+.4*h,.37*r,.35*r,h*.24,cap)
  poly(x,y,z+.4*h,r*.6,h*.23,leaf,6,.6)
  drop(x,y,z+h*.73,r*.19,h*.41,gem)
 elif e=='air':
  for k in range(3):
   poly(x,y,z+.2*h*k,r*(1-.17*k),h*.16,cap,9,.55)
   poly(x,y,z+.2*h*k,r*(1.02-.17*k),h*.032,gold,9)
  poly(x,y,z+.6*h,.36*r,h*.44,gold,6,.03)
  drop(x,y,z+.98*h,r*.17,.23*h,gem)
 else:
  for k in range(3):
   poly(x,y,z+.17*h*k,r*(1-.19*k),h*.43,cap if k==0 else gold,6,.22)
   poly(x,y,z+.17*h*k,r*(1.04-.19*k),h*.042,ice,6,.77)
  poly(x,y,z+.62*h,r*.33,h*.38,gem,5,.01)
def spire(x,y,z,r,h,roofH,broken=False):
 n=8 if e!='earth' else 4
 poly(x,y,z,r,h,wall,n,.94)
 for dz,s,d,m in [(0,1.19,.106,cap),(.1,1.18,.022,gold),(.46,1.07,.053,cap),(.51,1.06,.013,gold),(.87,1.1,.1,cap),(.963,1.16,.023,gold)]:
  poly(x,y,z+h*dz,r*s,d*h,m,n)
 for j in range(3):
  a=(j-2)*pi/4
  px=x+r*.9*cos(a);py=y+r*.9*sin(a)
  poly(px,py,z+h*.16,r*.083,h*.7,cap,4)
  if j==0:
   for dx in [-.32,0,.32]:
    lancet(x+r*dx,y-r*.94,z+h*.58,r*.155,h*.22,gem if dx else glass)
   lancet(x,y-r*.99,z+h*.23,r*.2,h*.145,gem)
 if not broken: roof(x,y,z+h,r*1.16,roofH)
 else:
  for i in range(8):
   stone(x+U(-1,1)*r*.64,y+U(-1,1)*r*.63,z+h-4,r*.33,r*.34,U(4,19),pick((wall,night,cap)))
def trees(x,y,z,r):
 for i in range(9):
  u,v=U(-r,r),U(0,r*.64)
  bar((x,y,z-r*.45),(x+u*.8,y,z+v),r*.078,bark)
  stone(x+u,y,z+v-r*.16,r*.44,r*.53,r*.6,pick([leaf,leaf,mat('73823c',.11,6)]))
def keep(el,damage):
 enamel(el);rng.seed(el+'keep')
 broken=damage>0
 # Basement and individually cut stones. Width 158, height 242.
 box(0,0,0,146,83,58,wall,.92)
 for j in range(6):
  for side in [-1,1]:
   for i in range(3):
    x=side*(27+i*16)
    box(x,-41,1+j*9,15.4,10,8,pick([wall,cap,wall,wall]),.96)
 for i in (0,53):
  box(0,-2,i,151,92,5,cap);box(0,-2,i+4,152,92,1.2,gold)
 lancet(0,-50,0,39,69,gold)
 lancet(0,-52,0,33,61,night)
 for i in range(-3,4):box(4*i,-54,1,1,2,48-abs(i)*4,cap)
 for i in (11,25,34):box(0,-54,i,29,1,1.4,gold)
 for d in (-1,1):
  box(d*24,-46,0,9,14,58,wall,.66)
  poly(d*24,-46,56,5,9,gold,6,.07)
  box(d*25,-54,35,4,1,6,glass)
 if damage==3:
  for j in range(123):
   x=U(-80,80)
   stone(x,U(-54,24),U(-5,39),U(6,22),14,U(14,51),pick([wall,wall,cap,night]),U(-7,7))
  for i in range(8):
   bar((U(-48,48),0,16),(U(-51,51),2,U(53,83)),2.3,cap)
  return
 for d in (-1,1):
  h=([111,104] if el=='earth' else [90,108])[d==1]
  bd=damage==2 or damage==1 and d<0
  if bd:h-=25+damage*9
  spire(d*59,-18,9,16.5,h,56 if el!='water' else 81,bd)
  # Buttresses and gold-trimmed banners
  box(d*47,-37,4,10,15,69,cap,.64)
  box(d*47,-45,5,3,1,61,gold)
  if not bd:
   box(d*58,-38,52,11,1,31,cap)
   box(d*58,-39,57,2,1,22,gem)
   box(d*58,-39,45,1,1,7,cap,11)
  for j in range(3):
   box(d*(29+j*9),-37,58,5,8,8,cap)
 # Inlaid portals, corbels, narrow buttresses and element-specific keystones
 for d in [-1,1]:
  for j in range(4):
   x=d*(27+j*10)
   bar((x,-51,4),(x,-49,46),1.45,cap)
   box(x,-49,43,5,5,4,gold)
  for j in range(5):
   box(d*20,-55,5+j*6,4,7,5.55,cap)
  for j in range(6):
   a=(j+.14)*pi/13
   box(d*20*cos(a),-54,34+27*sin(a),3.5,5,4.9,cap)
  for j in range(4):
   box(d*(29+j*10),-49,1,7,5,5,cap)
 if el=='fire':
  for d in [-1,1]:
   poly(d*21,-50,42,6,51,wall,6,.02,d*11)
   bar((d*20,-56,42),(d*33,-56,90),1.27,gem)
   if damage<2:
    # two great swept iron horns
    base=(d*36,-19,91)
    for j in range(9):
     t=(j+1)/9
     q=(d*(36+41*t-11*t*t),-25,91+97*t-63*t*(1-t))
     if not (damage and d<0 and j>=3):
      bar(base,q,7.35-j*.83,wall,7)
      bar((base[0],-33,base[2]),(q[0],-33,q[2]),1.3,gold)
     base=q
   for j in range(5):
    x=d*(29+j*8)
    poly(x,-42,20,3.4,29+U(-9,13),night,6,.06)
    box(x,-49,8,1.1,1,33,gem)
 if el=='water':
  for d in [-1,1]:
   for j in range(4):
    x=d*(25+j*11)
    r=8-j*.5
    poly(x,-50,1,r,72-10*j,gold,5,.055,d*(8+j))
    poly(x,-54,1,r*.64,62-9*j,cap,5,.14,d*(9+j))
   for j in range(3):
    x=d*(28+j*13)
    if damage<2:
     arc(x,-33,78,14,49-j*8,2.4,gold,.02,pi)
     poly(x,-36,108-j*10,3,26,ice,5,.03)
  arc(0,-59,35,16,23,1.65,gem,0,pi)
  drop(0,-60,55,4,17,glass)
 if el=='earth':
  # hewn stone masks over root bound gate
  for d in (-1,1):
   x=d*52
   box(x,-47,5,34,27,57,wall,.88)
   box(x,-51,48,27,22,36,cap,.93)
   box(x,-65,59,34,8,14,wall,1.12)
   for j in [-1,1]:
    box(x+j*7,-70,62,8,1,2.45,gem)
    box(x+j*12,-62,41,7,12,20,cap)
   box(x,-71,54,7,7,16,cap,.72)
   box(x,-61,72,37,19,7,gold)
   trees(x,-55,80,16)
   for j in range(6):
    a=(x+U(-10,10),-61,46)
    for k in range(5):
     b=(a[0]+U(-8,7),a[1]-2,a[2]-9)
     bar(a,b,3.7-.5*k,bark,5)
     a=b
  box(0,-51,55,69,13,12,cap)
  box(0,-58,62,72,5,3,gold)
 if el=='air':
  for d in [-1,1]:
   for i in range(3):
    a=(d*(19+i*6),-53,6)
    b=(d*(31+i*9),-51,25+i*7)
    v=(d*(73+i*4),-44,51+i*14)
    bar(a,b,4,cap);bar(b,v,4,cap)
    bar((b[0],-56,b[2]),(v[0],-49,v[2]),1.4,gold)
   if damage<2:
    arc(d*51,-37,123,19,29,1.8,gold,lean=.53*d)
    drop(d*51,-36,123,7,32,gem)
  arc(0,-54,46,31,33,2,gold,0,pi)
  for i in range(3):drop((i-1)*11,-57,65,3,17,gem)
 # Rear sanctuary, crenellated terraces, arched colonnade
 H=[162,136,101][damage]
 box(0,8,55,83,63,H-57,wall,.92)
 if el=='earth':box(0,2,102,89,65,max(2,H-108),cap)
 for i in range(-4,5):
  x=i*9
  if damage==2 and i<-2:continue
  box(x,-24,61,4,10,H-65,cap,.58)
  lancet(x+4.5,-25,67,2.7,22,gem)
  if H>128:lancet(x+4.5,-25,107,3,19,gem)
 for z in range(92,H,42):
  box(0,2,z,87,62,6,cap);box(0,2,z+5,89,66,1.8,gold)
 if damage<2:
  for d in (-1,1):
   bd=d<0 and broken
   spire(35*d,8,101,14,31 if bd else 59,54 if el!='water' else 74,bd)
   bar((d*47,-27,82),(d*21,-27,143),3.4,gold)
  if not broken:
   if el=='fire':
    spire(0,18,136,19,44,53)
    for d in (-1,1):
     poly(d*18,-10,147,7,72,wall,5,.03,d*14)
     bar((d*18,-15,146),(d*30,-15,207),1.3,gem)
     for j in range(20):
      t=j/19
      u=d*(35+27*t);z=184-69*t-24*sin(pi*t)
      if j:bar(last,(u,-18,z),1.32,trim)
      last=(u,-18,z)
   if el=='water':
    spire(0,10,142,20,26,75)
    for d in [-1,1]:
     for i in range(2):
      drop(d*(51+i*13),14,133-i*16,6,101-i*17,ice)
      arc(d*37,-22,104,23,42,2.3,gold,0,pi)
   if el=='earth':
    box(0,5,152,99,67,17,cap,.91)
    for i in range(-2,3):
     box(i*20,1,169,14,34,18,wall,.85);box(i*20,1,185,15,36,4,gold)
    trees(-18,12,191,44);trees(47,-5,133,28)
    for d in [-1,1]:
     for i in range(5):
      a=(d*(25+i*3),-32,166)
      for j in range(7):
       b=(a[0]+U(-9,11),a[1]-1,a[2]-U(11,24))
       bar(a,b,4-j*.43,bark);a=b
   if el=='air':
    for lean in [-.56,.56]:arc(0,4,189,43,36,2.4,gold,lean=lean,N=35)
    arc(0,3,189,36,36,1,gem,N=32)
    drop(0,-4,193,16,62,gem)
    for d in [-1,1]:drop(d*57,14,187,6,21,gold)
  else:
   spire(13,16,116,17,34,42,True)
   for i in range(13):stone(U(-36,34),-4,129,11,17,U(9,41),pick([wall,night,cap]))
 # Seal in the main gable. Each order has a different outline.
 if damage<2:
  arc(0,-34,114,23,25,3.8,night,N=24)
  if el=='earth':
   box(0,-37,87,40,7,46,wall)
   for d in (-1,1):
    for z in (90,112):box(18*d,-43,z,5,5,19,gold)
   box(0,-43,92,38,5,3,gem)
  elif el=='fire':
   for d in (-1,1):
    bar((0,-36,89),(d*19,-36,123),3,gold)
    bar((d*19,-36,123),(d*14,-36,151),2.1,gold)
    poly(d*11,-37,107,6,36,gem,5,.035,d*6)
  elif el=='water':
   for d in (-1,1):
    bar((0,-35,82),(d*19,-36,110),2.2,gold)
    bar((d*19,-36,110),(0,-35,145),2.2,gold)
   arc(0,-37,113,15,27,1.8,ice,N=18)
  else:
   arc(0,-39,114,21,23,2.2,gold,N=24)
   arc(0,-40,114,16,18,1.35,gem,N=24)
  for d in (-1,1):
   bar((d*32,-39,130),(0,-40,161),2.3,gold)
   bar((d*22,-39,112),(0,-40,80),1.8,gold)
  drop(0,-45,114,9,32,gem);drop(-1,-54,114,4,20,glass)
 else:
  for i in range(26):
   stone(U(-52,45),U(-26,22),87,13,16,U(10,42),pick([wall,night,cap]))
 if el=='earth':trees(-60,-5,89,18)
 if el=='water':
  for j in range(9):
   x=pick((-1,1))*U(28,71)
   drop(x,-45,22,4,U(22,38),ice)
 if el=='fire':
  for d in (-1,1):
   box(d*35,-48,12,2,1,42,gem)
   poly(d*35,-47,53,6,16,wall,6,.19)
 if damage:
  for j in range(27*damage):
   stone(U(-77,77),U(-54,-42),0,U(3,9),7,U(6,21),pick([wall,night,cap]))
  for i in range(damage+1):
   a=(U(-42,42),-55,U(62,130))
   for j in range(6):
    b=(a[0]+U(-11,9),a[1],a[2]-U(7,13))
    bar(a,b,1.5,night);bar((a[0]+1,-56,a[2]),(b[0]+1,-56,b[2]),.64,ember);a=b
def realm(el):
 enamel(el);rng.seed('city-'+el)
 # Sanctuary lies behind the ballistics plane. x spans -320..420.
 for i in range(38):
  x=U(-280,342);y=U(160,323)
  h=U(76,151)-max(0,x-80)*.34
  stone(x,y,-225,U(26,76),48,218+h,pick([rock,slate,wall]),U(-32,32))
  if i%3==0 and el=='earth':trees(x,y,h,44)
  if i%5==0 and el=='water':stone(x,y,h-36,30,30,U(54,107),ice,U(-14,14),sharp=True)
 for j,(x,h,r) in enumerate([(-248,222,33),(-174,348,44),(-114,255,30),(-51,342,32),(-4,236,33),(43,262,21),(91,216,32),(136,195,24),(189,169,18),(243,149,17),(269,125,16),(304,88,12)]):
  y=180+j%3*38
  spire(x,y,-62,r,h+62,2.75*r)
  if el=='air' and j%2:arc(x,y,h+2*r,r*1.38,r,2,gold,lean=-.34)
  if el=='earth':trees(x,y-12,h+5,r)
  if el=='fire':
   box(x,y-r-4,h-95,3,4,82,gem)
   if j>0:
    for k in range(14):
     t=k/13;p=(lx*(1-t)+x*t,133,lh*(1-t)+h*t-50*sin(pi*t))
     if k:bar(last,p,1.35,gold)
     last=p
    for k in range(4):poly(x+U(-24,24),y,h-52,5,71,wall,6,.04)
   lx=x;lh=h
 for i in range(44):
  x=U(-280,354);y=U(63,128);z=125-U(0,83)-max(0,x-105)*.3
  box(x,y,z-212,27,28,213,wall)
  poly(x,y,z,22,U(16,40),pick((cap,wall)),4,.04)
  for j in range(3):
   for k in range(3):
    if U(0,1)<.66:box(x-9+9*k,y-15,z-12-j*15,3,1,6,glass if j==0 else gem)
 for i in range(12):
  x=174+17*i
  box(x,45,-55,16,28,96-i*2,wall)
  box(x,45,41-i*2,18,30,5,cap);box(x,43,46-i*2,9,24,6,wall)
 for i in range(23):
  x=U(-265,350)
  stone(x,40,-98,47,36,U(67,132),slate)
def place(ob,x,baseline,reverse=False):
 ob.location=((x-800)/50,0,z_at(baseline,0)/50)
 if reverse:ob.scale.x=-1
def kingdoms():
 # Each asset pivot is the center of the foundation. Mesh builders use x=0 locally.
 group('03 Konutlar')
 for n,el in enumerate(realms):
  realm(el);ob=emit(el+' • yerleşim')
  ob.data.transform(Matrix.Translation((16,0,0)))
  ob.scale.z=.60
  place(ob,60+760*(n%2),147+520*(n//2))
 group('06 Kaleler')
 for n,el in enumerate(realms):
  for d in range(4):
   keep(el,d);ob=emit(el+' • '+str(d))
   ob.data.transform(Matrix.Translation((16,0,0)))
   ob.rotation_euler.z=.13
   place(ob,104+208*n,48+d*270)
def atlas(name,x,y,w,h,scale,groupName):
 r=sc.render
 r.use_border=True;r.use_crop_to_border=True
 r.border_min_x=(x+320)/2240;r.border_max_x=(x+w+320)/2240
 r.border_min_y=(1020-y-h)/1260;r.border_max_y=(1020-y)/1260
 frame(name,2240*scale,1260*scale,[groupName],6)
 r.use_border=False;r.use_crop_to_border=False
def layout():
 # Keep alternatives in the file, hidden in the default view.
 pair={'kanyon':('earth','fire'),'kul':('fire','water'),'buz':('water','air'),'firtina':('air','earth')}[mk]
 for key in ('03 Konutlar','06 Kaleler'):
  for ob in layers[key].objects:
   el=ob.name.split()[0]
   active=el in pair and (key=='03 Konutlar' or ob.name.endswith(' 0'))
   ob.hide_render=ob.hide_viewport=not active
   side=el==pair[1] if active else False
   ob.scale.z=1
   place(ob,1492 if side and key=='06 Kaleler' else 108 if key=='06 Kaleler' else 1600 if side else 0,772,side)
