// Frost follows the actual battlements, including the damaged silhouette.
// Prepare the rime, blue glass and icicle layers only once for each facade.
const frostJobs=new Map();
function frostLayer(im,x,y,w,h,warming=false){
 const key=x+':'+y;
 if(glazeCache.has(key))return glazeCache.get(key);
 // Bake a strip at a time before the first wave. A direct freeze can still
 // finish the same job synchronously. Never draw an unfinished surface.
 if(!frostJobs.has(key))frostJobs.set(key,bakeFrost(im,x,y,w,h));
 const job=frostJobs.get(key);
 do{
  const step=job.next();
  if(step.done){
   frostJobs.delete(key);glazeCache.set(key,step.value);return step.value
  }
 }while(!warming)
}
function* bakeFrost(im,x,y,w,h){
 const a=document.createElement('canvas');a.width=312;a.height=416;
 const g=a.getContext('2d',{willReadFrequently:true});
 g.drawImage(im,x,y,w,h,12,12,288,386);
 const pix=g.getImageData(0,0,312,416),p=pix.data,src=p.slice(),icicles=[];
 for(let v=4;v<404;v++){
  if((v-4)%10===0)yield;
  for(let u=4;u<308;u++){
  const i=4*(v*312+u);
  const alpha=src[i+3]/255;
  const upper=src[i-3741]/255,left=src[i-13]/255,right=src[i+19]/255;
  if(alpha<.12){
   if(src[i+3747]>159&&v<381){
    p[i]=174;p[i+1]=245;p[i+2]=255;p[i+3]=192;
   }
   if(v<344&&upper>.67&&src[i+2499]<24&&hrand(i)>.76)icicles.push([u,v]);
   continue
  }
  const lum=(src[i]*.25+src[i+1]*.55+src[i+2]*.2)/255;
  const snow=unitV(1-upper+.4*(2-left-right)+.006*(src[i+1]-src[i-1247]));
  const veins=Math.abs(Math.cos(u*.094+v*.065+Math.cos(v*.091+u*.04)*1.1));
  const sparkle=.21*veins**14+.125*hrand(i);
  const light=unitV(.04+lum*.79+.62*snow+sparkle);
  p[i]=5+251*light**2.1;p[i+1]=57+211*light;p[i+2]=116+184*light;
  p[i+3]=src[i+3]*(.89+snow*.11)
  }
 }
 g.putImageData(pix,0,0);
 for(const [u,v] of icicles){
  const len=8+36*hrand(u*101+v);
  paintV(g,'pusula',1,u,v+len*.39,len,len*.24,1.57,.89)
 }
 // Glaze key ridges without filling the open arches.
 g.globalCompositeOperation='source-atop';
 for(let i=0;i<8;i++){
  const dx=hrand(88+i)*244+24,dy=hrand(760+i)*310+51;
  g.save();g.translate(dx,dy);g.rotate(i*.67);
  g.globalAlpha=.57;
  g.drawImage(tempest.imgs.kemer,0,510,268,319,-39,-75,83,116);
  g.restore()
 }
 return a
}
const freezeOrigin=[null,null];
function iceSkin(c,im,x,y,w,h,H,age,s){
 const layer=frostLayer(im,x,y,w,h);
 const k=gentle?1:unitV(age/.55),T=gentle?0:myth.clock;
 const o=freezeOrigin[s]||{x:0,y:-122};
 const reach=28+318*(1-(1-k)**1.67);
 c.save();
 if(k<1){
  c.beginPath();
  for(let n=0;n<=88;n++){
   const a=n*tauV/88,r=reach*(.87+.19*hrand(n%88));
   c.lineTo(o.x+Math.cos(a)*r,o.y+Math.sin(a)*r)
  }
  c.closePath();c.clip()
 }
 c.drawImage(layer,-101,-H-8,202,H+24);
 if(k<1){
  c.globalCompositeOperation='lighter';
  const front=c.createRadialGradient(o.x,o.y,reach*.62,o.x,o.y,reach);
  front.addColorStop(0,'#50cfff00');front.addColorStop(.72,'#8eeeff83');front.addColorStop(1,'#dfffff00');
  c.fillStyle=front;c.fillRect(-95,-H,190,H+3)
 }
 c.restore();
 const formed=softV((age-.13)*2.8);
 c.save();c.globalCompositeOperation='lighter';
 rayV(c,0,-H*.52,116,'#20bfff',(.24+.06*Math.cos(T*4))*formed,1.38);
 rayV(c,0,-6,130,'#88eaff',.68*formed,.14);
 rayV(c,0,-H*.27,27,'#59eeff',formed*.68,1.74);
 c.restore();
 if(formed>0){
  for(let i of [-1,1]){
   c.save();c.scale(-i,1);
   c.beginPath();c.moveTo(-113,1);c.lineTo(-99,-33*formed);c.lineTo(-82,-54*formed);
   c.lineTo(-73,-31*formed);c.lineTo(-46,-42*formed);c.lineTo(-41,1);c.clip();
   c.drawImage(tempest.imgs.kemer,0,641,299,217,-113,-57*formed,74,59*formed);
   c.restore()
  }
 }
}
function tidalBreak(c,k,x,y,grounded){
 const dir=x>800?1:-1,ground=gy(x);
 const age=unitV(k*1.11);
 const power=grounded?.71:1;
 const size=power*455;
 const scale=northImpactScale(grounded),drop=(ground-y)/scale;
 const returnToDeck=softV(age*3.75)*Math.max(0,drop-107);
 const px=x+dir*softV(age*11)*39*scale;
 const fade=softV((1-k)*3.9),wash=softV((k-.115)*5.1)*fade;
 c.save();
 c.translate(px,ground+5);c.scale(dir*scale,scale);
 c.beginPath();c.rect(-356,-drop-612,695,614+drop);c.clip();
 rayV(c,-49,1,195*power,'#081728',wash*.89,.094);
 rayV(c,-66,0,163*power,'#78edff',wash*.72,.056);
 if(age<1){
  c.save();
  c.translate(0,grounded?0:-drop+returnToDeck);
  if(grounded)c.rotate(Math.PI*.5);
  // Match the projected point of contact in the baked 3D volume.
  volumeTileV(c,'kopuk',age,-size*.125,size*.317,size,size,1);
  c.restore()
 }
 // A tongue of foam flows back down the sloping deck after the main impact.
 for(let j=0;j<(spareFx()?5:10);j++){
  const f=unitV((k-.13-.021*j)*1.54),r=(1-(1-f)**2.4)*power;
  if(!f)continue;
  const X=48-hrand(78+j)*285*r;
  const taper=wash*Math.sin(f*Math.PI);
  rayV(c,X,-1-j%4*1.32,85*r,'#9ed9ff',taper*.49,.059);
  if(j<4)vaporV(c,X,-8,193*r,40*(1-f)+12,0,taper*.65)
 }
 c.restore()
}
function northDome(c,s,dm,t){
 const {x,y}=domeC(s),R=DOME_R;
 const age=magicAge('frost',s),T=gentle?0:t;
 c.save();c.translate(x,y);
 const forming=!gentle&&age<1.28;
 if(forming)crystalVapour(c,R,age);
 c.save();
 if(forming)iceFront(c,R,age);
 const pane=c.createRadialGradient(0,0,0,0,0,R);
 pane.addColorStop(0,'#0b3f6603');pane.addColorStop(.61,'#0a436921');pane.addColorStop(1,'#0d416870');
 c.fillStyle=pane;c.beginPath();c.arc(0,0,R,Math.PI,tauV);c.fill();
 if(!dm.sample||!bendIce(c,s,R))c.drawImage(tempest.imgs.kemer,-R*1.018,-R*1.056,R*2.036,R*1.095);
 c.restore();
 if(forming)crystalBranches(c,R,age);
 const flash=Math.exp(-Math.abs(age-.32)*12);
 rayV(c,0,-R*.934,41,'#6ee6ff',(.4+.4*flash)*(forming?softV((age-.11)*6):1));
 for(let dir of [-1,1]){
  const k=forming?softV((age-.92)*3):1;
  rayV(c,dir*R*.88,-4,106,'#6dcdff',.66*k,.115);
  const q=.6+.36*Math.sin(T*.93);
  const theta=q*Math.PI*.5;
  c.save();c.translate(dir*Math.cos(theta)*R*.94,-Math.sin(theta)*R*.94);
  c.rotate(-dir*theta);c.globalCompositeOperation='lighter';
  rayV(c,0,0,17,'#b6f4ff',.55*k,1.85);
  c.restore()
 }
 c.restore()
}
function mistBlessing(c,u,k,wind){
 // Quiet shafts under the existing cloud, following the same breeze as the drops.
 c.save();c.globalCompositeOperation='lighter';
 for(let i=0;i<4;i++){
  const q=i*2.4+u*.91;
  c.save();c.translate((i-1.5)*39+Math.cos(q)*7,-24);
  c.transform(1,0,wind*.105+.061*Math.sin(q),1,0,0);
  rayV(c,0,129,16+6*Math.sin(q),i===0?'#8bbdff':i===2?'#ded196':'#69eddc',.16+.062*Math.cos(q),11.5);
  c.restore()
 }
 for(let j=0;j<(spareFx()?4:10);j++){
  const f=(.26*u+hrand(25+j))%1;
  const X=hrand(j+70)*163-83+Math.sin(7*f+j)*13+wind*29*f,Y=290-277*f;
  const env=Math.sin(Math.PI*f)**2*(.55+.45*Math.cos(5*u+j));
  rayV(c,X,Y,12,'#67ffdb',env*.85);
  rayV(c,X,Y,3.6,'#ffefb9',env,3.6);rayV(c,X,Y,9,'#dcffe8',env,.32)
 }
 c.restore()
}
