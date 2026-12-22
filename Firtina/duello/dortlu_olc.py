"""Controlled two-event phone-sized run of each embedded scene. No game file edits."""
from pathlib import Path
import json,sys,time,statistics as st
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
out=base/'kontrol'/'dortlu'/sys.argv[1]
out.mkdir(exist_ok=True,parents=True)
keys=sys.argv[2:] or ['firtina','kul','buz','kanyon']
hook="""window.bench={
 state:()=>[S.turnNo,trialV?.t??eruptionV?.age??surgeV?.age??riftEvent?.age??null,QUAL.lv,tempest.fallback],
 resources(){
  let px=0,pcm=0;
  for(const i of new Set(Object.values(tempest.imgs)))if(i)px+=i.width*i.height;
  for(const ch of Object.values(SBUF))for(const buf of ch)pcm+=buf.length*buf.numberOfChannels*4;
  return [px,pcm,cv.width,world.width]
 },
 async play(num){
  const samples=[],last=frame.drawAt,start=performance.now();
  let fired=false,marker=last;
  if(num)S.turnNo=num;
  while(performance.now()-start<10500){
   await new Promise(requestAnimationFrame);
   const a=this.state()[1];
   if(a!==null)fired=true;
   if(fired&&a===null)break;
   if(frame.drawAt!==marker){
    marker=frame.drawAt;
    samples.push([marker,window.__work,a])
   }
   if(!num&&performance.now()-start>=2100)break
  }
  if(num&&(!fired||this.state()[1]!==null))throw Error('event '+num);
  return samples
 }
};bootValley();"""
def instrument(src):
 return src.replace('bootValley();',hook).replace('      render(d,t,frame.visDt,','      const startPaint=performance.now();render(d,t,frame.visDt,').replace('frame.drawAt=now;frame.visDt=0','window.__work=performance.now()-startPaint;frame.drawAt=now;frame.visDt=0')
def report(series):
 spans=[b[0]-a[0] for run in series for a,b in zip(run,run[1:])]
 work=[b[1] for run in series for b in run if b[1]!=None]
 def p95(x):return sorted(x)[int(.95*(len(x)-1))]
 return [round(v,3) for v in (1000/st.mean(spans),st.mean(work),p95(work),p95(spans),100*sum(x>25 for x in spans)/len(spans),len(spans))]
if __name__=='__main__':
 src=instrument((base/'Duello.html').read_text('utf8'))
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chromium')
  for key in keys:
   p=b.new_page(viewport={'width':844,'height':390},device_scale_factor=2,is_mobile=True,has_touch=True)
   session=p.context.new_cdp_session(p)
   err=[]
   p.on('pageerror',lambda e:(err.append(str(e)),print(str(e)[:160],flush=True)))
   p.add_init_script('let seedBench=7324;Math.random=()=>((seedBench=(Math.imul(seedBench,1664525)+1013904223)>>>0)/4294967296)')
   p.route('https://efekt.test/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'))
   p.goto('https://efekt.test/#'+key)
   p.wait_for_selector('#enterValley:enabled',timeout=22000);p.tap('#enterValley')
   p.wait_for_function("__kd.MUS.cur==='"+key+"'&&__kd.soundState==='running'")
   p.evaluate('__kd.S.turnNo=14')
   p.wait_for_timeout(3800)
   def heap():
    session.send('HeapProfiler.collectGarbage')
    return round(session.send('Runtime.getHeapUsage')['usedSize']/1048576,3)
   heaps=[heap()]
   idle=p.evaluate('bench.play(0)')
   series=[]
   for num in [15,18]:
    series.append(p.evaluate('n=>bench.play(n)',num))
    p.wait_for_timeout(550)
    heaps.append(heap())
   r={'engine':b.version,'idle':report([idle]),'live':report(series),'heap':heaps,'assets':p.evaluate('bench.resources()'),'state':p.evaluate('bench.state()')}
   print(key,r,flush=True)
   assert not err and r['state'][3]==False
   (out/(key+'.json')).write_text(json.dumps(dict(r,frames=series)),encoding='utf8')
   p.close()
  b.close()
