// Ice grows along the ribs first. The recessed panes lag at the same angle.
function iceFront(c,R,t){
 const base=softV((t-.15)/.9),a=softV((t-.14)*8);
 c.beginPath();
 for(let i=0;i<=140;i++){
  const u=i/140*Math.PI*2;
  const lobe=.085*Math.cos(11*u)+.034*Math.sin(27*u)+.025*hrand(i);
  const radius=R*(.112*a+base*(1.58+lobe)+lobe*.47*a);
  c.lineTo(radius*Math.cos(u),-R*.935+radius*Math.sin(u))
 }
 c.closePath();c.clip()
}
function crystalVapour(c,R,t){
 const spread=softV((t-.79)*2.35),fog=softV(t*6)*softV((1.28-t)*2.4);
 for(const side of [-1,1]){

  for(let i=0;i<3;i++){
   const v=softV((t-.07*i)*1.52),x=side*R*(.8-.59*v+.06*i);
   vaporV(c,x,-18-211*v,218+136*v,94+71*v,side*(v-1)*1.21,.76*fog*(1-v*.71))
  }
  if(spread){
   const x=side*R*(.78+.63*spread),a=Math.sin(Math.PI*spread);
   vaporV(c,x,-13,270,64+spread*32,side*.075,.93*a);
   rayV(c,x,-5,145,'#8ad5fc',.75*a,.08)
  }
 }
}
function crystalBranches(c,R,t){
 if(t<.14)return;
 const glint=Math.exp(-Math.abs(t-.32)*11);
 c.save();c.globalCompositeOperation='lighter';c.lineCap='round';c.lineJoin='round';
 rayV(c,0,-R*.935,109,'#5dbbff',glint,.69);
 rayV(c,0,-R*.935,94,'#c2f2ff',glint,.053);
 rayV(c,0,-R*.935,4,'#ebffff',glint,11);
 for(const side of [-1,1]){
  const f=softV((t-.21)*1.39),alpha=softV(f*11)*softV((1.12-t)*5);
  if(alpha<.01)continue;
  const pos=(v,r)=>[side*Math.sin(v*1.55)*r,-Math.cos(v*1.55)*r];
  const pts=[];
  c.globalAlpha=alpha;
  for(let j=0;j<=60*f;j++){
   const v=j/60,r=R*(.941+.031*Math.sin(j*.47)+.036*(hrand(j+side)-.5));
   const at=pos(v,r);pts.push(at);
   if(j%5!==2)continue;
   const branch=softV((f-v)*5.8),length=(36+hrand(j)*81)*branch;
   const fork=pos(v+.065*branch,r-length*.56);
   lineV(c,[at,pos(v+.014*branch,r-length*.27),fork,pos(v+.04*branch,r-length)],1.65,'#bceaffaf');
   if(!spareFx())lineV(c,[fork,pos(v+.114*branch,r-length*.78)],1,'#c0faff98')
  }
  lineV(c,pts,7,'#298ac565');lineV(c,pts,2.1,'#d0fbff');
  rayV(c,...pos(f,R*.94),45,'#70cfff',.85)
 }
 c.restore()
}


// A storm cell belongs to a single in-flight projectile, not to a timer.
let cellV=null,windProbe=null,wallHit=null;
function resetPressure(){cellV=null;windProbe=null;wallHit=null}
function sparkPath(a,b,seed,depth,rough=.21){
 const out=[a];
 function divide(p,q,n,i){
  if(!n){out.push(q);return}
  const dx=q[0]-p[0],dy=q[1]-p[1];
  const shift=(hrand(seed+i*71)-.5)*2*rough;
  const f=.41+.18*hrand(seed+235+i);
  const mid=[p[0]+dx*f-dy*shift,p[1]+dy*f+dx*shift];
  divide(p,mid,n-1,i*2);divide(mid,q,n-1,i*2+1)
 }
 divide(a,b,depth,1);return out
}
function plasmaV(c,pts,w,alpha){
 if(alpha<.012||pts.length<2)return;
 c.save();c.globalAlpha*=unitV(alpha);c.lineJoin=c.lineCap='round';
 if(!spareFx())lineV(c,pts,w*8,'#6841ef39');
 lineV(c,pts,w*3.4,'#a07cfe70');lineV(c,pts,w*1.68,'#d3baffca');lineV(c,pts,w,'#fffaff');
 c.restore()
}
function skyCell(side){
 const x=XS(side,378),y=169,dir=side?1:-1;
 const roots=[[-342,-74],[-229,41],[159,-91],[243,21],[-89,-105]].map(([u,v],i)=>
   sparkPath([x+dir*u,y+v],[x,y],15+i*12,5,.16));
 return {side,x,y,roots,level:.08,at:null}
}
function primeSky(f,sim){
 const side=1-sim.p,edge=XS(side,198);
 cellV={...skyCell(side),sim,edge,span:Math.max(1,Math.abs(f.x-edge))};
 flowFx(.29,(c,k)=>rayV(c,f.x,f.y,78,'#ab90ff',.74*(1-k)**2))
}
function skyPulse(t){return (.85*Math.exp(-t*6.9)+.21*Math.exp(-Math.abs(t-.155)*25))*softV((.59-t)*6)}
window.stormSignals=()=>{
 if(cellV){
  const z=cellV;
  if(z.at!==null){
   const dt=myth.clock-z.at;
   z.level=1-softV(dt/.63);
   if(dt>.73)cellV=null
  }else{
   const pr=z.sim.ps.find(q=>q.react==='over_air'&&q.live);
   if(!pr||z.sim!==flying?.sim)cellV=null;
   else z.level=Math.max(z.level,.09+.91*softV(1-Math.abs(pr.x-z.edge)/z.span))
  }
 }
 const z=cellV,shock=z&&z.at!==null?skyPulse(myth.clock-z.at):0;
 const wall=wallMotion();
 return {eruption:eruptionV?.age??-1,twin:trialV?.sky||0,charge:trialV?trialV.charge:(z?.level||0)*(gentle?.15:1),
  arcX:trialV?trialV.arms[0].root[0]/1600:(z?.x||1222)/1600,
  arcY:trialV?trialV.arms[0].root[1]/900:.189,
  rightX:trialV?trialV.arms[1].root[0]/1600:0,rightY:trialV?trialV.arms[1].root[1]/900:0,
  discharge:trialV?trialV.light:shock*(gentle?.19:1),
  bow:wall.bend/1600,bowY:wall.y/900,
  streamL:softV(magicAge('airshield',0)*2.15),streamR:softV(magicAge('airshield',1)*2.15)}
};
function drawCharge(c){
 const z=cellV;if(!z||gentle)return;
 const a=z.level*(z.at===null?1:Math.exp(-8*(myth.clock-z.at)));
 if(a<.04)return;
 c.save();c.globalCompositeOperation='lighter';
 rayV(c,z.x,z.y,221,'#6337ed',a*.54,.39);
 rayV(c,z.x,z.y,68,'#b490ff',a**3*.68,.7);
 for(let i=0;i<(spareFx()?3:5);i++){
  const f=softV((a-i*.097)*1.73),points=z.roots[i];
  const strength=.59+.27*Math.sin(19*myth.clock+4*i);
  plasmaV(c,points.slice(0,Math.ceil(points.length*f)),1.6,a*strength)
 }
 c.restore()
}
function releaseSky(x,y){
 const z=cellV||skyCell(x>800?1:0);
 cellV=z;z.at=myth.clock;z.level=1;z.sim=null;
 const path=sparkPath([z.x,z.y],[x,y],68,6,.178),dir=z.side?1:-1;
 const forks=[9,17,28,35,48].map((i,j)=>{
  const p=path[i],u=(j%2?1:-1)*dir;
  return sparkPath(p,[p[0]+u*(90+64*hrand(j)),p[1]+72+81*hrand(j+31)],97+j*33,5,.24)
 });
 const castle=XS(z.side,108);
 const traces=[[-67,544],[-42,742],[17,503],[53,666],[3,766]].map(([u,v],i)=>
  sparkPath([x,y],[castle+dir*u,v],327+i,5,.21));
 flowFx(.89,(c,k)=>{
  const t=k*.89,peak=skyPulse(t),hold=softV((.39-t)*4);
  c.globalCompositeOperation='lighter';
  rayV(c,x,gy(x),224,'#847aff',peak*.84,.095);
  rayV(c,x,y,136,'#a282ff',peak*.76);
  if(gentle){plasmaV(c,path,2.3,hold*.48);return}
  if(hold>0){
   for(let i=0;i<(spareFx()?2:5);i++)plasmaV(c,forks[i],1.4,hold*(.17+.62*peak));
   plasmaV(c,path,2.65+peak*1.74,hold*(.4+.8*peak));
   rayV(c,z.x,z.y,127,'#b98cff',peak,.64)
  }
  for(let j=0;j<(spareFx()?3:5);j++){
   const f=unitV((t-.038*j)*2.24);
   if(!f||f===1)continue;
   const pts=traces[j],end=Math.ceil(33*softV(f*2.11));
   plasmaV(c,pts.slice(Math.floor(33*f*f),end),1.66,.75*Math.sin(f*Math.PI));
   if(end>0)rayV(c,...pts[end-1],26,'#9474ee',.44*Math.sin(f*Math.PI))
  }
 })
}

// The target never takes a turn. Sample a throw against a private copy and
// display only its path. No request, damage, shield use or simulated time.
function probeWall(side,post){
 wallHit=null;
 if(!post.range)return;
 const sample=clone(post);
 sample.cores=[];sample.pups=[];
 const sim=makeSim(sample,1-side,'boulder',side?.31:Math.PI-.31,.84);
 let contact=-1;
 const points=[];
 while(!sim.done&&sim.step<140){
  const q=sim.ps[0];
  if(!q)break;
  points.push([q.x,q.y]);
  simStep(sim);
  if(contact<0&&sim.wall)contact=sim.step;
  if(contact>0&&sim.step>contact+36)break
 }
 if(contact<0||!points[contact])return;
 windProbe={side,points,contact,start:myth.clock+.51};
}
function reboundWall(f){wallHit={side:f.x<800?0:1,y:f.y,time:myth.clock}}
function wallMotion(){
 if(flying||drag)windProbe=null;
 const p=windProbe;
 if(p){
  const elapsed=myth.clock-p.start,delta=elapsed-p.contact/60;
  if(delta>=0&&!p.hit){p.hit=true;wallHit={side:p.side,y:p.points[p.contact][1],time:p.start+p.contact/60}}
  p.i=Math.max(0,elapsed-Math.min(.16,Math.max(0,delta)))*60;
  if(p.i>=p.points.length-1)windProbe=null
 }
 const age=wallHit?myth.clock-wallHit.time:2;
 if(age>.72)wallHit=null;
 const bend=gentle||!wallHit?0:age<.11?-83*softV(age/.11):-83*Math.cos((age-.11)*21)*Math.exp(-7.5*(age-.11));
 return {age,bend,y:wallHit?.y??560}
}
function drawProbe(c,side,m){
 const p=windProbe;
 if(!p||p.side!==side||!p.i)return;
 const n=Math.floor(p.i),a=p.points[n],b=p.points[n+1],f=p.i-n;
 const x=lerp(a[0],b[0],f)+(side?-1:1)*m.bend*softV(1-Math.abs(p.i-p.contact)/5);
 const y=lerp(a[1],b[1],f);
 c.save();c.globalAlpha=softV(p.i/6)*softV((p.points.length-p.i-1)/14);
 const u=p.i>p.contact?1:-1;
 c.translate(x,y);c.rotate(Math.atan2(b[1]-a[1],b[0]-a[0]));
 rayV(c,-44,0,77,'#d4e5ff',.31,.19);
 shotStone(c,'boulder',0,0,43,0,p.i*u*.067);
 c.restore()
}
function northWall(c,s,t){
 const x=XS(s,480),u=magicAge('airshield',s),time=gentle?.61:u,ground=gy(x)+6;
 const k=gentle?1:softV(u*2.15),height=503*k;
 if(k<.01)return;
 const m=wallMotion(),kick=wallHit?.side===s?m.bend:0;
 const bow=y=>kick*Math.exp(-(((ground-y-m.y)/117)**2));
 const axis=v=>bow(v*height)+8-48*(v-.35)**2-41*v**4+6*Math.sin(v*9-time*3.1);
 const cheap=spareFx(),weak=drag||flying?.sim||aimSet&&!windProbe;
 c.save();c.translate(x,ground);c.scale(s?-1:1,1);
 const opacity=k*(weak?.34:.96);
 c.globalAlpha=opacity;
 rayV(c,1,-7,146,'#99d6ff',.88,.096);
 // Broken, counter-rotating strands. The lee side is darker and narrower.
 const strands=cheap?14:31,steps=cheap?10:18;
 c.lineJoin=c.lineCap='round';
 for(let j=0;j<strands;j++){
  const phase=(time*(.48+.34*hrand(31+j))+hrand(73+j))%1;
  const len=.14+.46*hrand(j+521),base=phase*(1+len)-len;
  const pts=[],radius=16+hrand(22+j)*48;
  const angle=hrand(j)*tauV+time*(j%3===1?-2:2.6);
  for(let i=0;i<=steps;i++){
   const v=base+i*len/steps;
   if(v<0||v>1)continue;
   const a=angle+v*6.32+.65*Math.sin(v*10-time*5+j*.07);
   const r=radius*(.53+2.15*(v-.46)**2);
   pts.push([axis(v)+r*Math.cos(a)+9*Math.sin(v*23-7*time+angle),-height*v])
  }
  if(pts.length<2)continue;
  c.globalAlpha=opacity*Math.sin(phase*Math.PI)**1.7;
  const w=1.3+hrand(j+75)*3.1;
  lineV(c,pts,w*3.4,j%4?'#bac9fa12':'#16234532');
  lineV(c,pts,w,j%4?'#cef4ff64':'#33437678');
  if(j%3===1&&pts.length>3)lineV(c,pts.slice(1,-1),1.35,'#f0fbffe5')
 }
 c.globalAlpha=opacity;
 // Advected mist is split into bands only while the membrane is flexing.
 const im=tempest.imgs.yelve,sw=im.width/6,sh=im.height/6;
 const frame=Math.floor((time*.63%1)*36),slices=Math.abs(kick)>1?24:1;
 for(let i=0;i<slices;i++){
  const v=(i+.5)/slices;
  c.globalAlpha=opacity*(kick?.58:.44);
  c.drawImage(im,frame%6*sw+1,Math.floor(frame/6)*sh+1+(sh-2)*i/slices,sw-2,(sh-2)/slices,
   -104+bow((1-v)*height),-height*(1-i/slices),212,height/slices+.6)
 }
 c.globalAlpha=opacity;
 for(let j=0;j<(cheap?5:11);j++){
  const f=(time*(.39+.23*hrand(j))+hrand(j+37))%1;
  const v=f**1.7*.69,a=j*1.7+f*7;
  const X=axis(v)+Math.cos(a)*32+(j%2?1:-1)*136*(1-f)**5;
  const alpha=Math.sin(f*Math.PI);
  if(j<3){
   vaporV(c,X,-19-v*height*.53,233-96*f,68+58*f,(j%2?1:-1)*v*2.56,.97*alpha);
   vaporV(c,X*.85,-14,266-110*f,65,.058,.69*alpha)
  }
  else rockV(c,j,X,-height*v,6+hrand(j)*8,a,alpha)
 }
 if(kick){
  c.globalCompositeOperation='lighter';
  rayV(c,kick,m.y-ground,44,'#aacfff',.73*unitV(Math.abs(kick)/58),2.5)
 }
 c.restore();drawProbe(c,s,m)
}

// Cache feathered condensate once. Different orientations and rates break up the silhouette.
let vaporTileV;
function vaporV(c,x,y,w,h,r,a){
 if(a<.005)return;
 if(!vaporTileV){
  const tile=vaporTileV=document.createElement('canvas');
  tile.width=192;tile.height=96;
  const g=tile.getContext('2d'),pix=g.createImageData(192,96),data=pix.data;
  const field=Float32Array.from({length:4096},(_,i)=>hrand(i+552));
  function noise(x,y){
   const n=(Math.floor(y)*64+Math.floor(x))&4095,U=softV(x%1),V=softV(y%1);
   return lerp(lerp(field[n],field[(n+1)&4095],U),lerp(field[(n+64)&4095],field[(n+65)&4095],U),V)
  }
  for(let j=0,n=0;j<96;j++)for(let i=0;i<192;i++,n+=4){
   const u=i/96-1,v=j/48-1,p=i*.049,q=j*.045+noise(7+p*.51,1+j*.034)*1.64;
   const density=noise(p,q)*.51+noise(p*2,q*2)*.29+noise(p*4,q*4)*.14+noise(p*8,q*8)*.06;
   data[n]=142+density*83;data[n+1]=179+density*67;data[n+2]=240;
   data[n+3]=221*softV((density-.25)*2.1)*softV(1-u*u-v*v)
  }
  g.putImageData(pix,0,0)
 }
 c.save();c.translate(x,y);c.rotate(r);c.globalAlpha*=a;
 c.drawImage(vaporTileV,-w/2,-h/2,w,h);c.restore()
}
