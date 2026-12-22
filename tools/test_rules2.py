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
 // Sprint 2: yeni nadir kartlar ve öğretici kilitleri
 {const chk=(c,m)=>{if(!c){errs++;out.push('KURAL HATASI: '+m)}};
  let S=K.newSeries(7,['A','B']);S=K.apply(S,{t:'el',p:S.picker,el:'fire'});S=K.apply(S,{t:'el',p:S.picker,el:'water'});const p=S.turn,o=1-p,cp=x=>JSON.parse(JSON.stringify(x));
  // Use empty shot outcomes to isolate map damage. Expectations are independent of CFG.
  const miss=v=>K.apply(v,{t:'shot',p:v.turn,w:'boulder',ang:0,pow:0,out:[]});
  for(const [map,own] of Object.entries({kul:'fire',buz:'water',kanyon:'earth',firtina:'air'})){
   let v=cp(S);v.map=map;v.el=[own==='air'?'water':'air',own];v.turnNo=13;
   for(const q of v.P){q.cmax=q.castle=200;q.dome={k:'rune',hp:25,max:25}}
   const expected={15:[6,5],18:[8,7],21:[10,9],24:[12,10]},trace=[];
   for(let n=14;n<=24;n++){
    const hp=v.P.map(q=>q.castle);v=miss(v);
    const got=v.P.map((q,i)=>hp[i]-q.castle),want=expected[n]||[0,0];
    trace.push(n+'='+got.join('/'));
    chk(v.turnNo===n&&got.every((a,i)=>a===want[i]),map+' hasar '+n+' '+got);
    chk(v.P.every(q=>q.dome?.hp===25),map+' kalkan '+n);
    chk(expected[n]?v.liveHit?.n===n&&String(v.liveHit.d)===String(want):!v.liveHit,map+' efekt '+n)
   }
   out.unshift(map+' '+trace.join(' '));
   for(const mode of ['tut','train']){
    const u=cp(v);u.turnNo=14;u[mode]=1;u.P.forEach(q=>q.castle=200);
    const after=miss(u);
    chk(after.turnNo===15&&!after.liveHit&&after.P.every(q=>q.castle===200),map+' '+mode)
   }
   v.turnNo=14;v.cb=0;v.P[0].cmax+=K.CFG.comeback.hp;
   chk(miss(v).liveHit.d[0]===6,map+' telafi');
   v.P[0].castle=5;v.P[1].castle=2;
   const end=miss(v);
   chk(end.P[0].castle===1&&end.P[1].castle<=0&&end.rw===0,map+' iki kale')
  }
  let T=cp(S);T.rare[p].vampire=1;T.P[p].castle=100;T=K.apply(T,{t:'shot',p,w:'boulder',ang:0,pow:0,out:[{k:'hit',s:o,zone:'core',d:40}]});chk(T.P[p].castle===106,'vampir');
  T=cp(S);T.rare[p].hunter=1;let g0=T.gold[p];T=K.apply(T,{t:'shot',p,w:'boulder',ang:0,pow:0,out:[{k:'hit',s:o,zone:'core',d:20}]});chk(T.gold[p]-g0===17,'altın avcısı');
  T=cp(S);T.rare[o].last=1;T=K.apply(T,{t:'shot',p,w:'boulder',ang:0,pow:0,out:[{k:'hit',s:o,zone:'core',d:999}]});chk(T.P[o].castle===1&&T.phase==='play','son nefes');
  T=cp(S);T.phase='shop';T.ready=[false,false];T.offer=[['chance'],[]];T.gold[0]=500;T=K.apply(T,{t:'up',p:0,k:'chance'});chk(Object.keys(T.rare[0]).length===2,'şans sandığı');
  // Üç raunt, her iki avantaj ve rövanş. İkinci raundu ilk kaybeden kazanır.
  for(let seed=1;seed<=24;seed++)for(let mode=0;mode<4;mode++){
   let V=K.newSeries(seed,['A','B']),seen=[];
   const action=a=>{chk(K.valid(V,a),'harita serisi '+a.t);V=K.apply(V,a)};
   for(let n=1;n<=3;n++){
    if(n>1){
     const p=V.loser,manual=mode&(1<<(n-2));
     action({t:'mapchoice',p,c:manual?'map':'el'});
     if(manual){
      for(const map of seen){
       const a={t:'map',p,map};
       chk(!K.valid(V,a)&&K.apply(V,a)===V,'tekrar harita reddi');
      }
      const pool=Object.keys(K.MAPS).filter(map=>K.valid(V,{t:'map',p,map}));
      chk(pool.length===5-n,'harita sayısı');
      action({t:'map',p,map:pool[seed%pool.length]})
     }
    }
    chk(!seen.includes(V.map),'harita tekrarlandı');
    seen.push(V.map);
    for(const el of ['fire','water'])action({t:'el',p:V.picker,el});
    chk(JSON.stringify(seen)===JSON.stringify(V.playedMaps),'harita geçmişi');
    action({t:'shot',p:V.turn,w:'boulder',ang:0,pow:0,out:[{k:'hit',s:1-V.turn,zone:'core',d:999}]});
    if(n<3)for(const p of [0,1])action({t:'ready',p})
   }
   chk(V.phase==='over','üçüncü raunt sonu');
   action({t:'rematch',seed});
   chk(!V.playedMaps.length&&V.map===seen[0],'rövanşta harita havuzu')
  }
  for(const lv of [1,2,3]){let U=K.newSeries(9,['A','B']);U.tut=lv;U.first=1;U.picker=0;U=K.apply(U,{t:'el',p:0,el:'fire'});U=K.apply(U,{t:'el',p:1,el:'earth'});
   chk(U.P[0].castle===K.CFG.tut.hp[lv-1],'öğretici can '+lv);chk((U.cores.length>0)===(lv>1),'öğretici çekirdek '+lv);
   chk(K.valid(U,{t:'power',p:0,id:'curtain'})===(lv>1),'öğretici güç '+lv);chk(!K.valid(U,{t:'buy',p:0,item:'fix'}),'öğretici tezgâh '+lv);
   if(lv<3)chk(U.wind===0,'öğretici rüzgâr '+lv);
   let V=K.apply(U,{t:'shot',p:0,w:'boulder',ang:0,pow:0,out:[{k:'hit',s:1,zone:'watch',d:30}]});chk((V.P[1].z.watch<U.P[1].z.watch)===(lv===3),'öğretici zayıf nokta '+lv);
   V=K.apply(U,{t:'shot',p:0,w:'boulder',ang:0,pow:0,out:[{k:'hit',s:1,zone:'core',d:999}]});chk(V.phase==='over','öğretici tek raunt '+lv)}
 }
 return {errs,out};})()
"""
async def main():
    async with async_playwright() as p:
        b=await launch(p,["--no-sandbox"])
        pg=await b.new_page(viewport={"width":844,"height":390})
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage['kd-name']='Faik'"); await pg.goto("http://127.0.0.1:8765/game.html");await pg.wait_for_timeout(500)
        r=await pg.evaluate(JS)
        print("errs",r["errs"]);print("\n".join(r["out"][:80]))
        await pg.wait_for_timeout(2500);await pg.screenshot(path="r2.png")
        print("PAGEERRORS",errs)
        await b.close()
asyncio.run(main())
