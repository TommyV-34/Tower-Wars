"""Late-round visual checks. Set clocks only in the test page, leaving Duello.html unchanged."""
from bak import base, sync_playwright
dest=base/'kontrol'/'kesit'/'tekrar'
dest.mkdir(exist_ok=True,parents=True)
src=(base/'Duello.html').read_text('utf8').replace('bootValley();',"""window.lateTest={
 events:[],
 setup(){
  QUAL.auto=false;QUAL.lv=2;resize();energyV.spent=96;
  S.turnNo=14;bar();
  if(S.map==='kanyon'){groveV.damage=.83;groveV.level=3}
  if(S.map==='kul')ashHeat=.78;
  this.step(8)
 },
 step(n){for(let i=0;i<n;i++)frame(T0+1000/30)},
 start(turn){
  S.turnNo=turn;S.P[1].castle=turn===15?110:56;bar();
  const hp=S.P.map(p=>p.castle);
  this.step(2);return hp
 },
 state(){
  return [!!(trialV||surgeV||riftEvent||eruptionV),tempest.fallback,
   world.width,spareFx(),ashHeat,frostV.storm,groveV.damage,
   world.getContext('webgl2').getError()]
 }
};bootValley();""").replace('function queueV(){','function queueV(){if(gate.hidden)return;')
for call in ('openRift(false)','openFjord(false)','openCaldera(false)','startRidgeBolt(false)'):
 assert src.count(call)==1,call
 src=src.replace(call,'(lateTest.events.push(S.turnNo),'+call+')')
with sync_playwright() as pw:
 for engine,opts in [(pw.chromium,dict(channel='chromium')),(pw.webkit,{})]:
  b=engine.launch(**opts)
  for key,button,school,time in [('firtina','Bolt','water',56),('kul','Volcano','earth',62),('buz','Wave','air',76),('kanyon','Rift','fire',43)]:
   page=b.new_page(viewport=dict(width=844,height=390),device_scale_factor=2,has_touch=True,is_mobile=True)
   errors=[]
   page.on('pageerror',lambda e:errors.append(str(e)))
   page.route('https://efekt.test/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'))
   page.goto('https://efekt.test/#'+key);page.wait_for_selector('#enterValley:enabled')
   page.tap('[data-school='+school+']');page.tap('#enterValley')
   page.evaluate('lateTest.setup()')
   if key=='kul':
    page.tap('#trialVolcano')
    assert page.evaluate('lateTest.step(2);lateTest.state()[4]')>=.78
    page.tap('#trialVolcano')
   for turn in range(15,22):
    hp=page.evaluate('n=>lateTest.start(n)',turn)
    if turn in (16,17,19,20):
     assert not page.evaluate('lateTest.state()[0]'),(key,turn)
     page.evaluate('lateTest.step(12)')
     assert not page.evaluate('lateTest.state()[0]'),(key,turn)
     assert page.evaluate('__kd.S.P.map(p=>p.castle)')==hp
     continue
    assert page.evaluate('lateTest.state()[0]'), (key,turn,errors)
    state=page.evaluate('n=>{lateTest.step(n-2);return lateTest.state()}',time)
    assert state[0] and not state[1] and state[2]>1024 and not state[3] and not state[-1],state
    if key=='buz':assert state[5]>.91,state
    page.screenshot(path=dest/(engine.name+key+str(turn)+'.jpg'),quality=97)
    end=page.evaluate('()=>{for(let i=0;i<215&&lateTest.state()[0];i+=10)lateTest.step(10);return lateTest.state()}')
    assert not end[0] and not end[1] and not errors,(errors,end)
    page.evaluate('lateTest.step(12)')
    assert not page.evaluate('lateTest.state()[0]'),(key,turn,'duplicate')
    assert page.evaluate('__kd.S.P.map(p=>p.castle)')==hp
   events=page.evaluate('lateTest.events')
   assert events==[15,18,21] and not errors,(events,errors)
   print(engine.name,key,'PASS',state,'events',events,'quiet',[16,17,19,20],flush=True)
   page.close()
  b.close()
