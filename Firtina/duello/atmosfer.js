// The sixteen prelit tiles share a single upload. Animation state belongs to the renderer.
function soot(c,i,x,y,w,h=w,a=0,opacity=1){
 if(w<.3||h<.3||opacity<.006)return;
 c.save();c.translate(x,y);if(a)c.rotate(a);c.globalAlpha*=unitV(opacity);
 c.drawImage(tempest.imgs.ocak,(i%4)*192+1,(i>>2)*192+1,190,190,-w/2,-h/2,w,h);c.restore()
}
// Keep the same particle budget throughout a match at each quality level.
const spareFx=()=>gentle||!QUAL.lv;
function trail(pr){
 let q=TRL.get(pr);
 if(!q){
  // Reuse trail points even after the 19-sample window is full.
  const h=[],pool=Array.from({length:19},()=>({x:0,y:0,age:0}));
  q={h,add(x,y,age){const point=h.length===19?h.shift():pool[h.length];
    point.x=x;point.y=y;point.age=age;h.push(point)
  }};
  TRL.set(pr,q)
 }
 const {x,y,age}=pr,h=q.h,last=h.at(-1);
 if(last?.age===age)return;
 // Resample in simulation time; distance between adjacent samples stays bounded at 20 fps.
 if(last){
  const gap=age-last.age;
  for(let i=1;i<gap&&i<=18;i++)q.add(lerp(last.x,x,i/gap),lerp(last.y,y,i/gap),last.age+i)
 }
 q.add(x,y,age)
}
// The wake keeps its launch-side wind and disperses when its emitter has gone.
function wakeV(c,h,w,r,age,wind,react){
 if(isNorthShot(w))return northWake(c,h,w,r,age,wind,react);
 const fire=shotArt[w]>=4,large=w==='magma'||w==='fist',sun=w==='flare';
 const low=spareFx(),length=large?18:w==='chunk'?7:14;
 const z=r*(large?1.12:sun?1.28:.98);
 for(let j=0;j<h.length;j++){
  const p=h[j],k=(age-p.age)/length;
  if(k>=1||k<0)continue;
  const u=1-k,seed=hrand(p.age*5),drift=k*k*z;
  const v=h[j-1]||h[j+1]||p,angle=Math.atan2(p.y-v.y,p.x-v.x)+(j?0:Math.PI);
  const X=p.x+wind*drift*1.69,Y=p.y+drift*(fire?-1.56:.83)+Math.sin(p.age*.64+k)*k*z*.66;
  if(p.age%(low?3:2)===0){
   const width=z*(1.85+k*3.6+seed);
   soot(c,p.age%4,X,Y,width*1.67,width,angle+.66*k,softV(1-k)*softV(k*6)*(large?.39:fire?.32:.18))
  }
  if(k<.72&&(!low||p.age%2===0)){
   const f=softV(1-k/.72);
   soot(c,fire?13+p.age%2:15,X,Y,Math.max(48,z*5.7),z*(.45+1.42*f),angle,fire?f*.87:f*.18)
  }
  if((fire||w==='spark'||react)&&p.age%3===0){
   const dx=X+14*k*seed,dy=Y+(hrand(p.age)-.5)*k*87+26*k*k;
   const a=c.globalAlpha;
   c.globalAlpha*=u;
   lineV(c,[[dx,dy],[dx-9*u*Math.cos(angle),dy-9*u*Math.sin(angle)]],.77+u,react==='over_fire'?'#ff4931':react?'#dec8fa':seed>.5?'#ffce79':'#e9752d');
   c.globalAlpha=a
  }
 }
}
function settleWake(sim){
 for(const p of sim.ps){
  if(p.live)continue;
  const trace=TRL.get(p);
  if(!trace)continue;
  TRL.delete(p);
  const wind=dWind(),{w,r,age,react}=p;
  if(react==='over_fire'){
   flowFx(.3,(c,k)=>crimsonWake(c,p,trace.h,age+18*k));
   continue
  }
  if(materialColors[react]){
   flowFx(.30,(c,k)=>materialWake(c,p,trace.h,age+k*18));
   continue
  }
  flowFx(.30,(c,k)=>wakeV(c,trace.h,w,r,age+k*18,wind,react))
 }
}
function ribbon(c,pr){
 trail(pr);
 const {w,x,y,r,age}=pr,a=Math.atan2(pr.vy,pr.vx);
 if(materialWake(c,pr,TRL.get(pr).h))return;
 if(pr.react==='over_fire'){
  crimsonWake(c,pr,TRL.get(pr).h,age);
  rayV(c,x,y,r*3.7,'#c80814',.67);
  return
 }
 wakeV(c,TRL.get(pr).h,w,r,age,dWind(),pr.react);
 if(shotArt[w]>=4){
  rayV(c,x,y,r*4.1,w==='flare'?'#ffac40':'#f55923',.41);
  soot(c,13,x-1.45*r*Math.cos(a),y-1.45*r*Math.sin(a),r*4.3,r*1.79,a,.86)
 }
 if(pr.react)rayV(c,x,y,r*2.96,'#aa91ec',.35)
}
function solarShot(c,x,y,r,t){
 const z=r*5.5;
 rayV(c,x,y,z,'#ff8122',.64);
 soot(c,12,x,y,z,z,t);
 rayV(c,x+.25*r,y-.25*r,r*1.45,'#fff8ae',.55)
}
function moltenRain(c,X,Y,tx,ty,t,u){
 const low=spareFx(),wind=dWind();
 if(u>1.5)return;
 // Each shower starts with embers and breaks into two heavier accelerating falls.
 for(let i=0;i<(low?19:38);i++){
  const seed=hrand(i+91),big=i<2;
  const v=(u-(big?.018+i*.312:seed*.82))/(big?.639+i*.055:.43+hrand(3*i)*.23);
  if(v<=0||v>1.45)continue;
  const x0=X+(hrand(i*17+7)-.5)*221,dx=tx-x0+(hrand(i*23+19)-.5)*154,dy=ty-Y-33-65*seed;
  const q=Math.min(v,1),sin=Math.sin(q*Math.PI);
  const x=x0+dx*q+wind*26*sin,y=Y+12+dy*q*(.33+.67*q);
  const a=Math.atan2(dy*(.33+1.34*q),dx+wind*81*Math.cos(q*Math.PI));
  const z=big?21+seed*15:3.5+seed*4;
  if(v<1){
   const l=z*(1+2*q);
   if(big){
    for(let j=4;j>0;j--){
     const f=Math.max(0,q-j*.061),R=z*(1.02+j*.21);
     soot(c,(j+i)%4,x0+dx*f+wind*26*Math.sin(f*Math.PI),Y+12+dy*f*(.33+.67*f),R,R,i+f,.46-j*.076)
    }
    soot(c,13,x-Math.cos(a)*l*.42,y-Math.sin(a)*l*.42,l*1.55,z*1.32,a,.94);
    rayV(c,x,y,z*1.3,'#ff5919',.89);
    shotStone(c,'chunk',x,y,z*.76,a,t*4+i)
   }else{
    const L=12+q*(23+29*seed);
    soot(c,14,x-Math.cos(a)*L*.42,y-Math.sin(a)*L*.42,L*1.56,z,a,.95);
    lineV(c,[[x,y],[x-Math.cos(a)*L*.58,y-Math.sin(a)*L*.58]],1.55,seed>.5?'#ffca67':'#ed7623');
    discV(c,x,y,z*.32,seed>.5?'#fff3ac':'#ff8b35')
   }
  }else if(big){
   const f=(v-1)/.45;
   rayV(c,x,y,95,'#ff6420',.91*(1-f));
   volumeTileV(c,'kil',f,x+wind*f*21,y+14,61,63,.51*(1-f));
   for(let j=0;j<8;j++)discV(c,x+Math.cos(j*2.4)*63*f,y-(74+71*Math.sin(j*2.4))*f+93*f*f,2.5*(1-f),'#ffc360')
  }
 }
}
