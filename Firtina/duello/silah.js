const shotArt={boulder:0,spark:1,lance:2,fist:3,lava:4,chunk:4,flare:5,magma:6};
function shotStone(c,w,x,y,size,dir,turn){
 if(northShot(c,w,x,y,size,dir,turn))return;
 const id=shotArt[w],long=w==='fist'||w==='lance';
 const k=long?(id===2?2:1.35):1;
 const angle=long?dir:turn;
 paintV(c,'cephane',id,x,y,size*k,size*(id===2?.87:id===0?.89:1),angle)
}
// Grade each projectile once, retaining its silhouette, shading and fissures.
const crimsonShots=new Map();
// Track the hot edge from pickup onwards. Earlier samples retain the weapon's wake.
function crimsonWake(c,p,h,age){
 if(!fusedAt.has(p))fusedAt.set(p,p.age);
 const start=fusedAt.get(p),r=Math.max(7,p.r),low=spareFx();
 const cold=h.findIndex(q=>q.age>=start);
 if(cold!==0)wakeV(c,cold<0?h:h.slice(0,cold),p.w,r,age,dWind(),null);
 c.save();
 const stream=[];
 for(let i=Math.max(1,cold);i<h.length;i++){
  const a=h[i-1],b=h[i],u=(age-b.age)/12;
  if(u<0||u>=1||b.age<start)continue;
  const v=1-u,j=hrand(b.age+117),dy=-r*u*(.45+u)+Math.sin(b.age*.78)*u*r*.67;
  const tilt=Math.atan2(b.y-a.y,b.x-a.x);
  if(!low&&b.age%2===0)soot(c,1+b.age%3,b.x,b.y+dy,5*r,2.5*r,tilt+u,.32*v);
  c.globalAlpha=v*v;
  rayV(c,b.x,b.y+dy,3.1*r,'#cb0011',.74,.72);
  stream.push({x:b.x,y:b.y+dy,width:r*v*(.41+.33*j),v});
  if(!gentle&&b.age%2===0){
   const y=b.y+dy+(j-.48)*r*(1.9+4*u);
   lineV(c,[[b.x-8*Math.cos(tilt),y-8*Math.sin(tilt)],[b.x,y]],1.3+j,'#ffa737')
  }
  c.globalAlpha=1
 }
 // Two continuous tapered edges avoid discrete bars between simulation samples.
 if(stream.length>1){
  const tail=stream[0],head=stream.at(-1);
  const shade=c.createLinearGradient(tail.x,tail.y,head.x,head.y);
  shade.addColorStop(0,'#67061700');shade.addColorStop(.71,'#7b0417bb');shade.addColorStop(1,'#570215fd');
  function plume(width,paint){
   c.beginPath();
   for(const q of stream)c.lineTo(q.x,q.y-q.width*width);
   for(let i=stream.length-1;i>=0;i--){const q=stream[i];c.lineTo(q.x,q.y+q.width*width)}
   c.closePath();c.fillStyle=paint;c.fill()
  }
  c.globalAlpha=head.v**2;
  plume(1,shade);
  shade.addColorStop(.74,'#ff3315cd');shade.addColorStop(.96,'#ff661cff');
  plume(.31,shade)
 }
 c.restore()
}
function crimsonShot(c,w,x,y,r,age,vx){
 if(!crimsonShots.has(w)){
  const tile=document.createElement('canvas');
  tile.width=tile.height=192;
  const g=tile.getContext('2d');
  if(w==='flare')soot(g,12,96,96,192);
  else shotStone(g,w,96,96,192,0,0);
  const img=g.getImageData(0,0,192,192),p=img.data;
  for(let i=0;i<p.length;i+=4){
   const v=(p[i]*.52+p[i+1]*.38+p[i+2]*.10)/255;
   const heat=softV((v-.58)/.4);
   p[i]=37+264*v;p[i+1]=3+14*v+112*heat;p[i+2]=11+26*v*v
  }
  g.putImageData(img,0,0);crimsonShots.set(w,tile)
 }
 const sun=w==='flare',size=r*(sun?5.5:3.34);
 c.save();c.translate(x,y);c.rotate(age*(sun?.075:.061*Math.sign(vx)));
 c.drawImage(crimsonShots.get(w),-size/2,-size/2,size,size);
 c.restore()
}
function drawProj(c,pr,t){
 const {x,y,w,r,vx,vy,age}=pr;
 ribbon(c,pr);
 if(pr.react==='over_fire')return crimsonShot(c,w,x,y,r,age,vx);
 if(materialShot(c,pr))return;
 if(w==='flare'){solarShot(c,x,y,r,age*.075);return}
 shotStone(c,w,x,y,r*(w==='chunk'?2.55:2.98),Math.atan2(vy,vx),age*.061*Math.sign(vx))
}
function siegeArm(c,d,s,L,a,t){
 const ratio=d.P[s].castle/d.P[s].cmax,anchor=(ratio>.70?568:ratio>.35?601:635)-L.y;
 const shot=film||flying||animQ[0],age=shot&&shot.p===s?shot.sim.step*DT:2;
 c.save();c.translate(L.x,L.y+8);if(s)c.scale(-1,1);
 // Load-bearing timber stays below the pivot. The throwing arm has a separate local axis.
 const beam=stampV('cephane',9);
 for(const [x,y,X,Y] of [[-44,anchor+14,-31,0],[-16,anchor+20,0,0],[-56,7,7,7],[-47,anchor+14,0,6]]){
   c.save();c.translate(x,y);c.rotate(Math.atan2(Y-y,X-x));
   c.drawImage(beam,beam.width*.35,0,beam.width*.46,beam.height,0,-8,Math.hypot(Y-y,X-x),17);c.restore()
 }
 c.rotate(-(s?Math.PI-a:a)-(age<.44?Math.sin(age*17)*Math.exp(-7*age)*1.45:0));
 c.drawImage(beam,-33,-12,109,24);
 if(d.turn===s&&d.phase==='play'&&!busy()&&!pmode&&age>.5){
  const w=canAct(s)?sel.w:oppAim?.[2]||'boulder';
  if(d.P[s].devour||shotArt[w]>=4)rayV(c,67,-10,29,'#da6b33',.5);
  shotStone(c,w,67,-13,23,0,0)
 }
 c.restore()
}
