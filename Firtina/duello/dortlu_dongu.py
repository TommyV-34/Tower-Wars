"""Churn all four scene selectors and replay a long event series. JS heap only."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
out=base/'kontrol/dortlu'
src=(base/'Duello.html').read_text('utf8').replace('bootValley();',"""window.cycleLab={
 stats:()=>[groveVoices.size,iceVoices.size,ashVoices.size,!!fieldLoop,Object.keys(tempest.imgs).length],
 after(n){
  for(let i=0;i<n;i++)frame(T0+1000/30);
  return [riftEvent?.age??null,groveV.level,groveV.baked,tempest.fallback,energyV.spent]
 },
 quake(turn){
  S.turnNo=turn;this.after(12);if(!riftEvent)throw Error('missing quake');
  const res=this.after(188);
  if(res[0]!==null||res[3])throw Error('quake/fallback');return res
 }
};bootValley();""").replace('function queueV(){','function queueV(){if(gate.hidden)return;')
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chromium')
 p=b.new_page(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,device_scale_factor=1)
 p.set_default_timeout(32000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.route('https://efekt.test/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'))
 p.goto('https://efekt.test/#buz')
 p.wait_for_selector('#enterValley:enabled')
 for k in ['kul','buz','firtina','kanyon']*2:
  p.tap('[data-scene='+k+']');p.wait_for_selector('#enterValley:enabled')
  p.wait_for_timeout(170)
  assert not p.evaluate('tempest.fallback')
 p.tap('#enterValley')
 p.wait_for_function("__kd.soundState==='running'&&__kd.MUS.cur==='kanyon'")
 p.evaluate('cycleLab.after(105)')
 c=p.context.new_cdp_session(p)
 data=[]
 for j in range(17):
  res=p.evaluate('n=>cycleLab.quake(n)',15+3*j)
  assert res[1]==j+1
  if j in [0,3,7,11,16]:
   p.wait_for_timeout(850)
   c.send('HeapProfiler.collectGarbage')
   heap=round(c.send('Runtime.getHeapUsage')['usedSize']/1048576,3)
   data.append([j+1,res,heap,p.evaluate('cycleLab.stats()')])
   print(data[-1],flush=True)
 assert res[2]==8 and res[-1]>90 and not errors, errors
 p.tap('#mnu')
 assert p.evaluate('cycleLab.stats().slice(0,4)')==[0,0,0,False]
 (out/'uzun.json').write_text(json.dumps(data))
 b.close()
 print('PASS')
