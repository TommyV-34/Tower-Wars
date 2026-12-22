// Only in the response from the private phone server. Never retain nodes or buffers.
(()=>{
 const events=[], open=audio, play=startVoice, report=soundError;
 let last=null,seq=0,returned=0,away=false;
 const observed=new WeakSet();
 function log(label){
  const t=AC?.currentTime??null;
  events.push([Date.now(),String(label).slice(0,64),AC?.state||'unavailable',
   t===null?null:Math.round(t*10000)/10000,last===null||t===null?null:t>last]);
  last=t;
  if(events.length>100)events.shift()
 }
 async function save(){
  const body=JSON.stringify({seq:++seq,events});
  try{
   const r=await fetch('/ses',{method:'POST',headers:{
    'Content-Type':'application/json','X-Measurement':'@@KEY@@'},body});
   if(!r.ok)throw Error('HTTP '+r.status);
   await r.text()
  }catch(e){log('write-error '+e)}
 }
 function back(){
  clearTimeout(returned);
  returned=setTimeout(()=>{log('return+3s');save()},3000)
 }
 function state(){log('statechange')}
 function observe(){
  if(!AC||observed.has(AC))return;
  observed.add(AC);
  AC.addEventListener('statechange',state);
  last=null;log(soundEpoch?'renew':'open')
 }
 audio=function(...args){
  const old=AC;
  try{return open(...args)}
  finally{
   if(AC!==old){
    old?.removeEventListener('statechange',state);
    observe();
    if(old)save()
   }
  }
 };
 startVoice=function(name,...args){
  observe();
  play(name,...args);
  if(!document.hidden&&!soundDirty)log('play '+name)
 };
 soundError=e=>{log('error '+e);report(e)};
 for(const k of ['pagehide','pageshow','blur','focus'])addEventListener(k,e=>{
  log(k);
  if(k==='pagehide')away=true;
  if(k==='focus'||(k==='pageshow'&&(away||e.persisted)))back();
  if(k==='pageshow')away=false
 });
 document.addEventListener('visibilitychange',()=>{
  log(document.hidden?'hidden':'visible');
  if(!document.hidden)back()
 });
 document.addEventListener('freeze',()=>log('freeze'));
 document.addEventListener('resume',()=>{log('resume');back()});
 navigator.audioSession?.addEventListener?.('statechange',e=>log('session '+e.target.state));
 addEventListener('error',e=>log('error '+e.message));
 addEventListener('unhandledrejection',e=>log('error '+e.reason));
})();
