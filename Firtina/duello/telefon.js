// Never change the simulation step or input clock to fit a display budget.
const phoneV=navigator.maxTouchPoints>0||matchMedia('(pointer:coarse)').matches;
const energyV={away:null,raf:0,gate:null,spent:0,frames:0,sample:0,fps:0,urgent:0};
function queueV(){
 if(energyV.raf||energyV.away!==null||document.hidden)return;
 const task=energyV.gate&&!gate.hidden?energyV.gate:frame;
 if(task)energyV.raf=requestAnimationFrame(now=>{
  energyV.raf=0;
  if(energyV.away===null&&!document.hidden)task(now)
 })
}
function hideV(){
 if(energyV.away!==null)return;
 energyV.away=performance.now();
 if(iosSound){invalidateSound();cancelGesture()}
 cancelAnimationFrame(energyV.raf);energyV.raf=0;
 if(S?.phase==='play'&&!$('#bm.on'))bmOpen('hidden');
 document.documentElement.classList.add('offstage');
 iosTrack?.pause();
 if(AC&&!iosSound){
  stopPull();flightSound(null);updateSky('menu');AC.suspend().catch(()=>{})
 }
}
// Reassert playback after Safari hands the audio device back to this page.
function recoverV(){
 if(soundDirty||!AC||document.hidden||energyV.away!==null)return;
 sessionHeld=false;
 audio()
}
addEventListener('focus',()=>{if(AC&&AC.state!=='running')recoverV()});
function showV(){
 if(document.hidden||energyV.away===null)return;
 const now=performance.now();
 if(clockKey)clockStart+=now-energyV.away;
 T0=now;energyV.away=null;energyV.sample=0;energyV.frames=0;
 frame.drawAt=undefined;frame.lastStill=0;frame.visDt=0;
 document.documentElement.classList.remove('offstage');
 recoverV();
 queueV()
}
document.addEventListener('visibilitychange',()=>document.hidden?hideV():showV());
document.addEventListener('freeze',hideV);document.addEventListener('resume',showV);
addEventListener('pagehide',hideV);addEventListener('pageshow',showV);
document.addEventListener('pointerdown',()=>energyV.urgent=performance.now()+340,true);
function intenseV(){
 return !!(drag||flying||animQ.length||film||triumph||cos.length||trialV||eruptionV||surgeV||riftEvent||shake>0||performance.now()<energyV.urgent)
}
function dueV(now,span){
 energyV.warm??=now+450;
 const active=intenseV(),long=energyV.spent>=90;
 const rate=!phoneV?60:active?(QUAL.lv?60:30):(long||!QUAL.lv?24:30);
 const period=1000/rate;
 if(frame.rate!==rate){frame.nextAt=now;frame.rate=rate}
 if(now+1.1<frame.nextAt)return false;
 frame.nextAt=Math.max(now+period*.5,frame.nextAt+period);
 if(!paused&&now>energyV.warm){
  if(!energyV.sample)energyV.sample=now;
  else if(now-energyV.sample>=1000){
   energyV.fps=Math.round(energyV.frames*1000/(now-energyV.sample));
   energyV.sample=now;energyV.frames=0
  }
  energyV.frames++
 }else energyV.sample=energyV.frames=0;
 return true
}
