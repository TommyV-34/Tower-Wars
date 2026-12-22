// The point and its mantle share an axis. Each plate passes behind the
// projectile for half a revolution, then catches light on the upper face.
function drillV(c,r,join,spin){
 const z=clamp(r/12,.77,1.14),spread=1-join;
 c.save();c.scale(z,z);
 const plates=[];
 for(let i=0;i<5;i++){
  const a=spin+i*tauV/5;
  plates.push({i,y:Math.sin(a),depth:Math.cos(a)})
 }
 plates.sort((a,b)=>a.depth-b.depth);
 function plate({i,y,depth}){
  const span=16+spread*(36+16*hrand(i+6));
  const X=-29-spread*(i%2?23:6),Y=y*span;
  c.save();c.translate(X,Y);c.rotate(-y*(.32+spread*.37));
  const size=1+depth*.16;
  c.scale(1.43*size,.72*size);
  rockV(c,i,0,0,30,2.31*i+spread*1.3);
  if(depth>0){
   rayV(c,0,-5,19,'#65eb6a',.52*depth,.44);
   lineV(c,[[-11,-4],[0,-6],[13,-3]],1.3,'#b6ff95')
  }
  c.restore()
 }
 for(const p of plates)if(p.depth<=0)plate(p);
 const hot=softV(join*1.6);
 rayV(c,-13,0,61,'#3efa74',.46*hot,.62);
 paintV(c,'bilesim',2,-9,0,108,59,0,hot);
 for(const p of plates)if(p.depth>0)plate(p);
 rayV(c,4,0,32,'#49ff7c',.71*join,.26);
 if(join>.1)lineV(c,[[-13,1],[2,-2],[12,0],[32,0]],1.7*join,'#d5ffb6');
 c.restore()
}

// Bend only the local ice arch around the direction of contact. The rest
// of the shield, including its translucent inner pane, stays in place.
const bores=[null,null];
function boreIce({x,y,s}){
 const center=domeC(s);
 bores[s]={a:Math.atan2(y-center.y,x-center.x),time:myth.clock}
}
function bendIce(c,s,R){
 const bore=bores[s];
 if(!bore)return false;
 const t=myth.clock-bore.time;
 if(t<0||t>=.68){bores[s]=null;return false}
 const open=(.54+.46*softV(t/.08))*(1-softV((t-.19)/.39));
 const bend=gentle?0:open*(27+8*Math.sin(23*t));
 const gap=open*39,span=108;
 const arch=()=>{
  c.save();c.translate(-R,0);c.rotate(-bore.a);
  c.drawImage(tempest.imgs.kemer,-R*1.018,-R*1.056,R*2.036,R*1.095);
  c.restore()
 };
 c.save();c.rotate(bore.a);c.translate(R,0);
 c.save();c.beginPath();c.rect(-3*R,-2*R,5*R,4*R);
 c.roundRect(-115,-span,176,2*span,58);c.clip('evenodd');arch();c.restore();
 c.beginPath();c.roundRect(-115,-span,176,2*span,58);c.clip();
 // Keep a translucent, ragged rim where the ice turns into fine crystals.
 c.save();c.beginPath();c.rect(-116,-gap,177,2*gap);c.clip();
 c.beginPath();c.rect(-116,-gap,177,2*gap);
 c.moveTo(52,0);
 for(let i=0;i<=32;i++){
  const a=tauV*i/32,r=1+.13*Math.sin(7*a);
  c.lineTo(-20+72*Math.cos(a)*r,1.16*gap*Math.sin(a)*r)
 }
 c.closePath();c.clip('evenodd');arch();c.restore();
 const count=spareFx()?5:10;
 for(const sign of [-1,1]){
  const step=(span-gap)/count;
  for(let i=0;i<count;i++){
   const y=sign*(gap+(i+.5)*step),u=(i+.5)/count;
   const press=(1-u)**2;
   c.save();c.beginPath();c.rect(-142,y-step*.5-.33,203,step+.66);c.clip();
   c.translate(-bend*press,sign*gap*press*.42);
   c.transform(1,0,sign*2*bend*(1-u)/(span-gap),1,-y*sign*2*bend*(1-u)/(span-gap),0);
   arch();c.restore()
  }
  const edge=sign*gap,X=-bend-13;
  rayV(c,X,edge,42,'#90f6ff',open*.93);
  for(let i=0;i<5;i++){
   const seed=hrand(15+i+sign),p=X-38+i*14;
   paintV(c,'pusula',1,p,edge+sign*5,28+27*seed,13+11*seed,
          sign*(.25+seed*1.6),.91*open);
   rayV(c,p,edge,17,'#bbfaff',open*.58,.72)
  }
 }
 const mend=softV((t-.29)/.25)*softV((.68-t)/.14);
 rayV(c,-10,0,31,'#c2f9ff',mend*.97,1.85);
 c.restore();return true
}

// Compression peaks just before the outer blocks break loose. Keep the
// foundation fixed and leave the camera and projectile simulation alone.
const fractureTime=.285;
function stoneRecoil(c,o){
 const u=o.t-fractureTime,dir=o.fault?1:-1;
 const lean=softV(o.t/.125)*(1-softV((u+.06)/.14));
 const kick=u>0?Math.sin(29*u)*Math.exp(-5.8*u):0;
 c.rotate(dir*(.026*lean-.072*kick))
}

// Offset individual courses of masonry along the shot axis. The original
// silhouette masks both the shifted stones and the illuminated joints.
function pressBlocks(g,o,im,sx,sy,w,h,H){
 const amount=softV(o.t/.115)*(1-softV((o.t-fractureTime)/.25));
 if(gentle||amount<.005)return;
 const dir=o.fault?1:-1,px=o.X-XS(o.fault,107.5),py=o.Y-775;
 g.save();g.translate(px,py);g.scale(dir,1);
 rayV(g,5,0,91,'#0d0c0a',.97*amount);
 for(let j=-3;j<=3;j++){
  const y=j*18-9,impact=amount*(1-Math.abs(j)*.23);
  let left=-60+(j%2)*16;
  for(let i=0;i<4;i++){
   const wide=29+hrand(31+i*7+j)*18;
   const depth=impact*softV(1-Math.abs(left+wide*.5)/106);
   const dx=depth*(20+hrand(i+j*31+111)*16);
   if(depth>.01){
    g.save();g.globalAlpha=softV(depth*2.9);
    g.beginPath();g.moveTo(left+2,y);g.lineTo(left+wide-2,y+1);
    g.lineTo(left+wide,y+16);g.lineTo(left+4,y+18);g.closePath();g.clip();
    g.fillStyle='#17120e';g.fillRect(left,y,wide,19);
    g.translate(dx,j*depth*1.4);g.scale(dir,1);g.translate(-px,-py);
    g.drawImage(im,sx,sy,w,h,-93,-H,186,H+5);g.restore()
   }
   left+=wide
  }
 }
 g.restore()
}
let faultLayer;
function stoneFault(c,o,im,sx,sy,w,h,H){
 const t=o.t,front=softV((t-.075)/.205),fade=softV((1.04-t)/.48);
 const glow=softV((t-.09)/.16)*(1-softV((t-fractureTime)/.24));
 if(t>=1.04)return;
 if(!faultLayer){
  const layer=document.createElement('canvas');layer.width=372;layer.height=540;
  faultLayer=layer.getContext('2d');faultLayer.scale(2,2);faultLayer.translate(93,265)
 }
 const g=faultLayer,dir=o.fault?1:-1;
 g.clearRect(-93,-265,186,270);
 pressBlocks(g,o,im,sx,sy,w,h,H);
 g.save();g.translate(o.X-XS(o.fault,107.5),o.Y-775);g.scale(dir,1);
 rayV(g,12,0,87,'#0c160f',.8*front);
 rayV(g,12,0,124,'#29e567',.85*glow);
 for(let j=0;j<5;j++){
  const a=(j-2)*.67+.28*(hrand(37+j)-.5);
  let x=0,y=0;
  g.lineCap='round';
  for(let i=1;i<=13;i++){
   const f=unitV(front*13-i+1);
   if(!f)break;
   const L=5+hrand(17*j+i)*8,offset=(hrand(39*j+i)-.5)*1.98;
   const X=x+L*Math.cos(a+offset)*f,Y=y+L*Math.sin(a+offset)*f;
   const segment=[[x,y],[X,Y]],width=(6.6-.46*i)*(.53+.68*hrand(i+j*13));
   lineV(g,segment,width*1.68,'#100f0e');
   if(glow>.005){
    g.globalAlpha=glow;
    lineV(g,segment,width*2.12,'#2ded754f');
    lineV(g,segment,width*1.22,'#56fa81');
    lineV(g,segment,width*.53,'#e1ffb3');
    g.globalAlpha=1
   }
   if(i%4===2){
    const side=(hrand(j+i)>.5?1:-1),dx=12*Math.cos(a+side),dy=12*Math.sin(a+side);
    const splinter=[[X,Y],[X+dx,Y+dy],[X+dx+6,Y+dy],[X+dx*1.7+7,Y+dy*2]];
    lineV(g,splinter,width*.51,'#18271b');lineV(g,splinter,width*.22,glow>.25?'#a4e969':'#443a29')
   }
   x=X;y=Y
  }
 }
 g.restore();g.save();g.globalCompositeOperation='destination-in';
 g.drawImage(im,sx,sy,w,h,-93,-H,186,H+5);g.restore();
 c.save();c.globalAlpha*=fade;c.drawImage(g.canvas,-93,-265,186,270);c.restore()
}
// Crop broken faces from the painted stone rather than repeating its outline.
function wallFragment(c,j,x,y,r,angle,opacity){
 c.save();c.translate(x,y);c.rotate(angle);c.scale(r,r);
 c.globalAlpha*=opacity;
 c.beginPath();
 for(let i=0;i<8;i++){
  const a=i*Math.PI*.25,extent=.32+.15*hrand(j*8+i);
  c.lineTo(Math.cos(a)*extent,Math.sin(a)*extent*(j%2?.69:.94))
 }
 c.closePath();c.fillStyle='#322a21';c.fill();c.clip();
 c.drawImage(stampV('cephane',0),-.57,-.55,1.14,1.1);
 c.fillStyle='#cc88423a';c.fill();
 c.lineWidth=.042;c.strokeStyle='#deb772a8';c.stroke();
 c.restore()
}
function stoneStrike({x,y,hit,angle,radius}){
 const s=x>800?1:0,dir=s?1:-1;
 const X=hit?XS(s,161):x,Y=hit?clamp(y,557,744):gy(x);
 // Debris follows a ballistic arc. Solve for the deck crossing, then give
 // each stone one short rebound and let it settle before fading.
 const stones=[],gravity=hit?2210:1600;
 let firstLanding=Infinity;
 for(let j=0;j<(spareFx()?6:12);j++){
  const heavy=hit&&j<5;
  const r=heavy?35+hrand(77+j)*20:10+hrand(77+j)*21;
  const vy=hit?-70-hrand(31+j)*322:-69-hrand(31+j)*209;
  const vx=-dir*(heavy?139+j*79:hit?151+hrand(5+j)*317:94+hrand(5+j)*291);
  const start=hit?fractureTime+.076*hrand(j+15):.13*hrand(j+15);
  const floor=gy(X)-r*.29;
  const origin=hit?Math.min(Y+(hrand(j+8)-.5)*85,floor-5):Y;
  const land=(-vy+Math.sqrt(vy*vy+2*gravity*Math.max(0,floor-origin)))/gravity;
  firstLanding=Math.min(firstLanding,start+land);
  stones.push({r,vy,vx,origin,start,floor,land,bounce:(gravity*land+vy)*.19})
 }
 cos.push({t:0,dur:hit?1.2:1.22,wallTime:true,fault:hit?s:null,X,Y,draw(c,k){
  const t=this.t,seat=gentle?1:softV(t/.11);
  c.save();
  if(hit){
   const pulse=softV((t-.11)/.155)*(1-softV((t-fractureTime)/.19));
   rayV(c,X,Y,106,'#80ff67',.53*pulse);
   rayV(c,X,gy(X),118,'#53df71',.6*pulse,.096)
  }else rayV(c,X,Y,106,'#80ff67',.82*Math.exp(-7*t));
  if(hit&&t<fractureTime+.065){
   c.save();c.translate(lerp(x,X+dir*14,seat),lerp(y,Y,seat));c.rotate(angle);
   c.globalAlpha*=softV((fractureTime+.065-t)/.089);
   c.beginPath();c.rect(-130,-80,165-31*seat,160);c.clip();
   drillV(c,radius,1,seat*1.6);c.restore()
  }
  const dust=hit?(t-firstLanding)/(this.dur-firstLanding):(t-.04)/.77;
  if(dust>0){
   if(hit){
    const reach=softV(dust*3),fade=softV((1-dust)*2.8);
    for(let i=0;i<(spareFx()?2:4);i++){
     const age=dust*(1+i*.078)-i*.078,px=X-dir*(53+39*i+39*reach);
     if(age<0)continue;
     const h=62+36*hrand(i+54);
     volumeTileV(c,'kil',age,px,gy(px)+5+age*h*.31,142+hrand(i+27)*77,h,.8*fade)
    }
   }else volumeTileV(c,'kil',dust,X-dir*89,gy(X)+6,216,71,.6)
  }
  if(!gentle)stones.forEach(({r,vy,vx,origin,start,floor,land,bounce},j)=>{
   const u=t-start;
   if(u<0)return;
   const flight=Math.min(u,land),b=clamp(u-land,0,2*bounce/gravity);
   const px=X+vx*(flight+.38*b),py=u<land?origin+vy*u+gravity*.5*u*u:floor-bounce*b+gravity*.5*b*b;
   const opacity=softV((1-k)*(hit?6:4));
   if(hit&&j<5&&u>land)volumeTileV(c,'kil',(u-land)/.25,px,gy(px)+3,127,58,.81*opacity);
   rayV(c,px,floor+r*.26,r,'#110d13',opacity*softV(1-(floor-py)/72),.22);
   if(hit&&j<5)wallFragment(c,j,px,py,r,j+flight*8+b*4,opacity);
   else rockV(c,j,px,py,r,j+flight*8+b*4,opacity);
   rayV(c,px,py-r*.21,r*.63,'#90fd62',.67*Math.exp(-6*u),.54)
  });
  c.restore()
 }})
}
