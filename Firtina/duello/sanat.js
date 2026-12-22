const elShade=k=>({fire:'#ff8148',earth:'#74e7b1',water:'#67e2ff',air:'#ceacff'})[k],tauV=2*Math.PI;
const discV=(c,x,y,r,col)=>{c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,tauV);c.fill()};
const glintsV=new Map();
function rayV(c,x,y,r,col,alpha=1,aspect=1){
 if(alpha<.004||r<=0)return;
 let im=glintsV.get(col);
 if(!im){
  im=document.createElement('canvas');im.width=im.height=128;const g=im.getContext('2d');
  const grad=g.createRadialGradient(64,64,0,64,64,64);grad.addColorStop(0,col);grad.addColorStop(.3,col+'87');grad.addColorStop(1,col+'00');
  g.fillStyle=grad;g.fillRect(0,0,128,128);glintsV.set(col,im)
 }
 const a=c.globalAlpha;c.globalAlpha=a*alpha;c.drawImage(im,x-r,y-r*aspect,2*r,2*r*aspect);c.globalAlpha=a
}
function lineV(c,points,w,color){
 c.beginPath();c.moveTo(...points[0]);for(let i=1;i<points.length;i++)c.lineTo(points[i][0],points[i][1]);
 c.lineWidth=w;c.strokeStyle=color;c.stroke()
}
function arcV(c,x,y,r,a,b,w,col,h=r,tilt=0){
 c.strokeStyle=col;c.lineWidth=w;c.beginPath();c.ellipse(x,y,r,h,tilt,a,b);c.stroke()
}
// Rasterize the weave at 2x in local coordinates. Keep the pole attached to
// the tower on every frame. Weather flashes and aim wind invalidate instantly.
const bannerTiles=[null,null];
function cachedStandard(c,side,dir,state){
 let tile=bannerTiles[side];
 if(!tile){
  const surface=document.createElement('canvas');
  surface.width=848;surface.height=510;
  tile=bannerTiles[side]={surface,g:surface.getContext('2d'),time:-1};
  tile.g.setTransform(2,0,0,2,424,50)
 }
 if(tile.dir!==dir||state.t<tile.time||state.t-tile.time>=1/30-.001||
   Math.abs(tile.flash-state.flash)>.01||Math.abs(tile.wind-state.wind)>.02||
   Math.abs(tile.storm-state.storm)>.03){
  tile.g.clearRect(-212,-25,424,255);
  tempest.standard(tile.g,0,0,dir,state);
  tile.dir=dir;tile.time=state.t;tile.flash=state.flash;
  tile.wind=state.wind;tile.storm=state.storm
 }
 c.drawImage(tile.surface,-212,-25,424,255)
}
function drawFort(c,s,el,P,t,mk){
 if(typeof trimReady!=='undefined'&&!trimReady)return priorFort(c,s,el,P,t,mk);
 const R=hitR[s].castle,frac=P.castle/P.cmax,bad=frac<=.7,dead=P.castle<=0;
 const x=XS(s,107.5),floorY=775,col=elShade(el),weather=tempest.state;
 const cold=polar(el),im=cold?tempest.imgs.kutup:tempest.imgs.burc,fire=el==='fire';
 const [sx,sy,w,h]=el==='water'?(bad?[3,636,627,580]:[5,0,624,613]):
   el==='air'?(bad?[633,636,618,582]:[636,0,615,613]):fire?(bad?[4,636,614,569]:[33,0,584,610]):(bad?[624,635,620,571]:[625,50,610,560]);
 c.save();c.translate(x,floorY);
 if(trialV&&!gentle)trialRecoil(c,trialV,s);
 if(eruptionV&&!gentle)volcanicRecoil(c,s);
 if(surgeV&&!gentle)waveRecoil(c,s);
 if(!dead&&weather.ice&&(frostV.awake>0||surgeV)&&!glazeCache.has(sx+':'+sy))frostLayer(im,sx,sy,w,h,true);
 if(riftEvent&&!gentle)canyonRecoil(c,s);
 rayV(c,0,-2,132,'#030712',1,.143);
 const f=dead?Math.min(1,R.fall?R.fall.t/(el==='earth'?.83:1.04):1):0;
 const roof=frac<=.35?48:bad?20:0;
 const fault=!dead&&cos.find(o=>o.fault===s);
 if(fault&&!gentle)stoneRecoil(c,fault);
 if(!dead){
   c.save();c.translate(0,-297+roof);
   lineV(c,[[0,41],[0,bad?132:84]],3.6,'#281f1d');
   if(weather.ice)c.scale(.57,.92);
   cachedStandard(c,s,['fire','earth','water','air'].indexOf(el),{...weather,wind:D()?.range&&weather.ice? .27+.53*frostV.storm:dWind(),t:gentle?0:t});
   c.restore()
 }
 c.translate(gentle?0:R.hit*Math.sin(t*82)*4,0);
 const Ht=(fire?257:252)-roof;
 const sprite=(u,v,sw,sh,X,Y,W0,H0)=>c.drawImage(im,sx+u*w,sy+v*h,sw*w,sh*h,X,Y,W0,H0);
 c.save();c.beginPath();c.rect(-170,-300,340,310);c.clip();
 if(!dead){
  drawFiltered(c,'keep-'+el+'-'+roof,im,sx,sy,w,h,-93,-Ht,186,Ht+5);
  keepLight(c,im,sx,sy,w,h,Ht,weather,frac,gentle?0:t,s);
  if(cold)livingNorth(c,el,Ht,t,bad);
  if(P.frozen)iceSkin(c,im,sx,sy,w,h,Ht,magicAge('freeze',s),s);
  else if(surgeV&&surgeV.age>iceHit+.077*s){
   const age=surgeV.age-iceHit-.077*s;
   c.save();c.globalAlpha=.87*softV(age/.24)*(1-softV((age-1.60)/1.75));
   if(!gentle&&age<.75){
    c.beginPath();c.moveTo(-102,16);
    const edge=27-(Ht+90)*(1-(1-age/.75)**2);
    for(let i=-102;i<=102;i+=6)c.lineTo(i,edge+24*hrand(i+351)+12*Math.sin(.081*i));
    c.lineTo(102,16);c.closePath();c.clip()
   }
   c.drawImage(frostLayer(im,sx,sy,w,h),-101,-Ht-8,202,Ht+24);c.restore()
  }
  if(P.mud||P.noHeal)coatFort(c,im,sx,sy,w,h,Ht,s,P);
  if(fault)stoneFault(c,fault,im,sx,sy,w,h,Ht);
  if(bad){
   const deep=frac<=.35;
   for(let i=0;i<(deep?13:6);i++){
    const x0=(i%2?1:-1)*(40+hrand(27*i)*46);
    rockV(c,i,x0,-2-hrand(i)*7,14+hrand(7*i)*22,i)
   }
   for(let i=0;i<(deep?3:1);i++){
    const px=fire?(i-1)*43:(1-i)*55,py=-Ht*(i===1?.8:.64);
    rayV(c,px,py,26,'#1a131a',.72,1.4);
    rayV(c,px,py+10,19,'#d15e2e',.37+.12*Math.sin(t*7+i));
    for(let k=0;k<(QUAL.lv?4:2);k++){
     const u=((gentle?0:t)*.44+i*.36+k*.25)%1;
     paintV(c,'blast',2,px+u*dWind()*31,py-u*83,40+u*60,46+u*73,i+u,.56*(1-u))
    }
   }
  }
 }
 else{
   for(let j=0;j<11;j++){
    const k=j/11,dx=186*(k-.5),v=(.027+.045*Math.sin(j*17))*f;
    c.save();c.translate(dx+9+(j-5)*4*f,0);
    c.rotate((j-5)*(el==='earth'?-.053:.098)*f);
    const broken=Math.max(0,Math.sin(j*31+s))*41;
    const Y=(.83+v)*Ht*f*f+broken;
    sprite(k,0,1/11,1,-9,-Ht+Math.min(Y,Ht-28-13*Math.sin(j*2)),18,Ht+4);c.restore()
   }
 }
 c.restore();
 if(dead&&f>.5){
  c.save();c.globalAlpha=Math.min(1,(f-.5)*3);
  for(let j=0;j<17;j++){
   const u=hrand(j*41+2),dx=(j-8)*12,h0=15+(1-Math.abs(dx)/108)*(20+u*24);
   c.save();c.translate(dx,4);c.rotate(.95*(u-.5));
   sprite(.17+hrand(31*j)*.52,.79,.116,.206,-13,-h0,26,h0+8);
   c.restore()
  }
  rayV(c,0,-11,97,cold?col:el==='earth'?'#62ebbd':'#ed5924',.39,.28);
  c.restore()
 }
 if(!dead){
  wetStone(c,s,P.frozen?'water':el,t,frac,weather);
  rayV(c,0,-37,54,P.frozen?'#74edff':cold?col:el==='fire'?'#ff5b08':'#ffc456',.19+.044*Math.sin(t*7));
  if(R.flash>0||weather.flash>.01){
   c.save();c.globalCompositeOperation='lighter';
   rayV(c,s?-42:42,-152,121,R.flash>.1?'#ff8c46':'#b4baff',Math.min(.43,.3*R.flash+weather.flash*.37));c.restore()
  }
  if(!cold)for(let j=0;j<2;j++){
   let x0=j?58:-58;rayV(c,x0,-49,24,'#ff8228',.3+.13*Math.sin(t*11+j));
   for(let k=0;k<4;k++){let q=(t*.61+k*.26+j*.4)%1;c.globalAlpha=1-q;discV(c,x0+q*(dWind()*31+Math.sin(q*6+j)*4),-47-q*37,1.8,'#ffce63')}
  }
  c.globalAlpha=1;
 }
 c.restore()
}
function damageCall(s,m,y){
 const prev=floats.find(q=>q.dmg&&q.wall===s&&q.t<.39);
 const all=(prev?.amount||0)+m;
 const item=prev||{x:XS(s,304),y:y-56,dmg:1,wall:s};
 if(!prev){
  for(const q of floats)if(q.wall===s&&q.y>item.y-60&&q.y<item.y+60){q.y=item.y-65;q.t=Math.max(q.t,1.14)}
  floats.push(item)
 }
 Object.assign(item,{amount:all,t:0,txt:'−'+all,big:all>=CFG.feel.big,c:all>=CFG.feel.big?'#ffd47a':'#ff8360'})
}
function pickupText(label,c,labels){
 const m=c.getTransform(),x=(label.x*m.a+m.e)/cv.width,y=(label.y*m.d+m.f)/cv.height;
 const px=clamp(x,.17,.83),start=clamp(y,.23,.61),step=.075;
 let py=start;
 for(let i=0;i<=10;i++){
  const candidate=start+Math.ceil(i/2)*(i%2?step:-step);
  if(candidate<.225||candidate>.64)continue;
  if(!labels.some(a=>Math.abs(a.x-px)<.266&&Math.abs(a.y-candidate)<.072)){py=candidate;break}
 }
 labels.push({x:px,y:py});
 return {...label,x:(px*cv.width-m.e)/m.a,y:(py*cv.height-m.f)/m.d}
}
