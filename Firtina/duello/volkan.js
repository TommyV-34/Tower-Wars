// Local effects range. A preview owns only its camera, audio and weather.
const volcanoButton=$('#trialVolcano'),volcanoDelay=9.8;
let lastBlastTurn=0;
let calderaTake=0,ashTail=-10;
// Fixed-size ballistic trail storage shared by successive eruptions.
const wakeBuffers=[Array.from({length:57},()=>({})),Array.from({length:79},()=>({}))];
const ventV={x:550,y:274};
function openCaldera(preview){
 const delay=preview?volcanoDelay:.48;
 const variant=calderaTake++%3;
 const impacts=D().P.map((p,s)=>({
  x:XS(s,111),y:550+(p.castle/p.cmax<=.35?48:p.castle/p.cmax<=.7?20:0),
  launch:.19+.085*s,hit:1.97+.17*s,seed:183+212*s+97*variant,variant
 }));
 for(const b of impacts)seedWake(b);
 eruptionV={variant,t:0,delay,preview,impacts,age:-delay,initial:ashHeat,phase:0};
 volcanoButton?.setAttribute('aria-pressed','true');
 volcanoButton?.setAttribute('aria-label','Volkan önizlemesini durdur');
 bar()
}
function closeCaldera(){
 if(eruptionV.preview)ashTail=-10;
 ashHeat=eruptionV.initial;eruptionV=null;
 volcanoButton?.setAttribute('aria-pressed','false');
 volcanoButton?.setAttribute('aria-label','Kül Vadisi’nin dört aşamasını izle');
 bar()
}
if(volcanoButton)volcanoButton.onclick=()=>{
 if(paused||S?.map!=='kul'||!S.range)return;
 if(eruptionV){stopCalderaAudio();closeCaldera();return}
 if(busy()||drag||pmode)return;
 audio();hideLp();closePop();openCaldera(true)
};
function tickVolcano(d,dt){
 const progress=unitV((d.turnNo-1)/(CFG.live.after-1));
 if(!eruptionV){
  ashHeat+=(progress-ashHeat)*Math.min(1,dt*2.4);
  if(d===S&&d.range&&liveIndex(d)>=0&&d.turnNo!==lastBlastTurn&&
     !busy()&&!drag&&!pmode&&d.P[1].castle>0){
   lastBlastTurn=d.turnNo;openCaldera(false)
  }
 }
 const e=eruptionV;
 if(e){
  e.t+=dt;e.age=e.t-e.delay;
  if(e.preview)ashHeat=e.initial+(1-e.initial)*softV((e.t-1.1)/8.1)*(1-softV((e.age-3.82)/1.55));
  if(!e.rising&&e.age>=-2.35){
   e.rising=true;
   cue('kul','pressure',.176,-.22,{rate:1,offset:Math.max(0,2.35+e.age)})
  }
  if(e.age>=0&&e.phase===0){
   e.phase=1;
   ashTail=myth.clock;
   e.rock=nextTake('meteor');e.pass=nextTake('pass');
   cue('kul','vent'+nextTake('vent'),.43,-.24,{dip:.43});
   if(!gentle)shake=Math.max(shake,6)
  }
  for(const [s,b] of e.impacts.entries()){
   if(!b.heard&&e.age>=b.hit-.94){
    b.heard=true;
    const sound=['pass','pass1','pass2'][(e.pass+s)%3];
    cue('kul',sound,.177,-.22,{to:s?.74:-.74,travel:.93,rate:s?.96:1.04})
   }
   if(e.age<b.hit||e.phase!==1+s)continue;
   e.phase++;impactSide(s);
   cue('kul','block'+((e.rock+s)%3),.333,s?.69:-.67,{dip:.24});
   if(s)cue('kul','cinder',.12,.52,{to:-.45,travel:1.64,delay:.21});
   if(!gentle)shake=Math.max(shake,10)
  }
  if(e.age>(e.preview?5.4:3.92))closeCaldera()
 }
 calderaBed()
}

// Use the existing basalt and lava recordings in the unlocked Effects bus.
let rumbleV=null,rumbleBuffer=null;
const ashVoices=new Set();
function calderaSound(key,rate,gain,index=0,loop=false){
 if(soundDirty||!AC||!GS||muted||paused||document.hidden||AC.state!=='running'||musWant()!=='kul')return;
 const buf=SBUF[key]?.[index]||SBUF[key]?.[0];if(!buf)return;
 const n=AC.createBufferSource(),g=AC.createGain();
 if(loop&&!rumbleBuffer)rumbleBuffer=ridgeLoop(buf,.62);
 n.buffer=loop?rumbleBuffer:buf;n.loop=loop;n.playbackRate.value=rate;
 g.gain.value=gain*.505;n.connect(g);g.connect(GS);
 ashVoices.add(n);
 n.onended=()=>{ashVoices.delete(n);n.disconnect();g.disconnect()};
 startVoice(key,n);return {n,g}
}
function stopCalderaAudio(){
 for(const n of ashVoices){n.disconnect();n.stop()}
 ashVoices.clear();rumbleV=null;releaseMusic('kul')
}
function calderaBed(){
 if(!rumbleV)rumbleV=calderaSound('sky_kul',.66,0,0,true);
 if(!rumbleV||AC.currentTime<(rumbleV.next||0))return;
 const t=AC.currentTime;rumbleV.next=t+.13;
 const scale=VOL.m?Math.min(1,(VOL.m/VOL.s)**2):1;
 rumbleV.g.gain.setTargetAtTime((.019+.022*ashHeat**2)*scale,t,.2);
 rumbleV.n.playbackRate.setTargetAtTime(.64+.19*ashHeat,t,.43)
}
function volcanicLight(s){
 const ambient=.036+ashHeat*(.19+.036*Math.sin(3.81*myth.clock+s));
 if(!eruptionV)return ambient;
 const a=eruptionV.age-eruptionV.impacts[s].hit;
 return Math.min(1,ambient+.74*Math.exp(-Math.abs(a)*(a<0?6:3))+.24*Math.exp(-Math.abs(eruptionV.age)*4))
}
function volcanicRecoil(c,s){
 const t=eruptionV.age-eruptionV.impacts[s].hit;if(t<0||t>.66)return;
 const f=Math.exp(-8*t)*Math.sin(t*27);
 c.translate((s?1:-1)*f*6,0);c.scale(1+f*.035,1-f*.078)
}

// Curves use the original 1672 x 941 composition, not CSS pixels.
// A fixed, registered piece of the painted face. Separate the eye from the
// stone so the cracks warm first and the eyelid fills from the inside outward.
let basaltFace;
function kingLayers(){
 if(basaltFace)return basaltFace;
 const make=()=>{
  const cv=document.createElement('canvas');cv.width=294;cv.height=245;
  return cv.getContext('2d')
 };
 const portrait=make(),socket=make(),img=tempest.imgs.oracle;
 const sx=img.naturalWidth/1672,sy=img.naturalHeight/941;
 portrait.drawImage(img,198*sx,216*sy,294*sx,245*sy,0,0,294,245);
 const mask=(g,x,y,a,b,start,op)=>{
  g.save();g.globalCompositeOperation=op;g.translate(x,y);g.rotate(-.24);g.scale(a,b);
  const grad=g.createRadialGradient(0,0,0,0,0,1);
  grad.addColorStop(start,'#fff');grad.addColorStop(1,'#fff0');
  g.fillStyle=grad;g.fillRect(-4,-20,8,40);g.restore()
 };
 mask(portrait,145,123,138,118,.55,'destination-in');
 socket.drawImage(portrait.canvas,0,0);
 mask(socket,158,116,39,22,.72,'destination-in');
 mask(portrait,158,116,39,22,.72,'destination-out');
 return basaltFace={stone:portrait.canvas,eye:socket.canvas}
}
function wakeKing(c,t,h){
 if(h<.28)return;
 const {stone,eye}=kingLayers(),wake=softV((h-.28)/.51);
 const open=softV((h-.7)/.25),pulse=.84+.11*Math.sin(t*3)+.05*Math.cos(t*8);
 const blast=eruptionV?Math.max(0,1-Math.abs(eruptionV.age-.15)*1.32):0;
 c.save();
 c.globalAlpha=wake;c.drawImage(stone,198,216);
 c.globalAlpha=open;c.drawImage(eye,198,216);
 c.globalCompositeOperation='lighter';c.globalAlpha=1;
 for(const [x,y,r,k] of [[277,339,37,.27],[343,382,37,.38],[384,374,29,.46],[331,404,22,.55]]){
  rayV(c,x,y,r,'#ff4209',softV((h-k)*4)*(.18*pulse+.15*blast))
 }
 for(const x of [124,454,796,1289,1512])rayV(c,x,x===796?863:828,112,'#ec3b0b',.22*wake,.19);
 c.translate(356,332);c.rotate(-.249);
 rayV(c,0,0,55,'#ff5211',open*pulse*.23,.52);
 rayV(c,0,0,21,'#ffac38',open*(.3*pulse+.41*blast),.26);
 c.restore()
}

// Project a hanging strip, integrating fixed-length links from its pinned edge.
// Lateral and depth bending both shorten the visible vertical span.
function ruinSilk(c,x,y,w,len,t,s){
 const rows=spareFx()?10:18,mesh=[],step=len/rows;
 const gust=.29+.18*Math.sin(t*1.74+s)+.11*Math.sin(t*3.3+s*2)+.2*ashHeat;
 for(let j=0;j<=rows;j++){
  const v=j/rows,wave=4.2*t-7*v+s,dx=-gust*v+v*.39*Math.sin(wave);
  const dz=.43*v*Math.cos(wave),prev=mesh[j-1];
  const X=prev?prev.x+step*dx:x,Y=prev?prev.y+step*Math.sqrt(Math.max(.05,1-dx*dx-dz*dz)):y;
  mesh.push({x:X,y:Y,wave,v})
 }
 const point=(row,u)=>{
  const {x,y,wave,v}=mesh[row];
  return [x+(u-.5)*w*(1-.11*v)+v*2.5*Math.cos(9*u+wave),
   y+w*(.13*Math.sin(Math.PI*u)-.16*u)+v*4*Math.sin(6*u+wave)]
 };
 c.save();c.lineJoin='round';
 for(let i=0;i<9;i++){
  const a=i/9,b=(i+1)/9,n=rows-Math.floor(hrand(i+s*39)*rows*.18);
  const p=[],q=[];
  for(let j=0;j<=n;j++){p.push(point(j,a));q.push(point(j,b))}
  c.beginPath();c.moveTo(...p[0]);for(const pt of p)c.lineTo(...pt);
  for(const pt of q.reverse())c.lineTo(...pt);
  c.closePath();
  const glint=.48+.33*Math.sin(i*1.5+s)+.14*Math.sin(i+3*t);
  c.fillStyle='rgb('+Math.round(82+glint*92)+','+Math.round(22+glint*26)+',29)';
  c.strokeStyle=c.fillStyle;c.lineWidth=.82;c.fill();c.stroke();
  if(i===0||i===8)lineV(c,i?q:p,1.2,'#e4a054ac')
 }
 const at=(v,u)=>point(Math.round(v*rows),u);
 lineV(c,[at(.18,.5),at(.34,.77),at(.52,.5),at(.34,.23),at(.18,.5)],1.7,'#efb95eb0');
 lineV(c,[at(.23,.5),at(.41,.5)],2.1,'#e9ad609e');
 lineV(c,[[x-w*.68,y+2],[x+w*.68,y-w*.15]],2.2,'#5b3624');
 c.restore()
}
// The ruins stay quiet. Heat and moving ash build only along the existing lava beds.
function ashLandscape(c){
 const t=gentle?0:myth.clock,h=ashHeat;
 c.save();c.scale(1600/1672,900/941);
 if(tempest.fallback){
  c.fillStyle='rgba(110,23,4,'+(.45*h)+')';c.fillRect(0,0,1672,941);
  rayV(c,1139,82,83,'#ff3b09',h*.49)
 }
 ruinSilk(c,1398,286,53,81,t,.5);
 ruinSilk(c,1432,350,31,105,t,1);
 ruinSilk(c,1621,237,35,129,t,2);
 wakeKing(c,t,h);
 const elapsed=myth.clock-ashTail;
 if(!gentle&&elapsed>1&&elapsed<8)for(let i=0;i<7;i++){
  const q=(elapsed-1-.31*i)/4.65;
  if(q<=0||q>=1)continue;
  const size=74+192*q;
  plumeV(c,1,569-q*152+hrand(i)*63,258-175*q,size,size*.74,-.19+q*.6,.28*Math.sin(Math.PI*q),i%2)
 }
 c.restore();
 if(eruptionV){
  ridgeEjecta(c,eruptionV.age);
  for(const b of eruptionV.impacts)bombWake(c,b,eruptionV.age)
 }
}
// Draw from the isolated ash, torn fire and liquid ejecta cells. Prepare
// smaller mip levels once so long trails don't repeatedly resample 627px art.
let plumeTiles;
function preparePlumes(){
 if(plumeTiles)return;
  const img=tempest.imgs.puskuru;
  plumeTiles=Array.from({length:5},(_,cell)=>[112,336].map(n=>{
   const j=cell===4?2:cell;
   const cv=document.createElement('canvas');cv.width=cv.height=n;
   const g=cv.getContext('2d');g.imageSmoothingQuality='high';
   g.drawImage(img,(j%2)*627+2,(j>>1)*627+2,623,623,0,0,n,n);
   // Split emissive filaments from the cooler soot. Light accumulates in a
   // separate pass so overlapping pockets of ash never bleach the plume.
   if(j===1||j===2){
    const buffer=g.getImageData(0,0,n,n),d=buffer.data;
    for(let i=0;i<d.length;i+=4){
     const ember=softV((d[i]-d[i+2]-80)/115);
     if(cell===4){
      d[i+3]*=ember;d[i+1]*=.74;d[i+2]*=.51
     }else{
      d[i]*=.64+.34*ember;d[i+1]*=.58+.44*ember;d[i+2]*=.6+.18*ember
     }
    }
    g.putImageData(buffer,0,0)
   }
   return cv
  }))
}
function plumeV(c,i,x,y,w,h,angle,alpha,flip=false){
 if(alpha<.009||w<1||h<1)return;
 c.save();c.globalAlpha*=unitV(alpha);
 c.translate(x,y);if(angle)c.rotate(angle);if(flip)c.scale(-1,1);
 c.drawImage(plumeTiles[i][Math.max(w,h)>126?1:0],-w/2,-h/2,w,h);
 c.restore()
}
// A registered patch for devices without WebGL. Keep the screen-space
// position of the cliff exactly the same as the full shader path.
let stillRidge;
function ridgeFallback(c,t){
 if(!stillRidge){
  const plate=document.createElement('canvas'),g=plate.getContext('2d');
  plate.width=500;plate.height=430;
  const img=tempest.imgs.oracle;
  g.drawImage(img,324,0,500,430,0,0,500,430);
  g.globalCompositeOperation='destination-in';
  g.scale(232,306);
  const v=g.createRadialGradient(1.08,.36,0,1.08,.36,1);
  v.addColorStop(.48,'#fff');v.addColorStop(1,'#fff0');
  g.fillStyle=v;g.fillRect(0,0,3,2);
  stillRidge=plate
 }
 c.save();c.scale(1600/1672,900/941);
 c.globalAlpha=softV(t*2.4)*softV((3.8-t)*.84);
 c.drawImage(stillRidge,324,0);c.restore()
}
// Small material thrown out from behind the rim. Particle velocities form
// jets, with separate cooling times and perspective for each fragment.
const ejectaV=Array.from({length:314},(_,i)=>{
 const group=i%29,k=group*17+456,z=i*13+67;
 const spread=hrand(k)-.5;
 const speed=1-.4*Math.abs(spread)+.2*hrand(z);
 return {
  start:hrand(k+1)*2.04+.16*hrand(z+1),
  x:(hrand(z+2)-.5)*19,depth:.92+.14*hrand(z+3),
  vx:spread*569+(hrand(z+4)-.5)*56,vy:(375+hrand(k+3)*216)*speed,
  vz:(hrand(z+5)-.38)*.32,r:.45+1.89*hrand(z+6)**4,
  hot:.36+.54*hrand(z+7),tail:.009+.048*hrand(z+8)**3
 }
});
function ridgeEjecta(c,t){
 if(t<=0||t>3.9)return;
 if(tempest.fallback)ridgeFallback(c,t);
 if(gentle)return;
 const {x,y}=ventV;
 c.save();c.lineCap='round';
 for(let i=0;i<ejectaV.length;i+=spareFx()?3:1){
  const p=ejectaV[i],age=t-p.start;
  if(age<=0||age>1.72)continue;
  const depth=p.depth+p.vz*age,dx=(p.x+p.vx*age)/depth;
  const height=(p.vy-361*age)*age/depth;
  const clear=height+.16*dx-2;
  if(clear<0||height>290)continue;
  const flux=softV(1-age/p.hot);
  const alpha=softV(clear/12)*softV((3.86-t)*2.56)*(.42+.56*flux);
  const r=p.r/depth,px=x+dx,py=y-height,tail=Math.min(age,p.tail);
  const back=age-tail,Z=p.depth+p.vz*back;
  const tx=x+(p.x+back*p.vx)/Z,ty=y-back*(p.vy-361*back)/Z;
  c.globalAlpha=alpha*(.13+.58*flux);
  c.beginPath();c.moveTo(tx,ty);
  c.quadraticCurveTo((px+tx)*.5,(py+ty)*.5-180*tail*tail/depth,px,py);
  c.strokeStyle=flux>.6?'#ff981d':flux>.14?'#f04909':'#411d13';
  c.lineWidth=.41+r*.53;c.stroke();
  c.globalAlpha=alpha;
  if(flux>.13)rayV(c,px,py,r*2.86,'#ff3c02',flux*.57);
  discV(c,px,py,r*.63,flux>.7?'#ffd27a':flux>.26?'#ff8424':flux>.08?'#d43b07':'#3d2119')
 }
 c.restore()
}

// Perspective projection of a parabolic flight from the distant crater.
function bombPosition(b,u){
 const depth=1+.85*(1-u);
 const x=(ventV.x*1.85*(1-u)+b.x*u)/depth+37*Math.cos(b.seed)*u*(1-u);
 const y=(ventV.y*1.85*(1-u)+b.y*u-4*b.arc*u*(1-u))/depth;
 return [x,y,(18+u*37)/depth]
}
// Resample at fixed flight times. A particle stays in the air after its
// boulder hits, and the hot filament cools sooner than the soot around it.
function seedWake(b){
 b.arc=(b.x<800?323:348)+18*Math.sin(b.seed*.25);
 const n=b.x<800?56:78;
 b.wake=wakeBuffers[b.x<800?0:1];
 for(let i=0;i<=n;i++){
  const u=i/n,[x,y,r]=bombPosition(b,u),[px,py]=bombPosition(b,u-.01);
  const j=b.seed+5*i;
  Object.assign(b.wake[i],{x,y,r,dir:Math.atan2(y-py,x-px),time:b.launch+(b.hit-b.launch)*u,
   life:1.18+.72*(1-u)+hrand(j)*.34,roll:hrand(j+1)-.5,z:hrand(j+2),
   drift:hrand(j+3)-.5,w:hrand(j+4),u})
 }
}
function bombWake(c,b,t){
 if(t<b.launch||t>b.hit+1.74)return;
 const sparse=spareFx(),step=sparse?2:1;
 for(let i=0;i<b.wake.length;i+=step){
  const p=b.wake[i],a=t-p.time;if(a<0)break;
  const f=a/p.life;if(f>=1)continue;
  const curl=i*.47+b.seed+2.83*a,turn=Math.sin(curl);
  const drag=turn*13+Math.sin(i*.154+a*3.1)*9;
  const x=p.x+a*(p.drift*23-12)+drag*f;
  const y=p.y-a*(11+p.z*9)-f*f*22+p.roll*19*a+Math.cos(curl)*11*softV(a*2.5);
  const w=(p.r*(1.16+.84*p.w)+Math.sqrt(a)*(14+28*p.z))*(1+.21*turn);
  const origin=softV((p.u-.11)*4.6);
  const life=softV((1-f)*1.67)*softV(a*6)*origin;
  const heat=softV((.8-f)*1.49)*softV(a*27)*origin;
  const twist=p.dir-.68+p.roll*(.74+f)+turn*.21;
  if(i%2===0){
   const size=w*(.72+p.z*.41);
   plumeV(c,1,x,y,size*1.39,size*.95,p.roll*(.64+f*1.6),life*(.56+.27*p.w),i%4===0);
  }
  if(heat>.01){
   const width=(sparse?1.44:1.23)*w;
   plumeV(c,2,x,y,width,width*(.51+.21*p.w),twist,heat*(sparse?.8:.58));
   if(a<.37)rayV(c,x,y,w*.53,'#ff4604',.48*softV(1-a/.37))
  }
  if(!gentle&&a<.87&&heat>.01){
   const dx=x+(p.drift*147+36)*a,dy=y+a*(p.roll*244+115*a);
   rayV(c,dx,dy,7,'#ff4c04',heat*.68);
   c.globalAlpha=heat;discV(c,dx,dy,.48+p.z*1.07,p.w>.36?'#ffb454':'#372121');c.globalAlpha=1
  }
 }
 // Longitudinal flame strips lie along the tangent of the ballistic arc.
 c.save();c.globalCompositeOperation='lighter';
 for(let i=b.wake.length-1;i>=0;i-=step){
  const p=b.wake[i],a=t-p.time;
  if(a<0)continue;
  if(a>.74)break;
  const intensity=softV(1-a/.74)*softV(a*29)*(.39+.65*p.z);
  const length=p.r*(2.8+1.5*p.w);
  const eddy=Math.sin(i*.58+b.seed+3.4*a);
  plumeV(c,4,p.x,p.y-a*21+eddy*a*19,length,length*(.44+.09*eddy),p.dir-.59+p.roll*.32+eddy*.08,intensity*(sparse?.78:.41))
 }
 c.restore()
}
function glowingBomb(c,b,t){
 const u=(t-b.launch)/(b.hit-b.launch);
 if(u<=0||u>=1)return;
 const [x,y,r]=bombPosition(b,u),[px,py]=bombPosition(b,u-.01);
 const dir=Math.atan2(y-py,x-px),right=b.x>800;
 const frame=(Math.floor((t-b.launch)*19.2)+(right?10:15))%32+(right?32:0);
 const size=r*2.39;
 c.save();
 c.globalAlpha=softV((u-.042)*4.8);
 rayV(c,x,y,r*2.1,'#ff5f04',.84);
 // Trailing spall retains the velocity at detachment and falls behind in drag.
 if(!gentle)for(let i=0;i<12;i++){
  const j=b.seed+i*101,v=.28+.60*hrand(j),a=u-v;
  if(a<=0||a>.32)continue;
  const [sx,sy]=bombPosition(b,v+a*(1-a*1.24));
  const X=sx+(hrand(j+1)-.5)*a*608,Y=sy+a*(a*706-193*hrand(j+2)),w=(7+19*hrand(j+8))*u;
  c.save();c.translate(X,Y);c.rotate(j+8*a);c.globalAlpha*=softV((.32-a)/.13);
  c.drawImage(tempest.imgs.bazalt,144*(j%8),144*(i%8),144,144,-w/2,-w/2,w,w);c.restore()
 }
 c.translate(x,y);c.rotate(dir-Math.PI*.5);
 c.globalCompositeOperation='lighter';
 plumeV(c,3,0,-r*1.37,r*1.24,r*2.44,.1*Math.cos(17*t),.79,!right);
 c.globalCompositeOperation='source-over';
 c.save();c.rotate((right?-1:1)*u*(1.86+.43*b.variant)+.33*Math.sin(5.3*t+b.seed));
 c.drawImage(tempest.imgs.bazalt,(frame%8)*144,(frame>>3)*144,144,144,-size/2,-size/2,size,size);
 c.restore();
 c.globalCompositeOperation='lighter';
 rayV(c,0,r*.69,r*.71,'#ff5207',.92,.61);
 rayV(c,0,r*.78,r*.44,'#ffb733',.94,.32);
 c.restore()
}
function volcanicImpact(c,b,t){
 if(t<0||t>1.78)return;
 const {x,y,seed}=b,side=x<800?-1:1;
 const glare=Math.exp(-7*t),fade=softV((1.78-t)/.78),sparse=spareFx();
 c.save();
 // Jets shear outward from the contact point. After the flash, the hot
 // center breaks up and leaves rising ash and falling incandescent chips.
 rayV(c,x,gy(x),171,'#ff5905',.62*fade,.14);
 for(let i=0;i<9;i+=(sparse?2:1)){
  const a=t-.038*i;if(a<=0)continue;
  const spin=hrand(i+seed)-.5,k=hrand(i+seed+57);
  const w=(53+127*Math.sqrt(a))*(.66+.52*k);
  const X=x+(spin*202+side*31)*Math.sqrt(a)-a*a*18;
  const Y=y-(51+k*89)*a-58*Math.sqrt(a);
  plumeV(c,1,X,Y,w,w*.92,a*spin*2,softV(a*7)*fade*(.93-.43*a),i%3===0);
  plumeV(c,2,X,Y+8,w*1.19,w*.94,spin*3,softV((.93-a)*1.52)*.81*fade)
 }
 for(let j=0;j<5;j++){
  const a=t-.034*j;if(a<0||a>.69)continue;
  const angle=(j-2)*.92+side*.39;
  const h=(84+68*hrand(seed+j))*Math.sin(a*4.4);
  plumeV(c,3,x+Math.sin(angle)*h*.45,y-Math.cos(angle)*h*.45,h*.59,h,angle,softV((.59-a)*2.8)*.83,j%2===0)
 }
 c.globalCompositeOperation='lighter';
 for(let i=0;i<4;i++){
  const a=t-i*.058;if(a<0||a>.92)continue;
  const size=51+146*Math.sqrt(a);
  plumeV(c,4,x+side*34*a,y-a*64,size,size,a*2+seed+i*2.4,softV(1-a/.92)*.82)
 }
 rayV(c,x,y,172,'#ff6e14',glare*.89);
 rayV(c,x,y,81,'#ffbc4d',glare);
 c.globalCompositeOperation='source-over';
 if(!gentle){
  for(let j=0;j<(sparse?24:59);j++){
   const a=t-.126*hrand(seed+j);
   if(a<=0)continue;
   const vx=(hrand(j+seed+76)-.5)*659+side*36,vy=-334+hrand(j*11+seed)*460;
   const px=x+vx*a,py=y+vy*a+589*a*a,r=hrand(j+seed+8);
   const floor=gy(px);
   if(py>floor){
    if(vy+1178*a>0)rayV(c,px,floor,23,'#ff640a',softV(1-(py-floor)/99)*fade,.24);
    continue
   }
   const size=3+26*r**4;
   if(r>.62)plumeV(c,0,px,py,size,size,j+a*(4+9*r),fade);
   else lineV(c,[[px,py],[px-vx*.027,py-(vy+1178*a)*.027]],.62+r*2,'#ff943aca');
   rayV(c,px,py,5+size*.76,'#ff5506',.77*fade*Math.exp(-2*a))
  }
 }
 for(let i=0;i<3;i++){
  const k=t-.08*i;if(k<=0)continue;
  const X=x+(i-1)*53,Y=y+15+i*23;
  const strength=softV(k*8)*fade;
  plumeV(c,2,X,Y-k*16,71+23*Math.sin(k*9+i),76,-.99,strength*softV(1-k/1.33));
  plumeV(c,4,X,Y-k*23,86,68,-1.12,strength*.8);
  rayV(c,X,Y,59,'#ff5c06',strength*.59,.55)
 }
 c.restore()
}
function volcanicBombs(c){
 const e=eruptionV;
 for(const b of e.impacts){
  glowingBomb(c,b,e.age);
  volcanicImpact(c,b,e.age-b.hit)
 }
}
