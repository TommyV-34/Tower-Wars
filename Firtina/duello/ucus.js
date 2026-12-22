function stormEvent(f,sim){
 if(f.k==='react'&&f.r==='over_earth')stoneStrike(f);
 if(f.k==='bore')boreIce(f);
 if(f.k==='fuse'&&f.r==='over_air'){primeSky(f,sim);return}
 if(f.k==='deflect')reboundWall(f);
 const {x,y}=f;
 if(f.k==='curtain'){
  const side=x<800?0:1;
  myth.wounds[side]={t:myth.clock,y};
  sfx('pw_fire',false,x)
 }
 if(f.k==='boom'||f.k==='skid'){
  if(Math.abs(y-gy(x))<52){
   myth.scars.push({x,r:f.big?114:55,heat:['magma','flare','lava'].includes(f.w),time:myth.clock});
   if(myth.scars.length>9)myth.scars.shift()
  }
 }
 if(f.k==='fuse'||f.k==='pup'){
  const fusion=f.k==='fuse',u=sim.S.pups.find(v=>v.x===x&&v.y===y);
  const type=u?.type||Object.keys(PU).find(key=>PU[key].c===f.c);
  const col=type?PU[type].c:'#b2a6c4',p=sim.p??0,where=launchPt(p);
  if(AC&&!muted){[392,587,784].forEach((hz,i)=>tone(AC.currentTime+i*.061,hz,hz*1.003,.034,.34))}
  cos.push({t:0,dur:.68,draw(c,k){
   c.save();c.translate(x,y);
   if(fusion){
    for(let j=0;j<7;j++){
     const a=j*2.4+k*.8,r=14+k*66;
     rockV(c,j,Math.cos(a)*r,Math.sin(a)*r,14,a+k*4,1-k)
    }
   }else{
    const v=k*k;
    if(type)tokenV(c,type,(where.x-x)*v,(where.y-y)*v-95*Math.sin(k*Math.PI),46*(1-v));
    arcV(c,0,0,29+68*k,0,tauV,3*(1-k),col)
   }
   c.restore()
  }})
 }
}
function scald(c,d,t){
 for(const a of myth.scars){
  const u=myth.clock-a.time;
  rayV(c,a.x,gy(a.x)+4,a.r,'#170e17',.92,.18);
  if(a.heat)rayV(c,a.x,gy(a.x),a.r*.69,'#fe6129',.64*Math.exp(-u*.38),.096)
 }
}
function quarryImpact(x,y,style,big){
 const hot=style==='fire'||style==='sun',plain=style==='stone',shade=hot?'#ff8228':plain?'#f1c283':'#79ffb7';
 const scale=big?1:.62,side=x>800?-1:1,wind=dWind();
 if(AC&&!muted&&big){
  const a=AC.currentTime;tone(a,hot?158:104,51,.16,.46);
  rush(a+.025,hot?2150:710,.13,.95);rush(a+.04,184,.16,.78)
 }
 cos.push({t:0,dur:big?1.16:.76,draw(c,k){
  const u=1-k,r=scale*unitV(1-(1-k*1.2)**6);
  c.save();c.translate(x,y);c.scale(side,1);
  rayV(c,0,0,303*scale,shade,.65*u**3);
  rayV(c,0,gy(x)-y,248*scale,shade,.68*u**3,.116);
  if(big&&!gentle){
    const z=263*(1-u**4);
    c.globalAlpha=.36*u*u;arcV(c,0,0,z,0,tauV,6*u,shade,z*.83,.55);
    c.globalAlpha=1
  }
  for(let j=0;j<(QUAL.lv?5:2);j++){
   const a=j*2.4,v=k*(1+.5*hrand(j)),R=scale*(76+j*16);
   paintV(c,'blast',2,Math.cos(a)*R*v+wind*side*k*52,Math.sin(a)*R*v-67*v,(1+k)*R,(1+k)*R,j+k*.6,.67*u*softV(k*13))
  }
  if(!plain)paintV(c,'blast',hot?0:1,0,-k*19,r*(hot?225:266),r*214,k*(hot?.7:-.3),u**1.5);
  if(hot){
   for(let j=0;j<(big?6:3);j++){
    const a=(j*2.4+1.7),v=k*(.34+.7*hrand(j+9));
    paintV(c,'blast',3,Math.cos(a)*v*165,Math.sin(a)*v*145-71*v,scale*(45+110*k),44*scale,a,.88*u**1.7)
   }
  }
  for(let i=0;i<(QUAL.lv?23:11);i++){
   let a=i*2.4,l=scale*(102+230*hrand(5*i+2)),v=k*(1+.28*Math.sin(i)),X=l*Math.cos(a)*v,Y=l*(Math.sin(a)-.61)*v+350*v*v;
   if(y+Y>gy(x+X*side))continue;
   rockV(c,i,X,Y,(12+24*hrand(i+4))*scale,i+v*(5+i%6),unitV(u*3))
  }
  rayV(c,0,0,65*scale,hot?'#ffe278':shade,.72*u**8);
  c.restore()
 }})
}
