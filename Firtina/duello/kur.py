"""Rebuild the independent local vertical slice from the existing game and storm demo."""
import os,json,base64,sys
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
sky=here.parent/'kaynak'
os.chdir(root)
def read(p):return Path(p).read_text('utf8')
def data(p,mime):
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
# Scope the experiment's settings and statistics to their own namespace.
sub('// ================= DATA =================',"""const localStorage={getItem:k=>window.localStorage.getItem('stormlab:'+k),setItem:(k,v)=>window.localStorage.setItem('stormlab:'+k,v),removeItem:k=>window.localStorage.removeItem('stormlab:'+k)};
const fetch=(url,...args)=>window.fetch(soundBank[String(url).split('?')[0]]||url,...args);
""")
sub("if(!d){climate.key='';showFront();return}","if(!d){climate.key='';return}")
sub("if(ph==='play'){lastOvKey='';ov(null);return}","if(ph==='play'){lastOvKey='';ov(null);return}if(ph==='over'){if(lastOvKey!==key){lastOvKey=key;finale(d)}return}")
sub('function intro(d){','function intro(d){return}\nfunction archivedIntro(d){')
sub('function goMenu(force){','function goMenu(force){location.reload()}\nfunction archivedMenu(force){')
sub('function ft(k,t){try{', "function ft(k,t){if(k==='pup'||k==='mystery')return;try{")
sub('function fmSeen(key){','function fmSeen(key){return true}\nfunction priorFM(key){')
sub('function observeSeries(pre,d,a){','function observeSeries(pre,d,a){return}\nfunction priorStats(pre,d,a){')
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
sub('3 tur boyunca her tur kaleye +10 can','3 atış boyunca her tur kaleye +10 can')
sub("if(id==='frost')addDome(S,p,CFG.pw.frost.hp+(hasR(S,p,'sig_water')?CFG.rare.sig_water.hp:0),'ice');","if(id==='frost'){addDome(S,p,CFG.pw.frost.hp+(hasR(S,p,'sig_water')?CFG.rare.sig_water.hp:0),'ice');P.dome.k='ice'}")
sub('P.heals.push({a:R.hp,t:R.turns})','P.heals=[{a:R.hp,t:R.turns}]')
sounds={p.as_posix():data(p,'audio/mpeg') for p in Path('snd').rglob('*.mp3')
        if not p.name.startswith(('sky_firtina','zone')) and ('muzik_' not in p.name or 'firtina' in p.name or 'menu' in p.name or p.name in ('muzik_kul.mp3','muzik_buz.mp3','muzik_kanyon.mp3'))}
sounds['snd/liste.json']=data('snd/liste.json','application/json')
# CC0 rock samples from rubberduck's sfx_breaking_and_falling.zip.
quarry=('catirti','yarilma','dokuntu','heyelan','vadi','bogaz','sancak')
for key in quarry:sounds['Firtina/duello/ortam/'+key+'.mp3']=data(here/'ortam'/(key+'.mp3'),'audio/mpeg')
for cue in sorted((here/'ortam'/'sahne').glob('*.mp3')):
    sounds['Firtina/duello/ortam/sahne/'+cue.name]=data(cue,'audio/mpeg')
ridge=json.loads(read(here/'ortam'/'levels.json'))
for name in ridge:
    sounds['Firtina/duello/ortam/'+name+'.mp3']=data(here/'ortam'/(name+'.mp3'),'audio/mpeg')
# Offline media, including the texture read by the impact shader.
import re
for font in Path('fonts').glob('*.woff2'):
    s=s.replace('url('+font.as_posix()+')','url('+data(font,'font/woff2')+')')
s=s.replace('url(img/armalar.webp)','url('+data('img/armalar.webp','image/webp')+')')
s=re.sub(r'<link rel="(?:preload|apple-touch-icon)"[^>]*>','',s)
s=s.replace('url(img/sahne/duello.webp)','linear-gradient(#06091b70,#010611b3)')
sub('<base href="../">','')
used=['img/patlama.webp']+[p.as_posix() for p in Path('img/pu').glob('*.webp')]
used+=['img/ic/'+i+'.webp' for i in 'tez gem'.split()]
used+=['img/shop/'+k+'.webp' for k in ['energy','ammo','hp']]

media={k:data(k,'image/webp') for k in used if Path(k).is_file()}
s=s.replace('src="img/${icon}.webp"','src="${mediaV[\'img/\'+icon+\'.webp\']}"')
# One passive target, no opponent queue, clock, inventory cost or victory screen.
sub("const mapEl=S=>MAPS[S.map].el;", "const mapEl=S=>S.range?S.coreEl:MAPS[S.map].el;")
sub("function spawnPups(S,n){if(S.train", "function spawnPups(S,n){if(S.range||S.train")
sub("function apply(S0,a,visual){","function applyDuel(S0,a,visual){")
sub("function checkRoundEnd(S,acting){","function checkRoundEnd(S,acting){if(S.range)return false;")
sub("function liveTick(S){","function liveTick(S){if(S.range)return;")
sub("const liveOn=d=>d?.phase==='play'&&", "const liveOn=d=>d?.phase==='play'&&!d.range&&")
sub("if(d.phase==='play'&&liveNext(d)", "if(d.phase==='play'&&!d.range&&liveNext(d)")
sub("if(gentle||s.tut||s.train||","if(gentle||s.range||s.tut||s.train||")
sub("if(d&&d.phase==='play'&&!sceneLoading&&!disaster)timerTick(d,rdt);","if(d?.range)tickRange(rdt);")
sub("if(a.w!=='boulder')P.ammo[a.w]--;","if(!S.range&&a.w!=='boulder')P.ammo[a.w]--;")
sub("if(id==='crimson')O.zburn.push","if(S.range&&id==='crimson')O.zburn=O.zburn.filter(b=>!b.rain);if(id==='crimson')O.zburn.push")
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
sub("const repeat=aimSet||lastShot", "$('#fire').classList.remove('fullOre');const repeat=aimSet||lastShot")
# Inline exactly the same scripts, CSS, encoded textures and sounds for offline use.
s=section(s,'function loadFallback(k){','const travel=', '''function loadVista(k){for(const load of battleArt.splice(0))load()}''')
s=section(s,'battleArt.push(()=>',';return im\n}', 'if(mediaV[src])battleArt.push(()=>{im.src=mediaV[src]})')
def css(m):
    source=read(m[1])
    for img in ('doku/kor.webp','zumrut.webp'):
        source=source.replace('url('+img+')','url('+data(here/img,'image/webp')+')')
    return '<style>'+source+'</style>'
s=re.sub(r'<link rel="stylesheet" href="(Firtina/duello/[^"]+)">',css,s)
scripts=re.findall(r'<script src="(Firtina/duello/[^"]+)"></script>',s)
sky_code=read(scripts[0])
sky_code=re.sub(r'"(Firtina/duello/doku/[^"]+)"',lambda m:json.dumps(data(m[1],'image/webp')),sky_code)
hdr='<script>const soundBank='+json.dumps(sounds)+',mediaV='+json.dumps(media)+';'+sky_code+'</script>'
sub('<script>\nconst localStorage=',hdr+'\n<script>\n{\nconst localStorage=')
code='\n'.join(read(p) for p in scripts[1:] if not p.endswith(('/yukle.js','/olay.js')))
code+='\n'+'\n'.join(read(here/(name+'.js')) for name in ['felaket','volkan','gecit','kanyon'])
code+='\nfunction tickDisaster(){} function finishDisaster(){} function impactSide(){} function beginDisaster(){return false}const sceneReady=()=>true;\n'+read(here/'saha.js')+'\n'+read(here/'raunt.js')
s=section(s,'</script>\n<script src="Firtina/duello/', 'ui();queueV();beginWelcome();',code)
sub('ui();queueV();beginWelcome();','bootValley();\n}')
(here.parent/'Duello.html').write_text(s,'utf8')
