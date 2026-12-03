import asyncio
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kd_launch import launch
from playwright.async_api import async_playwright
JS = r"""
(()=>{const K=__kd,out=[];let errs=0;
 const pairs=[['fire','water','kanyon'],['earth','air','kul'],['water','fire','firtina'],['air','earth','buz'],['fire','air','kul'],['water','earth','buz']];
 const WPN={fire:['lava','flare','magma'],water:['orb','spikes','tidal'],earth:['spark','lance','fist'],air:['blade','tornado','bolt']};
 for(const [a,b,map] of pairs){
  K.commit({t:'init',seed:12345,names:['A','B']});
  // force map via internal: replay mapchoice isn't available in round1; mutate through apply chain is not possible, so pick els and accept map
  let S=K.S; K.commit({t:'el',p:S.picker,el:a}); S=K.S; K.commit({t:'el',p:S.picker,el:b});
  for(let turn=0;turn<16&&K.S.phase==='play';turn++){
   S=K.S;const p=S.turn,el=S.el[p];const pw=K.EL[el].pw[turn%3];
   const core=S.cores.find(c=>c.on);
   const act={t:'power',p,id:pw,x:p?1000:600,y:450,v:p?-1:1,cid:core&&core.id,zone:['watch','core','vault'][turn%3]};
   if(pw==='current'){act.x=800;act.y=400}
   const pre=K.S;K.commit(act);if(K.S===pre)out.push('power rejected '+pw+' energy '+pre.P[p].energy);
   S=K.S;const w=WPN[el][turn%3];const ww=S.P[p].ammo[w]>0?w:'boulder';
   // aim through a core if any: search a few angles
   let best=null;for(let i=0;i<10;i++)for(let j=0;j<8;j++){const a0=.35+.9*i/9,pow=.45+.55*j/7,ang=p?Math.PI-a0:a0;const sim=K.makeSim(S,p,ww,ang,pow,ww==='bolt'?[40,p?200:1400,600]:null);let n=0;while(!sim.done&&n++<2000)K.simStep(sim);
     const sc=sim.ev.reduce((a,e)=>a+(e.k==='hit'?e.d:0)+(e.k==='react'?40:0)+(e.k==='fuse'?10:0),0);if(!best||sc>best.sc)best={sc,ang,pow,sim}}
   const sim=best.sim;const pre2=K.S;K.commit({t:'shot',p,w:ww,ang:best.ang,pow:best.pow,redir:sim.redir,out:sim.ev},true);
   if(K.S===pre2){errs++;out.push('shot rejected '+el+' '+ww)}
   out.push(`${S.map} ${el} ${pw} ${ww} ev=${sim.ev.map(e=>e.k+(e.zone?':'+e.zone:'')+(e.r?':'+e.r:'')).join(',')} hp=${K.S.P?K.S.P.map(x=>x.castle+'['+Object.values(x.z).join('/')+']').join(' '):'-'}`);
  }
 }
 return {errs,out};})()
"""
async def main():
    async with async_playwright() as p:
        b=await launch(p,["--no-sandbox"])
        pg=await b.new_page(viewport={"width":844,"height":390})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto("http://127.0.0.1:8765/game.html");await pg.wait_for_timeout(500)
        r=await pg.evaluate(JS)
        print("errs",r["errs"]);print("\n".join(r["out"][:80]))
        await pg.wait_for_timeout(2500);await pg.screenshot(path="r2.png")
        print("PAGEERRORS",errs)
        await b.close()
asyncio.run(main())
