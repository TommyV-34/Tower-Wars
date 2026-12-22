"""Exercise the same preview button and shot path as the standalone game."""
from bak import base,start,sync_playwright
import sys,base64
out=base/'kontrol'/'batik-donanma'
out.mkdir(exist_ok=True)
hook="""window.glacier={
 run(n){for(let i=0;i<n;i++)frame(T0+1000/30);return this.state()},
 state(){return [S.turnNo,frostV.storm,surgeV?.phase??-1,surgeV?.t??0,frostV.last,iceVoices.size,frostV.awake]},
 shotTest(){
  S.turnNo=13;
  const log=[];
  for(let j=0;j<8;j++){
   if(busy())throw Error('Unexpected busy state');
   setAim({ang:.9,pow:.42,w:'boulder'});bar();fireNow();
   for(let i=0;i<200&&flying;i++)this.run(1);
   this.run(5);
   const before=JSON.stringify(S),phases=new Set();
   for(let i=0;i<196;i++)phases.add(this.run(1)[2]);
   log.push([S.turnNo,[...phases],frostV.last,JSON.stringify(S)===before])
  }
  return log
 },
 still(){
  const pic=this.pic??=Object.assign(document.createElement('canvas'),{width:1600,height:900});
  const ctx=pic.getContext('2d'),m=new DOMMatrix(world.style.transform==='none'?'':world.style.transform);
  ctx.setTransform(m.a,m.b,m.c,m.d,m.e*1600/world.clientWidth,m.f*900/world.clientHeight);
  ctx.drawImage(world,0,0,1600,900);ctx.resetTransform();ctx.drawImage(cv,0,0,1600,900);
  return pic.toDataURL('image/jpeg',.96).split(',')[1]
 }
};bootValley();"""
def instrument():
 return (base/'Duello.html').read_text('utf8').replace('bootValley();',hook).replace(
 'function queueV(){','function queueV(){if(gate.hidden)return;').replace(
 'preserveDrawingBuffer:false','preserveDrawingBuffer:true')
if __name__=='__main__':
 src=instrument()
 quick='quick' in sys.argv
 with sync_playwright() as pw:
  for engine,opts in [(pw.chromium,dict(channel='chromium')),(pw.webkit,{})]:
   b=engine.launch(**opts)
   p=b.new_page(viewport=dict(width=844,height=390),device_scale_factor=2 if quick else 1,has_touch=True,is_mobile=True)
   errors=[]
   p.on('pageerror',lambda e:(errors.append(str(e)),print('ERR',e,(e.stack or '')[:320],flush=True)))
   p.on('console',lambda m:print(m.type,m.text[:400],flush=True) if m.type in ['warning','error'] and 'GPU stall' not in m.text and 'readback' not in m.text else None)
   p.route('https://efekt.test/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'))
   p.goto('https://efekt.test/#buz');p.wait_for_selector('#enterValley:enabled',timeout=12000)
   p.wait_for_timeout(310)
   p.screenshot(path=out/(engine.name+'-giris.jpg'),quality=94)
   start(p)
   initial=p.evaluate('JSON.stringify(__kd.S)')
   print(engine.name,p.evaluate('glacier.run(5)'),p.evaluate('tempest.fallback'),p.evaluate('[typeof AudioContext,__kd.soundState,__kd.MUS.cur]'),flush=True)
   p.screenshot(path=out/(engine.name+'-saha.jpg'),quality=96)
   assert not p.evaluate('tempest.fallback')
   p.tap('#trialWave')
   a=p.evaluate('glacier.run(120)')
   print('preview',a,flush=True)
   assert .4<a[1]<.8
   p.tap('#mnu')
   paused=p.evaluate('glacier.run(35)')
   assert paused[:4]==a[:4] and not paused[5],paused
   p.tap('#bmc');p.tap('#trialWave')
   assert p.evaluate('glacier.state()[2]===-1')
   p.tap('#trialWave')
   last=0
   for step in ([50,165,201,218,235,250,259,266,273,281,297,307,322,345,369,428] if quick else [200,266,281,428]):
    a=p.evaluate('n=>glacier.run(n)',step-last);last=step
    assert 0<=a[6]<=1 and (not 200<=step<=322 or a[6]>.98),a
    if quick:(out/f'an{step}.jpg').write_bytes(base64.b64decode(p.evaluate('glacier.still()')))
    if step in (266,281):p.screenshot(path=out/(engine.name+str(step)+'.jpg'),quality=95)
    print(step,a,flush=True)
   assert initial==p.evaluate('JSON.stringify(__kd.S)') and a[2]==-1 and a[6]==0
   if not quick:
    log=p.evaluate('glacier.shotTest()')
    print(engine.name,log,errors,flush=True)
    assert log==[
     [14,[-1],0,True],[15,[1,2,3,4,-1],15,True],
     [16,[-1],15,True],[17,[-1],15,True],[18,[1,2,3,4,-1],18,True],
     [19,[-1],18,True],[20,[-1],18,True],[21,[1,2,3,4,-1],21,True]]
   assert not errors,errors
   if not quick:
    for key,button in [('kul','trialVolcano'),('firtina','trialBolt')]:
     p.reload();p.wait_for_selector('#enterValley:enabled')
     p.wait_for_timeout(250)
     p.tap('[data-scene='+key+']')
     start(p)
     p.evaluate('glacier.run(4)')
     assert p.evaluate('__kd.S.map')==key and not p.is_visible('#trialWave')
     p.tap('#'+button);p.evaluate('glacier.run(20)')
     assert not errors and not p.evaluate('tempest.fallback')
     print('switch',engine.name,key,'ok',flush=True)
   b.close()
   if quick:break
 print('PASS')
