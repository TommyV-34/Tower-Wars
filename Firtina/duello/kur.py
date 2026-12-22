"""Rebuild the independent local vertical slice from the existing game and storm demo."""
import os,json,base64,sys
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
sky=here.parent/'kaynak'
os.chdir(root)
def read(p):return Path(p).read_text('utf8')
def data(p,mime='image/png'):
    # Transcode distribution copies only. Keep the approved day/night paintings lossless.
    if mime=='image/png' and Path(p).stem not in ('vadi','gece'):
        import imageio_ffmpeg,subprocess,hashlib
        dest=here.parent/'kontrol'/'doku'
        dest.mkdir(parents=True,exist_ok=True)
        token=hashlib.sha256(Path(p).read_bytes()).hexdigest()[:12]
        webp=dest/(Path(p).stem+'_'+token+'.webp')
        if not webp.exists():
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-i',str(p),'-c:v','libwebp','-quality','95','-compression_level','5','-frames:v','1',str(webp)],check=True)
        p=webp
        mime='image/webp'
    return 'data:'+mime+';base64,'+base64.b64encode(Path(p).read_bytes()).decode()
def replace(text,a,b):
    if text.count(a)!=1:raise Exception((a,text.count(a)))
    return text.replace(a,b)
def section(text,start,end,body):
    i=text.index(start);j=text.index(end,i+len(start));return text[:i]+body+'\n'+text[j:]
s=read('game.html')
def sub(a,b):
    global s
    s=replace(s,a,b)
sub('<head>','<head><base href="../">')
sub('<title>Kale Düellosu</title>','<title>Element Wars · Efekt Sahası</title>')
from isleme import metal_styles
ore=read(here/'ocak.css')
for name,f in [('obsidian','kor'),('jade','zumrut')]:
    ore=':root{--'+name+':url('+data(here/(f+'.webp'),'image/webp')+')}'+ore
sub('</head>','<style>'+read(here/'savas.css')+read(here/'tirnak.css')+metal_styles()+ore+'</style></head>')
sub('<canvas id="cv">','<canvas id="world" aria-hidden="true"></canvas><canvas id="cv">')
sub('<div id="rot">',read(here/'giris.html')+'<div id="rot">')
sub('id="mnu" aria-label="Menü">☰</button>', '''id="mnu" aria-label="Menü">☰</button>
  <button class="icb" id="trialBolt" aria-label="Yıldırım felaketini dene" title="Yıldırım felaketini dene">
    <svg viewBox="0 0 32 32" aria-hidden="true"><path fill="#e6deff" stroke="#ac94ff" d="M18 2L5 19l9-1-3 12 16-19-10 2 6-11z"/></svg>
  </button>
  <button hidden class="icb" id="trialWave" aria-label="Batık Donanma’yı izle" title="Batık Donanma’yı izle">
   <svg viewBox="0 0 32 32" aria-hidden="true"><path fill="#a4faff" d="M1 23C9 20 8 6 20 5Q30 5 30 15C23 8 17 16 23 21Q26 23 31 20Q28 28 15 24Q9 22 1 23"/><path stroke="#60c8ff" fill="none" stroke-width="2" d="M3 27Q8 24 16 27T30 26"/></svg>
  </button>
  <button hidden class="icb" id="trialRift" aria-label="Fay Hattı depremini izle" title="Fay Hattı depremini izle">
   <svg viewBox="0 0 32 32" aria-hidden="true"><path fill="#ffd586" d="M1 25 10 9l4 5-4 4 6 1-4 6zm15 0 6-9-6-1 6-10 9 20z"/><path stroke="#ffc462" d="M3 28h26"/></svg>
  </button>
  <button hidden class="icb" id="trialVolcano" aria-label="Kül Vadisi’nin dört aşamasını izle" title="Kül Vadisi’nin dört aşamasını izle">
   <svg viewBox="0 0 32 32" aria-hidden="true"><path fill="#ff9841" d="M1 28 12 11h8l11 17H20l-4-8-4 8Z"/><path fill="none" stroke="#ffe0a2" stroke-width="2.2" stroke-linecap="round" d="m5 6 6 2m5-5v4m5 1 5-4M9 26l5-11 3 3 2-3 5 10"/></svg>
  </button>''')
sub('const busy=()=>!!(flying||','const busy=()=>!!(trialV||eruptionV||surgeV||riftEvent||flying||')
# Scope the experiment's settings and statistics to their own namespace.
sub('// ================= DATA =================',"""const localStorage={getItem:k=>window.localStorage.getItem('stormlab:'+k),setItem:(k,v)=>window.localStorage.setItem('stormlab:'+k,v),removeItem:k=>window.localStorage.removeItem('stormlab:'+k)};
const fetch=(url,...args)=>window.fetch(soundBank[String(url).split('?')[0]]||url,...args);
""")
sub("if(!d){climate.key='';showFront();return}","if(!d){climate.key='';return}")
sub("if(ph==='play'){lastOvKey='';ov(null);return}","if(ph==='play'){lastOvKey='';ov(null);return}if(ph==='over'){if(lastOvKey!==key){lastOvKey=key;finale(d)}return}")
sub('function intro(d){','function intro(d){return}\nfunction archivedIntro(d){')
sub('function goMenu(force){','function goMenu(force){location.reload()}\nfunction archivedMenu(force){')
sub('function ft(k,t){try{', "function ft(k,t){if(k==='pup'||k==='mystery')return;try{")
sub('if(bq.length&&!drag&&!document.body', 'if(bq.length&&!drag&&!pmode&&!document.body')
sub('const powerLabel=id=>id===\'devour\'?\'Kristali Yut\':PW[id].n;',"const powerLabel=id=>id==='devour'?'Çekirdeği Yut':PW[id].n;")
sub('function fmSeen(key){','function fmSeen(key){return true}\nfunction priorFM(key){')
sub('function observeSeries(pre,d,a){','function observeSeries(pre,d,a){return}\nfunction priorStats(pre,d,a){')
s=section(s,'function loadVista(k){','const travel=',"""function loadVista(k){if(battleArt.length)for(const load of battleArt.splice(0))load()}""")
sub("const trip=travel.remaining=travelFrame();","const trip=0;")
s=section(s," if(d?.phase==='play'||triumph){if(!triumph)liveAmb"," const M=MAPS[mk];",""" if(d?.phase==='play'&&!triumph)liveAmb(d,dt);
 c.save();c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,cv.width,cv.height);c.restore();
 tempest.paint(d,realDt,c);if(d.map==='kul')ashLandscape(c);if(d.map==='buz')fjordLake(c);if(d.map==='kanyon')canyonLandscape(c);drawCharge(c);if(trialV)trialSky(c,trialV);
""")
sub('for(const o of cos)o.draw(c,o.t/o.dur);','for(const o of cos)o.draw(c,o.t/o.dur);if(trialV)trialBolts(c,trialV);if(eruptionV)volcanicBombs(c);if(d.map==="buz")fjordFront(c);if(d.map==="kanyon")canyonFront(c);')
sub('if(d?.phase===\'play\'||triumph)battleFloor(c,d,t);','scald(c,d,t);')
sub("if(f.k==='deflect'){airFx(f.x,f.y,.9);","if(f.k==='deflect'){")
sub("if(f.k==='boom'||f.k==='skid')footprint(sim,f);","stormEvent(f,sim);")
sub('if(Ps.castle>0)flag(c,s,d.wind,t,el,collapseY(s,\'castle\',clamp(1-Ps.castle/Ps.cmax,0,1)));','')
s=section(s,'function ribbon(c,pr,col,w,a,add){','const RIB=',read(here/'ucus.js'))
sub('if(!quiet)detonate(x,y,sty,big);','if(!quiet)quarryImpact(x,y,sty,big);')
sub("consumeSimFx(sim);if(dt>0)sim.ps","consumeSimFx(sim);settleWake(sim);if(dt>0)sim.ps")
sub("flying.sim.ps.some(q=>q.redirect)", "flying.sim.ps.some(q=>q.live&&q.redirect)")
sub("Yıldırım uçuyor: yön değiştirmek için ekrana dokun!", "Yön vermek için sahaya dokun")
sub("settleWake(sim);if(dt>0)","settleWake(sim);if(flying&&sim.w==='bolt'&&$('#hint').textContent&&!sim.ps.some(q=>q.live&&q.redirect))bar();if(dt>0)")
sub("if(f.react)reactFx(f.react,f.x,f.y)","")
sub("else if(f.k==='react'){const R=REACT","else if(f.k==='react'){resonance(f.r,f.x,f.y);const R=REACT")
sub("impactFx(WSTY[f.w]||'stone',f.x,f.y,f.big)","impactFx(WSTY[f.w]||'stone',f.x,f.y,f.big,false,f,sim)")
sub("function impactFx(sty,x,y,big,quiet){","function impactFx(sty,x,y,big,quiet,contact,sim){")
sub(" if(!quiet)quarryImpact(x,y,sty,big);"," if(contact)newImpact(contact,sim);else if(!quiet){quarryImpact(x,y,sty,big);")
sub(" if(onGround(x,y))dirtKick(x,y,s);"," }if(!contact&&!quiet&&onGround(x,y))dirtKick(x,y,s);")
s=section(s," else if(f.k==='flare'){const x0=f.x","// ---- yaşayan harita:"," else if(f.k==='flare'&&!replacesImpact(sim,f))prominence(f)}}")
sub("sigil(f.x,f.y,R.c,158,.8);light(f.x,f.y,240,R.c,.23,.8);","")
# Use the contact itself for impact lighting. No second ring, flash or smoke on damage ticks.
sub("if(m>=CFG.feel.big)shock(XS(s,162),Math.max(zy,552),el);","if(!b.range&&m>=CFG.feel.big)shock(XS(s,162),Math.max(zy,552),el);")
sub("Math.round(30*feelQ()),el,{x:cx,y:r.y+r.h*.15}", "Math.round((b.range?7:30)*feelQ()),el,{x:cx,y:r.y+r.h*.15}")
sub("debrisBurst(s,'castle',Math.min(28,6+Math.round(m*.55)),el,{x:cx,y:zy});light(cx,zy,110+m*3,EL[el].c,.17,.35);", "if(!b.range||m>8)debrisBurst(s,'castle',b.range?Math.min(7,2+Math.floor(m*.12)):Math.min(28,6+Math.round(m*.55)),el,{x:cx,y:zy});")
sub("if(from)smoke(from.x,from.y,Math.min(6,2+n/5|0)", "if(from&&!S?.range)smoke(from.x,from.y,Math.min(6,2+n/5|0)")


s=section(s," if(id==='devour'&&core){for(let i=0;i<46","// big banners","}")

sub("if(!co.on||(live&&live.cored.has(co.id)))continue;","if(!co.on){sleepCore(c,co,t);continue}if(live&&live.cored.has(co.id))continue;")
sub("for(const b of Ps.zburn)burnMark(c,s,b.z,t);","if(Ps.castle>0){burnMark(c,s,Ps,t);riftSky(c,s,Ps,t)}shakeStone(c,s,t);")
s=section(s,"  if(pmode&&pmode.id==='crimson'&&pmode.zone","  for(const s of[0,1]){const Ps=d.P[s]","")
# One health pool. Impact bands still locate flames, splash and bounce effects.
def drop_line(prefix):
    matches=[line for line in s.splitlines() if line.lstrip().startswith(prefix)]
    if len(matches)!=1:raise Exception((prefix,len(matches)))
    sub(matches[0]+'\n','')
for prefix in [
 "if(zone&&T.z[zone]>0", "function stealAmmo(", "if(e.tidal&&zone",
 "if(e.s!==p&&vaultAlive", "if(id==='crimson')a.zone=", "if(id==='crimson'){pmode=",
 "if(pmode&&pmode.id==='crimson'){const w=", "else if(m.id==='crimson')",
 '<div class="zs">', "\u0024{T(pic('eye'),'Zayıf noktalar'",
]:drop_line(prefix)
sub("z:{watch:zmax(S,p),core:zmax(S,p),vault:zmax(S,p)},zm:zmax(S,p),","")
sub("let stolen=false,dealt=0;","let dealt=0;")
sub(",vaultAlive=zone==='vault'&&T.z.vault>0&&!(S.tut&&S.tut<3)","")
sub("if(P.z.vault<=0){feed(S,S.names[p]+': mahzen kırık, mermi alınamadı',1);return}","")
sub("if(h.z&&P.noHeal<=0)for(const z of ZONES)P.z[z]=Math.min(zmax(S,p),P.z[z]+h.z);","")
sub("(P.z.core>0?EN.regen:EN.regenBroken)","EN.regen")
sub("P.z.vault>0&&P.ammo","P.ammo")
sub("Ps.z.vault<=0?'Mahzen kırık':","")
sub(",Ps.z.watch<=0?'Gözcü kırık: önizlemen kısa':''","")
sub("(Pp.z.watch>0?W/4:W/8)","(W/4)")
sub("P.blind?1.8:P.z.watch<=0?1.3:1","P.blind?1.8:1")
sub("if(a.id==='crimson'&&!ZONES.includes(a.zone))return false;","")
sub("O.zburn.push({z:a.zone,","O.zburn.push({z:'core',")
sub("const broken=ZONES.filter(z=>before.z[z]>0&&after.z[z]===0);","const broken=[];")
s=section(s,"  if(TUT.on&&b.tut===3)for(const z of ZONES)","  if(!dv)continue;","")
sub("let zy=r.y;for(const z of ZONES)if(b.P[s].z[z]<a.P[s].z[z]){zy=zoneY(z);break}",
    "const zy=zoneY((flying||animQ[0])?.sim.ev.findLast(e=>e.s===s&&e.zone)?.zone||'core');")
s=section(s," if(tap&&!pmode&&Math.hypot(e.clientX-tap.x","tap=null;if(was","")
s=section(s,"function zoneTap(w){","$('#hp').addEventListener('scroll'","")
s=section(s,"  if(pmode.id==='crimson'){const O=","  const mx=Math.max(1,MAPS[d.map].wind);","")
sub("Seçtiğin rakip zayıf noktası 3 tur, her tur 8 yanar","Rakip kale 3 tur boyunca tur başına 8 hasar alır")
sub(r"Rakibin 3 zayıf noktasına 8\'er hasar; sıradaki turunda önizlemesi titrer","Kaleye toplam 24 hasar verir ve rakibin sonraki nişanını sarsar")
sub("Patlama diğer iki zayıf noktaya da sıçrar","İsabet, kaleye iki ek hasar darbesi verir")
sub("Çarptığı yerden komşu zayıf noktaya alev sıçratır, ıskalasa bile","Kalenin yakınına düşse bile alev sıçratır")
sub("Büyük hasar, vurduğu zayıf noktayı 3 tur yakar","Büyük hasar verir ve kaleyi 3 tur yakar")
sub("Zayıf nokta 3 tur yanar","Kale 3 tur yanar ve iyileşemez")
sub("Vurulan zayıf nokta 3 tur yanar, o süre kale iyileşemez","Kale 3 tur boyunca yanar ve iyileşemez")
sub("Rakibin menzili kısaldı","Rakibin menzili %20 kısaldı")
sub("  if(pmode.id==='skystone'){row.innerHTML=","  if(ritualBar(d,p,row,fb,hint))return;\n  if(pmode.id==='skystone'){row.innerHTML=")
sub(" if(flying){closePop();hideLp();"," a.classList.toggle('ritual',!!(pmode&&show));row.classList.remove('ritualRow');a.style.setProperty('--aura',show?elShade(d.el[d.turn]):'#ffbe63');if(flying){closePop();hideLp();")
sub("if(pmode&&pmode.simple){/* a simple power","if(pmode&&pmode.simple&&ritualBar(d,p,row,fb,hint))return;\n if(pmode&&pmode.simple){/* a simple power")
sub("let sx=0,sy=0;if(shake>0)","mythTick(d,realDt);let sx=0,sy=0;if(shake>0)")
s=section(s,"   if(imgOk(PART.cat.arm)","  // aim preview","   if(s===0)siegeArm(c,d,s,L,a,t)\n  }")
sub("castLight(p,post.el[p],id,core,a);","invoke(p,id,core,a,post);")
sub(" if(triumph)drawTriumph(c);"," if(triumph)lastElement(c,triumph,d);")
s=section(s,"  if(pmode&&pmode.id==='skystone'&&pmode.x!=null&&canAct(d.turn))","  // catapult arm","  if(pmode?.id==='skystone'&&canAct(d.turn))previewWard(c,d,t);")

sub("   if(Ps.curtain>0)drawCurtain(c,s,t);","")
sub("  for(const ob of d.obs){if(live", "  for(const side of [0,1])if(d.P[side].castle>0&&d.P[side].curtain>0)drawCurtain(c,side,t);\n  for(const ob of d.obs){if(live")
sub('function drawCurtain(c,s,t){','function priorCurtain(c,s,t){')
sub('function burnMark(c,s,z,t){','function priorBurnMark(c,s,z,t){')
sub('x:u.x,y:u.y-34,t:0,txt:PU[u.type].n','x:u.x,y:u.y<255?u.y+88:u.y-34,t:0,pickup:true,txt:PU[u.type].n')
sub('for(const f of floats){const F=CFG.feel,pt=', '''const labels=[];
 for(const label of floats){
 const f=label.pickup?pickupText(label,c,labels):label;
 const F=CFG.feel,pt=''')
sub('f.big?42:32)*pop;if(f.big&&f.dmg)','f.big?42:32)*(f.pickup?Math.min(1.09,pop):pop);if(f.big&&f.dmg)')
sub("col=dm.k==='ice'?'#9fe8ff':'#c3b5ff'","col=dm.k==='ice'?'#9fe8ff':'#bbd1e2'")
s=section(s," c.strokeStyle=col;c.lineWidth=1.3;c.globalAlpha=.16+.4*fl;"," const nc=Math.floor((1-fr)*9);",''' c.strokeStyle=col;c.lineWidth=2.7;c.globalAlpha=.68+.3*fl;
 c.beginPath();c.arc(C.x,C.y,R,Math.PI,0);c.stroke();
 for(let j=0;j<9;j++){
   const a=Math.PI+j*Math.PI/9;
   const op=.25+.21*Math.sin(j+(gentle?0:t*1.45));
   c.globalAlpha=op;c.lineWidth=2;
   c.beginPath();c.arc(C.x,C.y,R-6,a+.02,a+.29);c.stroke();
   rayV(c,C.x+Math.cos(a)*R,C.y+Math.sin(a)*R,35,col,op);
 }
''')
sub('function drawFort(c,s,el,P,t,mk,zones){','function priorFort(c,s,el,P,t,mk,zones){')
sub('function drawCore(c,co,mel,t,d,sel){','function priorCore(c,co,mel,t,d,sel){')
sub('function drawPup(c,u,t){','function priorPup(c,u,t){')
sub("function drawStick(c){","function priorStick(c){")
sub("function drawObs(c,ob,","function priorObs(c,ob,")
sub("function drawAim(c,d,p,A){drawBand(c,p,A);","function drawAim(c,d,p,A){")
s=section(s,'  const N=pts.length-1;\n  // Numuneler',' if(Pp.blind){','  auroraAim(c,pts,tt,px,d.el[p]);\n }')
sub(" a.classList.toggle('ritual',"," fb.removeAttribute('title');a.classList.toggle('ritual',")
sub(" c.save();c.translate(L.x,L.y);c.scale(px,px);"," aimGlyph(c,L,px,A.pow,d.el[p],A.ang);c.save();c.translate(L.x,L.y);c.scale(px,px);")
s=section(s,"function drawProj(c,pr,t){","const TRL=new WeakMap()",read(here/'silah.js'))
s=section(s," else if(f.k==='fuse'){const col=REACT"," else if(f.k==='react'){resonance(f.r,f.x,f.y);const R=", " else if(f.k==='fuse'){sfx('fuse',false,f.x);sparks(f.x,f.y,9,'#d6c4aa',{grav:150,v0:80,v1:225,life:.37,size:1.5})}")
s=section(s," else if(f.k==='pup'){light"," else if(f.k==='split'){Q", " else if(f.k==='pup'){sfx('pup')}")
s=section(s,'function drawDebris(c){','let sel={w:',"""function drawDebris(c){
 for(const q of debris){
  const a=Math.min(1,q.life/.65),n=q.sz*2.61;
  if(q.rest)rayV(c,q.x,q.y+2,n*.54,'#0a0913',.71*a,.18);
  rockV(c,Math.floor(q.sz*11),q.x,q.y,n,q.rot,a);
  if(q.glow&&!q.rest&&QUAL.lv)rayV(c,q.x,q.y,n*.55,q.glow,.37*a)
 }
}""")
# Draw at most 60 world frames/s. The native animation callback still simulates and polls input.
sub("   render(d,t,dt,paused?0:rdt)","""   const span=now-(frame.drawAt??now-17);
   frame.visDt=(frame.visDt||0)+dt;
   if(still||dueV(now,span)){
      render(d,t,frame.visDt,paused?0:Math.min(.09,span/1000));
      frame.drawAt=now;frame.visDt=0
   }""")
sub(" const active=cos;if(active.length)cos=[];"," if(!drag)myth.locked=0;const active=cos;if(active.length)cos=[];")
sub("o.t+=o.wallTime&&!paused?rdt:dt;", "if(o.born!==now)o.t+=o.wallTime&&!paused?rdt:dt;")
sub("if(sx||sy){c.fillStyle='#000';c.fillRect(0,0,W,H)}","")
sub('rgba(255,246,232,${flash*.42}', 'rgba(255,246,232,${flash*.09}')
s=section(s,'function hud(d){','function possessive(', '')
sub(" requestAnimationFrame(frame)}"," queueV()}")
sub("function frame(now){","function frame(now){if(!paused&&S?.phase==='play')energyV.spent+=Math.min(.05,Math.max(0,now-T0)/1000);")
sub("still||now-(frame.lastStill||0)>250","still||!frame.lastStill")
sub("if(still)frame.lastStill=now;","frame.lastStill=still?now:0;")
sub("function render(d,t,dt,realDt){","function render(d,t,dt,realDt){if(document.hidden||energyV.away!==null)return;")
sub("if(inBattle()&&QUAL.battleFps){","if(inBattle()&&energyV.fps){")
sub("meter.textContent=QUAL.battleFps+", "meter.textContent=(energyV.fps||QUAL.battleFps)+")
sub("if(document.hidden||(!VOL.s&&!VOL.m)){","if(document.hidden||energyV.away!==null){iosTrack?.pause();return}if(!VOL.s&&!VOL.m){")
sub("function audio(){\n if(document.hidden)return;","function audio(){\n if(document.hidden||energyV.away!==null)return;")
sub("if(!AC||AC.state!=='running'||iosTrack?.paused)audio()", "audio()")
s=section(s,"document.addEventListener('visibilitychange',()=>{\n if(!AC)return;","function setVol(s,m)", "")
sub("async function musicTick(){","async function musicTick(){if(energyV.away!==null||document.hidden)return;")
sub("  AC=new(window.AudioContext||window.webkitAudioContext)();","  AC=new(window.AudioContext||window.webkitAudioContext)();\n  AC.addEventListener('statechange',()=>{\n    if(AC.state==='interrupted'&&energyV.away===null&&!document.hidden)recoverV()\n  });")
sub("if(session.type!=='playback')session.type='playback';","if(session.type!=='playback'||!sessionHeld)session.type='playback';")
sub("if(!muted&&m!=='menu')loadEffect('sky_'+m)", """ridgeAudio.sync(m);
 if(!muted&&m!=='menu'&&m!=='firtina')loadEffect('sky_'+m)""")
sub("function skySound(m,p){","function skySound(m,p){if(m==='firtina'||m==='kul'||m==='kanyon')return;")
sub("paused=solo;closePop();","paused=solo;ridgeAudio.sync(musWant());closePop();")
sub("function bmClose(){paused=!!(FM.cur&&!FM.slowing);","function bmClose(){paused=!!(FM.cur&&!FM.slowing);ridgeAudio.sync(musWant());")
sub('ui();requestAnimationFrame(frame);beginWelcome();',read(here/'telefon.js')+'\n'+read(here/'ortam.js')+'\n'+read(here/'raunt.js')+'\n'+'\n'.join(read(here/f) for f in ('saha.js','atmosfer.js','tepkiler.js','sanat.js','kalem.js','kor.js','buyu.js','hedef.js','kuzey.js','kiragi.js','gerilim.js','bilesim.js','delici.js','felaket.js','volkan.js','gecit.js'))+'\nbootValley();')
# The first eligible fragment claims the shot's only core, even before impact.
sub("// element cores (pass through, one per projectile)",
    "// One core per shot, including simultaneous and newly spawned fragments.")
sub("if(!pr.react&&!pr.reflected&&pr.w!=='chunk'){for(const c of S.cores){if(!c.on||sim.cored.has(c.id))continue;",
    "if(!sim.cored.size&&!pr.react&&!pr.reflected){for(const c of S.cores){if(!c.on)continue;")
# Keep visual events tied to the exact simulation step, including a ghost crossing.
sub("if(sim.dome[t]>0&&!pr.domed&&!pr.ghost&&inDome(t,pr.x,pr.y)){","""if(sim.dome[t]>0&&pr.react==='over_earth'&&inDome(t,pr.x,pr.y)&&!inDome(t,pr.x-pr.vx*DT,pr.y-pr.vy*DT))
   sim.fx.push({k:'bore',x:pr.x,y:pr.y,s:t});
  if(sim.dome[t]>0&&!pr.domed&&!pr.ghost&&inDome(t,pr.x,pr.y)){""")
sub("sim.fx.push({k:'react',r:pr.react,x,y})","if(pr.react!=='magma'||hit)sim.fx.push({k:'react',r:pr.react,x,y,hit,angle:Math.atan2(pr.vy,pr.vx),radius:pr.r})")
sub("function resetStageFx(){","function resetStageFx(){bores.fill(null);")
sub("T.zburn.push({z:e.zone||'core',a:M.dmg","T.zburn.push({magma:true,z:e.zone||'core',a:M.dmg")
sub("if(da&&!db){for(let i=0;i<70;", "if(da&&!db&&!(da.sample&&b.coreEl==='water'&&b.el[0]==='water'&&flying?.sim.ev.some(e=>e.r==='over_water'))){for(let i=0;i<70;")
sub("if(Ps.castle>0){burnMark(c,s,Ps,t);","if(Ps.castle>0){surfaceReaction(c,s,Ps);burnMark(c,s,Ps,t);")
# Preserve real action, timing and simulation code; package the backdrop separately.
frag=read(sky/'gok.frag')
frag=frag.replace('.42,.284,.95','.326,.343,.81').replace('.082,.026,.175','.042,.05,.119').replace('.033,.033,.133','.034,.057,.121')
frag=section(frag,' float side=step(9.6,z.x);',' if(z.y>9.62){','')
frag=frag.replace('vec2 z=p/zoom+vec2(9.6,5.4+drift);',"""vec2 z=p+vec2(9.6,5.4);
 float mid=clamp((z.x-5.16)/8.88,0.,1.);
 z.y-=.012*(38.*sin(3.14159*mid)+(mid>0.&&mid<1.?7.*sin(mid*14.):0.))+.225;""")
frag=replace(frag,'uniform vec2 size;','uniform vec2 size;uniform float crackX,fireL,fireR,shearL,shearR,charge,arcX,arcY,rightX,rightY,discharge,bow,bowY,twin;')
frag=replace(frag,' vec2 q=p/(1.+', ''' if(fireL+fireR>0. && uv.y>.26 && uv.y<.87){
   float hot=(uv.x<.5?fireL:fireR)*gauss((abs(uv.x-.5)-.175)/.041)*ramp(.26,.54,uv.y);
   p.x+=hot*(noise2(vec2(uv.x*1.6,uv.y*.9+t*.15))-.5)*.17;
 }
 vec2 original=p;
 vec2 deflectRain=vec2(0.);
 if(shearL+shearR>0. && uv.y>.29 && uv.y<.88){
   float h=(.88-uv.y)*1.75;
   float sideFlow=uv.x<.5?1.:-1.;
   float d=sideFlow*(uv.x-.5)+.2-bow*gauss((uv.y-bowY)/.13);
   d+=(48.*(h-.35)*(h-.35)+41.*h*h*h*h-8.-6.*sin(h*9.-t*3.1))/1600.;
   float weight=(uv.x<.5?shearL:shearR)*ramp(.01,.12,h)*(1.-ramp(.77,1.,h));
   if(abs(d)<.115&&weight>0.){
    float ripple=noise2(vec2(d*4.7,h*.77-.38*t))-.5;
    float lane=d+.009*ripple+.003*sin(19.*h-4.*t);
    float front=weight*gauss(lane/.031);
    p.xy+=front*vec2(sideFlow*(lane*15.+.124*sin(198.*lane+11.*h-t*3.)),.36*ripple);
    deflectRain=weight*gauss(d/.059)*vec2(-sideFlow*(.46+.21*sin(h*5.1)),.24*ripple);
   }
 }
 vec2 q=p/(1.+''')
frag=replace(frag,' vec3 day=textureLod(daylight,uv,low*.45).rgb;', ''' vec2 toCell=uv-vec2(arcX,arcY);
 float bank=charge*glow(toCell,vec2(.208,.148));
 vec2 pull=bank*toCell;
 if(twin>0.){
   vec2 other=uv-vec2(rightX,rightY);
   float second=charge*glow(other,vec2(.208,.148));
   pull+=second*other;
   bank+=second*(1.-bank);
 }
 uv+=pull*.155+vec2(-pull.y*.087,pull.x*.29);
 vec3 day=textureLod(daylight,uv,low*.45).rgb;''')
frag=replace(frag,'   c+=halo*.112*shelf;', '''   c+=halo*.112*shelf;
   c*=1.-bank*.55;
   c+=vec3(.47,.31,.98)*bank*(silver*.47+max(0.,rim)*2.1);
   c+=vec3(.64,.46,1.)*discharge*bank*(.19+.58*silver);''')
frag=replace(frag,' vec2 z=p+vec2(9.6,5.4);',' vec2 z=original+vec2(9.6,5.4);')
frag=replace(frag,' float fogline=q.y',' float fogline=q.y+deflectRain.y*2.7')
frag=replace(frag,'rainBand(q,20.', 'rainBand(q+deflectRain,20.')
frag=replace(frag,'rainBand(q,10.', 'rainBand(q+deflectRain,10.')
frag=replace(frag,'rainBand(q+4.5,6.', 'rainBand(q+deflectRain+4.5,6.')
frag=replace(frag,' if(z.y>8.55){',""" float quake=gauss((z.x-crackX)/1.19);
 z.y+=quake*(.49+.1*sin(18.*z.x)+.08*sin(32.*z.x));
 if(z.y>8.55){""")
frag=replace(frag,'   c=over(c,rock);','   rock.rgb+=vec3(.49,.46,.94)*discharge*gauss((z.x-(arcX>.5||(twin>0.&&z.x>9.6)?17.5:1.7))/2.1)*(wet*.84+rock.b*.73); rock.rgb*=1.-.47*quake; rock.rgb+=vec3(.18,.21,.22)*quake*gauss((z.y-9.12)/.07); c=over(c,rock);')
frag=replace(frag,'void main(){',read(here/'kent.frag')+'\nvoid main(){')
frag=replace(frag,' vec3 c=sky(q/', ' if(ash>.5){color=vec4(ashValley(uv),1.);return;}\n vec3 c=sky(q/')
fx=read(sky/'hava.js')
# In this demo weather(t).wind is constant across every historical flag sample.
fx=replace(fx,'const breezes=Array.from({length:101},(_,i)=>weather(t-i*.0057).wind);','const breeze=weather(t).wind;')

# Cache the four thread colors at 1/512 luminance intervals. Same strip count,
# folds, floating gradient endpoints and frayed edge as the original banner.
fx=replace(fx,'function standard(g,x,y,dir,{wind,t,storm,flash}){',"""const silkColors=Array.from({length:4},()=>new Map());
function standard(g,x,y,dir,{wind,t,storm,flash}){""")
fx=section(fx,'   const rgb=col.map(v=>v*fac),coat=', '   g.fillStyle=coat;', '''
   const id=Math.round(fac*512),cache=silkColors[dir];
   let swatch=cache.get(id);
   if(!swatch){
    swatch=[[1.15,32],[1,12],[.84,0],[.51,9]].map(([m,c])=>'rgb('+col.map(v=>Math.round(v*id*m/512+c)).join(',')+')');
    cache.set(id,swatch)
   }
   const coat=g.createLinearGradient(0,pt(u,0)[1],0,pt(u,1)[1]);
   coat.addColorStop(0,swatch[0]);coat.addColorStop(.14,swatch[1]);coat.addColorStop(.72,swatch[2]);coat.addColorStop(1,swatch[3]);
''')
# In still air the original cloth collapses to a line. Let it drape by the pole.
fx=replace(fx,'let w=breezes[floor(u*90)];',"""if(!lift){
      const fall=1-Math.exp(-6*u),sway=1.8*u*sin(t*1.4+dir-u*3);
      return [fall*(36-23*v)+sway,82*u+v*(31-21*u)+3*sin(u*6)]
    }
    let w=breeze;""")
fx=replace(fx,'g.scale(Math.min(1,lift*3),1);','g.scale(lift?Math.min(1,lift*3):.74,1);')
fx=replace(fx,'const col=dir?[12,112,76]:[211,47,17];','const col=dir===2?[17,155,211]:dir===3?[153,87,225]:dir?[12,112,76]:[211,47,17];')
drop_line("if(!showAim&&pmode&&pmode.id==='tailwind'")
sub("const oc=O.castle;applyEvents(S,p,a.out);",'''
  if(S.range){
   // No opposing turn in the lab. Expire the old frost before resolving new contacts.
   O.frozen=0;
   P.heals=P.heals.filter(h=>{heal(S,p,h.a);return --h.t>0})
  }
  const oc=O.castle;applyEvents(S,p,a.out);''')
sub('id="bmm">Maçtan ayrıl','id="bmm">Element seç')
s=section(s," $('#bmh').onclick=()=>{bm.innerHTML=", "function bmClose()", '''
 $('#bmh').onclick=()=>{
  bm.innerHTML='<div class="card"><h2>Efekt sahası</h2><p class="sub">Sürükleyerek nişan al. ATEŞ ile gönder. Aynı atışı yapmak için ATEŞ’e tekrar dokun.</p><p class="sub">Güçler ve mermiler sınırsız. Değiştir ile iki kalenin yerini değiştir. Diğer ikili için menüden Element seç’e dokun.</p><button class="btn pri" id="bmb">Geri</button></div>';
  $('#bmb').onclick=()=>bmOpen()
 };
 $('#bmm').onclick=()=>location.reload()}''')
sub('function statuses(Ps){return STATI', 'function statuses(Ps){if(Ps.castle<=0)return [];return STATI')
sub('3 tur boyunca kaleye +10 can ve zayıf noktalarına +15 onarım','3 atış boyunca her tur kaleye +10 can')
sub("if(w==='tidal')return C.dmg+' + bölgeye '+C.tidal;","")
sub('Büyük hasar; vurduğu zayıf noktaya ekstra 10','Tek ağır darbe')
sub("if(id==='frost')addDome(S,p,CFG.pw.frost.hp+(hasR(S,p,'sig_water')?CFG.rare.sig_water.hp:0),'ice');","if(id==='frost'){addDome(S,p,CFG.pw.frost.hp+(hasR(S,p,'sig_water')?CFG.rare.sig_water.hp:0),'ice');P.dome.k='ice'}")
s=section(s," else if(f.k==='zap'){boltArcs", " else if(f.k==='flare'&&", " else if(f.k==='zap'){arcStrike(f.x,f.y,false);sfx('zap',false,f.x)}")

sub('P.heals.push({a:R.hp,t:R.turns,z:R.zone})','P.heals=[{a:R.hp,t:R.turns}]')
sub("if(Ps.heals.length)healing(c,s,t,.82);","if(Ps.heals.length)northRain(c,s,t);")
sub("if(Ps.windWall)drawWall(c,s,t);","if(Ps.windWall)northWall(c,s,t);")
sub("if(d.P[s].dome)drawDome(c,s,d.P[s].dome,t);","if(d.P[s].dome)(d.P[s].dome.k==='ice'?northDome:drawDome)(c,s,d.P[s].dome,t);")
sub("if(!co.on){sleepCore","if(inTransit(co))continue;if(!co.on){sleepCore")
s=section(s,"  if(d.phase==='play'&&canAct(d.turn)&&d.P[d.turn].magnet&&!live)", "  if(pmode&&pmode.id==='current'&&pmode.cid", "  if(d.P[d.turn].magnet&&!live)for(const co of d.cores)if(co.on)northField(c,co,t);")
sub("sigil(XS(p,CX(137)),772,col,120*CSC);sfx('pw_'","if(!polar(post.el[p]))sigil(XS(p,CX(137)),772,col,120*CSC);sfx('pw_'")

fx=replace(fx,"low flash boltX'.split","low flash boltX crackX fireL fireR shearL shearR charge arcX arcY rightX rightY discharge bow bowY twin ash eruption'.split")
fx=replace(fx,'const img=new Image();img.src=url;await img.decode();upload(name,img,true)',"upload(name,imgs[name]||emptyTile,true)")
fx=section(fx,'const weatherKeys=', 'let arcActive=',read(here/'hava.js'))
fx=section(fx,' standard(g,155',' g.restore();\n upload' if ' g.restore();\n upload' in fx else " upload('life',groundFx);",' g.restore();')
fx=fx.replace('preserveDrawingBuffer:true','preserveDrawingBuffer:false,powerPreference:"low-power"')
fx=section(fx,'function embers(g,','function herbs(g,','')
fx=section(fx,'function herbs(g,','function render(t)', '')
fx=replace(fx,'waterfall(g,state);flock(g,state);','if(ashMap)ashFlight(g,state);else{waterfall(g,state);flock(g,state)}')
fx=replace(fx,"upload('cloud',makeNoise(512),true);","upload('cloud',makeNoise(512),true);installAshVolume();")
fx+='\n'+read(here/'kent.js')+'\n'+read(here/'kul_gpu.js')
# Keep the main world and all gameplay pixels at native scale. Only the diffuse
# waterfall/air overlay uses a smaller surface. Ash is drawn on the GPU.
fx=replace(fx,'if(w===canvas.width&&w===groundFx.width)return;', 'if(w===canvas.width)return;')
fx=replace(fx,'canvas.width=groundFx.width=w;canvas.height=groundFx.height=w*9/16;', '''
 canvas.width=w;canvas.height=w*9/16;
 groundFx.width=16*Math.round(w*.8/16);groundFx.height=groundFx.width*9/16;''')
fx=replace(fx,'const g=brush,sc=canvas.width/1920;', '''const g=brush,sc=groundFx.width/1920;
 if(ashMap&&ashBatch===null)ashBatch=createAshBatch();
 if(!ashMap||!ashBatch){''')
fx=replace(fx,"upload('life',groundFx);","upload('life',groundFx);}")
fx=replace(fx,'gl.drawArrays(gl.TRIANGLES,0,3)\n}', 'gl.drawArrays(gl.TRIANGLES,0,3);if(ashMap&&ashBatch)drawAshBatch(state)\n}')
fx=replace(fx,'const gusts=Array.from({length:33},(_,i)=>weather(t-i/34).wind*1.16);','const gust=wind*1.16;')
fx=replace(fx,'mix(gusts[floor(v*30)],gusts[floor(v*30)+1],fract(v*30))','gust')
fx=replace(fx,'gusts[floor(q*30)]','gust')
fx+='\nconst iceSource='+json.dumps(read(here/'gecit.frag'))+';\n'+read(here/'buzul.js')
fx+='\nconst canyonSource='+json.dumps(read(here/'kanyon.frag'))+';'
art={k:data(here.parent/'sahne'/(f+'.png')) for k,f in zip('daylight night nearIsle farIsle tinyIsle stone'.split(),'vadi gece ada0 ada1 ada2 kopru'.split())}
art['city']=data(here.parent/'sahne'/'kemerler.png')
pack={'vadi':data(here/'vadi.png'),'burc':data(here/'burc.png'),'cephane':data(here/'cephane.png'),'brass':data(here/'pirinc.png'),'relics':data(here/'hazine.png'),'cast':data(here/'efsane.png'),'metal':data(here/'dokum.png'),'blast':data(here/'kirilma.png')}
for k in ('kutup','pusula','kemer','cekirdek','bilesim','bazalt','puskuru'):pack[k]=data(here/(k+'.png'))
art['oracle']=data(here.parent/'kontrol'/'kul-konsept'/'Volkan-Referans.png')
art['lavaField']=data(here/'lav_akisi.webp','image/webp')
pack['icePlate']=data(here/'liman.png')
pack['seaSpray']=data(here/'serpinti.png')
pack['breaker']=data(here/'dalga.png')
pack['iceNight']=data(here/'liman_gece.png')
for key in ('fay','yarma','toprakTozu','sutunlar'):pack[key]=data(here/(key+'.png'))
fx=fx.replace("!['life','bolt'].includes(name)","!['life','bolt','lavaField'].includes(name)")
for k in ('yelve','kopuk','poyraz','bulut','ocak','girdap','cephe','curuf','tac','kil','kor'):
    pack[k]=data(here/(k+'.webp'),'image/webp')
sounds={p.as_posix():data(p,'audio/mpeg') for p in Path('snd').rglob('*.mp3')
        if not p.name.startswith('sky_firtina') and ('muzik_' not in p.name or 'firtina' in p.name or 'menu' in p.name or p.name in ('muzik_kul.mp3','muzik_buz.mp3','muzik_kanyon.mp3'))}
sounds['snd/liste.json']=data('snd/liste.json','application/json')
# CC0 rock samples from rubberduck's sfx_breaking_and_falling.zip.
quarry=('catirti','yarilma','dokuntu','heyelan','vadi','bogaz','sancak')
for key in quarry:sounds['snd/'+key+'.mp3']=data(here/'ortam'/(key+'.mp3'),'audio/mpeg')
for cue in sorted((here/'ortam'/'sahne').glob('*.mp3')):
    sounds['snd/amb_'+cue.name]=data(cue,'audio/mpeg')
    quarry+=('amb_'+cue.stem,)
sub('duck.connect(hp);','sceneDuck=AC.createGain();duck.connect(sceneDuck);sceneDuck.connect(hp);')
sub('const ridgeLevels=/*levels*/{};',read(here/'ses.js')+'\nconst ridgeLevels=/*levels*/{};')
sub("SLIST=L||{};", "SLIST=L||{};for(const k of "+json.dumps(quarry)+")SLIST[k]=[k+'.mp3'];")
ridge=json.loads(read(here/'ortam'/'levels.json'))
for name in ridge:
    sounds['ortam/'+name+'.mp3']=data(here/'ortam'/(name+'.mp3'),'audio/mpeg')
sub('const ridgeLevels=/*levels*/{};', 'const ridgeLevels='+json.dumps(ridge)+';')
# Offline media, including the texture read by the impact shader.
import re
for font in Path('fonts').glob('*.woff2'):
    s=s.replace('url('+font.as_posix()+')','url('+data(font,'font/woff2')+')')
s=s.replace('url(img/armalar.webp)','url('+data('img/armalar.webp','image/webp')+')')
s=re.sub(r'<link rel="(?:preload|apple-touch-icon)"[^>]*>','',s)
s=s.replace('url(img/sahne/duello.webp)','linear-gradient(#06091b70,#010611b3)')
sub('<base href="../">','')
used=['img/patlama.webp']+[p.as_posix() for p in Path('img/pu').glob('*.webp')]
used+=['img/ic/'+i+'.webp' for i in 'tez eye gem vault'.split()]
used+=['img/shop/'+k+'.webp' for k in ['energy','ammo','hp']]

media={k:data(k,'image/webp') for k in used if Path(k).is_file()}
sub('battleArt.push(()=>{im.src=src})','if(mediaV[src])battleArt.push(()=>{im.src=mediaV[src]})')
s=s.replace('src="img/ic/\'+id+\'.webp"','src="\'+mediaV[\'img/ic/\'+id+\'.webp\']+\'"')
s=s.replace('src="img/${icon}.webp"','src="${mediaV[\'img/\'+icon+\'.webp\']}"')
sub("catch{return bloomTiles[id]=tile}","catch{return null}")
sub("floats.push({x:XS(s,296),y:zy-51,t:0,txt:'−'+m,c:m>=CFG.feel.big?'#ffcf4d':'#ff5d5d',big:m>=CFG.feel.big,dmg:1});","damageCall(s,m,zy);")
sub('const r=structRect(s),x=s?r.x-14:r.x+r.w+14,col=EL[el].c;', 'const r=structRect(s),x=s?r.x-14:r.x+r.w+14,col=elShade(el);')
# One passive target, no opponent queue, clock, inventory cost or victory screen.
sub("const mapEl=S=>MAPS[S.map].el;", "const mapEl=S=>S.range?S.coreEl:MAPS[S.map].el;")
sub("function spawnPups(S,n){if(S.train", "function spawnPups(S,n){if(S.range||S.train")
sub("function apply(S0,a){","function applyDuel(S0,a){")
sub("function checkRoundEnd(S,acting){","function checkRoundEnd(S,acting){if(S.range)return false;")
sub("function liveTick(S){","function liveTick(S){if(S.range)return;")
sub("if(!crafted.has(k)&&!k.startsWith('sky_'))loadEffect(k)", "if(!crafted.has(k)&&!k.startsWith('sky_')&&!k.startsWith('live_'))loadEffect(k)")
sub('bootValley();',read(here/'kanyon.js')+'\nbootValley();')
sub("const liveOn=d=>d?.phase==='play'&&", "const liveOn=d=>d?.phase==='play'&&!d.range&&")
sub("if(d.phase==='play'&&liveNext(d)", "if(d.phase==='play'&&!d.range&&liveNext(d)")
sub("if(gentle||s.tut||s.train||","if(gentle||s.range||s.tut||s.train||")
sub("if(d&&d.phase==='play')timerTick(d,rdt);","if(d?.range)tickRange(rdt);")
sub("if(a.w!=='boulder')P.ammo[a.w]--;","if(!S.range&&a.w!=='boulder')P.ammo[a.w]--;")
sub("if(id==='crimson')O.zburn.push","if(S.range&&id==='crimson')O.zburn=O.zburn.filter(b=>!b.rain);if(id==='crimson')O.zburn.push")
sub("O.zburn.push({z:'core',","O.zburn.push({rain:true,z:'core',")
sub("invoke(p,id,core,a,post);","if(id==='crimson')myth.rifts=[];invoke(p,id,core,a,post);")
sub("function commit(a,animated){","function commit(a,animated){if(a.t==='power')restoreRange();")
sub("if(!aimSet||aimSet.pow<.05){toast(", "const repeat=aimSet||lastShot[d.round+'|'+d.turn];if(!repeat||repeat.pow<.05){toast(")
sub("const A=aimSet;clearAim();fire(A)","hintT=0;clearTimeout(hintTm);clearAim();restoreRange();prepareRangeShot();fire(repeat)")
sub("fb.disabled=!aimSet;","fb.disabled=!aimSet&&!lastShot[d.round+'|'+d.turn];")
sub("feedShown=f.i;if(f.imp===1", "feedShown=f.i;if(d.range&&/ÇİFT ATIŞ|sıradaki güç bedava/.test(f.t))continue;if(f.imp===1")
sub("if(f.imp===1||(f.imp===2&&","if(f.imp===1||(!d.range&&f.imp===2&&")
sub("· ${c} güç ${dis}","· Sınırsız güç ${dis}")
sub('<em class="pw">${c}</em>','<em class="pw">∞</em>')
sub("${w==='boulder'?'sınırsız':Ps.ammo[w]+' adet'}","sınırsız")
sub("${w==='boulder'?'∞':'×'+Ps.ammo[w]}","∞")
s=section(s,'<div class="grp tz" data-l="Tezgâh">','</div>'+chr(96)+'}', '''<div class="grp tz" data-l="Değiştir"><button class="slot gold" data-swap aria-label="${EL[d.el[1]].n} elementine geç"><i class="crest crest-${d.el[1]}"></i><em>⇄</em></button>''')
s=section(s," if(row.querySelector('[data-tez]'))"," pop()}"," row.querySelector('[data-swap]').onclick=changeSchool;")
sub('function setAim(A){aim=A;', 'function setAim(A){loadOre(A);aim=A;')
sub(" fb.removeAttribute('title');a.classList.toggle", " if(show){a.dataset.school=d.el[d.turn];loadOre(pmode?{pow:.76}:aimSet||lastShot[d.round+'|'+d.turn],false)}fb.removeAttribute('title');a.classList.toggle")
sub("const repeat=aimSet||lastShot", "$('#fire').classList.remove('fullOre');const repeat=aimSet||lastShot")
hdr='<script id="shader" type="x-shader/x-fragment">'+frag+'</script><script>const mediaV='+json.dumps(media)+',soundBank='+json.dumps(sounds)+', artLab='+json.dumps(pack)+'; const tempest=(()=>{const ART='+json.dumps(art)+';\n'+fx+'\n'+read(here/'katman.js')+'\n})();</script>'
sub('<script>\n{\nconst localStorage=',hdr+'\n<script>\n{\nconst localStorage=')
(here.parent/'Duello.html').write_text(s,'utf8')
