// Scene resources live across shots, never across different maps.
const mediaV={}, sceneCover=document.createElement('div');
sceneCover.id='sceneCover';sceneCover.hidden=true;
sceneCover.setAttribute('role','status');
stage.append(sceneCover);
let sceneKey='',sceneEpoch=0,sceneFallback=false,trimReady=false;

const sceneReady=()=>!!sceneKey&&!sceneFailed&&!sceneLoading&&!sceneFallback&&!tempest.fallback;
const mapCode={firtina:'felaket',kul:'volkan',buz:'gecit',kanyon:'kanyon'},scripts=new Map();
// Streams are shared by draft and battle, and owned by a single candidate map.
const dokuRoot='Firtina/duello/doku/';
// ocak.css also uses kor for the fire and air control panel (--obsidian).
const partsV={
 fire:['burc-fire','vadi-fire','cast-fire','cephane-fire','curuf','tac','kil','kor'],
 earth:['burc-earth','vadi-earth','cast-earth','cephane-earth','kil'],
 water:['kutup-water','pusula-water','kemer','kopuk','bulut'],
 air:['kutup-air','pusula-air','poyraz','yelve','kor']
};
// tepkiler.js, bilesim.js and delici.js use the reaction of each shooter
// with the map core, never an arbitrary pair of the two selected schools.
function requiredArt(k,schools){
 const core=MAPS[k].el;
 const keys=new Set([...tempest.sceneArt[k],'brass','metal','blast','ocak','relics-base','cephane-base',
  core==='air'?'vadi-air':'cekirdek-'+core]);
 if(k==='firtina')keys.add('kopuk'); // trialBolts
 if(k==='kanyon')keys.add('kil');
 for(const el of schools){
  if(!el)continue;
  for(const name of partsV[el])keys.add(name);
  const reaction=reactKey(el,core);
  if(['over_earth','over_water','magma','mud'].includes(reaction))keys.add('bilesim-'+reaction);
  if(reaction==='firestorm')keys.add('girdap');
  if(reaction==='sand')keys.add('cephe');
  if(reaction==='magma')keys.add('curuf');
  if(reaction==='freeze')keys.add('bulut')
 }
 // The frozen battlements use a shard even without a water player.
 if(k==='buz'||(k==='firtina'&&schools.includes('water'))){
  keys.add('kemer');if(!schools.includes('water'))keys.add('pusula-ice')
 }
 return keys
}
let draftPack=null,foreground=null,readyRound='',waitingPeer=false;
const cancelPack=p=>p?.controller.abort();
function newPack(map){
 return {map,controller:new AbortController(),jobs:new Map(),bytes:0,done:0}
}
function progress(p,bytes=0){
 p.bytes+=bytes;
 if(p!==foreground)return;
 p.pulse?.();
 const time=performance.now();
 if(bytes&&time-p.last<90)return;
 p.last=time;
 sceneCover.textContent=MAPS[p.map].n+' hazırlanıyor… '+p.done+'/'+p.jobs.size+' · '+(p.bytes/1e6).toFixed(1).replace('.',',')+' MB'
}
async function readFileV(url,p,decode){
 const signal=p.controller.signal;
 for(let attempt=0;attempt<2;attempt++){
  try{
   const res=await fetch(url,{signal,cache:attempt?'reload':'default'});
   if(!res.ok)throw Error(url+' '+res.status);
   let blob;
   if(res.body?.getReader){
    const chunks=[],reader=res.body.getReader();
    for(;;){
     const {done,value}=await reader.read();if(done)break;
     chunks.push(value);progress(p,value.length)
    }
    blob=new Blob(chunks,{type:res.headers.get('content-type')||'image/webp'})
   }else{blob=await res.blob();progress(p,blob.size)}
   if(signal.aborted)throw signal.reason;
   const result=await decode(blob);
   p.done++;progress(p);return result
  }catch(e){
   if(signal.aborted||attempt)throw e
  }
 }
}
async function rasterV(blob,im=new Image()){
 const url=URL.createObjectURL(blob);
 try{im.bad=0;im.src=url;await im.decode();return im}
 finally{URL.revokeObjectURL(url)}
}
function addFile(p,name,url,decode=rasterV){
 if(!p.jobs.has(name)){
  const job=readFileV(url,p,decode);
  // An abandoned speculative load has no consumer. Keep its original
  // rejection for prepareBattle if this map is actually chosen.
  job.catch(()=>{});p.jobs.set(name,job)
 }
 return p.jobs.get(name)
}
function warmDraft(k,schools){
 if(draftPack?.map!==k){
  cancelPack(draftPack);draftPack=k?newPack(k):null
 }
 if(!k)return;
 const p=draftPack;
 schoolSounds(k,schools,p.controller.signal);
 for(const name of requiredArt(k,schools)){
  const path=(name.includes('-')?'parca/':'')+name+'.webp';
  addFile(p,name,dokuRoot+path)
 }
 if(!scripts.has(k))addFile(p,'script','Firtina/duello/'+mapCode[k]+'.js',b=>b);
 return p
}
function anticipate(d){
 if(d?.phase==='draft')warmDraft(d.map,d.el);
 else if(d?.phase==='shop'||d?.phase==='mapchoice'){
  // mapchoice may still override the random route. Never advance S.rs.
  const pool=availableMaps(d);
  warmDraft(pool[Math.floor(rnd({...d})*pool.length)],[])
 }else if(d?.phase!=='play')warmDraft(null)
}
function loadSceneScript(k,blob){
 if(!scripts.has(k))scripts.set(k,new Promise((resolve,reject)=>{
  const script=document.createElement('script'),url=URL.createObjectURL(blob);
  script.onload=()=>{URL.revokeObjectURL(url);resolve()};
  script.onerror=()=>{URL.revokeObjectURL(url);scripts.delete(k);reject(Error('Sahne kodu '+k))};
  script.src=url;document.head.append(script)
 }));
 return scripts.get(k)
}
async function decodePack(p){
 const assets={};
 const entries=await Promise.all([...p.jobs].map(async([name,job])=>[name,await job]));
 if(p.controller.signal.aborted)throw Error('Sahne değişti');
 for(const [name,img] of entries){
  if(name==='script')continue;
  if(!name.includes('-')){assets[name]=img;continue}
  // Atlas pieces retain the original pixel grid, including empty gutters.
  const key=name.split('-')[0];
  if(!assets[key]){
   const canvas=document.createElement('canvas');canvas.width=img.width;canvas.height=img.height;
   assets[key]=canvas
  }
  assets[key].getContext('2d').drawImage(img,0,0)
 }
 await loadSceneScript(p.map,await p.jobs.get('script'));
 return assets
}
function resetWeather(){
 trialV=eruptionV=surgeV=riftEvent=null;ashHeat=0;
 if(typeof ashTail!=='undefined')ashTail=-10;
 Object.assign(frostV,{storm:0,awake:0,age:-10,drift:0,last:0});
 Object.assign(groveV,{storm:0,awake:0,age:-10,damage:0,level:0,last:0,warning:0,wind:0,nextBird:1.1,pebble:0,clock:0,shed:null});
 clearNorth();myth.birth.clear();
 Object.assign(myth,{wounds:[],ash:[],rifts:[],scars:[],lastObs:[],lastCores:[]});
 resetStageFx();energyV.spent=0
}
function releaseScene(){
 if(!sceneKey)return;
 const old=sceneKey;
 try{tempest.setScene(null)}catch(err){console.warn('Sahne kapatılamadı',err)}
 for(const key of [...mapSamples[old],'sky_'+old,'live_'+old])delete SBUF[key];
 readyMaps.delete(old);
 if(old==='firtina')ridgeAudio.sync.clear();
 loopBed=null;
 if(old==='kul'&&typeof stopCalderaAudio==='function'){stopCalderaAudio();rumbleBuffer=basaltFace=plumeTiles=stillRidge=null}
 if(old==='buz'&&typeof stopFjordAudio==='function'){stopFjordAudio();brine.length=snowSea.length=0}
 if(old==='kanyon'&&typeof stopGrove==='function'){
  stopGrove();for(const a of [rockSlabs,powderSmall,powderTiles,talus,groveLeaves,groveFaults])a.length=0
 }
 tempest.clearShared();stampsV.clear();frostJobs.clear();trimReady=false;
 projectedTiles.clear();glazeCache.clear();
 depths.delete(old);delete MIMG[old];delete bgCache[old];
 sceneKey=''
}
function roundTicket(){
 const last=NET.log.findLastIndex(a=>a.t==='el'||a.t==='init'||a.t==='rematch');
 return [last,S.round,S.map,...S.el].join('/')
}
function syncWaiting(){
 if(!waitingPeer||NET.peer?.presence?.loaded!==readyRound)return;
 waitingPeer=false;sceneCover.hidden=true;sceneLoading=false;
 T0=clockStart=performance.now();bar();musicTick()
}
function waitForPeer(){
 if(NET.mode!=='online'||S?.phase!=='play'||!NET.nr)return;
 readyRound=roundTicket();
 waitingPeer=sceneLoading=true;
 sceneCover.textContent='Rakip hazırlanıyor';
 pres();syncWaiting()
}
function leaveScene(){
 cancelPack(draftPack);cancelPack(foreground);draftPack=foreground=null;
 waitingPeer=false;readyRound='';
 sceneFailed=false;disaster=null;sceneEpoch++;sceneLoading=false;sceneCover.hidden=true;
 if(sceneKey){releaseScene();resetWeather()}
 $('#world').hidden=true
}
function loadVista(k){
 if(!k||sceneKey===k)return;
 cancelPack(foreground);waitingPeer=false;readyRound='';
 releaseScene();resetWeather();
 sceneKey=k;sceneLoading=true;sceneFallback=false;
 sceneCover.hidden=false;sceneCover.textContent=MAPS[k].n+' hazırlanıyor…';
 $('#world').hidden=false;
 prepareBattle(k,++sceneEpoch)
}
async function useFallback(k){
 sceneFallback=true;$('#world').hidden=true;
 tempest.padMissingArt();
 loadFallback(k);loadEffect('live_'+k);
 await Promise.all([MIMG[k],...Object.values(depths.get(k))].map(im=>im.ready))
}
function boundedLoad(p,task){
 let timer;
 const timeout=new Promise((_,reject)=>{
  p.pulse=()=>{
   clearTimeout(timer);
   timer=setTimeout(()=>{reject(Error('12 saniyedir veri gelmedi'));cancelPack(p)},12000)
  };
  p.pulse()
 });
 return Promise.race([task,timeout]).finally(()=>{clearTimeout(timer);p.pulse=null})
}
function showSceneError(k,err){
 console.warn('Sahne açılamadı',k,err);
 sceneFailed=true;
 $('#world').hidden=true;
 intro(null);
 ov('<div class="card" role="alert" style="max-width:460px;text-align:center"><h2>Sahne yüklenemedi</h2><div class="btns" style="justify-content:center"><button class="btn pri" id="retryScene">Yeniden dene</button><button class="btn" id="exitScene">Menüye dön</button></div></div>');
 $('#retryScene').onclick=()=>{
  sceneFailed=false;ov(null);releaseScene();loadVista(k)
 };
 $('#exitScene').onclick=()=>{
  sceneFailed=false;
  if(TUT.on)tutEnd('main');else goMenu(true)
 }
}
function showBattle(){
 sceneLoading=false;QUAL.acc=QUAL.n=QUAL.low=0;T0=clockStart=performance.now();
 const d=D();clockKey=d?d.round+'.'+d.turnNo+'.'+d.shotsLeft:'';
 resize();ui();render(film?.view||d,T0/1000,0,0)
}
$('#world').addEventListener('webglcontextlost',()=>{
 if(!sceneKey||sceneLoading||sceneFailed||sceneFallback)return;
 prepareBattle(sceneKey,++sceneEpoch,true)
});
async function prepareBattle(k,id,fallbackOnly=false){
 sceneLoading=true;sceneCover.hidden=false;
 try{
  if(!fallbackOnly){
   const schools=(film?.view||D()).el;
   const p=foreground=warmDraft(k,schools);draftPack=null;progress(p);
   try{
    tempest.setScene(k);
    const assets=await boundedLoad(p,decodePack(p));
    if(id!==sceneEpoch)return;
    await tempest.init(assets);
    if(id!==sceneEpoch)return;
    metalTrim(schools);trimReady=true;
    if(tempest.fallback)throw Error('WebGL 2');
    if(k==='kul'){preparePlumes();kingLayers()}
    if(k==='buz')prepareFjord();
    if(k==='kanyon')prepareGrove();
    await boundedLoad(p,Promise.all(battleArt.map(load=>load())));
    if(id===sceneEpoch){showBattle();waitForPeer()}
    return
   }catch(err){
    if(id!==sceneEpoch)return;
    cancelPack(p);sceneLoading=true;
    console.warn('Yedek sahne',k,err)
   }
  }
  const backup=foreground=newPack(k);
  progress(backup);
  await boundedLoad(backup,useFallback(k));
  if(id===sceneEpoch){showBattle();waitForPeer()}
 }catch(err){
  if(id===sceneEpoch){cancelPack(foreground);showSceneError(k,err)}
 }finally{
  if(id===sceneEpoch){
   foreground=null;
   if(!waitingPeer){sceneLoading=false;sceneCover.hidden=true;musicTick()}
  }
 }
}
Object.assign(__kd,{sceneStatus:()=>({map:sceneKey,loading:sceneLoading,fallback:!sceneReady(),fps:energyV.fps}),getDisplay:D,busy});
