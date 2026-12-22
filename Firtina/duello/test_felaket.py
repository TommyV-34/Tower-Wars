"""Check the real local file, including interrupted and repeated lightning previews."""
from bak import pageFor,start,aim,sync_playwright

with sync_playwright() as pw:
 for engine,opts,el,size in [(pw.chromium,dict(channel='chromium'),'air',(844,390)),(pw.webkit,{},'earth',(667,375))]:
  b=engine.launch(**opts)
  p=pageFor(b,*size)
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  start(p,el)
  initial=p.evaluate('JSON.stringify(__kd.S)')
  p.tap('#trialBolt')
  p.wait_for_function("document.querySelector('#trialBolt').disabled")
  p.tap('#mnu')
  p.wait_for_selector('#bm.on')
  p.wait_for_timeout(450)
  p.tap('#bmc')
  p.wait_for_function("!document.querySelector('#trialBolt').disabled",timeout=25000)
  assert p.evaluate('JSON.stringify(__kd.S)')==initial
  p.tap('#trialBolt')
  p.wait_for_function("!document.querySelector('#trialBolt').disabled",timeout=25000)
  assert p.evaluate('JSON.stringify(__kd.S)')==initial
  aim(p)
  p.tap('#fire')
  p.wait_for_function('__kd.S.turnNo>1',timeout=18000)
  assert not errors,errors
  print(engine.name,'PASS',size,el,'pause, replay, preserved state, next shot',flush=True)
  b.close()
