"""Check the turn boundary, pause, stop, replay, audio and unchanged range state."""
from bak import base,start,sync_playwright
out=base/'kontrol'/'volkan-4'
out.mkdir(exist_ok=True)

hook="""window.ashTest={
 run(n){for(let i=0;i<n;i++)frame(T0+1000/30);return this.state()},
 state(){return [S.turnNo,ashHeat,eruptionV?.phase??-1,eruptionV?.t??0,lastBlastTurn,ashVoices.size,!!rumbleV]},
 volley(){
  S.turnNo=13;
  const log=[];
  for(let j=0;j<8;j++){
   if(busy())throw Error('Unexpected busy state');
   setAim({ang:.9,pow:.42,w:'boulder'});bar();fireNow();
   for(let i=0;i<200&&flying;i++)this.run(1);
   this.run(7);
   const before=JSON.stringify(S);
   const phases=new Set();
   for(let i=0;i<162;i++)phases.add(this.run(1)[2]);
   log.push([S.turnNo,[...phases],lastBlastTurn,JSON.stringify(S)===before])
  }
  return log
 }
};bootValley();"""
src=(base/'Duello.html').read_text('utf8').replace('bootValley();',hook).replace(
 'function queueV(){','function queueV(){if(gate.hidden)return;')
with sync_playwright() as pw:
 for engine,opts in [(pw.chromium,dict(channel='chromium')),(pw.webkit,{})]:
  b=engine.launch(**opts)
  p=b.new_page(viewport=dict(width=844,height=390),has_touch=True,is_mobile=True)
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.route('https://efekt.test/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'))
  p.goto('https://efekt.test/#kul');p.wait_for_selector('#enterValley:enabled');start(p)
  assert not p.evaluate('tempest.fallback'), 'Volumetric ash shader failed to load'
  initial=p.evaluate('JSON.stringify(__kd.S)')
  p.evaluate('ashTest.run(5)')
  p.tap('#trialVolcano')
  a=p.evaluate('ashTest.run(170)')
  print(engine.name,'preview',a,flush=True)
  assert .4<a[1]<.8 and a[2]==0
  if engine.name=='chromium':assert a[6]
  p.tap('#mnu')
  paused=p.evaluate('ashTest.run(60)')
  assert paused[:4]==a[:4] and not paused[5]
  p.tap('#bmc');p.tap('#trialVolcano')
  assert p.evaluate('ashTest.state()[2]===-1')
  p.tap('#trialVolcano')
  assert p.evaluate('ashTest.run(271)[2]===0')
  p.screenshot(path=out/(engine.name+'-oncesi.jpg'),quality=96)
  assert p.evaluate('ashTest.run(77)[2]===1')
  p.screenshot(path=out/(engine.name+'-ucus.jpg'),quality=96)
  assert p.evaluate('ashTest.run(25)[2]===3')
  p.screenshot(path=out/(engine.name+'-darbe.jpg'),quality=96)
  assert p.evaluate('ashTest.run(21)[2]===3')
  p.screenshot(path=out/(engine.name+'-soguma.jpg'),quality=96)
  assert p.evaluate('ashTest.run(99)[2]===-1')
  assert initial==p.evaluate('JSON.stringify(__kd.S)')
  log=p.evaluate('ashTest.volley()')
  print(engine.name,log,errors,flush=True)
  assert log==[
   [14,[-1],0,True],[15,[0,1,2,3,-1],15,True],
   [16,[-1],15,True],[17,[-1],15,True],[18,[0,1,2,3,-1],18,True],
   [19,[-1],18,True],[20,[-1],18,True],[21,[0,1,2,3,-1],21,True]]
  assert not errors,errors
  b.close()
print('PASS')
