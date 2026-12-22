// Donmuş Geçit. All times in seconds on the unpaused visual clock.
// A shot increments turnNo only after its simulation is committed.
const waveButton=$('#trialWave');
let tideCount=0;
const iceVoices=new Set();
function fjordSound(key,rate,volume,offset=0){
 if(soundDirty||!AC||!GS||muted||paused||document.hidden||AC.state!=='running'||musWant()!=='buz')return;
 const buffer=SBUF[key]?.[0];if(!buffer)return;
 const n=AC.createBufferSource(),g=AC.createGain();
 n.buffer=buffer;n.playbackRate.value=rate;n.connect(g);g.connect(GS);
 g.gain.setValueAtTime(0,AC.currentTime);
 g.gain.linearRampToValueAtTime(volume*.421,AC.currentTime+.015);
 iceVoices.add(n);
 n.onended=()=>{iceVoices.delete(n);n.disconnect();g.disconnect()};
 startVoice(key,n,0,offset)
}
function stopFjordAudio(){
 for(const n of iceVoices){n.disconnect();n.stop()}
 iceVoices.clear();releaseMusic('buz')
}
function openFjord(preview){
 const wait=preview?6.85:.80;
 surgeV={variant:tideCount++%3,preview,t:0,age:-wait,wait,phase:0,initial:frostV.storm,lanterns:frostV.awake};
 waveButton?.setAttribute('aria-pressed','true');
 waveButton?.setAttribute('aria-label','Batık Donanma’yı durdur');bar()
}
function closeFjord(){
 frostV.age=-10;
 if(surgeV.preview){frostV.storm=surgeV.initial;frostV.awake=surgeV.lanterns}
 surgeV=null;waveButton?.setAttribute('aria-pressed','false');
 waveButton?.setAttribute('aria-label',waveButton.title);bar()
}
if(waveButton)waveButton.onclick=()=>{
 if(paused||S?.map!=='buz'||!S.range)return;
 if(surgeV){stopFjordAudio();closeFjord();return}
 if(busy()||drag||pmode)return;
 audio();closePop();hideLp();openFjord(true)
};
function tickFjord(d,dt){
 const f=frostV,turn=d.turnNo;
 if(!surgeV){
  const target=softV((turn-2)/(CFG.live.after-2));
  f.storm+=(target-f.storm)*Math.min(1,dt*1.26);
  if(turn>=CFG.live.after-1){
   const before=f.awake;
   f.awake=Math.min(1,before+dt*.365);
   if(before<.06&&f.awake>=.06)fjordSound('sky_buz',.79,.137);
   if(before<.32&&f.awake>=.32)shipBell(1)
  }
  if(d===S&&d.range&&liveIndex(d)>=0&&turn!==f.last&&!busy()&&!pmode&&!drag&&d.P[1].castle>0){
   f.last=turn;openFjord(false)
  }
 }
 const e=surgeV;
 if(e){
  e.t+=dt;const a=e.age=f.age=e.t-e.wait;
  const fade=softV((a-4.70)/2.10);
  if(e.preview){
   f.storm=(e.initial+(1-e.initial)*softV((e.t-.72)/5.88))*(1-fade)+e.initial*fade;
   f.awake=(e.lanterns+(1-e.lanterns)*softV((e.t-2.93)/3.77))*(1-fade)+e.lanterns*fade;
   if(e.t>=2.77&&e.t-dt<2.77)fjordSound('sky_buz',.72,.14);
   if(e.t>=4.91&&e.t-dt<4.91)shipBell(1)
  }else{
   f.storm+=(1-f.storm)*Math.min(1,dt*1.26);
   f.awake=Math.min(1,f.awake+dt*1.6)
  }
  if(a>=-.75&&e.phase===0){e.phase=1;shipBell(.64)}
  if(a>=0&&e.phase===1){
   e.phase=2;e.take=nextTake('breaker');
   cue('buz','curl'+e.take,.225,-.04,{to:-.59,travel:2.1})
  }
  if(a>=.55&&e.phase===2){
   e.phase=3;
   cue('buz','curl'+((e.take+1)%3),.194,.09,{to:.62,travel:1.55,offset:.41})
  }
  if(a>=iceHit+.077)impactSide(1);
  if(a>=iceHit&&e.phase===3){
   impactSide(0);
   e.phase=4;
   cue('buz','surf'+e.take,.354,-.56,{dip:.39});
   cue('buz','surf'+((e.take+2)%3),.32,.58,{delay:.077});
   cue('buz','frost',.185,-.44,{delay:.21,to:.54,travel:.53});
   cue('buz','backwash',.177,.38,{delay:.776,to:0,travel:1.83});
   if(!gentle)shake=Math.max(shake,7)
  }
  if(a>=(e.preview?6.8:5.52))closeFjord()
 }
 f.drift+=dt*(d.range?.21+.79*f.storm:d.wind)*(.92+.21*Math.sin(myth.clock*1.45))
}
function waveRecoil(c,side){
 const t=surgeV.age-iceHit-.077*side;if(t<0||t>.73)return;
 const w=Math.exp(-6*t)*Math.sin(24*t);
 c.translate(0,w*3.5);c.scale(1+.035*w,1-.067*w)
}

// The distant bell and its quieter return from the opposite cliff share
// the effects bus and stop with the other map voices.
function shipBell(level){
 fjordSound('sancak',.89+(surgeV?.variant||0)*.031,.26*level)
}
const brine=[],snowSea=[];
function prepareFjord(){
 if(brine.length)return;
 for(let i=1;i<=290;i++){
  const k=i*61;
  snowSea.push([hrand(k)*1680,hrand(k+1)*970,.35+hrand(k+2)**2*1.35,6*hrand(k+3)]);
  const side=i%2;
  brine.push({side,delay:.36*hrand(k+4),speed:137+572*hrand(k+5),x:130+106*hrand(k+6),
    vx:375*hrand(k+7)-226,r:.56+1.67*hrand(k+8)**3})
 }
}
// The positions are the waterline and gunports on the registered day/night plates.
const wrecks=[[900,632],[1040,632],[1101,632],[1215,637],[320,633],[535,629],[409,634],[424,636],[438,637],[453,638]];
function fjordLake(c){
 const {awake,storm,age}=frostV,t=gentle?0:myth.clock;
 c.save();c.globalCompositeOperation='lighter';
 const lamp=.23+.35*storm+.29*awake;
 rayV(c,1388-storm*1.5,313,49,'#ffae51',lamp*.5);
 rayV(c,1388-storm*1.5,313,8,'#ffe7a5',lamp);
 for(let i=0;i<wrecks.length;i++){
  const [x,y]=wrecks[i],on=softV((awake-.12-.075*i)/.17);
  if(!on)continue;
  const backwash=age>0?Math.exp(-age*3.1)*Math.sin(age*9+i):0;
  if(backwash>0)rayV(c,x,y+8,38,'#acfffa',backwash*.61,.18);
  const fire=on*(.81+.12*Math.sin(4*t+i)+.07*Math.cos(8*t-i));
  const ripple=1+.18*Math.sin(t*3+i);
  rayV(c,x,y,23,'#08ccc4',fire*.54);
  rayV(c,x,y,4.6,'#caffff',fire);
  rayV(c,x,y+17,12*ripple,'#39ecf5',fire*.32,.51);
  rayV(c,x,y+29,4*ripple,'#6bdfff',fire*.32,4.3)
 }
 c.restore();
 // The low wake and the rolling crest share the same projected path.
 // Only loose spindrift remains above the surface at impact.
 const a=age-iceHit;
 if(a<-.14||a>1.91)return;
 for(let s=0;s<2;s++){
  // Filter the fine droplets as each sheet expands from the waterline.
  c.save();c.imageSmoothingQuality='high';if(s){c.translate(1600,0);c.scale(-1,1)}
  for(let j=0;j<3;j++){
   const u=unitV((a+.14-.16*j-.077*s)/(1.46-.17*j+.043*s));
   if(u===0||u===1)continue;
   const lift=4*u*(1-u),h=lift*(s?330:357)*(1-.21*j),w=(192+154*u)*(1-.15*j);
   const x=106+j*39+u*(s?117:69)+14*s+18*Math.sin(j+surgeV.variant*2);
   rayV(c,x,757-h*.35,w*.69,'#8dedff',.58*lift,.93);
   c.globalAlpha=.96*softV(u/.13)*(1-softV((u-.34)/.66));
   if(s===1&&j!==1){
    c.save();c.translate(x+w*.63,774);c.scale(-1,1);
    c.drawImage(tempest.imgs.seaSpray,0,0,635,807,0,-h,w,h);c.restore()
   }else c.drawImage(tempest.imgs.seaSpray,646,49,608,740,x-w*.37,774-h,w,h);
   c.globalAlpha=1
  }
  c.restore()
 }
}
function fjordFront(c){
 const {age,drift,storm}=frostV,a=age-iceHit;
 c.save();
 if(a>=0&&a<1.93){
  c.imageSmoothingQuality='high';
  for(let side=0;side<2;side++){
   c.save();if(side){c.translate(1600,0);c.scale(-1,1)}
   const u=unitV((a-.077*side)/(1.14+.12*side)),h=4*u*(1-u)*(side?204:181);
   rayV(c,130,749,204,'#80eeff',.73*Math.exp(-a*3.3),.44);
   if(h>0){
    c.globalAlpha=.95*softV(u/.12)*(1-softV((u-.22)/.78));
    c.drawImage(tempest.imgs.seaSpray,0,0,635,807,-26-u*67,788-h,263,h)
   }
   const mist=softV(a/.24)*(1-softV((a-.34)/1.57));
   c.globalAlpha=mist*.69;
   c.drawImage(tempest.imgs.seaSpray,665,805,589,416,63+a*48,669-64*a,268+119*a,151+40*a);
   c.globalAlpha=mist;
   c.drawImage(tempest.imgs.seaSpray,0,921,661,243,-60,718+29*a,351+115*a,79-26*a);
   c.restore()
  }
  if(!gentle){
   c.fillStyle='#daffff';
   for(const b of brine){
    const v=a-b.delay-.077*b.side;if(v<0)continue;
    const y=765-v*(b.speed-503*v);if(y>776)continue;
    const x=b.x+v*(b.vx+63*Math.sin(b.x+surgeV.variant));
    c.globalAlpha=.9*(1-softV((y-685)/100));
    c.fillRect(b.side?1600-x:x,y,b.r,b.r*(1+Math.abs(b.speed-1006*v)*.0034))
   }
  }
 }
 if(!gentle){
  c.fillStyle='#edfaff';
  const t=myth.clock;
  for(const [x,y,z,p] of snowSea){
   const X=((x+z*(drift*119+23*Math.sin(t+p)))%1680+1680)%1680-37;
   const Y=(y+z*(34*t+51*drift))%970-33;
   c.globalAlpha=(.11+.29*storm)*(.84+.16*Math.sin(p+2*t));
   c.fillRect(X,Y,z*(1+storm),z)
  }
 }
 c.restore()
}
