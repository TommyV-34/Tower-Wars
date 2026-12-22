let school='fire',chosenCore='air',sceneV='firtina';
const gate=$('#valleyGate'),startBtn=$('#enterValley');
function selectGate(key,action){
 const buttons=gate.querySelectorAll('[data-'+key+']');
 buttons.forEach(b=>b.onclick=()=>{sfx('ui');buttons.forEach(x=>x.setAttribute('aria-pressed',x===b));action(b.dataset[key])})
}
function enterValley(){
 audio();sfx('ui');cancelAnimationFrame(energyV.raf);energyV.raf=0;T0=performance.now();
 gate.hidden=true;document.body.classList.add('valleyOpen');
 NET.mode='local';NET.bot=0;
 const d=openRange(school,chosenCore,sceneV);tempest.commitScene();
 if(sceneV==='kul'){preparePlumes();kingLayers()}
 trialButton.hidden=sceneV!=='firtina';
 volcanoButton.hidden=sceneV!=='kul';
 waveButton.hidden=sceneV!=='buz';
 riftButton.hidden=sceneV!=='kanyon';
 if(sceneV==='kanyon')prepareGrove();
 if(sceneV==='buz')prepareFjord();
 S=d;shown=d;feedShown=d.fi;resetStageFx();ui();resize();queueV()
}
async function bootValley(){
 let ready=false;
 function unlock(){
  if(!ready)return;
  startBtn.disabled=false;startBtn.textContent='Sahaya gir';startBtn.onclick=enterValley
 }
 function gateReady(){
  const map=sceneV;
  startBtn.disabled=true;
  tempest.warmScene().then(()=>{if(sceneV===map)unlock()}).catch(e=>{
   if(sceneV!==map)return;
   console.error(e);startBtn.textContent='Yeniden yükle';startBtn.disabled=false;startBtn.onclick=()=>location.reload()
  })
 }
 function preview(){ $('#fusionPreview').textContent=REACT[reactKey(school,chosenCore)].n }
 selectGate('school',v=>{school=v;preview()});
 selectGate('core',v=>{chosenCore=v;preview()});
 function chooseScene(map){
  sceneV=map;gate.dataset.place=map;
  chosenCore=MAPS[map].el;
  for(const b of gate.querySelectorAll('[data-scene]'))b.setAttribute('aria-pressed',b.dataset.scene===map);
  for(const b of gate.querySelectorAll('[data-core]'))b.setAttribute('aria-pressed',b.dataset.core===chosenCore);
  tempest.setScene(map);preview();gateReady()
 }
 selectGate('scene',chooseScene);
 chooseScene(location.hash==='#kanyon'?'kanyon':location.hash==='#buz'?'buz':location.hash==='#kul'?'kul':'firtina');
 try{
  await tempest.init();metalTrim();loadVista(sceneV);resize();
  for(const b of gate.querySelectorAll('[data-core]'))b.querySelector('img').src=coreMark(b.dataset.core);
  ready=true;gateReady();
  let prev=performance.now();
  function idle(t){if(gate.hidden)return;const dt=Math.max(0,Math.min(.08,(t-prev)/1000));prev=t;
   tempest.tick(dt,.4,1,gentle,false);queueV()}
  energyV.gate=idle;queueV()
 }catch(e){console.error(e);startBtn.textContent='Yeniden yükle';startBtn.disabled=false;startBtn.onclick=()=>location.reload()}
}
function finale(d){
 const victory=NET.bot?(d.rw?'Mağlubiyet':'Zafer'):d.names[d.rw]+' kazandı';
 const stats=d.stats[0];
 ov('<div class="valleyResult"><i class="crest crest-'+d.el[d.rw]+'"></i><small>FIRTINA ZİRVESİ</small><h2>'+victory+'</h2><p>'+d.turnNo+' tur &nbsp; · &nbsp; '+stats.dmg[0]+' / '+stats.dmg[1]+' hasar</p><button class="btn pri" id="returnGate">Yeni düello</button></div>');
 $('#returnGate').onclick=()=>location.reload()
}
