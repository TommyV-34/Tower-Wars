"""Verify missing texture / GPU fallback and the actual stripped defence."""
from test_aktarim import CLOCK, PHONE, START, server, sync_playwright

WATER = """()=>{
 const before=JSON.stringify(S);
 const outcomes=[];
 for(const kind of ['wall','ice','sky','fire','none']){
  const d=clone(S),p=d.P[1];
  if(kind==='wall')p.windWall=true;
  if(kind==='ice')p.dome={hp:40,max:40,k:'ice'};
  if(kind==='sky')d.obs.push({id:291,o:1,k:'sky',x:1270,y:630,hp:25,w:86,h:130});
  if(kind==='fire')p.curtain=2;
  const n=cos.length;
  const removed=waterContact({S:d,p:0,ev:[]},{index:0,s:1,x:1360,y:588});
  if((removed?.type||'none')!==kind||((cos.length>n)!==(kind!=='none')))throw Error(kind);
  const ctx=document.createElement('canvas').getContext('2d');
  for(const effect of cos.slice(n))effect.draw(ctx,.33);
  outcomes.push(kind);
 }
 if(JSON.stringify(S)!==before)throw Error('visual mutated the match');
 return outcomes
}"""

if __name__=='__main__':
    with server() as url, sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chromium')
        # A broken first response must never leave the bot running behind
        # the element selection screen with a missing effect module.
        pg=browser.new_page(**PHONE)
        failed=[]
        pg.on('pageerror',lambda e:failed.append(e.stack))
        pg.add_init_script(CLOCK)
        pg.route('**/duello/buyu.js', lambda route:route.abort())
        pg.goto(url)
        pg.evaluate(START,'firtina')
        pg.wait_for_function("sceneReady() && typeof myth==='object' && typeof invoke==='function'")
        assert pg.evaluate("performance.getEntriesByType('resource').some(e=>e.name.endsWith('buyu.js?retry=1'))")
        assert not failed,failed
        pg.close()
        print('shared retry OK')
        for mode in ['gpu','missing','context']:
            errors=[]
            pg=browser.new_page(**PHONE)
            pg.on('pageerror',lambda e:errors.append(e.stack))
            pg.add_init_script(CLOCK)
            if mode=='gpu':
                pg.add_init_script("""const create=HTMLCanvasElement.prototype.getContext;
                  HTMLCanvasElement.prototype.getContext=function(type,...args){
                   return type==='webgl2'?null:create.call(this,type,...args)
                  }""")
            if mode=='missing':
                pg.route('**/doku/daylight.webp*',lambda r:r.abort())
            pg.goto(url)
            if mode=='context':
                # WATER puts all four defences in the same Fire/Earth test match.
                # Include the two extra schools fixture-only, via the real loader.
                pg.evaluate("()=>{warmDraft('firtina',['air','water'])}")
            pg.evaluate(START,'firtina')
            pg.wait_for_function('!sceneLoading')
            if mode=='context':
                assert pg.evaluate('sceneReady()')
                print('water',pg.evaluate(WATER))
                pg.evaluate("document.querySelector('#world').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()")
            pg.wait_for_function("sceneFallback&&imgOk(MIMG.firtina)&&sceneCover.hidden")
            pg.evaluate("S.turnNo=14;fire({ang:S.turn?Math.PI-.1:.1,pow:.08})")
            pg.wait_for_function('!!disaster')
            pg.wait_for_function('!busy()')
            assert pg.evaluate('D().P.every((p,s)=>p.castle===S.P[s].castle&&p.castle<p.cmax)')
            assert not errors,errors
            print(mode,'OK')
            pg.close()
        browser.close()
