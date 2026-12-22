// North coast. All stochastic detail is sampled from the local visual clock.
const northNames=['orb','spikes','tidal','blade','tornado','bolt','current','frost','rain','magnet','airshield','tailwind'];
const polar=el=>el==='water'||el==='air';
const isNorthShot=w=>northNames.indexOf(w)>=0&&northNames.indexOf(w)<6;
const glacier='#66ceff',stormViolet='#b9a1ff';
const carried=new Map();
function clearNorth(){carried.clear();resetPressure()}
function inTransit(co){
 const to=carried.get(co.id);
 if(!to)return false;
 if(flying||myth.clock>to.end||co.x!==to.x||co.y!==to.y){carried.delete(co.id);return false}
 return true
}
function windChoice(row,fb,hint){
 closePop();hideLp();row.classList.add('ritualRow');hint.style.display='none';hint.textContent='';
 row.innerHTML='<label class="northWind">Sonraki atışın rüzgârı<output></output><input type="range" min="-100" max="100" step="5" aria-label="Rüzgâr yönü ve şiddeti" id="wr"></label>';
 const r=$('#wr'),out=row.querySelector('output');
 r.value=Math.round(pmode.v*100);
 r.oninput=()=>{pmode.v=Number(r.value)/100;out.textContent=pmode.v?(pmode.v<0?'← ':'→ ')+Math.round(Math.abs(pmode.v)*10):'Durgun'};
 r.oninput();fbSet(fb,'UYGULA','tailwind');fb.disabled=false;return true
}
function livingNorth(c,el,h,t,bad){
 const T=gentle?0:t;
 if(el==='water'){
  for(const dir of [-1,1]){
   const x=dir*41;
   rayV(c,x,-6,30,glacier,.51,.26);
   for(let i=0;i<6;i++){
    const u=(T*1.92+hrand(56+i))%1,X=x+dir*(3*u+4*hrand(i)-2);
    const Y=1-h*(bad?.181:.15)*(1-u*u);
    lineV(c,[[X,Y],[X+dir,Y+3*u+1]],1.4,'#deffffc0')
   }
  }
 }else{
  const y=-(bad?.68:.66)*h;
  rayV(c,0,y,43,'#9957fc',.41+.17*Math.cos(T*3));
  rayV(c,0,y,15,'#f7daff',.31+.25*Math.cos(T*3),.46)
 }
}
// Refract the stone behind the ice, including broken edges and window recesses.
const glazeCache=new Map();

function northShot(c,w,x,y,z,heading,turn){
 if(!isNorthShot(w))return false;
 const i=northNames.indexOf(w),air=i>2,a=i===0?turn*.48:i===2?turn*.25:heading+(i===3?Math.PI:0);
 const L=z*[1.26,2.84,1.16,1.65,1.7,2.45][i],H=L*[1,.45,1,.84,.75,.59][i];
 rayV(c,x,y,z*1.45,air?stormViolet:glacier,.36);
 paintV(c,'pusula',i,x,y,L,H,a);
 if(i===4){
  c.save();c.translate(x,y);c.rotate(heading+Math.PI*.5);
  volumeTileV(c,'poyraz',(turn*.22+1)%1,0,L*.51,H,L,.53);c.restore()
 }
 return true
}
// The stroke keeps its endpoints pinned. Branches only appear at two larger fissures.
function filament(c,x,y,X,Y,seed,r,branches){
 const dx=X-x,dy=Y-y,L=Math.hypot(dx,dy)||1,pts=[];
 for(let i=0;i<=20;i++){
  const f=i/20,j=Math.sin(Math.PI*f)*((hrand(seed+13*i)-.5)*13+Math.sin(i*.85+seed)*6);
  pts.push([x+f*dx-j*dy/L,y+f*dy+j*dx/L])
 }
 c.save();c.lineJoin='round';c.lineCap='round';
 lineV(c,pts,8*r,'#9964ff42');lineV(c,pts,3.4*r,'#c7a0ffbd');lineV(c,pts,1.55*r,'#fffaff');
 if(branches)for(let i of [6,13]){
  const [a,b]=pts[i],s=i===6?-1:1;
  filament(c,a,b,a+dx*.27+dy*s*.17,b+dy*.27-dx*s*.17,seed+i,r*.45,false)
 }
 c.restore()
}
function northWake(c,h,w,r,age,wind,react){
 if(h.length<2)return;
 const low=spareFx(),bolt=w==='bolt',tornado=w==='tornado',blade=w==='blade',ice=w==='spikes';
 const water=!(blade||bolt||tornado),size=r*(ice?.84:1);
 c.save();c.lineCap='round';
 for(let j=h.length-1;j>0;j--){
  const p=h[j],q=h[j-1],u=(age-p.age)/(ice?9:18);
  if(u<0||u>1)continue;
  const a=Math.atan2(p.y-q.y,p.x-q.x),k=1-u,z=hrand(p.age+617);
  const px=p.x+wind*u*u*24,py=p.y+(water?34:-21)*u*u;
  c.globalAlpha=k*k;
  if(bolt||react==='over_air'){
   if((h.length-1-j)%5===0){
    const tail=h[Math.max(0,j-5)];filament(c,px,py,tail.x,tail.y,Math.floor(age/3)+p.age,bolt?1.17:.61,!low&&j===h.length-1)
   }
   if(bolt)continue
  }
  if(!low||j%2===0){
   c.save();c.translate(px,py);c.rotate(a);
   rayV(c,0,0,water?33:42,water?'#57c6fb':'#cdc0fc',ice?.27:.48,tornado?.56:.21);
   if(water&&!ice&&j%3===0)volumeTileV(c,'bulut',.15+.74*u,0,9,48+33*u,18+17*u,.68);
   c.restore()
  }
  const thickness=size*(.37+u*1.55);
  for(let n=0;n<(low?2:3);n++){
   const phase=(age-p.age)*.57+n*2.1+age*.17;
   const bend=tornado?Math.cos(phase)*size*(1+u*1.2):blade?(n-1)*size*(.95+u):Math.sin(phase)*thickness;
   const bx=-Math.sin(a)*bend,by=Math.cos(a)*bend;
   const len=(blade?31:18)*(.8+.4*z);
   lineV(c,[[px+bx,py+by],[px+bx-len*Math.cos(a),py+by-len*Math.sin(a)]],n===0?(water?3.2:2.5):1.4,
     n===0?(water?'#4fbcea':'#a193ec'):water?'#d5f6ff':'#e8e1ff')
  }
  if(water&&!low){
   const y=py+(z-.4)*u*61;
   if(ice)paintV(c,'pusula',1,px,y,11*k,5*k,p.age,.76);
   else discV(c,px,y,1.3+2.5*k*z,'#c9f4ff')
  }
 }
 c.restore()
}
// Ballistic spray is rendered once per contact, outside of the gameplay sim.
function sprayNorth(c,x,y,t,scale,ice=false){
 const dir=x>800?-1:1,wind=dWind();
 for(let i=0;i<(spareFx()?10:23);i++){
  const n=hrand(i*43+11),v=(t-.09*hrand(i+77))/(.52+n*.52);
  if(v<=0||v>=1)continue;
  const a=(.44+hrand(17*i+96)*1.81),dx=dir*scale*(57+212*hrand(i+50))*Math.sin(a);
  const dy=-scale*(90+265*n)*Math.cos(a-.92);
  const X=x+dx*v+wind*51*v*v,Y=y+dy*v+411*v*v;
  if(Y>gy(X))continue;
  const al=softV((1-v)*3),ang=Math.atan2(dy+822*v,dx+102*wind*v);
  if(ice)paintV(c,'pusula',1,X,Y,(12+n*22)*scale,(5+n*11)*scale,ang+v*i,al);
  else{
   c.globalAlpha=al;lineV(c,[[X,Y],[X-Math.cos(ang)*(6+n*11),Y-Math.sin(ang)*(6+n*11)]],1.2+scale*n*2,'#cdf1ff');
   discV(c,X,Y,1+n*scale,'#f2ffff')
  }
 }
 c.globalAlpha=1
}
// Shared linear size for the tidal wave and tornado, measured from the deck.
const northImpactScale=grounded=>grounded?.45:.60;
function northImpact(w,x,y,reaction,grounded){
 if(reaction)return;
 const ground=gy(x),dir=x>800?-1:1,wind=dWind();
 if(AC&&!muted)rush(AC.currentTime,({tidal:680,orb:1890,spikes:4400,bolt:2810,blade:2140,tornado:455})[w],w==='spikes'?.038:.09,.66);
 if(w==='tidal'){
  flowFx(1.19,(c,k)=>tidalBreak(c,k,x,y,grounded));
 }else if(w==='spikes'||w==='orb'){
  const ice=w==='spikes';
  flowFx(.87,(c,k)=>{
   rayV(c,x,y,ice?51:103,glacier,.61*Math.exp(-6*k));
   volumeTileV(c,'bulut',k,x+dir*k*54,y+23-44*k,ice?80:154,ice?73:106,.52*softV(1-1.11*k));
   sprayNorth(c,x,y,k,ice?.45:.76,ice)
  })
 }else if(w==='tornado'){
  const scale=northImpactScale(grounded);
  flowFx(1.18,(c,k)=>{
   const u=softV(k*3),a=softV(6*k)*softV((1-k)*3.1);
   c.translate(x,ground);c.scale(scale,scale);
   c.translate(wind*68*k*k,13-160*k*k*k);
   c.transform(1,0,-wind*.23,1,0,0);
   volumeTileV(c,'poyraz',k,0,0,140+119*u,260+136*u,a*.9);
   for(let j=0;j<(spareFx()?4:9);j++){
    const f=(k-.026*j)*1.4;if(f<0||f>1)continue;
    rockV(c,j,(54+49*f)*Math.sin(14*f+j*3),-318*f,11+j,9*k+j,a*(1-f))
   }
  })
 }else if(w==='blade'){
  flowFx(.52,(c,k)=>{
   c.translate(x,y);c.rotate(-dir*.61);
   const z=1-Math.exp(-7*k);
   rayV(c,0,0,164*z,'#aaa6fc',.96*(1-k)**2,.067);
   for(let n of [-1,1])soot(c,15,n*z*57,0,170,19,k*n*.17,.84*(1-k));
   lineV(c,[[-98*z,0],[91*z,0]],3*(1-k),'#f5f4ff')
  })
 }else arcStrike(x,y,false)
}
function arcStrike(x,y,sky){
 const X=sky?x+(x>800?-192:192):x,Y=sky?Math.max(107,y-459):y;
 flowFx(sky?.79:.46,(c,k)=>{
  const a=Math.max(Math.exp(-10*k),.67*Math.exp(-Math.abs(k-.31)*22));
  const seed=k>.3?43:29;
  rayV(c,x,y,167,stormViolet,a*.7);rayV(c,x,gy(x),153,stormViolet,a*.56,.113);
  if(a<.02)return;
  c.globalAlpha=a;
  if(sky)filament(c,X,Y,x,y,seed,1.85,true);
  for(let j=0;j<(sky?3:5);j++){
   const ang=1.42*j+seed*.12,L=53+hrand(j+14)*86;
   filament(c,x,y,x+Math.cos(ang)*L,Math.min(gy(x),y+Math.sin(ang)*L),seed+j,.8,!spareFx())
  }
 })
}
function northReaction(key,x,y){
 if(key==='over_air'){releaseSky(x,y);return}
 const s=x>800?1:0;
 myth.birth.set('freeze'+s,myth.clock);
 freezeOrigin[s]={x:clamp(x-XS(s,108),-85,85),y:clamp(y-775,-211,-18)};
 flowFx(.95,(c,k)=>{
  const dx=XS(s,108),v=softV(k*3.8),fade=softV((1-k)*2.1);
  rayV(c,dx,773,182,'#98f5ff',.78*v*fade,.11);
  // An icy mist spreads along the bridge, below the freezing stone.
  volumeTileV(c,'bulut',k,dx+(s?-1:1)*73*k,787,344*v,71+54*k,fade*.69);
  if(!gentle)sprayNorth(c,x,y,k*1.21,.51,true)
 })
}
function northCast(p,id,core,a,post){
 myth.birth.set(id+p,myth.clock);
 windProbe=null;
 if(id==='airshield'&&!gentle)probeWall(p,post);
 if(AC&&!muted){
  const t=AC.currentTime;
  rush(t,({current:1320,frost:3550,rain:2100,airshield:520,magnet:814,tailwind:375})[id],.083,1.13);
  if(id==='frost'||id==='magnet')for(const n of [0,1,2]){
   const freq=(id==='frost'?1096:289)*[1,1.51,2.01][n];
   tone(t+.092*n,freq,freq*1.04,.021,.35)
  }
 }
 if(id==='current'&&core){
  const to=post.cores.find(q=>q.id===core.id);
  const path={x:to.x,y:to.y,end:myth.clock+.61};
  carried.set(core.id,path);
  flowFx(.65,(c,k)=>{
   if(carried.get(core.id)!==path)return;
   const pt=u=>{const f=softV(u);return [lerp(core.x,to.x,f),lerp(core.y,to.y,f)-Math.sin(f*Math.PI)*52]};
   const [x,y]=pt(k);
   for(let j=1;j<=13;j++){
    const [u,v]=pt(k-j*.016),[l,m]=pt(k-(j-1)*.016),r=(14-j)/14;
    if(k<j*.016)break;
    lineV(c,[[u,v],[l,m]],12*r,'#3889ca91');
    lineV(c,[[u,v-3*r],[l,m-3*r]],3*r,'#b9f7ff');
    discV(c,u,v+hrand(j)*22,2*r,'#9adfff')
   }
   rayV(c,x,y,60,glacier,.51);
   c.drawImage(coreTile(mapEl(post)),x-38,y-43,76,86)
  })
 }
 if(id==='tailwind'){
  const dir=Math.sign(a.v)||1;
  flowFx(1.15,(c,k)=>{
   const x=lerp(187,1413,softV(k)),amp=Math.abs(a.v);
   c.translate(dir<0?1600-x:x,518);c.scale(dir,1);
   for(let n=0;n<5;n++){
    const y=57*n-111,pts=[];
    for(let j=0;j<16;j++)pts.push([-j*27,y+Math.sin(k*9+n+j*.45)*(11+amp*14)]);
    c.globalAlpha=Math.sin(k*Math.PI)*.55;
    lineV(c,pts,2,'#dfd9ff');soot(c,15,-130,y,510,42,.02,.6)
   }
  })
 }
}

function northRain(c,s,t){
 const x=XS(s,125),wind=dWind(),age=magicAge('rain',s);
 const u=gentle?.68:age,k=softV(age*3.5),phase=.49-.46*Math.cos(u*1.67);
 c.save();c.translate(x,458);c.globalAlpha=k;
 volumeTileV(c,'bulut',phase,0,0,296,134,1);
 rayV(c,0,-32,99,'#71fff1',.46,.29);
 mistBlessing(c,u,k,wind);
 for(let j=0;j<(spareFx()?17:35);j++){
  const f=(hrand(j+17)+u*(1.11+hrand(j)*.38))%1;
  const X=(hrand(j+77)-.5)*217+f*wind*27,Y=f*f*298-33;
  if(f>u*1.7)continue;
  lineV(c,[[X,Y],[X+wind*2,Y+7+23*f]],2.3,'#a8f9ffcf');
  if(f>.79)rayV(c,X,Y,13,'#67ffdc',.55)
 }
 rayV(c,0,315,135,'#48fada',.53,.11);c.restore()
}
function northField(c,co,t){
 const radius=hitCore()+CFG.pw.magnet.r,angle=gentle?0:t*1.45;
 c.save();c.translate(co.x,co.y);
 for(let j=0;j<3;j++){
  const a=angle+j*tauV/3;
  arcV(c,0,0,radius,a,a+1.23,2,'#dccbff8c');
  const v=gentle?.48:(t*.87+j*.28)%1,r=lerp(radius,42,v);
  rayV(c,Math.cos(a)*r,Math.sin(a)*r,17,stormViolet,Math.sin(v*Math.PI))
 }
 c.restore()
}
