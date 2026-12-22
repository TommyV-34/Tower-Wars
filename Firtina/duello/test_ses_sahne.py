"""Record actual Web Audio output across ten disasters and their phase changes."""
from bak import base,sync_playwright,start
import base64,json
folder=base/'kontrol'/'kesit'/'ses-takvim'
folder.mkdir(exist_ok=True,parents=True)
hook="""window.aCheck=async()=>{
 const log=[],begin=AC.currentTime,clock=()=>+(AC.currentTime-begin).toFixed(4);
 const mark=(...args)=>log.push([clock(),...args]);
 mark('vol',VOL.s,VOL.m,AC.sampleRate,GS.gain.value,GM.gain.value);
 const recs=[master,GS,sceneDuck].map(bus=>{
  const dst=AC.createMediaStreamDestination();bus.connect(dst);
  const recorder=new MediaRecorder(dst.stream,{mimeType:'audio/webm;codecs=opus',audioBitsPerSecond:192000});
  const chunks=[];recorder.ondataavailable=e=>chunks.push(e.data);
  const stop=new Promise(resolve=>recorder.onstop=()=>{bus.disconnect(dst);const r=new FileReader();r.onload=()=>resolve(r.result.split(',')[1]);r.readAsDataURL(new Blob(chunks))});
  recorder.start();return {recorder,stop}
 });
 const old=AudioBufferSourceNode.prototype.start;
 AudioBufferSourceNode.prototype.start=function(...args){
  const k=Object.keys(SBUF).find(k=>SBUF[k]?.includes(this.buffer));
  mark('play',k||'other',this.playbackRate.value,+this.buffer.duration.toFixed(3),args);
  return old.apply(this,args)
 };
 const cycle=()=>new Promise(r=>requestAnimationFrame(r));
 const wait=async n=>{const end=clock()+n;while(clock()<end)await cycle()};
 let peak=0,low=1,top=0;
 const check=()=>{peak=Math.min(peak,master.reduction);low=Math.min(low,sceneDuck.gain.value);top=Math.max(top,ashVoices.size,groveVoices.size,boltVoices.size,iceVoices.size)};
 await wait(3);
 mark('shot');setAim({ang:.64,pow:.79,w:'boulder'});bar();fireNow();
 await wait(.25);while(flying){check();await cycle()}
 mark('land');await wait(2.6);S.turnNo=14;mark('warn');await wait(3.5);
 const state=()=>trialV||surgeV||eruptionV||riftEvent;
 for(let n=15;n<=42;n+=3){
  S.turnNo=n;const start=clock();mark('turn',n);
  while(!state()&&clock()-start<2)await cycle();
  if(!state())throw Error('no event');
  let prev=-1;
  while(state()){
   const t=state(),phase=t.phase??(t.hit?1:0);
   if(phase!==prev){mark('phase',phase);prev=phase}
   check();await cycle()
  }
  mark('end',n);await wait(.85)
 }
 await wait(1);mark('done',peak,low,top,sceneDuck.gain.value);
 AudioBufferSourceNode.prototype.start=old;
 recs.forEach(({recorder})=>recorder.stop());
 return [log,await Promise.all(recs.map(x=>x.stop))]
};bootValley();"""
src=(base/'Duello.html').read_text('utf8').replace('bootValley();',hook)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chromium')
 errors=[]
 for k in ['buz','kul','kanyon','firtina']:
  p=b.new_page(viewport=dict(width=844,height=390),has_touch=True,is_mobile=True,device_scale_factor=2)
  p.route('https://efekt.test/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'))
  p.on('pageerror',lambda e:errors.append(str(e)[:150]))
  p.goto('https://efekt.test/#'+k);p.wait_for_selector('#enterValley:enabled');start(p)
  p.wait_for_function("__kd.MUS.cur==='"+k+"'&&__kd.soundState==='running'")
  p.wait_for_timeout(1900)
  log,clips=p.evaluate("aCheck()")
  (folder/(k+'.json')).write_text(json.dumps(log))
  for key,clip in zip(['mix','fx','music'],clips):
   (folder/(k+key+'.webm')).write_bytes(base64.b64decode(clip))
  p.close()
 b.close()
 assert not errors,errors
 for k in ['buz','kul','kanyon','firtina']:
  log=json.loads((folder/(k+'.json')).read_text())
  family=dict(kul='vent',kanyon='slide',buz='curl',firtina='fork')[k]
  turns=[x[0] for x in log if x[1]=='turn']
  assert [x[2] for x in log if x[1]=='turn']==list(range(15,43,3))
  ids=[]
  for a,b in zip(turns,turns[1:]+[log[-1][0]]):
   calls=[r for r in log if a<=r[0]<b and r[1]=='play' and r[2].startswith('amb_')]
   ids.append(next(r[2][-1] for r in calls if r[2].startswith('amb_'+family)))
   hits=dict(kul=['vent','block','block'],kanyon=['slide','block'],buz=['surf'],firtina=['fork'])[k]
   phases=dict(kul=[1,2,3],kanyon=[1,4],buz=[4],firtina=[1])[k]
   for key,phase in zip(hits,phases):
    onset=next(r[0] for r in log if a<=r[0]<b and r[1]=='phase' and r[2]==phase)
    assert any(r[2].startswith('amb_'+key) and abs(r[0]-onset)<.09 for r in calls),(k,a,onset,key)
  print(k,ids,log[-1],flush=True)
  assert len(ids)==10 and all(a!=b for a,b in zip(ids,ids[1:]))
  assert all(len(set(ids[i:i+3]))==3 for i in [0,3,6])
  assert .74<log[-1][3]<.80 and log[-1][4]<=10 and log[-1][5]>.995
