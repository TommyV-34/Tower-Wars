// A separate gain so shot ducking and the music slider stay independent.
let sceneDuck,duckOwner;
const boltVoices=new Set(),takeBags=new Map();
const takes=(...families)=>families.flatMap(f=>[0,1,2].map(i=>'amb_'+f+i));
const mapSamples={
 kul:['amb_ember','amb_pressure','amb_pass','amb_pass1','amb_pass2','amb_cinder',...takes('vent','block')],
 buz:['bogaz','sancak','amb_frost','amb_backwash',...takes('curl','surf')],
 kanyon:['vadi','catirti','yarilma','dokuntu','heyelan','amb_scree',...takes('slide','block')],
 firtina:takes('fork','arcs')
};
// Short excerpts from the map ambience, independent of the impact cues.
// Kanyon's crack and falling gravel share a single warning time.
const warningVoices=new Set();
let warningMap='';
function warningSound(map){
 if(soundDirty||!GS||AC.state!=='running'||muted||paused||document.hidden||energyV.away!==null||musWant()!==map)return;
 const start=AC.currentTime;
 warningMap=map;
 function excerpt(buf,offset,rate,level,length,delay=0){
  if(!buf||buf.duration<=offset)return;
  const t=start+delay,d=Math.min(length,(buf.duration-offset)/rate);
  const n=AC.createBufferSource(),g=AC.createGain();
  n.buffer=buf;n.playbackRate.value=rate;
  g.gain.setValueAtTime(0,t);
  g.gain.linearRampToValueAtTime(level,t+d*.16);
  g.gain.setValueAtTime(level,t+d*.49);
  g.gain.linearRampToValueAtTime(0,t+d);
  n.connect(g);g.connect(GS);warningVoices.add(n);
  n.onended=()=>{warningVoices.delete(n);n.disconnect();g.disconnect()};
  startVoice('warning_'+map,n,t,offset);n.stop(t+d)
 }
 if(map==='kul')excerpt(SBUF.sky_kul?.[0],.31,.68,.146,1.4);
 if(map==='buz')excerpt(SBUF.sky_buz?.[0],.71,.97,.098,1.26);
 if(map==='kanyon'){
  excerpt(SBUF.catirti?.[0],0,.63,.19,.77);
  excerpt(SBUF.dokuntu?.[0],0,.69,.118,.43,.45)
 }
 if(map==='firtina')excerpt(ridgeAudio.strike.distant(),.78,.74,.163,1.34)
}
function nextTake(family){
 let b=takeBags.get(family);
 if(!b){b={left:[],last:-1};takeBags.set(family,b)}
 if(!b.left.length)b.left=[0,1,2];
 const options=b.left.filter(i=>i!==b.last);
 const id=options[Math.floor(Math.random()*options.length)];
 b.left.splice(b.left.indexOf(id),1);b.last=id;return id
}
function releaseMusic(map){
 if(!sceneDuck||duckOwner!==map)return;
 const t=AC.currentTime,g=sceneDuck.gain;
 g.cancelScheduledValues(t);g.setTargetAtTime(1,t,.06);duckOwner=null
}
function cue(map,key,level,pan=0,{to=pan,travel=1,delay=0,rate=.966+Math.random()*.068,offset=0,dip=0}={}){
 if(soundDirty||!GS||AC.state!=='running'||paused||muted||document.hidden||energyV.away!==null||musWant()!==map)return;
 const buf=SBUF['amb_'+key]?.[0];if(!buf)return;
 const voices=map==='kul'?ashVoices:map==='buz'?iceVoices:map==='kanyon'?groveVoices:boltVoices;
 if(voices.size>=10)return;
 const t=AC.currentTime+delay,n=AC.createBufferSource(),g=AC.createGain(),p=AC.createStereoPanner?.();
 n.buffer=buf;n.playbackRate.value=rate;n.connect(g);
 g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(level*(p?1:.707),t+(offset?.035:.002));
 if(p){
  p.pan.setValueAtTime(pan,t);
  if(to!==pan)p.pan.linearRampToValueAtTime(to,t+travel);
  g.connect(p);p.connect(GS)
 }else g.connect(GS);
 voices.add(n);
 n.onended=()=>{voices.delete(n);n.disconnect();g.disconnect();p?.disconnect()};
 startVoice('amb_'+key,n,t,offset);
 if(dip&&VOL.s>0){
  duckOwner=map;
  const gain=sceneDuck.gain;
  gain.cancelScheduledValues(t);
  gain.setTargetAtTime(.76,t,.025);
  gain.setTargetAtTime(1,t+dip,.19)
 }
}
function stopBoltAudio(){
 for(const n of boltVoices){n.disconnect();n.stop()}
 boltVoices.clear();releaseMusic('firtina')
}
