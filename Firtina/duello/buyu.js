const myth={clock:0,birth:new Map(),wounds:[],ash:[],rifts:[],scars:[],zoom:1,focusX:0,lastObs:[],lastCores:[]};
function magicAge(type,id){return myth.clock-(myth.birth.get(type+id)??-20)}
function mythTick(d,dt){
 if(!d?.P||paused)return;
 myth.clock+=dt;
 if(d.range&&d.map==='firtina'&&!trialV)autoRidge(d);
 if(trialV)tickTrial(dt);
 if((sceneReady()||eruptionV)&&d.map==='kul')tickVolcano(d,dt);
 if((sceneReady()||surgeV)&&d.map==='buz')tickFjord(d,dt);
 if((sceneReady()||riftEvent)&&d.map==='kanyon')tickCanyon(d,dt);
 for(const o of myth.lastObs)if(!d.obs.some(b=>b.id===o.id)){
  if(o.k==='pillar'){if(sceneReady())crumbleSpire(o);continue}
  fractureWard(o.x,o.y);myth.birth.delete('skystone'+o.id)
 }
 myth.lastObs=d.obs;
 for(const co of myth.lastCores){
  const now=d.cores.find(x=>x.id===co.id);
  if(co.seal&&!now?.seal)fractureWard(co.x,co.y);
  if(!co.on&&now?.on)myth.birth.set('reborn'+co.id,myth.clock)
 }
 myth.lastCores=d.cores;
}
function fractureWard(x,y){
 cos.push({t:0,dur:.74,draw(c,k){
   for(let j=0;j<11;j++){
    const dx=(hrand(j+4)-.5)*178*k,dy=(j-5)*15-77*k+345*k*k;
    rockV(c,j,x+dx,y+dy,16+13*hrand(j),j+k*4,1-k)
   }
 }})
}
function magicSound(id){
 if(!AC||!GS||muted)return;
 const now=AC.currentTime;
 const score={
  devour:[[172,480,.38,.065],[492,93,.63,.06]],curtain:[[125,364,.47,.059],[363,260,.68,.029]],
  crimson:[[104,51,.95,.084],[217,82,1.2,.046]],quake:[[86,34,1.23,.13],[167,48,.62,.06]],
  skystone:[[95,140,.22,.076],[273,119,.51,.047]],seal:[[571,357,.36,.031],[847,533,.46,.024]]
 }[id];
 score.forEach(([a,b,r,g],i)=>tone(now+i*.18,a,b,g,r));
 rush(now,({devour:730,curtain:1890,crimson:501,quake:186,skystone:373,seal:1080})[id],.13,id==='quake'?1.45:.82)
}
function invoke(p,id,core,a,post){
 const target=1-p;
 if(polar(post.el[p]))return northCast(p,id,core,a,post);
 magicSound(id);
 if(id==='devour'&&core)consumeSpirit(p,core,mapEl(post));
 if(id==='seal'&&core){
  myth.birth.set('seal'+core.id,myth.clock);
  const {x,y}=core;
  cos.push({t:0,dur:.58,draw(c,k){
   const reach=1-softV(k*1.7);
   for(let j=0;j<4;j++){
    const angle=Math.PI*(.25+.5*j);
    c.save();c.translate(x,y);c.rotate(angle);
    for(let n=0;n<5;n++){
     const a=16+reach*(39+n*10)+n*5;
     const h=n%2?2:4;
     c.globalAlpha=1-softV((k-.32)*3);
     arcV(c,a,0,6,0,tauV,4.5,'#1d1d20',h);
     arcV(c,a,-.7,6,0,tauV,1.8,'#c9ad7d',h)
    }
    c.restore()
   }
   if(k>.46){
    const v=(k-.46)/.54;
    rayV(c,x,y,51,'#c4cd7b',.61*Math.sin(Math.PI*v));
    cindersV(c,x,y,46,55,v*.61,0,8)
   }
  }})
 }
 if(id==='skystone'){
  const ob=post.obs.filter(b=>b.k==='sky'&&b.o===p).at(-1);
  if(ob)myth.birth.set(id+ob.id,myth.clock)
 }
 if(id==='curtain')myth.birth.set(id+p,myth.clock);
 if(id==='crimson'){
  const burn=post.P[target].zburn.filter(b=>b.a===CFG.pw.crimson.dmg).at(-1);
  if(burn)myth.rifts.push({s:target,n:burn.t,t:myth.clock,last:myth.clock});
 }
 if(id==='quake')tectonic(p)
}
function consumeSpirit(p,core,el){
 const L=launchPt(p),side=p?-1:1;
 cos.push({t:0,dur:1.24,wallTime:true,draw(c,k){
  const grip=softV(k*4.6),open=1-softV((k-.17)/.22),r=(88+19*grip)*open;
  const end=softV((k-.64)/.18)*(1-softV((k-.83)/.17));
  c.save();
  rayV(c,core.x,core.y,r*1.44,'#e85622',grip*.59);
  if(r>0){
   c.save();c.globalAlpha*=1-grip;
   c.drawImage(coreTile(el),core.x-.435*r,core.y-r*.5,.87*r,r);
   c.restore();
   paintV(c,'vadi',2,core.x,core.y,.87*r,r,0,grip)
  }
  const count=gentle?5:QUAL.lv?25:13;
  for(let j=0;j<count;j++){
   const a=j*2.4,seed=hrand(3*j+6),u=(k-.11-.25*seed)/.53;
   if(u<=0||u>=1)continue;
   const v=softV(u),bend=Math.sin(v*Math.PI);
   const radius=(23+32*seed)*(1-v);
   const X=lerp(core.x,L.x,v)+radius*Math.sin(a+u*5)+side*bend*23;
   const Y=lerp(core.y,L.y,v)+radius*Math.cos(a+u*5)-bend*Math.min(126,core.y*.32);
   const ang=Math.atan2(L.y-core.y-115*Math.PI*Math.cos(v*Math.PI),L.x-core.x);
   const size=(.68+seed*.72)*(.6+Math.sin(u*Math.PI)*.53);
   c.save();c.translate(X,Y);c.rotate(ang);
   paintV(c,'blast',3,-29*size,0,90*size,17*size,0,.8*v);
   rockV(c,j,0,0,17*size,a+v*6,.92);
   rayV(c,0,0,21*size,v>.36?'#ff862d':'#84cdff',.74);
   c.restore()
  }
  // The burning heart is pulled into the loaded cup. Ash follows the arc.
  if(k>.19&&k<.81){
   const v=softV((k-.19)/.62),h=Math.min(126,core.y*.32);
   const x=lerp(core.x,L.x,v)+side*23*Math.sin(Math.PI*v);
   const y=lerp(core.y,L.y,v)-h*Math.sin(Math.PI*v);
   const a=Math.atan2(L.y-core.y-h*Math.PI*Math.cos(v*Math.PI),L.x-core.x);
   const l=Math.sin(v*Math.PI),size=(30+19*l)*softV((k-.19)*8)*softV((.81-k)*12);
   c.save();c.translate(x,y);c.rotate(a);
   rayV(c,0,0,size*1.9,'#ec5622',.64);
   paintV(c,'blast',3,-size*1.14,0,size*3.5,size*1.18,0,.97);
   paintV(c,'vadi',2,0,0,size*.9,size,k*7);
   c.restore()
  }
  if(end>0){
   rayV(c,L.x,L.y,118,'#fd6922',end*.78);
   flameV(c,L.x,L.y+12,81,127,k*2,dWind(),end);
   cindersV(c,L.x,L.y,56,112,k*2,dWind(),23)
  }
  c.restore()
 }})
}
function previewWard(c,d,t){
 const p=d.turn,z=SKY_ZONE,ready=pmode.x!=null;
 const left=Math.min(XS(p,z.min),XS(p,z.max)),width=z.max-z.min,top=z.ymin-80,height=z.ymax-z.ymin+160;
 c.save();c.translate(left,top);
 const fill=c.createLinearGradient(0,0,0,height);
 fill.addColorStop(0,'#71e8c62e');fill.addColorStop(.52,'#112f362b');fill.addColorStop(1,'#5ac89e41');
 c.fillStyle=fill;c.fillRect(0,0,width,height);
 c.strokeStyle='#12292ea3';c.lineWidth=4;c.strokeRect(0,0,width,height);
 c.strokeStyle='#bfebd792';c.lineWidth=1.6;c.strokeRect(0,0,width,height);
 for(let i=0;i<4;i++){
  c.save();c.translate(i&1?width:0,i&2?height:0);c.scale(i&1?-1:1,i&2?-1:1);
  lineV(c,[[0,28],[0,0],[28,0]],4,'#ffe3a3');c.restore()
 }
 c.restore();
 const q={k:'sky',o:p,x:pmode.x??XS(p,(z.min+z.max)/2),y:pmode.y??(z.ymin+z.ymax)/2};
 c.save();c.globalAlpha=ready?.87:.43;drawObs(c,q,null,t);c.restore()
}
function riftSky(c,s,P,t){
 for(const r of myth.rifts){
  if(r.s!==s||r.done)continue;
  const b=P.zburn.filter(b=>b.a===CFG.pw.crimson.dmg).at(-1);
  if((b?.t||0)!==r.n){
   r.n=b?.t||0;r.last=myth.clock;
   if(!b)r.end=myth.clock;
   if(AC&&!muted&&!paused)rush(AC.currentTime,264,.074,.67)
  }
  const age=myth.clock-r.t,u=myth.clock-r.last;
  if(r.end!=null&&u>1){r.done=true;continue}
  const env=softV(age*3.3)*(r.end!=null?softV((1-u)*2):1);
  const X=XS(s,225),Y=231,amp=u<1?.8+.2*Math.sin(u*4):.68;
  c.save();c.globalAlpha*=env*(drag||aimSet||pmode?.id==='crimson'?.45:1);
  rayV(c,X,Y,359,'#d51719',amp*.52,.64);
  paintV(c,'cast',2,X,Y,(320+Math.sin(t*3)*13)*env,146*env,.04*Math.cos(t*2),amp);
  rayV(c,X,Y-18,131,'#f23d14',.37,.31);
  for(let i=0;i<13;i++){
   const u=(t*.53+hrand(i*4))%1;
   discV(c,X+Math.sin(i*5)*113,Y+9+u*85,1.3+Math.sin(i),'#ffb558')
  }
  const tx=XS(s,106),ty=641+(P.castle/P.cmax<=.35?34:0);
  moltenRain(c,X,Y,tx,ty,t,u);
  c.restore()
 }
}
function drawObs(c,ob,st,t){
 if(ob.k==='pillar'&&sceneReady())return drawSpire(c,ob);
 if(ob.k!=='sky')return priorObs(c,ob,st,t);
 const r=obsRect(ob,st),ratio=(ob.hp??CFG.pw.skystone.hp)/CFG.pw.skystone.hp;
 const age=magicAge('skystone',ob.id),u=softV(age/.39);
 c.save();c.translate(r.x+r.w*.5,r.y+r.h*.5);
 rayV(c,0,0,57,'#18d297',.48+.12*Math.sin(t*4),1.91);
 if(age<.56)for(let j=0;j<14;j++){
  let a=j*2.4+u;rockV(c,j,(1-u)*98*Math.sin(a),Math.cos(a)*(177-117*u),36*(1-u),a)
 }
 paintV(c,'blast',4,0,0,69,168,0,.1+.9*u);
 for(let j=0;j<3;j++)if(ratio<1-j*.31){
  const y=-40+39*j;
  lineV(c,[[-27,y],[-10,y+9],[0,y+5],[7,y+12],[28,y-3]],4,'#171313');
  lineV(c,[[-27,y],[-10,y+9],[0,y+5],[7,y+12],[28,y-3]],1.7,'#7affb9')
 }
 for(let i=0;i<5;i++){
  const a=i*2.4+t*1.66;
  rockV(c,i,Math.sin(a)*39,Math.cos(a)*41,10-i,a,.91)
 }
 if(ob.hp!=null){c.fillStyle='#100f1f';c.fillRect(-36,-97,72,9);c.fillStyle='#95f1b1';c.fillRect(-34,-95,68*ratio,5)}
 c.restore()
}
function tectonic(p){
 myth.fault={at:myth.clock,p};
 const target=1-p;
 myth.birth.set('quake'+target,myth.clock);
 cos.push({t:0,dur:1.83,wallTime:true,draw(c,k){
  const x=XS(p,338),y=gy(x),slam=softV(k/.22);
  if(k<.5){
   const op=softV(k*16)*softV((.5-k)*5);
   c.save();c.translate(x,y);if(p)c.scale(-1,1);
   rayV(c,-20,-217,220,'#36886e',.5*op);
   paintV(c,'cast',3,-37,-424+298*slam,239,264,-.39+.3*slam,op);c.restore()
  }
  if(k<.17)return;
  const phase=unitV((k-.17)/.51);
  c.save();c.globalAlpha=softV((1-k)*3.6);
  // Follow the lifted bridge surface. Each slab settles before its dust clears.
  for(let i=0;i<28;i++){
   const x=XS(p,316+i*44),y=gy(x),u=(phase*1218-i*44)/265+(k>.68?(k-.68)*8:0);
   if(u<0||u>2.3)continue;
   const seed=hrand(i*9),lift=Math.sin(Math.PI*unitV(u*1.2)),z=lift*(79+51*seed);
   if(lift>.02){
    paintV(c,'vadi',6,x,y+18-z,87+11*seed,68,(.35-seed)*lift*1.22,lift);
    for(let j=0;j<5;j++){
     const f=unitV(u*(.87+hrand(i+j)*.53)),d=Math.sin(f*Math.PI);
     rockV(c,j,x+(hrand(j+i*4)-.5)*103*f,y-(88+hrand(i*6+j)*131)*d,7+13*hrand(i+j+4),i+f*5,d)
    }
   }
   const dust=unitV(u*.46),h=(126+seed*65)*Math.sin(dust*2.54);
   paintV(c,'vadi',7,x+dWind()*dust*47,y-h*.55,122,h,0,.37*(1-dust));
   paintV(c,'blast',2,x,y-z*.41-8-u*22,117,83,u+i,.46*(1-dust))
  }
  for(let j=0;j<16;j++){
   let x0=XS(p,128+hrand(j*13+2)*210),y0=323+hrand(j+5)*139;
   const f=unitV((k-.21-.017*j)*1.8);
   rockV(c,j,x0+77*f,y0+262*f*f,8+11*hrand(j*4),j+5*f,.72*Math.sin(f*Math.PI))
  }
  c.restore()
 }})
}
function shakeStone(c,s,t){
 const age=magicAge('quake',s);
 if(age<.97||age>3.2)return;
 for(let j=0;j<3;j++){
  const f=unitV((age-.99-j*.09)/1.8),x=XS(s,103);
  paintV(c,'blast',2,x+f*(93-j*31),impactY(j)-f*91,92+82*f,74+38*f,j+f,.64*Math.sin(f*Math.PI))
 }
}
function quakePos(){
 if(!myth.fault||gentle)return -20;
 const q=((myth.clock-myth.fault.at)/1.83-.17)/.51;
 return q<0||q>1?-20:XS(myth.fault.p,309+1218*q-114)*.012
}
function lastElement(c,o,d){
 const sec=(performance.now()-o.start)/1000;
 const fire=d.el[o.loser]==='fire',s=o.loser,x=XS(s,106);
 const col=fire?'#f44610':'#55dfac',n=QUAL.lv?32:14;
 const t=gentle?1.36:sec,first=softV(t*5),tail=1-softV((t-1.75)/2.7);
 c.save();c.translate(x,774);if(s)c.scale(-1,1);
 c.globalAlpha=tail;rayV(c,0,-5,217,col,.82,.24);
 if(fire){
  rayV(c,14,-117,346,col,.51*tail,1.42);
  for(let i=0;i<(QUAL.lv?8:4);i++){
   const q=(i*1.71+t*.83)%1,h=(171+164*hrand(i+8))*first;
   const X=112*Math.sin(i*2.4)+q*49;
   paintV(c,'blast',2,X,-h*q-146,173+q*120,135+q*137,i+q,.63*(1-q));
   paintV(c,'blast',0,X*.82,-h*q*.58,149*(1-q*.4),168,i-2*q,(1-q)*.87)
  }
  for(let j=0;j<n;j++){
   const u=t-.49*hrand(j+16);if(u<0)continue;
   const vx=(hrand(j*13)-.36)*402,vy=386+hrand(j*7)*471;
   const y=-u*vy+413*u*u;if(y>0)continue;
   const size=13+13*hrand(j+3);
   paintV(c,'blast',3,vx*u,y,size*3,size,Math.atan2(-vy+826*u,vx));
   paintV(c,'stone',(j+Math.floor(t*21))%24,vx*u,y,size,size)
  }
 }else{
  const spread=softV(t*.96);
  for(let i=0;i<n;i++){
   const x0=i*451/n-91,Y=gy(XS(s,106+x0))-774;
   const k=unitV(spread*1.36-i/n*.62);
   if(!k)continue;
   rayV(c,x0,Y,49,col,.57*(1-k*.62),.32);
   rockV(c,i,x0,Y-144*Math.sin(k*Math.PI)*hrand(i+89),47-16*k,i+4*k);
   if(i%3===0)paintV(c,'blast',2,x0,Y-168*k,146+81*k,224,k+i,.79*Math.sin(Math.PI*k))
  }
  for(let j=0;j<5;j++)paintV(c,'blast',2,j*60-56,-38-t*(31+j*8),165+t*11,147+t*13,j+.5*t,.59*first)
 }
 c.restore()
}
