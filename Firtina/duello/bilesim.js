// The projectile's fuse, the shield crossing and the final contact are
// separate events. None of the visual clocks change projectile physics.
const materialColors={steam:'#e4eff5',magma:'#ff5715',mud:'#754326',over_water:'#44eaff',over_earth:'#7bff8a'};
const fusedAt=new WeakMap();
function materialWake(c,p,h,age=p.age){
 const key=p.react,col=materialColors[key];
 if(!col)return false;
 if(!fusedAt.has(p))fusedAt.set(p,p.age);
 const water=key==='over_water',stone=key==='over_earth',hot=key==='magma',mist=key==='steam';
 const low=spareFx(),size=Math.max(10,p.r);
 c.save();
 for(let j=1;j<h.length;j++){
  const q=h[j],prev=h[j-1],u=(age-q.age)/16;
  if(u<0||u>=1||q.age<fusedAt.get(p))continue;
  const seed=hrand(q.age+211),v=1-u,tilt=Math.atan2(q.y-prev.y,q.x-prev.x);
  const x=q.x,y=q.y+u*u*(mist?0:water?26:59);
  c.globalAlpha=v*v;
  if(mist){
   if(j%(low?4:2)===0){
    vaporV(c,x,y,71+57*u,42+59*u,tilt,1);
    c.drawImage(spr('#fff5db',1+j%3),x-28,y-22,58,46)
   }
   continue
  }
  if(stone){
   const spin=(q.age*.37+u*2),trailY=y+Math.sin(spin)*size*(.88+u*1.8);
   if(j%(low?4:2)===0){
    soot(c,j%4,x,trailY,53,27,tilt,.28*v);
    rockV(c,q.age,x,trailY,9+seed*15,tilt+u*7,v);
    rayV(c,x+4,trailY,11,'#74ec77',.58*v)
   }
   continue
  }
  if(water){
   for(const side of [-1,1]){
    const offset=side*(size*.78+Math.sin(q.age*.57+u)*7);
    const last=side*(size*.78+Math.sin(prev.age*.57+u)*7);
    const segment=[[prev.x,prev.y+last+u*u*26],[x,y+offset]];
    lineV(c,segment,v*10,'#087c9e');
    lineV(c,segment,v*4,'#abfaff');
    if(!low)discV(c,x,y+offset*(1+seed*2),1+seed*2.5,'#ecffff')
   }
  }
  if(hot){
   soot(c,13+q.age%2,x,y,55,25,tilt,.85);
   discV(c,x,y-28*u*seed,1+seed*3,'#ffb343')
  }else if(!water&&q.age%(low?3:2)===0){
   clayDrop(c,x,y+seed*17*u,2+seed*6,tilt)
  }
 }
 c.restore();return true
}
function materialShot(c,p){
 const {x,y,w,r,react:key}=p,col=materialColors[key];
 if(!col)return false;
 const a=Math.atan2(p.vy,p.vx),k=gentle?1:softV((p.age-fusedAt.get(p)+1)/6);
 const earth=key==='over_earth',water=key==='over_water',hot=key==='magma';
 const z=Math.max(10,r);
 c.save();c.translate(x,y);c.rotate(a);
 rayV(c,0,0,z*3.4,col,.52);
 if(earth){
  const ticks=p.age-fusedAt.get(p);
  const join=gentle?1:softV((ticks+1)/9);
  if(join<1)shotStone(c,w,0,0,r*2.9,0,0);
  drillV(c,p.r,join,gentle?0:ticks*.32)
 }else if(water){
  if(k<1)shotStone(c,w,0,0,r*2.9,0,0);
  paintV(c,'bilesim',3,-6.8*z*.22,0,6.8*z,4.5*z,0,k);
  vaporV(c,-z*1.6,0,z*4,z*2.7,0,.33);
 }else{
  shotStone(c,w,0,0,r*2.98,0,p.age*.061);
  if(hot||key==='mud'){
   paintV(c,'bilesim',hot?0:1,0,0,z*3.4,z*3.4,Math.PI*.5,k);
   if(hot)rayV(c,z*.33,0,z*1.36,'#ff7821',.65)
  }else{
   rayV(c,-z*.61,0,z*1.75,'#ffae55',.56);
   vaporV(c,-z*.96,0,z*4,z*3.3,0,.74)
  }
 }
 c.restore();return true
}

const deposits=[{},{}];
function materialStrike(key,x,y){
 const s=x>800?1:0;

 const mark=deposits[s][key]={time:myth.clock,x,y};
 if(key==='steam'){
  // Condensation rolls sideways and down into the bank at the gate.
  flowFx(.66,(c,k)=>{
   const reach=1-(1-k)**3,dx=lerp(x,XS(s,218),reach),dy=lerp(y,686,reach);
   rayV(c,x,y,110,'#ffe6b8',.54*Math.exp(-10*k));
   vaporV(c,dx,dy,95+214*reach,83+156*reach,0,1-k);
   vaporV(c,dx+(s?-1:1)*63*reach,dy+24,204,84,-.06,.77*(1-k))
  });return
 }
 const hot=key==='magma',dir=s?-1:1;
 flowFx(hot?1.04:1.3,(c,k)=>{
  const reach=1-Math.exp(-k*12),target=XS(s,151);
  const X=lerp(x,target,reach),Y=lerp(y,hot?clamp(y,586,735):685,reach);
  if(hot){
   rayV(c,X,Y,164,'#ff5310',.83*Math.exp(-4*k));
   volumeTileV(c,'curuf',k,X,Math.min(787,Y+57),177,179,.77*softV(3*(1-k)));
   if(!gentle)driftEmbers(c,x,y,k,0,139,1.32,17)
  }else{
   // Follow the moving front of the heavy splash with a shallow ground wave.
   const slide=softV(k*3);
   volumeTileV(c,'kil',k,target+dir*82*slide,782,311,138,.65);
   rayV(c,X,Y,108,'#392317',.65*(1-slide))
  }
  if(!gentle)throwSlag(c,mark,dir,k,hot)
 },hot?{x:XS(s,138),decay:3.2}:null)
}
function clayDrop(c,x,y,r,tilt){
 paintV(c,'bilesim',1,x,y,r*1.68,r*3.06,tilt+Math.PI*.5)
}
function throwSlag(c,mark,dir,k,hot){
 const count=spareFx()?12:31;
 for(let j=0;j<count;j++){
  const seed=hrand(j+32),u=k-.085*hrand(j*13);
  if(u<0)continue;
  const vx=dir*(35+hrand(j+17)*268),vy=-67-hrand(j*7)*376;
  const x=mark.x+vx*u,y=mark.y+vy*u+735*u*u;
  if(y>gy(x))continue;
  const r=2+seed*(hot?6:9),tilt=Math.atan2(vy+1470*u,vx);
  if(hot){
   rayV(c,x,y,r*2.25,'#ff3909',.52);
   paintV(c,'bilesim',0,x,y,r*1.71,r*3.6,tilt+Math.PI*.5);
   if(j%3===0)rockV(c,j,x,y,r*1.36,j+u*8)
  }else clayDrop(c,x,y,r,tilt)
 }
}

// The mist is bound to the bridge. Billows churn inside a fixed height band,
// leaving the standard, the HP plate and the far half of the keep readable.
function steamBank(c,s,mark){
 const t=gentle?1:myth.clock-mark.time,spread=softV(t/.48);
 const side=s?-1:1;
 c.save();c.translate(XS(s,222),773);c.scale(side,1);
 c.beginPath();c.rect(-260,-287,560,300);c.clip();
 c.globalAlpha=spread;
 rayV(c,0,-59,176,'#27394d',.81,.52);
 rayV(c,0,-8,170,'#cce9ff',.57,.084);
 const n=spareFx()?7:12;
 for(let i=0;i<n;i++){
  const seed=hrand(i+63),a=i*2.4+t*(.49+seed*.4);
  const x=(i%4-1.5)*47+17*Math.sin(a);
  const y=-52-(i%3)*44-10*Math.cos(a);
  const w=126+seed*81;
  c.drawImage(spr('#eef6fb',1+i%3),x-w*.54,y-w*.49,w*1.08,w);
  vaporV(c,x,y,w*1.21,w*.79,.22*Math.sin(a),.83)
 }
 vaporV(c,63+14*Math.sin(t),-22,333,85,0,.93);
 vaporV(c,-12,-163,211,103,.12*Math.cos(t),.65);
 c.restore()
}

// Project the deposits through the actual alpha of each intact or broken keep.
let coating;
function coatFort(c,im,sx,sy,w,h,H,s,P){
 if(P.noHeal)drawCoat(c,im,sx,sy,w,h,H,s,true);
 if(P.mud)drawCoat(c,im,sx,sy,w,h,H,s,false)
}
function drawCoat(c,im,sx,sy,w,h,H,s,hot){
 const mark=deposits[s][hot?'magma':'mud'];
 if(!mark)return;
 if(!coating){
  const canvas=document.createElement('canvas');canvas.width=279;canvas.height=405;
  coating=canvas.getContext('2d');coating.scale(1.5,1.5);coating.translate(93,265)
 }
 const g=coating,t=gentle?2:myth.clock-mark.time;
 const spread=softV(t/.25),fall=softV((t-.08)/(hot?.91:.68));
 const x=(s?-1:1)*(hot?34:18),y=hot?clamp(mark.y-775,-H*.69,-85):-H*.42;
 const width=(hot?123:181)*spread;
 g.clearRect(-93,-265,186,270);
 if(hot)rayV(g,x,y,119,'#ec4009',.61,.94);
 // Advance a jagged wetting front. The crust stays fixed as the rivulets open.
 g.save();g.beginPath();g.moveTo(-94,-260);g.lineTo(94,-260);
 for(let j=0;j<=36;j++){
  const X=94-188*j/36,tip=fall*(1.11-.36*hrand(j+81));
  g.lineTo(X,y+19+tip*(-y+43))
 }
 g.closePath();g.clip();
 paintV(g,'bilesim',hot?0:1,x,y*.5-8,width,(-y+59),0,.97);
 if(hot){
  for(let i=0;i<3;i++){
   const x0=x+21*(i-1);
   const pts=[];
   for(let j=0;j<15;j++){
    const u=j/14;
    pts.push([x0+(i-1)*u*13+Math.sin(i*4+u*13)*4+hrand(i*23+j)*5,y*(1-u)-6])
   }
   for(let j=1;j<pts.length;j++){
    const thickness=(i===1?7:4)*(1+.47*Math.cos(j*1.6+i+t*2));
    const segment=[pts[j-1],pts[j]];
    lineV(g,segment,thickness+3,'#5a1e0a');lineV(g,segment,thickness,'#ef4405');
    lineV(g,segment,thickness*.48,'#ffb82a')
   }
   const dot=pts[Math.floor((t*.58+i*.33)%1*14)];
   rayV(g,...dot,23,'#ffb331',.86,.64)
  }
 }else{
  paintV(g,'bilesim',1,34,-33,112,99,-.14,.9);
  paintV(g,'bilesim',1,-54,-21,115,77,.06,.96)
 }
 g.restore();
 g.save();g.globalCompositeOperation='destination-in';
 g.drawImage(im,sx,sy,w,h,-93,-H,186,H+5);g.restore();
 c.save();c.globalAlpha*=spread;c.drawImage(g.canvas,-93,-265,186,270);c.restore()
}
function surfaceReaction(c,s,P){
 const marks=deposits[s],hot=P.noHeal>0&&!P.mud;
 const mark=marks[hot?'magma':'mud'];
 if((hot||P.mud)&&mark){
  const t=gentle?2:myth.clock-mark.time;
  const k=softV((t-.26)/.63),dir=s?-1:1,x=XS(s,171);
  c.save();c.globalAlpha=k;
  rayV(c,x,775,155,'#170e0a',.97,.12);
  const width=hot?155:236;
  for(let j=0;j<3;j++){
   const X=x+dir*(j-1)*width*.32,Y=gy(X);
   paintV(c,'bilesim',hot?0:1,X,Y-3,width*.69,hot?20:33,0,.96);
   if(hot){
    reflected(c,X,Y,74,.61+.25*Math.sin(t*4+j));
    rayV(c,X,Y-7,65,'#fb4b07',.58,.38);
    if(!gentle)cindersV(c,X,Y-4,42,59,t+j,0,4)
   }else{
    const u=(t*.53+j*.29)%1;
    paintV(c,'bilesim',1,X,Y-5,49,18+6*Math.sin(u*Math.PI),.04);
    rayV(c,X-5,Y-11,22,'#ffe0a4',.56,.088)
   }
  }
  c.restore()
 }
 if(P.blind&&marks.steam)steamBank(c,s,marks.steam)
}

// Water unseats the actual ice arch. Narrow sectors peel from the contact
// in sequence and are pulled down into a return current along the deck.
function waterContact(sim,f){
 // Replay up to the contact so earlier damage, reflection and rune pickups
 // participate in the very same priority decision as the action log.
 const at=clone(sim.S);
 applyEvents(at,sim.p,sim.ev.slice(0,f.index));
 const removed=stripOne(at,f.s);
 if(!removed)return null;
 sim.washed=removed;
 for(const ward of removed.wards||[null])washShield(f.s,f.x,f.y,removed,ward);
 return removed
}
function washShield(s,x,y,def,ward){
 const C=domeC(s),R=DOME_R;
 let tile=null;
 if(def.type!=='ice'){
  // Use the original arch's falling sectors with the pixels of the
  // actual barrier. Capture the barrier alone, never the background.
  tile=document.createElement('canvas');tile.width=2*R;tile.height=R;
  const g=tile.getContext('2d'),t=performance.now()/1000;
  if(ward){C.x=ward.x;C.y=ward.y+87}
  else if(!def.dome){C.x=XS(s,def.type==='fire'?520:480);C.y=gy(C.x);y=C.y-R*.6}
  if(!def.dome)x=C.x;
  g.translate(R,R);
  if(!ward&&!def.dome)g.scale(.68,R/520);
  g.translate(-C.x,-C.y);
  if(ward)drawObs(g,ward,null,t);
  else if(def.dome)drawDome(g,s,def.dome,t);
  else if(def.type==='wall')northWall(g,s,t);
  else drawCurtain(g,s,t)
 }
 const theta=Math.atan2(y-C.y,x-C.x);
 const contact=clamp(theta>0?-Math.PI:theta,-Math.PI,0);
 const side=s?-1:1;
 flowFx(1.43,(c,k)=>{
  const t=k*1.43,fade=softV((1-k)*3.8);
  const pull=softV(t*1.4),sink=C.x+side*(R*.56+115*pull);
  rayV(c,x,y,159,'#42ecff',.76*Math.exp(-6*t));
  rayV(c,sink,771,216,'#48dbff',fade*.73,.12);
  const n=spareFx()?14:27;
  for(let j=0;j<n;j++){
   const a=-Math.PI+j*Math.PI/n,b=a+Math.PI/n,mid=(a+b)*.5;
   const age=Math.max(0,t-.139*Math.abs(mid-contact));
   const u=unitV(age/(.62+.18*hrand(j+42)));
   if(u>=1)continue;
   const p=1-(1-u)**2,ox=Math.cos(mid)*R,oy=Math.sin(mid)*R;
   const X=lerp(C.x+ox,sink,p*.93)+side*46*Math.sin(u*Math.PI);
   const Y=lerp(C.y+oy,C.y-5,u*u)-Math.sin(u*Math.PI)*(32+32*hrand(j+17));
   c.save();c.translate(X,Y);c.rotate((hrand(j+22)-.5)*5*u);
   c.scale(1-u*.71,1-u*.68);c.translate(-ox,-oy);
   c.globalAlpha=softV((1-u)*3);
   c.beginPath();c.moveTo(0,0);c.arc(0,0,R*1.16,a-.006,b+.006);c.closePath();c.clip();
   if(tile)c.drawImage(tile,-R,-R);else c.drawImage(tempest.imgs.kemer,-R*1.018,-R*1.056,R*2.036,R*1.095);
   c.restore()
   if(age>.01&&j%2===0)rayV(c,X,Y,42,'#71faff',.43*(1-u))
  }
  // A crest follows the fragments, rolling back away from the keep.
  const front=softV(t*2.2),X=lerp(x,sink,front),Y=lerp(y,764,front);
  c.save();c.translate(X,Y);c.scale(-side,1);
  volumeTileV(c,'kopuk',unitV(k*1.13),-22,Math.min(59,gy(X)+12-Y),275,244,fade);
  c.restore();
  const wash=softV((t-.26)*3)*fade;
  for(let j=0;j<6;j++){
   const z=hrand(23+j),xx=sink+side*(j-2)*37*pull;
   vaporV(c,xx,gy(xx)-11-z*10,136,39+z*18,0,wash*.89)
  }
  if(!gentle)sprayNorth(c,x,y,k*1.5,.65,true)
 })
}
