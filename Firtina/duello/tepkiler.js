// Only the local effects use wall time. The main sim can pause on a hit without
// leaving a frozen flame behind the still moving weather.
const volumeGrid={kor:[6,6],yelve:[6,6],kopuk:[6,6],poyraz:[6,6],bulut:[6,4],girdap:[7,6],cephe:[6,6],curuf:[6,6],kil:[6,4],tac:[6,4]};
function volumeTileV(c,id,k,x,y,w,h,alpha=1){
 if(k<0||k>=1||alpha<.005)return;
 const im=tempest.imgs[id],[cols,rows]=volumeGrid[id];
 const sw=im.width/cols,sh=im.height/rows;
 const n=k*(cols*rows-1),i=Math.floor(n),f=n-i;
 const last=c.globalAlpha;
 function tile(index,a){
  c.globalAlpha=last*unitV(a);
  c.drawImage(im,index%cols*sw+1,Math.floor(index/cols)*sh+1,sw-2,sh-2,x-w*.5,y-h,w,h)
 }
 if(spareFx())tile(Math.round(n),alpha);
 else{
  tile(i,alpha*(1-f*f));
  if(f>.02)tile(i+1,alpha*f)
 }
 c.globalAlpha=last
}
function flowFx(dur,draw,cast){
 cos.push({t:0,dur,cast,wallTime:true,draw(c,k){c.save();draw(c,k);c.restore()}})
}
function reflected(c,x,ground,w,en){
 if(en<.015)return;
 c.save();c.globalCompositeOperation='lighter';
 rayV(c,x,ground,w,'#c74e14',en*.48,.083);
 for(let i=0;i<5;i++)
  rayV(c,x+(hrand(23+i)-.5)*w*.87,ground+i*2.9,w*(.14+.36*hrand(i)),i===0?'#ffad48':'#d36124',en*.54,.027);
 c.restore()
}
// Charcoal entrained in a rising draft. The warm segment follows the actual tangent.
function driftEmbers(c,x,y,t,wind,span,scale,count){
 const n=spareFx()?Math.ceil(count*.45):count;
 for(let j=0;j<n;j++){
  const seed=hrand(j+16),u=(t-.084*hrand(2*j+11))/(.35+.71*hrand(73+j));
  if(u<=0||u>=1)continue;
  const a=(seed-.5)*3.9,V=span*(.33+.64*hrand(j*4)),res=1-Math.exp(-3*u);
  const X=x+Math.sin(a)*V*res+wind*38*u*u;
  const Y=y-Math.cos(a)*V*res-48*u*u;
  const l=scale*(1-u)*(.04+.04*seed);
  c.globalAlpha=softV((1-u)*2.7);
  lineV(c,[[X-l*Math.sin(a)*V,Y+l*Math.cos(a)*V],[X,Y]],scale*(1+seed),seed>.46?'#ffc05a':'#ef662d')
 }
 c.globalAlpha=1
}
function resonance(key,x,y){
 if(key==='over_fire'||key==='over_earth')return; // Both need the actual contact event.
 if(key==='over_air'||key==='freeze')return northReaction(key,x,y);
 if(key!=='firestorm'&&key!=='sand')return materialStrike(key,x,y);
 const dir=x>800?1:-1,ground=gy(x),wind=dWind(),hot=key==='firestorm';
 if(AC&&!muted)rush(AC.currentTime,hot?920:470,.14,1.13);
 const wall=dir===1?1473:127;
 const goal=Math.abs(wall-x)<258?wall:x;
 if(hot)flowFx(1.58,(c,k)=>{
   const reach=softV(k*4.6),out=softV((1-k)*4),strength=softV(k*7)*out;
   const cx=lerp(x,goal,reach),base=gy(cx)+4;
   reflected(c,cx,ground,153,strength*(1-k*.65));
   c.translate(cx,base);
   // Grounded foot, wind-sheared tip.
   c.transform(dir,0,-.14*wind*reach,1,0,0);
   const h=345+67*reach;
   rayV(c,0,-h*.26,136,'#ea490d',.27*strength*(1-k),1.21);
   volumeTileV(c,'girdap',k,0,6,367,h,out*.98);
   if(!spareFx()){
    for(let i=0;i<14;i++){
     const u=(k-.027*i)/(.52+.19*hrand(i+19));
     if(u<0||u>1)continue;
     const a=14*u+2.4*i,R=38+u*(37+hrand(i)*66);
     if(Math.sin(a)<0)continue;
     const X=Math.cos(a)*R,Y=-u*h*.87+Math.sin(a)*R*.19;
     c.globalAlpha=strength*softV((1-u)*3);
     lineV(c,[[X,Y],[X+Math.sin(a)*R*.085,Y+3]],1.6,'#ffb54b')
    }
   }
 },{x:goal,decay:1.2});
 else flowFx(1.52,(c,k)=>{
   const u=unitV((k-.035)/.965);
   if(!u)return;
   const p=1-(1-u)**1.42,front=goal-dir*(558-721*p);
   const foot=gy(front),fade=softV(u*6)*softV((1-u)*3.8);
   c.translate(front,foot+6);c.scale(dir,1);
   // The billow travels along the deck; keep the loose sand above its surface.
   c.transform(1,dir*(gy(front+80)-gy(front-80))/160,0,1,0,0);
   rayV(c,-28,-9,270,'#271c20',.72*fade,.105);
   volumeTileV(c,'cephe',u,0,3,561,363,fade*.95);
   const n=spareFx()?7:16;
   for(let j=0;j<n;j++){
    const v=(u-hrand(j+57)*.46)/(.29+.24*hrand(j+6));
    if(v<=0||v>=1)continue;
    const speed=hrand(j+73),X=95+hrand(j)*75-240*v;
    const Y=-12-(39+131*speed)*4*v*(1-v);
    rockV(c,j,X,Y,7+12*hrand(j*13),3*j+v*4,fade*Math.sin(v*Math.PI)*.91)
   }
 })
}
// One transfer from the impact point to the secondary burn, never a radial burst.
function prominence(f){
 const dx=f.tx-f.x,dy=f.ty-f.y,L=Math.hypot(dx,dy);
 if(L<5)return;
 flowFx(.685,(c,k)=>{
  const w=clamp(1.16*L,155,247);
  c.translate(f.x,f.y);
  c.rotate(Math.atan2(dy,dx)+Math.PI*.5);
  if(dy>0)c.scale(-1,1);
  volumeTileV(c,'tac',k,w*.052,5,w,L+10,softV((1-k)*5));
  if(k>.46)rayV(c,0,-L,54,'#ff8b29',.58*Math.sin((k-.46)*5.8))
 },{x:f.tx,decay:1.9})
}
function replacesImpact(sim,f){
 return sim.fx.some(e=>e.k==='react'&&e.r!=='over_fire'&&e.x===f.x&&e.y===f.y)
}
function crimsonBurst(x,y){
 const floor=gy(x),side=x>800?-1:1,height=floor-y;
 flowFx(.88,(c,k)=>{
  const flash=Math.exp(-6*k),reach=1-Math.exp(-9*k);
  reflected(c,x+side*27*reach,floor,190,flash*(1.24-.43*unitV(height/210)));
  c.translate(x,y);c.scale(side,1);
  // The bridge cuts off the downward jet. Heat runs across the wet stones.
  c.beginPath();c.rect(-210,-315,590,315+height+5);c.clip();
  rayV(c,0,0,212,'#ef2307',.87*flash);
  rayV(c,-12,0,65,'#ff5720',.7*flash,2.09);
  const lift=reach*Math.max(0,91-height)*.57;
  volumeTileV(c,'kor',k,24*reach,116-lift,324,276,softV((1-k)*2.9));
  rayV(c,4,0,72,'#ffb632',.69*flash);
  if(gentle)return;
  // Fragments carry hot edges into the cooler air, then drop out of the flash.
  for(let j=0;j<(spareFx()?8:18);j++){
   const u=(k-.085*hrand(j+5))/(.55+.39*hrand(j+28));
   if(u<=0||u>=1)continue;
   const a=(hrand(12+j)-.57)*2.93,speed=111+hrand(63+j)*163;
   const vx=speed*Math.cos(a),vy=speed*Math.sin(a)-38;
   const dist=1-Math.exp(-4*u),X=vx*dist,Y=vy*dist+218*u*u;
   if(Y>=height+2)continue;
   const v=1-u,dx=.071*v*vx*(1-dist),dy=.071*v*(vy*(1-dist)+109*u);
   c.globalAlpha=softV(v*2.5);
   if(j%4===0)rockV(c,j,X,Y,8+9*hrand(j+47),u*6+j,v);
   rayV(c,X,Y,16*v,'#ff4006',.92*v);
   lineV(c,[[X-dx,Y-dy],[X,Y]],1.1+1.6*v,v>.51?'#ffce62':'#ff561b')
  }
 },{x,decay:4.6})
}
function newImpact(f,sim){
 const overFire=f.react==='over_fire';
 primaryImpact(f,sim,overFire?WP[f.w].dmg>=40:f.big);
 if(overFire&&sim.ev.some(e=>e.k==='react'&&e.r==='over_fire'&&e.hit)){
  // Queue after the original impact so the fire blooms in front of its dust.
  const {x,y}=f;
  cos.push({born:T0,t:0,dur:.2,wallTime:true,draw(c,k){
   const heat=softV((k-.26)/.74);
   rayV(c,x,y,49,'#b0090d',.84*heat);
   rayV(c,x,y,19,'#ff9016',heat)
  },end(){crimsonBurst(x,y)}})
 }
}
function primaryImpact(f,sim,big){
 const {x,y,w}=f,wind=dWind(),floor=gy(x),grounded=Math.abs(y-floor)<32,side=x>800?-1:1;
 const hit=sim.ev.some(e=>e.k==='hit')&&!grounded;
 const surface=hit?x-side*Math.min(42,Math.max(0,Math.abs(x-(side<0?1492:108))-63)):x;
 const reaction=replacesImpact(sim,f);
 if(isNorthShot(w))return northImpact(w,x,y,reaction,grounded&&!sim.ev.some(e=>e.k==='hit'));
 const sun=w==='flare',magma=w==='magma',hot=sun||magma||w==='chunk'||w==='lava';
 if(AC&&!muted&&big){
  const a=AC.currentTime;tone(a,hot?158:104,51,.16,.46);
  rush(a+.025,hot?2150:710,.13,.95);rush(a+.04,184,.16,.78)
 }
 // Secondary fragments are already visible in flight; leave only contact heat.
 if(w==='chunk'||reaction){
  if(hot)flowFx(.27,(c,k)=>{rayV(c,lerp(x,surface,k),y,w==='chunk'?31:81,'#ff912d',.63*(1-k)**2);if(grounded)reflected(c,x,floor,71,1-k)});
  return
 }
 if(w==='boulder'||w==='fist'){quarryImpact(x,y,WSTY[w],big);return}
 if(sun){
  flowFx(.52,(c,k)=>{
    const u=Math.exp(-7*k),z=45+33*softV(k*6);
    rayV(c,x,y,103,'#ff9d27',.73*u);
    soot(c,12,x,y,z,z,k,.84*softV(1-k*2.36));
    if(!gentle)driftEmbers(c,x,y,k,wind,99,.95,9)
  });return
 }
 if(magma||w==='lava'){
  const r=magma?1:.49;
  flowFx(magma?1.34:.64,(c,k)=>{
    const fade=softV((1-k)*3.6),u=1-Math.exp(-11*k);
    const X=lerp(x,surface,softV(k*7))+wind*32*k*k*r+side*8*k*r,Y=y+(.27-.05*u)*248*r;
    reflected(c,x,floor,114*r,Math.max(0,1-(floor-y)/190)*Math.exp(-4*k));
    rayV(c,x,y-8,125*r,'#ee5217',.47*Math.exp(-9*k));
    volumeTileV(c,'curuf',k,X,Math.min(Y,floor+22*r),226*r,249*r,fade);
    if(!gentle)driftEmbers(c,x,y,k,wind,133*r,1.28,magma?14:6)
  },{x,decay:4.3});return
 }
 // A lance drives a narrow cone away from the face. Small split impacts raise much less dust.
 const spear=w==='lance';
 flowFx(spear?.85:.54,(c,k)=>{
   const s=spear?1:.48,dx=side*s*(1-Math.exp(-4*k))*54;
   c.translate(lerp(x,surface,softV(k*11))+dx*.65+wind*k*k*35,Math.min(y+s*36,floor+14));c.rotate(side*(grounded?.18:.38));
   volumeTileV(c,'kil',k,0,0,s*131,s*151,.81*softV((1-k)*2.8))
 })
}
