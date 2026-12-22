// Scene resources live across shots, never across different maps.
const mediaV={}, sceneCover=document.createElement('div');
sceneCover.id='sceneCover';sceneCover.hidden=true;
sceneCover.setAttribute('role','status');
stage.append(sceneCover);
let sceneKey='',sceneEpoch=0,sceneFallback=false,trimReady=false;

const sceneReady=()=>!!sceneKey&&!sceneFailed&&!sceneLoading&&!sceneFallback&&!tempest.fallback;
const mapCode={firtina:'felaket',kul:'volkan',buz:'gecit',kanyon:'kanyon'},scripts=new Map();
function loadSceneScript(k){
 if(!scripts.has(k))scripts.set(k,new Promise((resolve,reject)=>{
  const script=document.createElement('script');
  script.onload=resolve;
  script.onerror=()=>{scripts.delete(k);reject(Error('Sahne kodu '+k))};
  script.src='Firtina/duello/'+mapCode[k]+'.js';
  document.head.append(script)
 }));
 return scripts.get(k)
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
 projectedTiles.clear();glazeCache.clear();
 depths.delete(old);delete MIMG[old];delete bgCache[old];
 sceneKey=''
}
function leaveScene(){
 sceneFailed=false;disaster=null;sceneEpoch++;sceneLoading=false;sceneCover.hidden=true;
 if(sceneKey){releaseScene();resetWeather()}
 $('#world').hidden=true
}
function loadVista(k){
 if(!k||sceneKey===k)return;
 releaseScene();resetWeather();
 sceneKey=k;sceneLoading=true;sceneFallback=false;
 sceneCover.hidden=false;sceneCover.textContent=MAPS[k].n+' hazırlanıyor…';
 $('#world').hidden=false;
 const id=++sceneEpoch;
 prepareBattle(k,id)
}
async function useFallback(k){
 sceneFallback=true;$('#world').hidden=true;
 tempest.padMissingArt();
 loadFallback(k);loadEffect('live_'+k);
 await Promise.all([MIMG[k],...Object.values(depths.get(k))].map(im=>im.decode()))
}
function boundedLoad(task){
 let timer;
 const timeout=new Promise((_,reject)=>{
  timer=setTimeout(()=>reject(Error('Sahne zaman aşımı')),12000)
 });
 return Promise.race([task,timeout]).finally(()=>clearTimeout(timer))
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
 sceneLoading=true;
 try{
  if(!fallbackOnly){
   try{
    tempest.setScene(k);
    const ready=await boundedLoad(Promise.allSettled([
     loadSceneScript(k),tempest.active?tempest.warmScene():tempest.init()
    ]));
    if(id!==sceneEpoch)return;
    for(const r of ready)if(r.status==='rejected')throw r.reason;
    if(!trimReady){metalTrim();trimReady=true}
    if(tempest.fallback)throw Error('WebGL 2');
    if(k==='kul'){preparePlumes();kingLayers()}
    if(k==='buz')prepareFjord();
    if(k==='kanyon')prepareGrove();
    await boundedLoad(Promise.allSettled(battleArt.map(load=>load())));
    if(id===sceneEpoch)showBattle();
    return
   }catch(err){
    if(id!==sceneEpoch)return;
    sceneLoading=true;
    console.warn('Yedek sahne',k,err)
   }
  }
  await boundedLoad(useFallback(k));
  if(id===sceneEpoch)showBattle()
 }catch(err){
  if(id===sceneEpoch)showSceneError(k,err)
 }finally{
  if(id===sceneEpoch){sceneLoading=false;sceneCover.hidden=true}
 }
}
Object.assign(__kd,{sceneStatus:()=>({map:sceneKey,loading:sceneLoading,fallback:!sceneReady(),fps:energyV.fps}),getDisplay:D,busy});
