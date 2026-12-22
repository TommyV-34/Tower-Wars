const coreOrder=['fire','water','earth','air'];
// All angles, phases and particles here are local to the renderer.
const unitV=x=>Math.max(0,Math.min(1,x)),softV=x=>{x=unitV(x);return x*x*(3-2*x)};
const atlasV={
 bilesim:[[2,22,614,598],[633,39,620,573],[6,744,620,378],[627,680,627,478]],
 cekirdek:[[25,49,570,751],[596,49,570,751],[1177,49,570,751]],
 pusula:[[9,12,337,346],[363,94,362,187],[731,24,346,322],[12,395,336,263],[362,388,351,281],[718,415,362,212],[9,683,346,332],[361,728,363,247],[726,677,353,340],[15,1046,342,368],[364,1011,339,397],[703,1025,383,398]],
 vadi:[[24,0,359,415],[433,0,369,416],[854,0,367,415],[50,418,316,409],[415,425,445,399],[929,418,244,401],[0,947,410,232],[415,832,427,388],[856,889,375,322]],
 cephane:[[31,206,350,292],[428,205,387,285],[832,248,416,205],[4,518,432,293],[462,510,350,298],[846,466,406,348],[18,826,401,386],[518,808,202,410],[818,818,435,405],[8,52,1237,132]],
 brass:[[24,11,578,584],[654,4,571,586],[39,651,553,541],[649,623,581,573]],
 cast:[[1,1,558,644],[626,1,621,629],[1,743,624,444],[628,644,625,603]],
 blast:[[3,5,500,483],[520,6,492,458],[1037,1,493,481],[4,626,502,219],[677,468,177,551],[1026,488,495,502]],
 relics:[[5,1,401,381],[429,5,393,372],[893,1,307,378],[4,385,410,420],[449,378,356,422],[870,383,364,415],[6,818,396,415],[404,801,432,436],[837,800,416,426]]
};
const stampsV=new Map();
// Prefilter small atlas sprites once with enough resolution for impact zoom.
// Keep only the current screen scale for each sprite, even after rotation.
const projectedTiles=new Map();
function drawFiltered(c,key,img,sx,sy,sw,sh,x,y,w,h){
 const scale=K*DPR*1.24;
 const width=Math.min(sw,Math.ceil(w*scale)),height=Math.min(sh,Math.ceil(h*scale));
 let tile=projectedTiles.get(key);
 if(!tile||tile.width!==width||tile.height!==height||tile.source!==img){
  const canvas=document.createElement('canvas');canvas.width=width;canvas.height=height;
  const g=canvas.getContext('2d');g.imageSmoothingQuality='high';
  g.drawImage(img,sx,sy,sw,sh,0,0,width,height);
  tile={width,height,source:img,canvas};projectedTiles.set(key,tile)
 }
 c.drawImage(tile.canvas,x,y,w,h)
}
function stampV(sheet,i){
 const key=sheet+i;
 if(stampsV.has(key))return stampsV.get(key);
 const im=tempest.imgs[sheet==='stone'?'metal':sheet],rect=sheet==='stone'?[i%6*192,Math.floor(i/6)*192,192,192]:atlasV[sheet][i];
 const [x,y,w,h]=rect,sc=Math.min(1,(sheet==='relics'||sheet==='brass'?144:sheet==='cast'?438:sheet==='cephane'&&i===9?568:300)/Math.max(w,h));
 const tile=document.createElement('canvas');tile.width=Math.round(w*sc);tile.height=Math.round(h*sc);
 const g=tile.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(im,x,y,w,h,0,0,tile.width,tile.height);
 // One-time weather grade, keeping metal cool and the luminous areas amber.
 if(sheet==='cast'||sheet==='blast'||sheet==='cephane'){
  const pixel=g.getImageData(0,0,tile.width,tile.height),p=pixel.data;
  for(let j=0;j<p.length;j+=4){
   const y=(p[j]*.29+p[j+1]*.57+p[j+2]*.14),a=sheet==='cephane'?.13:.29;
   p[j]=p[j]*(1-a)+y*a;
   p[j+1]=p[j+1]*(1-a)+y*a+2;
   p[j+2]=p[j+2]*(1-a)+y*a+Math.max(0,11-y*.07)
  }
  g.putImageData(pixel,0,0)
 }
 // Discard the nearly invisible atlas matte before GPU compositing.
 if(sheet==='blast'||sheet==='cast'||sheet==='cephane'||sheet==='vadi'){
  const data=g.getImageData(0,0,tile.width,tile.height),a=data.data;
  for(let j=3;j<a.length;j+=4){
   const u=(j>>2)%tile.width,v=Math.floor((j>>2)/tile.width);
   const edge=Math.min(u,v,tile.width-1-u,tile.height-1-v);
   a[j]=a[j]<9?0:a[j]*unitV(edge/(sheet==='blast'?5:2))
  }
  g.putImageData(data,0,0)
 }
 stampsV.set(key,tile);return tile
}
function paintV(c,key,id,x,y,w,h=w,rot=0,opacity=1){
 if(opacity<=.005||w<=0||h<=0)return;
 c.save();c.translate(x,y);c.rotate(rot);c.globalAlpha*=unitV(opacity);
 c.drawImage(stampV(key,id),-w/2,-h/2,w,h);c.restore()
}
function rockV(c,i,x,y,r,ang,al=1){paintV(c,'stone',24+(i&3),x,y,r,r,ang,al)}
function gemV(c,x,y,r,shade,angle=0){
 c.save();c.translate(x,y);c.rotate(angle);
 shardPath(c,[[0,-r],[.67*r,0],[0,r],[-.67*r,0]],shade,'#361d18',1.4);
 shardPath(c,[[0,-r],[0,.18*r],[-.67*r,0]],'#fff1cb',null);c.restore()
}
function skyRing(c,r,tilt,spin,ratio,al){
 c.save();c.rotate(tilt);c.scale(1,ratio);
 paintV(c,'relics',8,0,0,r*2,r*2,spin,al);c.restore()
}
function tokenV(c,type,x,y,size){
 const im=PUIMG[type];
 if(imgOk(im))c.drawImage(im,x-size/2,y-size/2,size,size);
 else drawIcon(c,type,x,y,size*.61,PU[type].c)
}
function drawPup(c,u,t){tokenV(c,u.type,u.x,u.y+(gentle?0:Math.sin(t*1.32+u.id)*2),54)}
function irisV(c,x,y,r,col,t){
 c.save();c.translate(x,y);c.rotate(t);
 arcV(c,0,0,r,0,tauV,3.7,'#100e1ad9');
 arcV(c,0,0,r,0,tauV,1.5,col);
 for(let i=0;i<4;i++){c.rotate(Math.PI/2);gemV(c,0,r,7,col);arcV(c,0,0,r+6,.25,1.32,1.6,col)}
 c.restore()
}
function sleepCore(){}
function coreTile(el,sealed=false){
 if(el==='air')return stampV('vadi',sealed?1:0);
 const tile=stampV('cekirdek',coreOrder.indexOf(el));
 if(!sealed)return tile;
 const key='sealed-'+el;
 if(!stampsV.has(key)){
  // Keep the approved bronze lock and chains over the selected material.
  const canvas=document.createElement('canvas');canvas.width=canvas.height=300;
  const g=canvas.getContext('2d');
  g.drawImage(tile,0,0,300,300);
  g.beginPath();
  g.moveTo(48,76);g.lineTo(65,61);g.lineTo(246,230);g.lineTo(227,246);g.closePath();
  g.moveTo(221,55);g.lineTo(242,74);g.lineTo(68,247);g.lineTo(50,225);g.closePath();
  g.rect(99,105,101,107);g.clip();
  g.drawImage(stampV('vadi',1),0,0,300,300);
  stampsV.set(key,canvas)
 }
 return stampsV.get(key)
}
function coreMotion(c,el,t){
 if(gentle||el==='air')return;
 c.save();c.globalCompositeOperation='lighter';
 if(el==='fire'){
  const pulse=.48+.12*Math.sin(7*t)+.09*Math.cos(13*t);
  rayV(c,2,7,23,'#ff630c',pulse,1.16);
  for(let i=0;i<4;i++){
   const u=(t*.67+i*.25)%1;
   c.globalAlpha=Math.sin(u*Math.PI);
   discV(c,8*Math.sin(t*3+i*5)+i*3-4,12-33*u,1.6-u*.6,'#ffd666')
  }
 }else if(el==='water'){
  const u=t*.64%1,a=u*3.7;
  rayV(c,3-13*Math.cos(a),4-12*Math.sin(a),12,'#58daff',.58*Math.sin(Math.PI*u));
  c.globalAlpha=Math.sin(Math.PI*u);
  lineV(c,[[4,18+20*u*u],[4,20+21*u*u]],2,'#98faff')
 }else{
  const u=t*.43%1,s=Math.sin(u*Math.PI);
  rayV(c,1,13,22,'#7bec3a',.15+.3*s);
  c.globalAlpha=s;
  lineV(c,[[2+12*u,12-24*u],[6+10*u,11-24*u]],2.6,'#deffaf')
 }
 c.restore()
}
function drawCore(c,co,mel,t,d,sel){
 if(!d.range&&!trimReady)return priorCore(c,co,mel,t,d,sel);
 const x=co.x,y=co.y+(gentle?0:2*Math.sin(t*1.2+co.id)),age=magicAge('reborn',co.id);
 const k=co.seal!=null,b=magicAge('seal',co.id),lock=k?softV((b-.17)*4.4):0;
 const size=(.7+.3*softV(age*3.5))*(k?92:86);
 c.save();c.translate(x,y);
 c.save();c.scale(size/86,size/86);
 if(lock<1){
  const gem=coreTile(mel);
  drawFiltered(c,'core-'+mel,gem,0,0,gem.width,gem.height,-38.27,-43,76.54,86);
  coreMotion(c,mel,t+co.id*.73)
 }
 if(k){
  const gem=coreTile(mel,true);c.globalAlpha*=lock;
  drawFiltered(c,'locked-'+mel,gem,0,0,gem.width,gem.height,-38.27,-43,76.54,86)
 }
 c.restore();
 if(pmode&&['seal','devour','current'].includes(pmode.id)){
  const r=sel?53:47;
  for(let j=0;j<4;j++){
   const a=j*Math.PI/2;
   arcV(c,0,0,r,a-.28,a+.28,6,'#172131');
   arcV(c,0,0,r,a-.28,a+.28,sel?4:2,sel?'#ffda85':'#f5eee4')
  }
 }
 c.restore()
}
function wetStone(c,s,el,t,frac,weather){
 const T=gentle?0:t,m=el==='fire',col=polar(el)?elShade(el):m?'#ff7121':'#ffc96b',n=.5+.23*Math.sin(T*6+s)+.14*Math.cos(T*13);
 c.save();
 rayV(c,0,1,111,'#160f19',.95,.12);
 c.globalCompositeOperation='lighter';
 for(let j=0;j<8;j+=QUAL.lv?1:3){
  const X=Math.sin(j*43+T*2)*7,Y=3+j*2.8;
  rayV(c,X,Y,46+Math.cos(j*3)*18,col,.29*n*(1-j*.09),.061)
 }
 rayV(c,0,-44,45,col,n*.35,1.3);
 if(frac>.35){
  rayV(c,0,m?-168:-179,24,col,.19+.17*n,1.45);
  for(let j of [-1,1])rayV(c,j*57,-64,17,col,.41*n,1.4)
 }
 if(weather.flash>.025)rayV(c,s?-61:61,-147,138,'#a6caff',weather.flash*.47,1.6);
 c.restore()
}
function metalTrim(schools=coreOrder){
 const portraits={devour:['vadi',2],curtain:['vadi',4],crimson:['cast',2],seal:['vadi',1],skystone:['blast',4],quake:['cast',3]};
 for(const [name,idx] of Object.entries(shotArt))if(name!=='chunk')portraits[name]=['cephane',idx];
 northNames.forEach((name,i)=>portraits[name]=['pusula',i]);
 for(const [name,slot] of Object.entries(portraits)){
  if(name!=='boulder'&&!schools.some(el=>EL[el].wp.includes(name)||EL[el].pw.includes(name)))continue;
  const im=stampV(...slot),tile=document.createElement('canvas'),g=tile.getContext('2d');
  tile.width=tile.height=112;g.imageSmoothingQuality='high';g.translate(56,56);

  if(name==='skystone')g.scale(1.45,1);
  if(name==='crimson')g.scale(1,1.4);
  if(['lance','spikes','bolt'].includes(name))g.rotate(-.55);
  const k=(name==='lance'?124:108)/Math.max(im.width,im.height);
  g.drawImage(im,-im.width*k/2,-im.height*k/2,im.width*k,im.height*k);
  mediaV['img/ic/'+name+'.webp']=tile.toDataURL()
 }
 const st=document.documentElement.style;
 for(let i=0;i<4;i++)st.setProperty('--rim'+i,'url('+stampV('brass',i).toDataURL()+')');
 // Prewarm texture caches, including the dark portions of the premultiplied atlas.
 for(let i=0;i<6;i++)stampV('blast',i);
 if(!heatV.length)warmFireV();
 stampV('relics',8)
}
// Two surfaces per keep: cold bevel highlights and a warm emissive window mask.
const reliefV=new Map();
function keepLight(c,im,sx,sy,w,h,ht,weather,frac,t,side){
 const id=(im===tempest.imgs.kutup?'n':'s')+(sx>600?'e':'f')+(frac<=.7?'b':'a');
 let layers=reliefV.get(id);
 if(!layers){
  const W0=314,H0=430;
  const sheet=()=>{const a=document.createElement('canvas');a.width=W0;a.height=H0;return a};
  const warm=sheet(),rim=sheet(),stone=sheet(),g=warm.getContext('2d'),r=rim.getContext('2d');
  g.imageSmoothingQuality='high';g.drawImage(im,sx,sy,w,h,0,0,W0,H0);
  const p=g.getImageData(0,0,W0,H0),q=r.createImageData(W0,H0),A=p.data,B=q.data,copy=A.slice();
  for(let j=W0*4+4;j<A.length-W0*4-4;j+=4){
   const d=j-(W0+1)*4,warmth=unitV((A[j]-A[j+2]-25)/85)*unitV((A[j]-89)/115);
   const shine=unitV((copy[j+1]-copy[d+1])*.008+(255-copy[d+3])*.002);
   B[j]=154;B[j+1]=202;B[j+2]=255;B[j+3]=shine*A[j+3];
   A[j+3]*=warmth
  }
  g.putImageData(p,0,0);r.putImageData(q,0,0);
  // Grazing firelight belongs only on exposed masonry. Weight the relief by its albedo.
  const face=stone.getContext('2d'),mask=face.createImageData(W0,H0),F=mask.data;
  for(let i=0;i<F.length;i+=4){
   F[i]=255;F[i+1]=119;F[i+2]=41;
   F[i+3]=copy[i+3]*unitV((copy[i]+copy[i+1])*.0032+B[i+3]*.0035)
  }
  face.putImageData(mask,0,0);layers={warm,rim,stone};reliefV.set(id,layers)
 }
 c.save();c.globalCompositeOperation='lighter';
 c.globalAlpha=.14+weather.storm*.07+.09*Math.sin(t*4.9)+.064*Math.sin(t*9.1);
 c.drawImage(layers.warm,-93,-ht,186,ht+5);
 const over=(weather.twin||side===Number(weather.arcX>.5)?weather.discharge:0)||0;
 const blue=weather.ice?.09+.36*frostV.awake+.49*Math.exp(-3*Math.abs(frostV.age-iceHit-.077*side)):0;
 c.globalAlpha=Math.min(.64+.36*over+blue,.11+1.37*over+weather.flash*.86+.035*Math.cos(t*.86)+blue);
 c.drawImage(layers.rim,-93,-ht,186,ht+5);
 let reflected=weather.ash&&sceneReady()?volcanicLight(side):0;
 for(const o of cos)if(o.cast){
  const proximity=softV(1-Math.abs(o.cast.x-XS(side,107.5))/227),u=o.t/o.dur;
  reflected=Math.max(reflected,proximity*Math.exp(-u*o.cast.decay)*softV((1-u)*3.6))
 }
 if(reflected>.015){
  c.globalAlpha=reflected*.79;
  c.drawImage(layers.stone,-93,-ht,186,ht+5)
 }
 c.restore()
}
