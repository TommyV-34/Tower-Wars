"""Cold scene and effect checks. Run with python tools/test_indirme.py."""
from itertools import permutations
from test_aktarim import CLOCK, MAPS, PHONE, server, sync_playwright

START = """([map,els])=>{
 if(S)goMenu(true);
 cancelAnimationFrame(energyV.raf);energyV.raf=0;queueV=()=>{};
 commit({t:'init',seed:1,quickMap:map,names:['A','B']});
 for(const el of els)commit({t:'el',p:S.picker,el});
}"""

PROBE = """()=>{
 const check=(ok,label)=>{if(!ok)throw Error(S.map+' '+S.el+' '+label)};
 check(sceneReady()&&!sceneFailed,'fallback');
 $('#ingo')?.click();
 const base=clone(S), seen=new Set();
 const canvas=document.createElement('canvas');canvas.width=1600;canvas.height=900;
 const g=canvas.getContext('2d',{willReadFrequently:true});
 function visible(im,label){
  check(im?.width>1&&im.height>1,label);
  const probe=document.createElement('canvas');probe.width=probe.height=100;
  const p=probe.getContext('2d');p.drawImage(im,0,0,100,100);
  check(p.getImageData(0,0,100,100).data.some((v,i)=>i%4===3&&v>8),'empty '+label)
 }
 for(const [key,img] of Object.entries(tempest.imgs))visible(img,key);
 const stamp=stampV;
 stampV=(sheet,i)=>{
  const tile=stamp(sheet,i),id=sheet+i;
  if(!seen.has(id)){visible(tile,id);seen.add(id)}
  return tile
 };
 const fx=()=>{
  for(const o of cos){
   for(const k of [.21,.56,.84]){g.save();o.draw(g,k);g.restore()}
   o.end?.()
  }
  cos.length=0
 };
 try{
  for(const p of [0,1]){
   const el=base.el[p],E=EL[el];
   for(const id of E.pw){
    S=clone(base);S.turn=p;S.P[p].energy=100;
    const a={t:'power',p,id,cid:S.cores[0].id,x:XS(p,535),y:407,v:.3};
    check(valid(S,a),id);
    const post=apply(S,a);powerFx(a,S,post);S=post;
    mythTick(post,.25);render(post,2,.025,.025);fx();
    if(id==='crimson')moltenRain(g,225,231,106,641,2,.77)
   }
   for(const w of ['boulder',...E.wp]){
    S=clone(base);S.turn=p;
    const sim=makeSim(S,p,w,p?Math.PI-.24:.24,.88),pr=sim.ps[0];
    Object.assign(pr,{x:800,y:400,age:23});
    const paint=()=>{
     g.clearRect(0,0,1600,900);drawProj(g,pr,2);
     check(g.getImageData(754,354,92,92).data.some((v,i)=>i%4===3&&v>20),'empty '+w)
    };
    paint();newImpact({x:800,y:695,w,big:true},sim);fx();
    fuse(sim,pr,S.cores[0]);paint();pr.age+=14;paint();
    if(sim.rkey==='over_water'){
     const foe=1-p;
     if(S.el[foe]==='air')S.P[foe].windWall=true;
     if(S.el[foe]==='fire')S.P[foe].curtain=2;
     if(S.el[foe]==='earth')S.obs.push({id:291,o:foe,k:'sky',x:XS(foe,330),y:630,hp:25,w:86,h:130})
    }
    reactAt(sim,pr,XS(1-p,108),655,true);
    check(sim.reacted,sim.rkey);
    consumeSimFx(sim);
    if(sim.rkey==='over_water')check(sim.washed,'defence removal');
    newImpact({x:XS(1-p,108),y:655,w,react:sim.rkey,big:true},sim);fx()
   }
  }
  return base.el.map(e=>reactKey(e,mapEl(base)))
 }finally{S=base;stampV=stamp}
}"""


def prefetch(browser, url):
    page = browser.new_page(**PHONE)
    errors, requests = [], []
    page.on("pageerror", lambda e: errors.append(e.stack))
    page.on("request", lambda req: requests.append(req.url))
    page.add_init_script(CLOCK)
    page.goto(url)
    page.wait_for_selector("#bot")
    # The first map request fails once. Its second attempt must be reused at kickoff.
    page.route("**/doku/city.webp", lambda route: route.abort(), times=1)
    page.evaluate(START, ["kul", []])
    page.wait_for_function("draftPack?.done > 0")
    assert page.evaluate("!draftPack.jobs.has('burc-earth') && draftPack.jobs.has('lavaField')")
    page.evaluate("commit({t:'el',p:S.picker,el:'earth'})")
    assert page.evaluate("draftPack.jobs.has('burc-earth') && !draftPack.jobs.has('kutup-water')")
    page.evaluate("commit({t:'el',p:S.picker,el:'water'})")
    page.wait_for_function("!sceneLoading")
    assert page.evaluate("sceneReady() && !tempest.imgs.kor && !tempest.imgs.yelve")
    assert sum(u.endswith("/city.webp") for u in requests) == 2
    assert not [u for u in requests if u.endswith(("_ufuk.webp", "_sur.webp", "/kor.webp", "/yelve.webp"))]
    assert page.evaluate("""()=>{
      const plan={...S,phase:'shop'},rs=plan.rs;
      anticipate(plan);
      const next=draftPack;
      const inShop=next.jobs.size>0 && !plan.playedMaps.includes(next.map) && plan.rs===rs;
      goMenu(true);
      return inShop && !draftPack && next.controller.signal.aborted
    }""")
    assert not errors, errors
    print("OK draft, retry, selected effects, shop, cancel")
    page.close()


def combinations(browser, url):
    errors, reactions = [], set()
    for pair in permutations(('fire', 'earth', 'water', 'air'), 2):
        page = browser.new_page(**PHONE)
        page.on('pageerror', lambda e: errors.append(e.stack))
        page.add_init_script(CLOCK)
        page.goto(url)
        page.wait_for_selector('#bot')
        for key in MAPS:
            page.evaluate(START, [key, pair])
            page.wait_for_function('!sceneLoading && sceneCover.hidden')
            reactions.update(page.evaluate(PROBE))
            assert not errors, errors
        print('OK', pair, len(reactions), flush=True)
        page.close()
    assert len(reactions) == 10
    print('48 scenes, 12 ordered pairs, 10 reactions, no missing images')


if __name__ == '__main__':
    with server() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chromium')
        prefetch(browser, url)
        combinations(browser, url)
        browser.close()
