// A replayable range cue. The clock, weather override and recoil are visual only.
let lastStrikeTurn=0,boltTake=0;
const trialButton=$('#trialBolt'),strikeAt=1.84;
function trialArm(s,seed){
 const x=XS(s,107.5),inward=s?-1:1,frac=D().P[s].castle/D().P[s].cmax;
 const roof=frac<=.35?48:frac<=.7?20:0;
 const crown=[x,({fire:557,earth:536,air:544,water:550})[D().el[s]]+roof],root=[XS(s,368+hrand(seed+53)*178),127+hrand(seed+33)*96];
 const at=(u,y)=>[x+u*inward,y];
 const trunk=sparkPath(root,crown,seed,7,.205);
 const leads=[[800,149],[676,26],[503,52],[249,88],[693,213]].map(([u,y],i)=>
  sparkPath([XS(s,u),i?y+hrand(seed+i)*37:y],root,seed+13*i,6,.21));
 const branches=[12,24,32,52,66,74,91,106].map((n,j)=>{
  const a=trunk[n],dx=inward*(j%2?1:-1)*(61+hrand(seed+j)*118);
  const path=sparkPath(a,[a[0]+dx,a[1]+68+hrand(seed+37+j)*104],seed+33*j,5,.23);
  return {n,path,twig:sparkPath(path[15],[a[0]+dx*1.24,a[1]+45],seed+j*18,4,.2)}
 });
 const web=[[-51,682],[71,722],[0,765],[56,602],[-33,766],[88,771]].map(([u,y],i)=>
  sparkPath(crown,at(u,y),112+i*47+seed,6,.17));
 return {x,crown,root,trunk,leads,branches,web,inward,seed}
}
if(trialButton)trialButton.onclick=()=>startRidgeBolt(true);
function startRidgeBolt(manual){
 if(manual&&(!S?.range||S.map!=='firtina'||paused||busy()||drag||pmode))return;
 if(manual)audio();closePop();hideLp();
 const seed=Math.floor(Math.random()*99999);
 trialV={variant:boltTake++%3,t:0,sky:0,charge:0,light:0,hit:false,arms:[trialArm(0,seed),trialArm(1,seed+434)]};
 if(trialButton)trialButton.disabled=true;bar();ridgeAudio.thunderclap(false,trialV.variant)
}
function autoRidge(d){
 if(d!==S||!d.range||liveIndex(d)<0||d.turnNo===lastStrikeTurn||d.P[1].castle<=0)return;
 if(!busy()&&!pmode&&!drag){startRidgeBolt(false);if(trialV)lastStrikeTurn=d.turnNo}
}
function tickTrial(dt){
 const e=trialV;e.t+=dt;
 const t=e.t-strikeAt;
 e.sky=softV(e.t/1.32)*softV((4.55-e.t)/1.54);
 e.charge=softV((e.t-.24)/1.46)*softV((.89-t)/.9)*(gentle?.28:1);
 if(t>=0&&!e.hit){
  e.hit=true;e.offset=t;impactSide(0);impactSide(1);
  ridgeAudio.thunderclap(true,e.variant);
  if(!gentle)shake=Math.max(shake,9)
 }
 const age=t-(e.offset||0);
 e.light=e.hit?(gentle?.14*Math.exp(-3*age):.86*Math.exp(-6*age)+.19*Math.exp(-Math.abs(age-.16)*19)):0;
 if(e.t>=4.55){
  trialV=null;if(trialButton)trialButton.disabled=false;bar()
 }
}
function trialRecoil(c,e,s){
 if(!e.hit)return;
 const t=e.t-strikeAt-e.offset,a=Math.exp(-8*t);
 c.translate((s?1:-1)*Math.sin(39*t)*4*a,0);
 c.scale(1+.018*a*Math.sin(t*29),1-.053*a*Math.sin(t*29))
}
function trialSky(c,e){
 const t=e.t-strikeAt;
 c.save();
 const shade=c.createLinearGradient(0,0,0,890);
 shade.addColorStop(0,'#04051c');shade.addColorStop(.65,'#080820');shade.addColorStop(1,'#100e25');
 c.globalAlpha=(gentle?.1:.32)*e.sky*(1-e.light);c.fillStyle=shade;c.fillRect(0,0,1600,900);
 c.globalAlpha=1;c.globalCompositeOperation='lighter';
 for(const {root,leads,seed,x} of e.arms){
  const [X,Y]=root,a=e.charge;
  rayV(c,X,Y,370,'#4825cb',.42*a,.45);
  rayV(c,X,Y,142,'#9f70ff',a**3*.58,.49);
  rayV(c,x,544,332,'#3a58db',.64*e.light,1.23);
  rayV(c,800,146,252,'#6552dd',a*.23,.36);
  if(gentle)continue;
  for(let j=0;j<(spareFx()?3:5);j++){
   const p=leads[j],u=softV((e.t-.33-j*.177)/.61);
   if(!u)continue;
   const k=Math.ceil(u*64),glint=.45+.26*Math.sin(e.t*11+seed+j*5);
   if(j===0)plasmaV(c,p.slice(0,k+1),1.65,(glint+.28*(1-u))*a);
   else plasmaV(c,p.slice(64-k),1.21,(glint+.17)*a*.74);
   rayV(c,...p[j?64-k:k],66,'#a291fd',a*(1-u)*.85,.47)
  }
  if(t>-.6&&t<.57){
   const f=softV((t+.53)*2.23);
   rayV(c,X,Y,154,'#c7dcff',f*a*.7,.061);
   rayV(c,X,Y,36,'#ebeaff',f*a,.43)
  }
 }
 c.restore()
}
function trialBolts(c,e){
 const t=e.t-strikeAt-(e.offset||0);
 if(t<-.16||t>1.82)return;
 c.save();c.globalCompositeOperation='lighter';c.lineJoin=c.lineCap='round';
 for(const arm of e.arms){
  const {trunk,branches,crown,web,x,seed,inward}=arm;
  if(t>0&&!gentle){
   const glow=Math.exp(-2.5*t)*(.82+.18*Math.cos(33*t+seed));
   rayV(c,x,gy(x)-7,223,'#829ffd',.55*glow,.18);
   rayV(c,x,655,110,'#556ef5',.52*glow,1.31)
  }
  const front=e.hit?1:.81*softV(1+t/.16),hold=softV((.53-t)/.39);
  if(!gentle&&hold>0){
   for(let j=0;j<branches.length;j++){
    const {path,n,twig}=branches[j],u=softV((front-n/128)*4.3);
    if(!u||spareFx()&&j%2)continue;
    const a=hold*(.38+e.light*.5)*u;
    plasmaV(c,path.slice(0,1+Math.ceil(32*u)),1.3+j%3*.24,a);
    if(!spareFx())plasmaV(c,twig,.81,a*.72)
   }
  }
  if(front&&hold){
   const path=trunk.slice(0,Math.ceil(128*front)+1);
   if(e.hit&&!gentle){
    for(let i=0;i<128;i+=16)rayV(c,...trunk[i],94,'#4647eb',e.light*.21);
    c.globalAlpha=e.light*.36;lineV(c,path,16,'#459eff');c.globalAlpha=1
   }
   plasmaV(c,path,gentle?2.2:e.hit?3.05+e.light*3.9:1.8,hold*(gentle?.58:e.hit?.73+e.light:.61));
  }
  if(!e.hit)continue;
  const [X,Y]=crown,after=Math.exp(-3.1*t);
  rayV(c,X,Y,139,'#728aff',e.light*.87,.96);
  rayV(c,X,Y,172,'#c0edff',e.light*.81,.055);
  rayV(c,X,Y,46,'#f3fcff',e.light);
  rayV(c,x,774,239,'#6463ea',.69*after,.125);
  if(gentle)continue;
  for(let j=0;j<(spareFx()?3:6);j++){
   const age=t-.031*j;
   if(age<=0||age>.86)continue;
   const p=web[j],n=Math.ceil(64*softV(age/.27)),f=Math.floor(64*softV((age-.14)/.72));
   const a=softV((.86-age)/.52);
   plasmaV(c,p.slice(f,n+1),1.31+.4*(j%2),a*.92);
   rayV(c,...p[n],40,'#789dff',a*.78)
  }
  if(t>.13){
   const u=(t-.13)/1.45;
   if(u<1){
    const reach=x+inward*(64+135*softV(u*2.7));
    c.save();c.translate(reach,gy(reach)+4);c.scale(inward,1);
    volumeTileV(c,'kopuk',u,0,0,293,49,.26*softV((1-u)*3));
    c.restore();
    rayV(c,reach,gy(reach),125,'#756efa',.43*(1-u),.061)
   }
  }
  for(let i=0;i<(spareFx()?15:39);i++){
   const n=seed+17*i,u=t-hrand(n+1)*.17;
   if(u<=0)continue;
   const vx=(hrand(n)-.31)*641*inward,vy=-257+hrand(n+2)*398;
   const px=X+vx*u,py=Y+vy*u+598*u*u;
   if(py>gy(px))continue;
   c.globalAlpha=softV(1-u)*.93;
   lineV(c,[[px,py],[px-vx*.019,py-(vy+1196*u)*.019]],1.1+2.1*hrand(n+4),i%4?'#d2edff':'#ffca81');
   if(i%3===0)rayV(c,px,py,14,'#707fff',.66)
  }
  c.globalAlpha=1
 }
 c.restore()
}
