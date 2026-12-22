// Injected only by the LAN launcher, before game initialization. Storage writes
// (including profile, medals and tutorials) never touch the browser's Storage.
const localStorage=(()=>{
 const memory=new Map([['kd-name','Deneme'],['kd-profile','1']]);
 for(const key of ['kd-readable','kd-gentle','kd-lean','kd-vol-s','kd-vol-m','kd-mute']){
  try{const value=window.localStorage.getItem(key);if(value!==null)memory.set(key,value)}catch{}
 }
 return {getItem:k=>k.startsWith('kd-fm-')?'1':memory.get(k)??null,
  setItem:(k,v)=>memory.set(k,String(v)),removeItem:k=>memory.delete(k)}
})();
const phoneBench=(()=>{
 const token=new URL(document.baseURI).pathname.split('/')[2];
 const clock=()=>performance.now(),round=x=>Math.round(x*1000)/1000;
 const maps=['kul','buz','kanyon','firtina'];
 const overlay=document.createElement('div');
 overlay.id='phoneBench';
 overlay.innerHTML=`<style>
 #phoneBench{position:fixed;inset:0;z-index:2147483647;background:radial-gradient(ellipse at top,#1d2c46,#070a16 75%);color:#fff3d8;display:grid;place-items:center;text-align:center;font:16px/1.5 system-ui;touch-action:manipulation;padding:12px}
 #phoneBench section{max-width:580px}
 #phoneBench h1{font:bold clamp(23px,5vw,36px)/1.2 system-ui;margin:8px auto 15px}
 #phoneBench p{color:#d0d9e6;margin:0 auto 18px;max-width:440px}
 #phoneBench small{letter-spacing:2px;color:#e5bc7f;font:bold 13px system-ui}
 #phoneBench button{font:bold 16px system-ui;border:1px solid #dfb673;padding:12px 21px;border-radius:9px;color:#fff2dc;background:#182339;min-height:48px;margin:5px}
 #phoneBench button:first-of-type{background:#ffda92;color:#24170b}
 #phoneBench button:disabled{opacity:.5}
 #phoneBench aside,#phoneBench.running{display:none}
 @media(orientation:portrait){#phoneBench.running{display:grid}#phoneBench section{display:none}#phoneBench aside{display:block;font:bold 23px system-ui}}
 </style>
 <aside>Telefonu yatay çevir</aside>
 <section><small>KALE DÜELLOSU</small><h1>Telefon performansı</h1>
 <p>Dört harita otomatik oynanır. Ses için telefonun sesini kontrol et. Ölçüm boyunca ekranı açık, oyunu ön planda tut.</p>
 <button id="measureStart" disabled>Ölçümü başlat</button>
 <button id="playNormal">Normal oyna</button></section>`;
 document.body.append(overlay);
 const button=overlay.querySelector('#measureStart');
 overlay.querySelector('#playNormal').onclick=()=>location.replace('/game.html?fps=1');
 let current=null,part=null,band=null,since=0,drawn=false,run=0,active=false,filename='';
 let losses=0,pausedAt=null,pausedMs=0,inGame=false;
 const errors=[];
 function note(error){
  if(errors.length<12)errors.push(String(error?.message||error).slice(0,240))
 }
 addEventListener('error',e=>note(e.error||e.message));
 addEventListener('unhandledrejection',e=>note(e.reason));
 addEventListener('webglcontextlost',()=>{losses++},true);
 const time=()=> (pausedAt??clock())-pausedMs;
 function orientation(){
  if(!active)return;
  if(document.hidden||innerWidth<=innerHeight){
   if(pausedAt===null)pausedAt=clock();
   if(S?.phase==='play'&&!paused)bmOpen('hidden')
  }else if(pausedAt!==null){
   pausedMs+=clock()-pausedAt;pausedAt=null;
   if(document.querySelector('#bm.on'))bmClose()
  }
 }
 addEventListener('resize',orientation);
 document.addEventListener('visibilitychange',orientation);
 function mark(next){
  if(!part||pausedAt!==null)return;
  const t=clock();
  if(band)part[band]+=t-since;
  since=t;band=next
 }
 function panel(fn){
  return function(...args){
   if(!part||pausedAt!==null)return fn.apply(this,args);
   const t=clock();
   try{return fn.apply(this,args)}finally{
    const elapsed=clock()-t;
    part.panel+=elapsed;
    if(!inGame)part.game+=elapsed
   }
  }
 }
 // A game tick can skip drawing on the phone. Count only render submissions,
 // but include the CPU work of skipped ticks between two painted frames.
 function instrument(){
  const tick=frame,paint=render,play=sfx,impact=impactSide,write=commit,firstPaint=showBattle;
  // The loader paints the first frame outside requestAnimationFrame.
  showBattle=()=>action(firstPaint);
  hud=panel(hud);bar=panel(bar);timerTick=panel(timerTick);
  render=function(...args){drawn=true;return paint(...args)};
  frame=function(now){
   if(!part||pausedAt!==null)return tick(now);
   drawn=false;
   const t=clock();
   inGame=true;
   try{tick(now)}finally{inGame=false;part.game+=clock()-t}
   if(drawn||part.name==='load')part.times.push(t-pausedMs-part.start);
   part.low=Math.min(part.low,QUAL.lv)
  };
  sfx=function(k,...args){
   if(current&&k==='launch'&&AC?.state==='running'&&!muted&&SBUF.launch?.length)current.audio.launches++;
   return play(k,...args)
  };
  impactSide=function(side){
   if(current&&disaster&&!disaster.contacts[side])current.contacts++;
   return impact(side)
  };
  commit=function(a,...args){
   const before=S;
   write(a,...args);
   if(!current||S===before)return;
   if(a.t==='power')current.power=true;
   if(a.t==='shot'){
    current.shots++;
    for(const e of a.out){
     if(e.k==='react'&&e.hit)current.reaction=e.r;
     if(e.k==='hit')current.bigHit=Math.max(current.bigHit,e.d)
    }
   }
  }
 }
 function begin(name){
  band=null;
  part={name,start:time(),times:[],game:0,background:0,castles:0,effects:0,panel:0,quality:QUAL.lv,low:QUAL.lv};
  overlay.dataset.step=name
 }
 function finish(){
  const p=part,duration=time()-p.start,times=p.times,n=times.length;
  part=null;band=null;
  let long=0,prev=0,worst=n,j=0;
  // Min count over sliding half-second windows, including stalls at the edges.
  for(let i=-1;i<n;i++){
   const at=i<0?0:times[i];
   if(i>=0){if(at-prev>50)long++;prev=at}
   if(at+500<=duration){
    while(j<n&&times[j]<=at+500)j++;
    worst=Math.min(worst,j-i-1)
   }
  }
  if(duration-prev>50)long++;
  const fps=n*1000/Math.max(duration,1),mean=k=>round(p[k]/Math.max(n,1));
  current.sections.push({name:p.name,durationMs:round(duration),frames:n,fps:round(fps),
   worst500Fps:duration<500?round(fps):worst*2,over50ms:long,
   intervalMs:round(n>1?(times[n-1]-times[0])/(n-1):duration),gameMs:mean('game'),
   backgroundMs:mean('background'),castlesMs:mean('castles'),effectsMs:mean('effects'),panelMs:mean('panel'),
   qualityStart:p.quality,qualityEnd:QUAL.lv,qualityMin:p.low})
 }
 function action(fn){
  if(!part||inGame)return fn();
  const t=clock();inGame=true;
  try{return fn()}finally{part.game+=clock()-t;inGame=false}
 }
 function until(test,limit=90000){
  const start=time();
  return new Promise((resolve,reject)=>{
   function step(){
    try{
     if(sceneFailed)throw Error('Harita açılamadı');
     if(time()-start>limit)throw Error('Ölçüm zaman aşımı: '+overlay.dataset.step);
     if(pausedAt===null&&test(time()-start))return resolve();
     requestAnimationFrame(step)
    }catch(e){reject(e)}
   }
   step()
  })
 }
 const wait=ms=>until(t=>t>=ms);
 async function post(body){
  const payload=JSON.stringify(body);
  for(let attempt=0;attempt<2;attempt++){
   const abort=new AbortController(),timer=setTimeout(()=>abort.abort(),12000);
   try{
    const response=await fetch('/sonuc',{method:'POST',body:payload,signal:abort.signal,
     headers:{'Content-Type':'application/json','X-Measurement':token}});
    if(!response.ok)throw Error('Kayıt başarısız ('+response.status+')');
    filename=await response.text();return
   }catch(e){
    if(attempt||!(e instanceof TypeError||e.name==='AbortError'))throw e;
    await new Promise(resolve=>setTimeout(resolve,400))
   }finally{clearTimeout(timer)}
  }
 }
 async function save(status='partial'){
  current.status=status;current.fallback=sceneFallback||!!tempest.fallback;
  current.errors=errors.slice();current.webglLosses=losses;
  Object.assign(current.audio,{state:AC?.state||'unavailable',sampleRate:AC?.sampleRate||0,effects:VOL.s,music:VOL.m});
  await post(current)
 }
 function shoot(w,a,pow){
  action(()=>{
   if(AC&&AC.state!=='running')audio();
   sel.w=w;setAim({w,ang:S.turn?Math.PI-a:a,pow});bar();fireNow();
   if(!flying||flying.w!==w)throw Error('Atış başlamadı: '+w)
  })
 }
 async function measure(map){
  overlay.dataset.map=map;
  current={action:'map',map,sections:[],audio:{launches:0},contacts:0,shots:0,bigHit:0,power:false,reaction:''};
  begin('load');
  action(()=>{
   commit({t:'init',seed:1,quickMap:map,names:['Kuzey','Güney']});
   for(const el of ['fire','earth'])commit({t:'el',p:S.picker,el})
  });
  await until(()=>!sceneLoading&&sceneCover.hidden);
  document.querySelector('#ingo')?.click();
  finish();await save();
  begin('idle');await wait(8000);finish();
  begin('aim');
  const radius=aimBase(),a=S.turn?Math.PI-.46:.46;
  drag={sx:innerWidth*.5,sy:innerHeight*.42,moved:true};
  await until(t=>{
   const pow=.39*Math.min(1,t/1700);
   drag??={sx:innerWidth*.5,sy:innerHeight*.42,moved:true};
   drag.fx=drag.sx-Math.cos(a)*radius*pow;drag.fy=drag.sy+Math.sin(a)*radius*pow;
   action(()=>{setAim({ang:a,pow,w:'boulder'});woodPull(pow)});return t>=1700
  });
  drag=null;stopPull();finish();
  begin('rock');shoot('boulder',.46,.39);await until(()=>!busy());finish();
  // Seed 1 places a crystal and the enemy castle on this magma trajectory
  // in each map. Check the actual reducer events rather than injecting effects.
  begin('reaction');shoot('magma',.20,.95);await until(()=>!busy());await wait(900);finish();
  if(!current.reaction||current.bigHit<CFG.feel.big)throw Error('Tepkime isabeti oluşmadı');
  begin('power');action(()=>send({t:'power',p:S.turn,id:'quake'}));
  await wait(2300);finish();await save();
  begin('shots');
  for(let i=3;i<=14;i++){
   shoot('boulder',-.46,.32);
   await until(()=>!flying);
   if(i<14)await until(()=>!busy())
  }
  finish();
  if(!disaster||S.turnNo!==15||current.shots!==14)throw Error('14. atış felaketi başlamadı');
  begin('disaster');await until(()=>!busy());finish();
  if(current.contacts!==2)throw Error('Felaket çarpması eksik');
  await save('complete');
  current=null;goMenu(true)
 }
 async function runTests(){
  if(active)return;
  active=true;button.disabled=true;overlay.classList.add('running');run++;
  try{
   audio();
   await post({action:'start',ua:navigator.userAgent.slice(0,512),platform:(navigator.platform||'').slice(0,64),
    width:innerWidth,height:innerHeight,screenWidth:screen.width,screenHeight:screen.height,dpr:devicePixelRatio,
    cores:navigator.hardwareConcurrency||0,run,version:KD_VER,gentle,autoQuality:QUAL.auto});
   for(const map of maps)await measure(map);
   overlay.querySelector('h1').textContent='Bitti, telefonu bırakabilirsin';
   overlay.querySelector('p').textContent=run+'. ölçüm bilgisayara kaydedildi. Isınmayı karşılaştırmak için tekrar çalıştırabilirsin.';
   overlay.dataset.file=filename;
   button.textContent='Tekrar ölç';button.disabled=false
  }catch(e){
   note(e);part=null;
   if(current)try{await save('error')}catch{}
   overlay.querySelector('h1').textContent='Ölçüm durdu';
   overlay.querySelector('p').textContent=e.message+' · Bilgisayardaki sunucuyu kontrol et.';
   button.textContent='Yeniden aç';button.onclick=()=>location.reload();button.disabled=false
  }finally{
   active=false;overlay.classList.remove('running')
  }
 }
 return {mark,ready(){
  instrument();button.onclick=runTests;button.disabled=false
 }}
})();
