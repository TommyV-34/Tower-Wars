// Worlds share the real shot counter. Landscape damage lives outside the
// reducer: previews never change a castle, the ammunition, or a pillar.
const riftButton=$('#trialRift'),groveV={storm:0,awake:0,age:-10,damage:0,level:0,
 last:0,warning:0,wind:0,nextBird:1.1,pebble:0,clock:0};
let riftEvent=null;
const faultStops=[.1,.313,.58,.83,1];
const scarAt=n=>faultStops[Math.min(4,n)];
function openRift(preview){
 const g=groveV,wait=preview?8:.63;
 riftEvent={t:0,age:-wait,wait,preview,phase:0,from:g.damage,light:g.storm,
  startWarn:g.warning,stage:g.level};
 riftButton.setAttribute('aria-pressed','true');
 riftButton.setAttribute('aria-label','Deprem gösterisini durdur');bar()
}
function endRift(){
 const e=riftEvent,g=groveV;
 if(e.preview){g.damage=e.from;g.storm=e.light;g.warning=e.startWarn;g.shed=null}
 else{g.level=e.stage+1;g.damage=scarAt(g.level)}
 g.age=-10;riftEvent=null;
 riftButton.setAttribute('aria-pressed','false');
 riftButton.setAttribute('aria-label',riftButton.title);bar()
}
riftButton.onclick=()=>{
 if(paused||S?.map!=='kanyon'||!S.range)return;
 if(riftEvent){
  stopGrove();endRift()
  return
 }
 if(busy()||drag||pmode)return;
 audio();closePop();hideLp();openRift(true)
};
function tickCanyon(d,dt){
 const g=groveV,turn=d.turnNo,after=CFG.live.after;
 g.clock+=dt;g.wind+=dt*(.37+1.34*g.storm);
 const old=g.warning;
 if(!riftEvent){
  g.storm+=(softV((turn-2)/(after-2))-g.storm)*Math.min(1,dt*1.17);
  if(turn>=after-1){
   g.warning=Math.min(3.6,old+dt);
   g.damage=Math.max(g.damage,.1*softV((g.warning-.87)/1.48));
  }
  if(d===S&&liveIndex(d)>=0&&g.last!==turn&&d.range&&!busy()&&!drag&&!pmode&&d.P[1].castle>0){
   g.last=turn;openRift(false)
  }
 }
 const e=riftEvent;
 if(e){
  const v=e.stage%3;
  e.t+=dt;
  const a=g.age=e.age=e.t-e.wait;
  const p=e.preview?softV((e.t-1)/5.78):1;
  const back=e.preview?softV((a-4.86)/1.63):0;
  g.storm=e.light+(1-e.light)*p*(1-back);
  if(!e.stage)g.warning=Math.min(3.6,e.startWarn+Math.max(0,e.t-(e.preview?4.35:0))*(!e.preview?5:1));
  const start=e.stage?scarAt(e.stage):.1*softV((g.warning-.87)/1.48);
  const fall=softV(a/1.11);
  const target=scarAt(e.stage+1);
  const reveal=e.preview&&e.stage<3?(scarAt(3)-target)*softV((a-1.39)/1.55):0;
  g.damage=(start+(target-start)*fall+reveal)*(1-back)+e.from*back;
  if(e.preview&&e.t>=2.28&&e.t-dt<2.28){g.shed=g.clock;groveSound('dokuntu',.78,.16)}
  if(a>=0&&e.phase===0){
   e.phase=1;e.take=nextTake('fault');
   groveSound('yarilma',.61+v*.054,.18);
   cue('kanyon','slide'+e.take,.315,.72,{to:.06,travel:2.1,rate:.87+e.take*.055});
   if(!gentle)shake=Math.max(shake,3)
  }
  if(a>=.68&&e.phase===1){e.phase=2;groveSound('heyelan',.62+.12*v,.123)}
  if(a>=1.4&&e.phase===2){e.phase=3;groveSound('sky_kanyon',.77+.05*v,.113)}
  if(a>=2.05&&e.phase===3){
   e.phase=4;
   cue('kanyon','block'+e.take,.382,.06,{rate:.72+.054*e.take,dip:.38});
   cue('kanyon','scree',.21,.42,{to:-.32,delay:.19+e.take*.04,travel:1.55});
   if(!gentle)shake=Math.max(shake,8)
  }
  if(a>=(e.preview?6.49:4.85))endRift()
 }
 if(!riftEvent&&old===0&&g.warning>0)groveSound('dokuntu',.78,.16);
 if(old<.94&&g.warning>=.94)groveSound('catirti',.78,.33);
 if(old<1.66&&g.warning>=1.66)groveSound('dokuntu',.87,.29);
 if(!e&&g.storm>.42&&g.clock>g.pebble&&g.warning<.5){
  g.shed=g.clock;g.pebble=g.clock+3.7+hrand(Math.floor(g.clock))*3;groveSound('dokuntu',1.02,.13)
 }
}
function canyonRecoil(c,s){
 const a=groveV.age-2.05;
 if(a<0||a>1.05)return;
 const r=Math.exp(-3.6*a);
 c.translate(r*6*Math.sin(a*39),-r*8*Math.abs(Math.sin(a*21)));
 c.rotate((s?-1:1)*.042*r*Math.sin(a*23))
}

// Map-only voices use the same unlocked audio context and sliders as the game.
const groveVoices=new Set();
function groveNode(n,filter){
 const gain=AC.createGain();gain.connect(GS);
 if(filter){n.connect(filter);filter.connect(gain)}else n.connect(gain);
 groveVoices.add(n);
 n.onended=()=>{groveVoices.delete(n);n.disconnect();filter?.disconnect();gain.disconnect()};
 return gain.gain
}
function stopGrove(){
 for(const n of groveVoices){n.disconnect();n.stop()}
 groveVoices.clear();releaseMusic('kanyon')
}
function groveEnabled(){
 return AC&&GS&&AC.state==='running'&&!muted&&!paused&&!document.hidden&&energyV.away===null&&musWant()==='kanyon'
}
function groveSound(key,rate,level){
 if(!groveEnabled()||!SBUF[key]?.[0])return;
 const n=AC.createBufferSource();n.buffer=SBUF[key][0];n.playbackRate.value=rate;
 groveNode(n).value=level*.563;n.start()
}
// Source coordinates are those of the 1672x941 plate. Each slab is a solid
// with a textured front and hewn side facets. Its exposed depth changes as
// it tips away from the fault plane. The projection is orthographic.
const rockSlabs=[],powderSmall=[],powderTiles=[],talus=[],groveLeaves=[],groveFaults=[];
// Follow the far lip of the painted ledge, which differs from the collision line.
const canyonLip=[[1600,781],[1360,779],[1277,787],[1158,785],[1120,789],
 [1054,788],[983,793],[933,807],[916,810],[876,819],[806,819],[723,804],
 [639,799],[561,801],[484,792],[431,775],[273,773],[0,775]];
function canyonLipAt(x){
 const i=canyonLip.findIndex(p=>p[0]<=x);
 const [u,h]=canyonLip[i-1],[v,k]=canyonLip[i];
 return h+(k-h)*(x-u)/(v-u)
}
function buildSlab(stage,delay,points,depth,vx,gravity,tilt,spin){
 const x=points.reduce((sum,p)=>sum+p[0],0)/points.length;
 const y=points.reduce((sum,p)=>sum+p[1],0)/points.length;
 const verts=[];
 for(let i=0;i<points.length;i++){
  const [u,v]=points[i],[a,b]=points[(i+1)%points.length];
  const n=Math.ceil(Math.hypot(u-a,v-b)/14);
  for(let j=0;j<n;j++){
   const X=u+(a-u)*j/n,Y=v+(b-v)*j/n;
   const seed=Math.round(X)*941+Math.round(Y);
   verts.push([X-x+(j?7*(hrand(seed)-.5):0),Y-y+(j?8*(hrand(seed+5)-.5):0)])
  }
 }
 const sides=verts.map(([u,v],i)=>{
  const [a,b]=verts[(i+1)%verts.length],len=Math.hypot(a-u,b-v);
  const w=Math.max(8,Math.ceil(len)),h=depth;
  const tile=document.createElement('canvas');tile.width=w;tile.height=h;
  const ctx=tile.getContext('2d');
  ctx.drawImage(tempest.imgs.fay,1060+hrand(i*53)*164,247+hrand(i*76)*141,w*1.65,depth*1.32,0,0,w,h);
  const shade=ctx.createLinearGradient(0,0,0,h);
  shade.addColorStop(0,'#ffbc6040');shade.addColorStop(1,'#100b09ce');
  ctx.fillStyle=shade;ctx.fillRect(0,0,w,h);
  return {tile,u,v,dx:a-u,dy:b-v,len}
 });
 // Pre-render only the stone face and its alpha silhouette. Depth, lighting,
 // occlusion and the projected wall facets are still evaluated in 3D.
 const left=Math.floor(Math.min(...verts.map(v=>v[0])))-1,top=Math.floor(Math.min(...verts.map(v=>v[1])))-1;
 const face=document.createElement('canvas');
 face.width=Math.ceil(Math.max(...verts.map(v=>v[0])))-left+2;
 face.height=Math.ceil(Math.max(...verts.map(v=>v[1])))-top+2;
 const brush=face.getContext('2d');brush.translate(-left,-top);
 for(const [u,v] of verts)brush.lineTo(u,v);
 brush.closePath();brush.clip();brush.drawImage(tempest.imgs.fay,-x,-y,1672,941);
 const tint=document.createElement('canvas');tint.width=face.width;tint.height=face.height;
 const mask=tint.getContext('2d');mask.drawImage(face,0,0);
 mask.globalCompositeOperation='source-in';mask.fillStyle='#1b120c';mask.fillRect(0,0,tint.width,tint.height);
 rockSlabs.push({stage,delay,x,y,face,tint,left,top,sides,depth,vx,gravity,tilt,spin})
}
function slabMotion(c,b,time,fade){
 const {x,y,face,tint,left,top,depth,vx,gravity,tilt,spin}=b;
 const t=Math.max(0,time-b.delay);
 const d=Math.max(0,t-.53);
 const drop=22*t+gravity*t*t+148*d*d;
 const tx=x-vx*t-63*t*t,ty=y+drop;
 if(ty>1120)return;
 const yaw=tilt*(.31*t+.67*d*d),pitch=.26*t+.16*d,rz=spin*(.17*t+.67*d*d);
 const cs=Math.cos(rz),sn=Math.sin(rz),cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
 // Project the three local axes after yaw, pitch and roll.
 const ux=cs*cy-sn*sp*sy,uy=sn*cy+cs*sp*sy,vx2=-sn*cp,vy=cs*cp;
 const zx=cs*sy+sn*sp*cy,zy=sn*sy-cs*sp*cy;
 c.save();c.translate(tx,ty);
 c.globalAlpha=fade;
 for(const f of b.sides){
  const {u,v,dx,dy,tile}=f;
  const ex=ux*dx+vx2*dy,ey=uy*dx+vy*dy;
  if(ex*zy-ey*zx<.035)continue;
  c.save();
  c.transform(ex/tile.width,ey/tile.width,-zx,-zy,u*ux+v*vx2,u*uy+v*vy);
  c.drawImage(tile,-.24,0,tile.width+.48,depth);
  c.fillStyle=ey-ex>0?'#1e130c7d':'#ffe0a622';c.fillRect(0,0,tile.width,depth);
  c.restore()
 }
 c.transform(ux,uy,vx2,vy,0,0);
 c.drawImage(face,left,top);
 c.globalAlpha=fade*unitV(.09+.17*t+.10*sy);
 c.drawImage(tint,left,top);
 c.restore()
}
function prepareGrove(){
 if(rockSlabs.length)return;
 // Adjacent fracture surfaces meet before acceleration separates the pieces.
 buildSlab(0,.02,[[1011,524],[1069,451],[1108,402],[1156,381],[1129,446],[1113,517],[1072,550],[1006,591],[974,599]],54,93,211,-.85,-.52);
 buildSlab(0,.07,[[1108,402],[1178,363],[1228,325],[1292,299],[1335,262],[1417,223],[1391,297],[1357,336],[1335,391],[1262,436],[1244,462],[1156,505],[1113,517],[1129,446],[1156,381]],81,51,141,-.61,-.29);
 buildSlab(0,.18,[[1357,336],[1391,297],[1417,223],[1442,199],[1477,175],[1448,257],[1439,304],[1391,357],[1369,387],[1335,391]],48,34,178,-1.09,.39);
 buildSlab(0,.0,[[1106,526],[1154,506],[1201,485],[1166,549],[1144,577],[1084,603],[1060,572]],40,128,237,.57,.69);
 buildSlab(1,.11,[[1160,195],[1264,187],[1348,153],[1321,192],[1288,233],[1213,267],[1167,302],[1124,301]],48,79,186,-1.2,.52);
 buildSlab(2,.07,[[1270,605],[1332,573],[1367,458],[1401,450],[1369,560],[1358,591],[1264,665],[1218,682]],39,66,195,-.73,-.49);
 // Pad each dust cell with a soft optical edge. Animation uses many expanding
 // parcels at different velocities, illuminated from the top left.
 const sheet=tempest.imgs.toprakTozu;
 for(let i=0;i<4;i++){
  const cv=document.createElement('canvas');cv.width=cv.height=384;
  const ctx=cv.getContext('2d'),s=sheet.width/2;
  ctx.drawImage(sheet,(i%2)*s,Math.floor(i/2)*s,s,s,0,0,384,384);
  ctx.globalCompositeOperation='destination-in';
  for(const axis of [0,1]){
   const mask=ctx.createLinearGradient(0,0,axis?0:384,axis?384:0);
   mask.addColorStop(0,'#0000');mask.addColorStop(.13,'#000');mask.addColorStop(.86,'#000');mask.addColorStop(1,'#0000');
   ctx.fillStyle=mask;ctx.fillRect(0,0,384,384)
  }
  powderTiles.push(cv);
  const small=document.createElement('canvas');small.width=small.height=128;
  const mip=small.getContext('2d');mip.imageSmoothingQuality='high';mip.drawImage(cv,0,0,128,128);powderSmall.push(small)
 }
 // Small detached blocks carry the same material and strata as the slope.
 for(let i=0;i<14;i++){
  const cv=document.createElement('canvas');cv.width=cv.height=112;
  const ctx=cv.getContext('2d');
  ctx.translate(56,56);ctx.beginPath();
  for(let j=0;j<10;j++){
   const z=hrand(i*37+j),a=j*.6283,r=34+z*20;
   ctx.lineTo(r*Math.cos(a),r*Math.sin(a)*(.62+.35*hrand(i)))
  }
  ctx.closePath();ctx.clip();
  ctx.drawImage(tempest.imgs.fay,1132+hrand(i*118)*180,280+hrand(i*17)*145,65,67,-55,-55,110,110);
  ctx.beginPath();ctx.moveTo(-50,-3);ctx.lineTo(9,-21);ctx.lineTo(60,-53);ctx.lineTo(-54,-58);ctx.closePath();
  ctx.fillStyle='#ffcc8075';ctx.fill();
  ctx.beginPath();ctx.moveTo(18,-15);ctx.lineTo(60,-37);ctx.lineTo(60,60);ctx.lineTo(-38,55);ctx.closePath();
  ctx.fillStyle='#190f08ad';ctx.fill();talus.push(cv)
 }
 for(let i=1;i<=118;i++){
  groveLeaves.push([hrand(i)*1760,hrand(i+121)*990,.24+hrand(i+355)**2,hrand(i+902)*6.28])
 }
 for(let j=0;j<8;j++)for(const side of [-1,1]){
  const path=[],seed=j*163+side*17;
  for(let i=0;i<=66;i++){
   const x=800+side*(10.9*i+hrand(seed+i)*5);
   const y=canyonLipAt(x)+17+8*j+6*Math.sin(i*.39+j)+10*hrand(seed+i*2);
   path.push({x,y,w:1.2+hrand(seed+5*i)**2*10,branch:hrand(seed+13*i)})
  }
  groveFaults.push({side,j,path})
 }
}
function drawSpire(c,o){
 const h=o.h+8,w=o.x<800?84:73,base=gy(o.x)+5;
 const hit=1-o.hp/CFG.map.kanyon.pillarHp;
 c.save();c.translate(o.x,base);
 rayV(c,0,-2,w*.8,'#121109',1,.23);
 const box=o.x<800?[101,18,476,1210]:[722,82,437,1145];
 drawFiltered(c,o.x<800?'spireL':'spireR',tempest.imgs.sutunlar,...box,-w/2,-h,w,h);
 for(let i=0;i<21;i++){
  const j=i+(o.x<800?0:27),u=hrand(j+19);
  shaleChip(c,j,(u-.5)*w*1.18,hrand(j+10)*6-6,6+18*hrand(j+15),j*.53,.92)
 }
 if(hit>0){
  for(let i=0;i<(hit>.62?3:1);i++){
   const y=-h*(.41+.175*i);
   const points=[[-16,y+4],[-7,y-4],[-4,y],[10,y-16],[18,y-19]];
   lineV(c,points,4.7,'#130f08');lineV(c,points,1.55,'#ffb42c');
   rayV(c,1,y,23,'#ff9610',.41,.43)
  }
  for(let i=0;i<9;i++)rockV(c,i,-35+9*i,-2,7+hrand(i)*11,i)
 }
 c.restore()
}
function crumbleSpire(o){
 const base=gy(o.x);groveSound('yarilma',.87,.50);
 flowFx(1.1,(c,k)=>{
  for(let i=0;i<28;i++){
   const z=hrand(i+55),t=k*1.1,dx=(hrand(i+22)-.5)*242*t;
   const y=base-z*o.h-(47+127*z)*t+590*t*t;
   rockV(c,i,o.x+dx,Math.min(base-5,y),9+23*hrand(21*i),i+t*7,1-softV((k-.57)/.43))
  }
  volumeTileV(c,'kil',k,o.x,base,263,195,.72)
 })
}
function driftDust(c,i,x,y,w,h,r,a){
 if(a<=.006)return;
 c.save();c.translate(x,y);c.rotate(r);c.globalAlpha=unitV(a);
 c.drawImage((Math.max(w,h)*DPR*K<=112?powderSmall:powderTiles)[i%4],-w/2,-h/2,w,h);c.restore()
}
function shaleChip(c,i,x,y,r,angle,a){
 if(a<.01||y>878)return;
 c.save();c.globalAlpha=unitV(a);c.translate(x,y);c.rotate(angle);
 c.drawImage(talus[i%14],-r*.5,-r*.5,r,r);c.restore()
}
function fallingGrove(c){
 const g=groveV,a=g.age;
 const warning=g.warning,pre=g.clock-(g.shed??-20);
 if(a<0&&pre>2.3&&(warning<.1||warning>=3.6))return;
 c.save();c.beginPath();c.moveTo(0,0);c.lineTo(1600,0);
 for(const [x,y] of canyonLip)c.lineTo(x,y);
 c.closePath();c.clip();c.scale(1600/1672,900/941);
 if(!gentle){
  // Pebbles spill over the seam in small runs before the mass moves.
  const clock=warning>0?warning:pre;
  for(let i=0;i<54;i++){
   const r=hrand(i*13),s=hrand(i+105),t=clock-s*(warning>0?2.19:.68);
   if(t<0||t>1.34)continue;
   const x=(warning>0?1368:1113)-r*135;
   const y=(warning>0?312:458)+r*97;
   const k=1-softV((t-.75)/.59);
   shaleChip(c,i,x-112*t-79*t*t,y+42*t+337*t*t,2+9*hrand(i+1)**3,i+5*t,k);
   if(i%7===0)driftDust(c,3,x-87*t,y+80*t,76+91*t,54+75*t,-.6,.26*softV(7*t)*k)
  }
 }
 if(a>=0&&a<4.85){
  const strength=g.level===0?1:.78;
  // Fine dust streams down the cut before the rock reaches the floor.
  for(let i=0;i<20;i++){
   const u=hrand(i*84+1),k=(a-u*.37-i*.026)/2.51;
   if(k<=0||k>=1)continue;
   const x=1473-339*u-255*k,y=191+287*u+364*k*k;
   const r=53+174*k+42*hrand(37+i);
   driftDust(c,i,x,y,r,r*1.38,.34,.49*softV(7*k)*(1-softV((k-.33)/.67)))
  }
  if(!gentle){
   for(const b of rockSlabs)if(b.stage===g.level)slabMotion(c,b,a,softV(a/.16));
   // Grit sheared off the bottom edge trails the moving blocks.
   if(!g.level)for(let i=0;i<12;i++){
    const u=hrand(41*i+13),t=a-.24-.44*hrand(17*i+11);
    if(t<=0||t>1.25)continue;
    const r=96+138*t;
    driftDust(c,i,1014+367*u-108*t,619-212*u+259*t*t,r*1.36,r,-.63,
      .58*softV(t/.38)*(1-softV((t-.72)/.53)))
   }
   // Boulder spray and sand share gravity, differing release time and
   // restitution. Farther stones are slower and smaller in projection.
   for(let i=0;i<315;i++){
    const j=i+413*g.level,h=hrand(j+17),z=hrand(7*j+5),k=hrand(15*j+2);
    const t=a-1.32*z*z-.19*h;
    if(t<0||t>2.16)continue;
    const side=i%3===0,px=(side?1120:1427)-h*(side?188:325),py=(side?394:276)+207*h;
    const size=1.7+hrand(j+759)**5*(i%9===0?74:21);
    const vx=(side?-160:-62)+119*(k-.52);
    const x=px+vx*t-39*t*t;
    const v0=67-179*hrand(j*23),gravity=234+154*k;
    const y=py+t*(v0+gravity*t);
    const opacity=softV(t/.08)*(1-softV((y-749)/110));
    if(size<5){
     const dx=(k-.5)*size;
     c.globalAlpha=opacity*.78;c.fillStyle=i%4?'#432e21':'#dec19a';
     c.beginPath();c.moveTo(x+dx,y-size*.63);c.lineTo(x+size*.48,y);
     c.lineTo(x-dx,y+size*.76);c.lineTo(x-size*.42,y+size*.12);c.fill();c.globalAlpha=1
    }else shaleChip(c,i,x,y,size,t*(5.1*k-2.86)+i*.73,opacity)
   }
  }
  // The ascending billows are born at different heights along the foot
  // of the fault. Keep the air between the ramparts open.
  for(let i=0;i<24;i++){
   const u=hrand(i*61+5),v=hrand(i*13+18),k=(a-.34-1.24*v)/3.12;
   if(k<=0||k>=1)continue;
   const front=i>15,lift=1-(1-k)**3,r=(front?175:232)+u*106;
   const x=794+531*u-(front?115:187)*k;
   const y=861-56*v-((front?84:159)+hrand(i*52)*93)*lift;
   const radius=r*(.30+lift*.88+.55*k);
   const fade=softV(k/.22)*(1-softV((k-.32)/.68));
   driftDust(c,i,x,y,radius,radius*(.79+.33*v),(.5-u)*.37+k*(v-.56)*.62,fade*strength*(front?.74:.71))
  }
 }
 c.restore()
}
function canyonLandscape(c){
 const g=groveV,a=g.age;
 fallingGrove(c);
 if(!gentle){
  // Birds clear the valley before the slip.
  const k=g.warning>0?g.warning/3.18:((g.clock+2.2)%19)/8;
  if(k<1&&g.level===0){
   c.save();c.strokeStyle='#222525';c.lineWidth=1.72;
   for(let i=1;i<=12;i++){
    const x=286+678*k+hrand(i)*142,y=412-226*k-73*hrand(i+12)+21*Math.sin(4*k+i*.36);
    const size=(3+hrand(i*8)*5)*(1-.49*k),wing=Math.sin(g.clock*11+i*2)*size*.52;
    c.globalAlpha=.89*softV(k*8)*(1-softV((k-.66)/.31));
    c.beginPath();c.moveTo(x-size,y-wing);c.quadraticCurveTo(x-size*.41,y-3,x,y);
    c.quadraticCurveTo(x+size*.41,y-3,x+size,y-wing);c.stroke()
   }
   c.restore()
  }
 }
 // Completed faults are baked into a narrow strip once, even in long matches.
 if(g.level>0){
  if(!g.scars){
   const strip=document.createElement('canvas');strip.width=1600;strip.height=152;
   g.scars=strip.getContext('2d');g.scars.translate(0,-748);g.baked=0
  }
  while(g.baked<Math.min(g.level,8)){
   for(const f of groveFaults)if(f.j===g.baked)renderFault(g.scars,f,1,false,0);
   g.baked++
  }
  c.drawImage(g.scars.canvas,0,748)
 }
 const reach=unitV((a-1.13)/.92);
 if(reach)for(const f of groveFaults)if(f.j===g.level%8)renderFault(c,f,reach,true,a)
}
function renderFault(c,f,reach,active,a){
  const n=Math.floor(66*reach),p=f.path;
  c.save();
  if(active)c.globalAlpha=1-softV((a-4.86)/1.63);
  for(let i=1;i<=n;i++){
   const v=p[i],b=p[i-1],w=v.w/(1+.18*f.j);
   const z=v.branch,s=f.side,half=w*.43,prev=b.w*.43/(1+.18*f.j);
   const mx=(b.x+v.x)*.5+(z-.5)*8,my=(b.y+v.y)*.5+5*Math.sin(i*4.77+f.j);
   const lip=[[b.x,b.y-prev],[mx,my-half*.59],[v.x,v.y-half]];
   lineV(c,lip,1.6,z>.54?'#c49a63ad':'#564936a0');
   c.beginPath();
   for(const [x,y] of lip)c.lineTo(x,y);
   c.lineTo(v.x,v.y+half);c.lineTo(mx-s*2,my+prev*.9);c.lineTo(b.x,b.y+prev);
   c.closePath();c.fillStyle='#150e09ca';c.fill();
   if(z>.76){
    shaleChip(c,i+f.j,v.x+s*6,v.y-4,w+3,z*5,.62*(active?1-softV((a-4.86)/1.63):1));
    const length=14+47*(z-.74)*3.5,lean=length*(z-.92)*3.5;
    const bend=v.x+lean*.4-s*(3+w);
    c.beginPath();c.moveTo(v.x-2,v.y);c.lineTo(bend,v.y+length*.38);
    c.lineTo(bend+s*6,v.y+length*.49);c.lineTo(v.x+lean,v.y+length);
    c.lineTo(bend+s*6+2,v.y+length*.49);c.lineTo(bend+3,v.y+length*.38);c.lineTo(v.x+2,v.y);c.fill()
   }
   if(active&&i>n-11&&a<2.6){
    c.save();c.globalAlpha*=softV((i+11-n)/11)*(1-softV((a-2.03)/.5));
    lineV(c,lip,1.8,'#ffce72');c.restore()
   }
  }
  if(active&&a<2.6){
   const v=p[n];rayV(c,v.x,v.y,102,'#ffaf41',.66*(1-softV((a-2.03)/.57)),.61)
  }
  c.restore()
}
function canyonFront(c){
 const g=groveV,a=g.age;
 if(a>1.1&&a<4.04){
  for(let i=0;i<30;i++){
   const side=i%2?1:-1,x=800+side*(i*23+48);
   const seed=hrand(i*106+7);
   const k=(a-1.15-i*.029)/(.49+.53*seed);
   if(k<0||k>=1)continue;
   driftDust(c,i,x+side*k*37,gy(x)-k*48,94+71*seed,34+98*seed,side*.13,.54*softV(5*k)*(1-softV((k-.28)/.68)));
   for(let j=1;j<=4;j++){
    const v=hrand(29*i+j);
    shaleChip(c,i+j,x+side*(23+115*v)*k,gy(x)-k*(244+331*v-719*k),5+14*v,k*6+j,1-softV((k-.34)/.47))
   }
  }
  for(const x of [110,1490]){
   const k=(a-2.05)/1.89;
   if(k>0&&k<1)for(let j=0;j<5;j++){
    const q=unitV(k-.037*j),s=1-(1-q)**3;
    driftDust(c,j,x+(j-2)*(32+41*s),795-(28+36*hrand(j+6))*s,108+129*s,77+(67+42*hrand(j))*s,.2*(j-2),.55*softV(q*7)*(1-softV((q-.24)/.57)))
   }
   if(k>0&&k<.93)for(let i=1;i<29;i++){
    const v=hrand(i+x),dx=(hrand(i*23+x)-.5)*(119+302*k);
    const y=759-217*v+810*k*k-93*k;
    if(y<783)shaleChip(c,i,x+dx,y,4+16*hrand(i+45),i+k*6,1-k)
   }
  }
 }
 if(gentle)return;
 c.save();
 for(let i=0;i<groveLeaves.length;i++){
  const [x,y,z,phase]=groveLeaves[i],t=g.clock;
  const xx=(x+(109*g.wind+29*Math.sin(t+phase))*z)%1760-80;
  const yy=(y+(51*t+42*g.wind+29*Math.cos(t*.71+phase))*z)%990-56;
  if(i>46||xx>765)continue;
  c.globalAlpha=(.27+.31*z)*(1-softV((xx-390)/375));
  c.fillStyle=i%3?'#e7a134':'#ffdc7a';
  c.beginPath();c.ellipse(xx,yy,2.24*z,.28+.9*z*Math.abs(Math.sin(t*3+phase)),phase+t*1.9,0,tauV);c.fill()
 }
 c.restore()
}
