// Embedded mono MP3s share the music player's unlocked AudioContext.
const ridgeLevels={
  "rain": {
    "gain": 0.023174,
    "overlap": 2.3
  },
  "soft": {
    "gain": 0.023442,
    "overlap": 1.15
  },
  "harsh": {
    "gain": 0.023442,
    "overlap": 1.7
  },
  "strike1": {
    "gain": 0.107152,
    "overlap": 0
  },
  "strike2": {
    "gain": 0.153109,
    "overlap": 0
  },
  "strike3": {
    "gain": 0.144544,
    "overlap": 0
  },
  "strike4": {
    "gain": 0.11885,
    "overlap": 0
  },
  "strike5": {
    "gain": 0.186209,
    "overlap": 0
  }
};
function ridgeLoop(input,seconds){
 // Discard codec padding, then wrap the beginning into the end. The last
 // sample and the first now belong to adjacent frames in the same take.
 const hz=input.sampleRate,edge=Math.round(.12*hz),n=Math.round(seconds*hz);
 const x=input.getChannelData(0).subarray(edge,input.length-edge);
 if(x.length<2*n)throw Error('Short ambience recording');
 const loop=AC.createBuffer(1,x.length-n,hz),out=loop.getChannelData(0);
 out.set(x.subarray(n));
 for(let i=0;i<n;i++){
  const a=i*Math.PI/(2*(n-1)),j=out.length-n+i;
  out[j]=out[j]*Math.cos(a)+x[i]*Math.sin(a)
 }
 return loop
}
// The bed and its bus belong to the selected scene, including menu pauses.
let fieldLoop,loopBed;
const readyMaps=new Set();
function fieldMix(map){
 const keys=map!=='firtina'&&mapSamples[map],on=keys&&AC?.state==='running'&&GS&&!muted&&!paused&&!document.hidden&&energyV.away===null;
 if(fieldLoop&&(!on||map!==fieldLoop.map)){
  fieldLoop.src.stop();fieldLoop.src.disconnect();fieldLoop.g.disconnect();fieldLoop=null
 }
 if(!on||!SLIST)return;
 if(loopBed&&loopBed.key!==keys[0])loopBed=null;
 if(!fieldLoop){
  const bed=SBUF[keys[0]]?.[0];if(!bed)return;
  const src=AC.createBufferSource(),g=AC.createGain();
  if(loopBed?.key!==keys[0])loopBed={key:keys[0],buf:ridgeLoop(bed,1.3)};
  src.buffer=loopBed.buf;src.loop=true;g.gain.value=0;
  const pan=AC.createStereoPanner?.();src.connect(g);if(pan){g.connect(pan);pan.connect(GS)}else g.connect(GS);startVoice(keys[0],src,0,Math.random()*src.buffer.duration);
  fieldLoop={map,src,g,pan,next:0}
 }
 const m=fieldLoop,t=AC.currentTime;
 if(t<m.next)return;m.next=t+.15;
 const wind=D()?.range?0:clamp(dWind(),-1,1);
 m.pan?.pan.setTargetAtTime(wind*.52,t,.16);
 const calm=map==='kanyon'&&groveV.warning>1.5&&!groveV.level&&groveV.age<.3;
 const gain=map==='kul'?.078+ashHeat*.046:map==='buz'?.088+.042*frostV.storm:calm?.015:.105;
 const lull=map==='kul'&&eruptionV?.age>-.2&&eruptionV.age<.45;
 const balance=VOL.m?Math.min(1,(VOL.m/VOL.s)**2):1;
 const wave=map==='buz'&&surgeV?.age>-.35&&surgeV.age<4.6;
 m.g.gain.setTargetAtTime(gain*balance*(D()?.range?1:.66+.5*Math.abs(wind))*(lull?.24:wave?.48:1),t,lull?.04:.28)
}
const ridgeAudio=(()=>{
 const buffers=new Map(),pending=new Set(),retry=new Map();
 const beds=['rain','soft','harsh'],hits=Object.keys(ridgeLevels).filter(k=>k.startsWith('strike'));
 let group=null,bag=[],last='';
 function enabled(){
  return !soundDirty&&AC&&GS&&!muted&&!paused&&!document.hidden&&energyV.away===null&&musWant()==='firtina'
 }
 async function prepare(key){
  if(buffers.has(key)||pending.has(key)||performance.now()<(retry.get(key)||0))return;
  pending.add(key);
  try{
   const file=await fetch('Firtina/duello/ortam/'+key+'.mp3');
   if(!file.ok)throw Error(key);
   const raw=await file.arrayBuffer();
   const decoded=await new Promise((ok,no)=>AC.decodeAudioData(raw,ok,no));
   if(!enabled()&&!(iosSound&&musWant()==='firtina'))return;
   const blend=ridgeLevels[key].overlap;
   buffers.set(key,blend?ridgeLoop(decoded,blend):decoded);
   if(group&&enabled()&&blend&&key!=='rain')startLoop(key)
  }catch(e){
   retry.set(key,performance.now()+15000);
   soundError('Ortam sesi yüklenemedi '+key+' '+e)
  }finally{pending.delete(key)}
 }
 function voice(key,loop,filter=null){
  const owner=group,n=AC.createBufferSource(),g=AC.createGain();
  n.buffer=buffers.get(key);n.loop=loop;
  if(filter){n.connect(filter);filter.connect(g)}else n.connect(g);
  g.connect(owner.bus);
  owner.voices.add(n);
  n.onended=()=>{owner.voices.delete(n);n.disconnect();filter?.disconnect();g.disconnect()};
  return {n,g}
 }
 function startLoop(key){
  if(group.loops.has(key))return;
  const v=voice(key,true);
  group.loops.set(key,v);
  v.g.gain.value=0;startVoice(key,v.n,0,Math.random()*v.n.buffer.duration)
 }
 // Follow the rain uniform of the last drawn sky, including a static GPU fallback.
 function rainSound(amount){
  if(soundDirty||!group||!buffers.has('rain'))return;
  const current=group.loops.get('rain');
  if(!amount){
   if(current){
    const t=AC.currentTime;
    current.g.gain.setTargetAtTime(0,t,.012);
    current.n.stop(t+.07);group.loops.delete('rain')
   }
   return
  }
  if(!current)startLoop('rain');
  const v=group.loops.get('rain');
  if(v.amount===amount)return;
  v.amount=amount;
  v.g.gain.setTargetAtTime(ridgeLevels.rain.gain*amount,AC.currentTime,.12)
 }
 function stop(){
  if(!group)return;
  const old=group,t=AC.currentTime;group=null;
  const immediate=soundDirty||document.hidden||energyV.away!==null||AC.state!=='running';
  old.bus.gain.cancelScheduledValues(t);
  old.bus.gain.setTargetAtTime(0,t,.018);
  for(const n of old.voices)n.stop(t+(immediate?0:.11));
  if(immediate)old.bus.disconnect()
 }
 function sync(map,release=false){
  if(iosSound&&!release&&(document.hidden||soundDirty))return;
  if(warningVoices.size&&(!mapSamples[map]||map!==warningMap||muted||paused||document.hidden||energyV.away!==null)){
   for(const n of warningVoices){n.stop();n.disconnect()}
   warningVoices.clear()
  }
  const keys=mapSamples[map];
  if(keys&&AC&&SLIST&&!muted&&!readyMaps.has(map)&&keys.every(k=>SLIST[k])){
   for(const k of keys)loadEffect(k);
   readyMaps.add(map)
  }
  fieldMix(map);
  if(map!=='kanyon'||paused||muted||document.hidden||energyV.away!==null)if(typeof stopGrove==='function')stopGrove();
  if(map!=='buz'||paused||muted||document.hidden||energyV.away!==null)if(typeof stopFjordAudio==='function')stopFjordAudio();
  if(map!=='kul'||paused||muted||document.hidden||energyV.away!==null)if(typeof stopCalderaAudio==='function')stopCalderaAudio();
  if(map!=='firtina'||!enabled()){stopBoltAudio();stop();return}
  if(!group){
   const bus=AC.createGain();bus.wind=AC.createStereoPanner?.();
   if(bus.wind){bus.connect(bus.wind);bus.wind.connect(GS)}else bus.connect(GS);
   group={bus,loops:new Map(),voices:new Set()}
  }
  for(const key of Object.keys(ridgeLevels))if(!buffers.has(key))prepare(key);
  const t=AC.currentTime,s=D()?.range?unitV(tempest.state.storm):unitV(Math.abs(dWind()));
  // Wind on this practice range is visual only. Let the sky drive the mix.
  const weight={soft:(1-.60*s)*(D()?.range?1:Math.min(1,s*4)),harsh:s*s};
  const balance=VOL.m?Math.min(1,(VOL.m/VOL.s)**2):1;
  group.bus.wind?.pan.setTargetAtTime(clamp(dWind(),-1,1)*.55,t,.12);
  group.bus.gain.setTargetAtTime(balance,t,.09);
  for(const key of beds){
   if(key==='rain'||!buffers.has(key))continue;
   startLoop(key);
   group.loops.get(key).g.gain.setTargetAtTime(ridgeLevels[key].gain*weight[key],t,.68)
  }
 }
 // Separate the two similar rolling tails even across a reshuffle.
 const rolling=k=>k==='strike3'||k==='strike5';
 const rate={strike1:1.06,strike2:1.17,strike3:1.01,strike4:.94,strike5:.83};
 function strike(storm){
  if(!group||!enabled()||AC.state!=='running')return;
  // A shuffled deck prevents repeats even at the boundary of two rounds.
  if(!bag.length)bag=hits.filter(k=>buffers.has(k));
  const rolls=bag.filter(rolling);
  const choices=rolling(last)?bag.filter(k=>!rolling(k)):
   rolls.length>bag.length/2?rolls:bag.filter(k=>k!==last);
  if(!choices.length){bag=[];return}
  const key=choices[Math.floor(Math.random()*choices.length)];
  bag.splice(bag.indexOf(key),1);last=key;
  const {n,g}=voice(key,false);
  n.playbackRate.value=rate[key]*(.95+.10*Math.random());
  g.gain.value=ridgeLevels[key].gain*(.76+.24*storm)*(rolling(key)?.82:1);
  startVoice(key,n,AC.currentTime)
 }
 function thunderclap(impact,variant=0){
  if(!group||!enabled()||AC.state!=='running')return;
  const now=AC.currentTime;
  if(impact){
   const v=nextTake('bolt'),dir=Math.random()<.5?-1:1;
   cue('firtina','fork'+v,.50,dir*.17,{to:-dir*.21,travel:.77,dip:.38});
   cue('firtina','arcs'+v,.113,-dir*.66,{delay:.019});
   cue('firtina','arcs'+((v+1)%3),.088,dir*.71,{delay:.105+v*.029});
  }
  const layers=impact?[[variant===2?5:3,.31+.085*variant,.82+.044*variant,.82,0]]:[[variant===2?3:5,0,.84+.07*variant,.54,0]];
  for(const [i,delay,speed,volume,offset] of layers){
   const key='strike'+i;
   if(!buffers.has(key))continue;
   const {n,g}=voice(key,false),at=now+delay;
   n.playbackRate.value=speed;
   g.gain.setValueAtTime(0,at);
   g.gain.linearRampToValueAtTime(volume*ridgeLevels[key].gain,at+.005);
   startVoice(key,n,at,offset)
  }
 }
 sync.clear=()=>{stop();buffers.clear();bag=[]};
 strike.distant=()=>buffers.get('strike4');
 return {sync,strike,rainSound,thunderclap}
})();
