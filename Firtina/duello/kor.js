// A periodic billowing flame field, calculated once at load rather than per frame.
// Octaves travel upwards at different speeds. Wind, embers and damage age are live.
const heatV=[];
function warmFireV(){
 const w=72,h=128,N=32;
 const field=new Float32Array(128*128);
 let seed=716297;
 for(let i=0;i<field.length;i++){
  seed=(Math.imul(1664525,seed)+1013904223)>>>0;field[i]=seed/4294967296
 }
 const mix=(a,b,t)=>a+(b-a)*t;
 function noise(x,y,m){
  const u=Math.floor(x),v=Math.floor(y),a=softV(x-u),b=softV(y-v),i=128*(v&m),j=128*((v+1)&m);
  return mix(mix(field[i+u],field[i+u+1],a),mix(field[j+u],field[j+u+1],a),b)
 }
 for(let f=0;f<N;f++){
  const frame=document.createElement('canvas');frame.width=w;frame.height=h;
  const ctx=frame.getContext('2d'),p=ctx.createImageData(w,h),buf=p.data,t=f/N;
  for(let y=0;y<h;y++){
   const u=1-y/h,Y=9*y/h-3*u;
   for(let x=0;x<w;x++){
    const X=x/w-.5;
    const a=noise(6+X*4,Y*.43+4*t,3);
    const b=noise(25+X*11,Y*.73+8*t,7);
    const v=X+.41*(a-.5)*(.24+u)+.116*(b-.5);
    const z=noise(60+19*v,Y*.82+8*t,7),r=noise(90+40*v,Y*2.51+16*t,15);
    const heat=.73-1.01*u-1.59*Math.abs(v)+.72*(a-.5)+.51*(b-.5)+.42*(z-.5)+.32*(r-.5);
    if(heat<-.18)continue;
    const i=4*(x+y*w),k=unitV(heat);
    buf[i]=101+168*softV((heat+.17)*2.68);
    buf[i+1]=39+184*softV((k+.053)*1.36);
    buf[i+2]=21+102*softV((k-.32)*1.8);
    buf[i+3]=247*softV((heat+.18)*3.5)*softV((.49-Math.abs(X))*9)*softV(u*12)*softV((1-u)*9)
   }
  }
  ctx.putImageData(p,0,0);heatV.push(frame)
 }
}
function flameV(c,x,y,w,h,t,wind,alpha){
 const i=Math.floor(t*24)%heatV.length;
 if(!heatV[i]||alpha<=0||h<1)return;
 c.save();c.translate(x,y);c.transform(1,0,-wind*.16,1,0,0);
 c.globalAlpha*=alpha;c.drawImage(heatV[i],-w/2,-h*.937,w,h);c.restore()
}
function sootV(c,x,y,size,t,wind,amount){
 for(let j=0;j<(QUAL.lv?5:3);j++){
  const f=(t*.49+j*.39)%1;
  const d=size*(.53+f*1.25),dx=size*f*(wind*.94+.14*Math.sin(j*11+f*3));
  paintV(c,'blast',2,x+dx,y-f*size*1.55,d,d*.94,j*4+f,.65*amount*Math.sin(Math.PI*f))
 }
}
function cindersV(c,x,y,w,h,t,wind,n){
 for(let j=0;j<n;j++){
  const v=(hrand(j*27)+t*(.42+.31*hrand(j+50)))%1;
  const X=x+w*(hrand(j*9+2)-.5)+wind*v*h*.19+Math.sin(v*9+j*8)*6;
  const Y=y-h*v;
  c.save();c.globalAlpha*=Math.sin(Math.PI*v);
  lineV(c,[[X,Y],[X-wind*2,Y+2+4*hrand(j)]],1.3+hrand(j+3),j%3?'#ff9944':'#ffe591');
  c.restore()
 }
}
function burnMark(c,s,P,t){
 const frac=P.castle/P.cmax,x=XS(s,107.5),T=gentle?.41:myth.clock,wind=dWind(),rain=tempest.state.rain;
 // Attach separate fires to the gate, a side arch and the broken crown.
 const groups={};
 for(const b of P.zburn){
  if(b.magma)continue;
  const key=b.band??1;
  // The roof catches only after the leading meteor reaches the masonry.
  if(b.a===CFG.pw.crimson.dmg&&myth.rifts.some(r=>r.s===s&&!r.done&&myth.clock-r.t<.61)&&!myth.ash[s]?.[key])continue;
  groups[key]=Math.max(b.t,groups[key]||0)
 }
 const roof=frac<=.35?48:frac<=.7?20:0;
 const old=myth.ash[s]??={};
 for(const key of [0,1,2]){
  const turns=groups[key]||0;
  if(turns)old[key]=myth.clock;
  if(old[key]==null)continue;
  const f=turns?1:unitV(1-(myth.clock-old[key])/.86);
  const side=s?1:-1,top=key===0,gate=key===2;
  const X=x+(top?-10:gate?0:38)*side,Y=top?574+roof:gate?751:666+roof*.43;
  const k=gate?.83:top?.93:1;
  c.save();c.translate(X,Y);
  rayV(c,0,-6,49*k,'#110f18',.71,.71);
  if(f>0){
   const burn=f*(.4+.2*Math.min(3,turns))*(1-rain*.13);
   const H=71*burn*k;
   sootV(c,1,-12,63*k,T,wind,.64*f);
   rayV(c,0,-10,71*k,'#ce3a0a',.47*burn,.76);
   rayV(c,0,772-Y,57,'#ee5923',.51*burn,.09);
   for(let j=-1;j<=1;j++){
    const x0=j*15*k,baseline=j===0?0:j<0?-17:13;
    const strength=j===0?1:j<0?.68:.48;
    // The base sits inside an opening, behind the remaining sill.
    const br=9+4*strength;
    rayV(c,x0,baseline,br*1.35,'#180e12',.78,1.4);
    flameV(c,x0,baseline+3,br*2.5,H*strength,T+1.77+j*.39,wind,f*.87);
    if(j===0)paintV(c,'vadi',4,x0,baseline-H*.18,27,32,0,.54*burn);
    lineV(c,[[x0-br,baseline+3],[x0+br,baseline+3]],3.2,'#341d1a');
    rayV(c,x0,baseline-4,12,'#ff9927',burn*.6,1.42)
   }
   cindersV(c,0,0,43,H*1.43,T,wind,QUAL.lv?11:5)
  }
  c.restore()
 }
}
function drawCurtain(c,s,t){
 const x=XS(s,520),ground=gy(x),wind=dWind(),a=magicAge('curtain',s);
 const T=gentle?.53:myth.clock,open=softV(a/.36),h=445*open;
 const wound=myth.wounds[s],u=wound?(myth.clock-wound.t)/.55:2;
 const gap=u<1?Math.sin(Math.PI*Math.max(0,u)):0;
 c.save();c.translate(x,ground);
 rayV(c,0,0,161,'#f66624',.78*open,.13);
 rayV(c,0,-h*.4,101,'#d9481a',.32*open,2.3);
 const veil=drag||aimSet||pmode;
 c.globalAlpha*=veil?.4:1;
 if(gap>0){
  c.beginPath();c.rect(-310,-950,620,1050);c.ellipse(0,wound.y-ground,154*gap,54*gap,0,0,tauV);c.clip('evenodd')
 }
 sootV(c,wind*18,-h*.54,121*open,T,wind,.59);
 paintV(c,'vadi',3,wind*22,-h*.45,144,h*.92,wind*.09,.72);
 for(let i=0;i<8;i++){
  const f=(T*.62+hrand(i+72))%1;
  const X=(hrand(i*9)-.5)*(83-40*f)+wind*f*29+Math.sin(f*7+i)*6;
  const size=24+32*hrand(i+1);
  flameV(c,X,-h*(.03+.62*f),size,size*2.25*open,T+i*.53,wind,.52*Math.sin(f*Math.PI))
 }
 for(let i=0;i<4;i++){
  const y=-h*i*.162,dx=wind*h*i*.017;
  flameV(c,dx,y,127-i*13,h*(.77-i*.045),T+.37*i,wind,.62-i*.113)
 }
 for(let j=-2;j<=2;j++){
  const X=j*23,Y=gy(x+X)-ground;
  flameV(c,X,Y,58,(140-17*Math.abs(j))*open,T+1+j*.36,wind,.78);
  rockV(c,j,X,Y+3,24+hrand(j+11)*19,j,.9);
  rayV(c,X+8,Y-1,22,'#ff6a1e',.83,.26)
 }
 cindersV(c,0,0,103,h,T,wind,QUAL.lv?36:13);
 c.restore();
 if(gap>0)rayV(c,x,wound.y,87,'#ff743a',gap,.36)
}
