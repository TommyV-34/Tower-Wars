"""Exercise actual decoded loops and visual cues without changing the shipped page."""
from bak import base, start, sync_playwright
folder=base/'kontrol'/'ortam'
hook="""window.sceneTest={
 info(){return [AC?.state,typeof AudioContext,MUS.cur,ridgeAudio.status(),tempest.fallback]},
 volume:setVol,
 turn(n){S.turnNo=n},
 rain(){return [tempest.state.rain,ridgeAudio.status().rain]},
 switchMap(id){S.map=id;musicTick()},
 cues(){
  const log=[];
  for(let i=0;i<320&&log.length<11;i++){
   tempest.tick(1,0,0,false,false,s=>{
    ridgeAudio.strike(s);
    log.push([tempest.state.t,tempest.state.hit?.age,ridgeAudio.status().last])
   },{phone:true})
  }
  return log
 }
};bootValley();"""
src=(base/'Duello.html').read_text('utf8').replace('bootValley();',hook).replace(
 'return {sync,strike,rainSound,thunderclap}',"""return {sync,strike,rainSound,thunderclap,status(){
  const seams=beds.map(key=>{
   const a=buffers.get(key)?.getChannelData(0);if(!a)return null;
   let peak=0;for(let i=1;i<a.length;i++)peak=Math.max(peak,Math.abs(a[i]-a[i-1]));
   return [a.length,Math.abs(a[0]-a.at(-1))/peak]
  });
  return {count:buffers.size,last,seams,remaining:bag.length,loops:group?.loops.size||0,rain:group?.loops.get('rain')?.g.gain.value||0}
 }}""").replace('group={bus,loops:',"""window.meter=AC.createAnalyser();
 bus.connect(window.meter);group={bus,loops:""")
with sync_playwright() as pw:
 for engine,opts,rate in [(pw.chromium,dict(channel='chromium'),None),(pw.chromium,dict(channel='chromium'),44100),(pw.webkit,{},None)]:
  b=engine.launch(**opts)
  p=b.new_page(viewport=dict(width=844,height=390),has_touch=True,is_mobile=True)
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('console',lambda m:print(m.text[:150],flush=True) if 'Ortam sesi' in m.text else None)
  page=src if not rate else src.replace('AC=new(window.AudioContext||window.webkitAudioContext)();',
     'AC=new(window.AudioContext||window.webkitAudioContext)({sampleRate:44100});')
  p.route('https://efekt.test/',lambda r:r.fulfill(body=page,content_type='text/html; charset=utf-8'))
  p.goto('https://efekt.test/');p.wait_for_selector('#enterValley:enabled')
  start(p)
  p.wait_for_timeout(1800)
  print(engine.name,p.evaluate('sceneTest.info()'),errors,flush=True)
  if not p.evaluate('!!(window.AudioContext||window.webkitAudioContext)'):
   print('SKIP sound: no Web Audio implementation',flush=True);b.close();continue
  p.wait_for_function("sceneTest.info()[2]==='firtina'&&sceneTest.info()[3].count===8",timeout=16000)
  state,_,mus,status,fallback=p.evaluate("sceneTest.info()")
  assert state=='running' and status['loops']==2 and p.evaluate('sceneTest.rain()')==[0,0]
  assert all(n>100000 and seam<1 for n,seam in status['seams'])
  p.wait_for_function("""()=>{const x=new Float32Array(meter.fftSize);meter.getFloatTimeDomainData(x);return x.some(v=>Math.abs(v)>.00001)}""")
  p.evaluate('sceneTest.turn(4)')
  p.wait_for_timeout(800)
  assert p.evaluate('sceneTest.rain()')==[0,0]
  p.evaluate('sceneTest.turn(10)')
  p.wait_for_function('sceneTest.rain()[0]>.18&&sceneTest.rain()[1]>0')
  drizzle=p.evaluate('sceneTest.rain()')
  p.evaluate('sceneTest.turn(18)')
  p.wait_for_function('sceneTest.rain()[0]>.98&&sceneTest.rain()[1]>.021')
  downpour=p.evaluate('sceneTest.rain()')
  print('rain [visible, gain]',drizzle,downpour,flush=True)
  assert 0<drizzle[1]<downpour[1]
  p.evaluate("window.gpu=document.querySelector('#world').getContext('webgl2').getExtension('WEBGL_lose_context');gpu.loseContext()")
  p.wait_for_function('tempest.fallback&&sceneTest.info()[3].loops===2')
  assert p.evaluate('sceneTest.rain()[1]')==0
  p.evaluate('gpu.restoreContext()')
  p.wait_for_function('!tempest.fallback&&sceneTest.rain()[1]>.021')
  # Real time can already have consumed part of the first shuffle.
  offset,cues=p.evaluate('[sceneTest.info()[3].remaining,sceneTest.cues()]')
  print('cues',cues,flush=True)
  assert len(cues)==11 and all(x[1]==0 for x in cues)
  assert all(8<=b[0]-a[0]<=23 and a[2]!=b[2] for a,b in zip(cues,cues[1:]))
  assert all({a[2],b[2]}!={'strike3','strike5'} for a,b in zip(cues,cues[1:]))
  assert len({x[2] for x in cues[offset:offset+5]})==5
  for name in ['kul','buz','kanyon','firtina']:
   p.evaluate('n=>sceneTest.switchMap(n)',name)
   if name=='firtina':p.wait_for_function('sceneTest.info()[3].loops===3')
   else:assert p.evaluate('sceneTest.info()[3].loops')==0
  p.evaluate('sceneTest.volume(0,100)')
  assert p.evaluate('sceneTest.info()[3].loops')==0
  p.evaluate('sceneTest.volume(100,100)')
  p.evaluate("window.dispatchEvent(new Event('pagehide'))")
  assert p.evaluate('sceneTest.info()[3].loops')==0
  p.evaluate("window.dispatchEvent(new Event('pageshow'))")
  p.tap('#bmc')
  p.wait_for_function("sceneTest.info()[0]==='running'&&sceneTest.info()[3].loops===3")
  assert not errors,errors
  print('PASS music, dry, drizzle, downpour, GPU fallback, five strikes, seams, sync, maps, mute, resume',flush=True)
  b.close()
