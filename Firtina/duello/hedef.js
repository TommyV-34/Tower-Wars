const marksOre=new Map();
function coreMark(el,sealed=false){
 const tile=coreTile(el,sealed);
 if(!marksOre.has(tile))marksOre.set(tile,tile.toDataURL());
 return marksOre.get(tile)
}
function ritualBar(d,p,row,fb,hint){
 const id=pmode.id;
 if(id==='tailwind')return windChoice(row,fb,hint);
 if(!['current','frost','rain','magnet','airshield','seal','crimson','devour','skystone','quake','curtain'].includes(id))return false;
 closePop();hideLp();
 row.classList.add('ritualRow');
 hint.style.display='none';hint.textContent='';
 let ready=true,body='',tip='',title=id==='devour'?'Çekirdeği Yut':PW[id].n;
 if(['current','seal','devour'].includes(id)){
  const enabled=d.cores.filter(q=>q.on).sort((a,b)=>a.x-b.x);
  body=enabled.map((q,i)=>'<button class="markV" data-cr="'+q.id+'" aria-pressed="'+(pmode.cid===q.id)+'"><i class="emblemOre"><img src="'+coreMark(mapEl(d),q.seal!=null)+'" alt=""></i><span>'+(enabled.length===1?'Çekirdek':i?'Sağ':'Sol')+'<small>'+(q.seal!=null?'Mühürlü':'Etkin')+'</small></span></button>').join('');
  ready=!!pmode.cid;tip=id==='seal'?'Rakibin tepkimesini engelle':'Sonraki atışa +%25 hasar'
  if(id==='current'){
   ready=ready&&pmode.x!=null;
   tip=!pmode.cid?'Taşınacak çekirdeği seç':ready?'Sürükleyerek ayarla':'Yeni konuma dokun'
  }
 }else{
  if(id==='skystone'){ready=pmode.x!=null;tip=ready?'Konumu sürükleyerek değiştir':'Kendi sahana dokun veya sürükle'}
  else tip=id==='crimson'?'Hedef kaleye 3 atış × 8 hasar':id==='quake'?'Hedef kaleye 24 hasar':'2 atış boyunca etkin';
  tip=({rain:'3 atış boyunca şifa yağmuru',frost:'40 kalkan · En fazla 60',magnet:'Sonraki atış çekirdekleri çeker',airshield:'Gelen ilk mermiyi geri çevirir'})[id]||tip;
  body='<button class="markV spellV" '+(pmode.simple?'data-pw="'+id+'"':'disabled')+'><i class="emblemOre">'+pic(id)+'</i><span>'+title+'<small>'+tip+'</small></span></button>'
 }
 const header=id==='current'||id==='seal'||id==='devour';
 row.innerHTML='<div class="spellWrap">'+(header?'<div class="labelV"><b>'+title+'</b> · '+tip+'</div>':'')+'<div class="marksV">'+body+'</div></div>';
 row.querySelectorAll('[data-cr]').forEach(b=>b.onclick=()=>{pmode.cid=Number(b.dataset.cr);pmode.x=pmode.y=null;bar()});
 if(pmode.simple)row.querySelector('[data-pw]').onclick=confirmMode;
 $('#cxl').setAttribute('aria-label','Büyüyü iptal et');fbSet(fb,'UYGULA',id);fb.disabled=!ready;
 fb.setAttribute('title',title+(d.range?' · Sınırsız güç':''));
 return true
}
function auroraAim(c,pts,t,px,el){
 const N=pts.length-1,col=elShade(el),hot=el==='fire',time=gentle?0:t;
 const fade=c.createLinearGradient(...pts[0],...pts[N]);
 fade.addColorStop(0,'#fff2dc');fade.addColorStop(.55,hot&&S.map==='kul'?'#fff2c4':col);fade.addColorStop(1,col+'00');
 lineV(c,pts,(S.map==='kul'?4.5:3.6)*px,S.map==='kul'?'#190f1bd9':'#08101d77');lineV(c,pts,1.65*px,fade);
 let step=(time*30)%18;
 for(let i=1;i<=N;i++){
  const [x,y]=pts[i-1],dx=pts[i][0]-x,dy=pts[i][1]-y,L=Math.hypot(dx,dy);
  while(step<L){
   const k=(i-1)/N; c.save();c.translate(x+dx*step/L,y+dy*step/L);c.rotate(Math.atan2(dy,dx));
   c.globalAlpha=1-k*k;c.scale(px*(1-k*.38),px*(1-k*.38));
   rayV(c,0,0,9,col,.85);
   if(hot){
    paintV(c,'blast',3,-4,0,15,6,0,.94);
    discV(c,0,0,2.45,'#5c2014');discV(c,0,0,1.8,'#fff1bb')
   }else gemV(c,0,0,4.6,col,Math.PI*.5);
   c.restore();step+=18
  }
  step-=L
 }
}
function drawStick(c){
 const r=cv.getBoundingClientRect(),x=(drag.sx-r.left)/K,y=(drag.sy-r.top)/K,R=aimBase(),f=aimSet?.pow||0,a=aimSet?.ang||0;
 const hue=elShade(S.el[S.turn]),full=f>=.997;
 c.save();c.translate(x,y);c.scale(1/K,1/K);c.rotate(-a);
 if(full&&!myth.locked){myth.locked=myth.clock;if(!gentle&&AC&&!muted)tone(AC.currentTime,264,139,.026,.12)}
 if(!full)myth.locked=0;
 const d=myth.clock-myth.locked;
 if(full&&!gentle&&d<.33){
  c.save();c.globalAlpha=1-d*3;arcV(c,0,0,R+95*d,0,tauV,1.45,hue);c.restore()
 }
 arcV(c,0,0,R,0,tauV,3,'#080e177d');arcV(c,0,0,R,0,tauV,1,full?hue:'#ffe2aaac');
 for(let i=0;i<56;i++){
  const a=i*tauV/56;
  arcV(c,0,0,R-4,a-.004,a+.004,i%7?3:7,i%7?'#ffdf9d9e':'#fff5dc')
 }
 for(const z of [0,Math.PI]){
  arcV(c,0,0,R-9,z-.45,z+.45,4,'#101521');
  arcV(c,0,0,R-9,z-.45*f,z+.45*f,2.6,hue);gemV(c,Math.cos(z)*R,0,7,hue,z+1.57)
 }
 lineV(c,[[0,0],[-R*f,0]],6,'#101220cb');lineV(c,[[0,0],[-R*f,0]],2.6,'#ffe3a8');
 arcV(c,-R*f,0,11,0,tauV,1.6,hue);discV(c,0,0,4.5,'#fff4dc');
 arcV(c,0,0,11,0,tauV,1.5,hue);c.restore()
}
function aimGlyph(c,L,px,f,el,ang){
 const T=gentle||f>.99?0:myth.clock*.56,col=elShade(el);
 c.save();c.translate(L.x,L.y);c.scale(px,px);
 const r=Math.max(31,32/px);
 skyRing(c,r+4,0,T+f,1,.69);
 c.rotate(-ang);
 arcV(c,0,0,r+5,-.33,.33,1.3,col);
 shardPath(c,[[r+12,0],[r+1,4],[r+4,0],[r+1,-4]],'#fff0a6','#332024',1.3);
 c.restore()
}
