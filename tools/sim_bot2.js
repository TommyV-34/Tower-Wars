window.runMatch = function(elA, elB, seed, opts){
 const K=__kd,{EL,WP,PW,apply,makeSim,simStep,costOf,newSeries}=K;
 opts=opts||{};const noise=opts.noise??0.03, grid=opts.grid??9, map=opts.map||'kul';
 let S=newSeries(seed,['A','B']);S.map=map;
 S.first = seed%2; S.picker=S.first;
 const pick=[elA,elB];
 S=apply(S,{t:'el',p:S.picker,el:pick[S.picker]});S=apply(S,{t:'el',p:S.picker,el:pick[S.picker]});
 let r=seed*9301+49297;const rand=()=>{r=(r*9301+49297)%233280;return r/233280};
 const gauss=()=>{let u=0,v=0;while(!u)u=rand();while(!v)v=rand();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v)};
 const runSim=(S,p,w,ang,pow,redir)=>{const sim=makeSim(S,p,w,ang,pow,redir);let n=0;while(!sim.done&&n++<1500)simStep(sim);return sim};
 const score=(ev,p)=>{let sc=0;for(const e of ev){
   if(e.k==='hit'||e.k==='splash'||e.k==='flare'){sc+=(e.s===p?-1.2:1)*e.d}
   else if(e.k==='dome')sc+=e.d*.6;else if(e.k==='pup')sc+=6;else if(e.k==='obs')sc+=.25*Math.min(e.d,40);else if(e.k==='strip')sc+=20;else if(e.k==='reflect')sc-=10;
   else if(e.k==='react')sc+=e.r==='firestorm'?14:e.r==='magma'?18:16;else if(e.k==='fuse')sc+=3}return sc};
 let turns=0;const stats={pw:{},wp:{},react:{}};
 while(S.phase==='play'&&turns<90){turns++;
  const p=S.turn,P=S.P[p],el=S.el[p],O=S.P[1-p];
  if(rand()<0.75&&!P.frozen){const cores=S.cores.filter(c=>c.on);
   const aff=EL[el].pw.filter(id=>P.energy>=costOf(S,p,id)&&!(['devour','seal','current'].includes(id)&&!cores.length)&&!(id==='frost'&&P.dome&&P.dome.hp>30)&&!(id==='airshield'&&P.windWall)&&!(id==='curtain'&&P.curtain>0)&&!(id==='rain'&&P.heals.length));
   if(aff.length){const id=aff[Math.floor(rand()*aff.length)];const a={t:'power',p,id};
    if(id==='skystone'){a.x=p?1600-600:600;a.y=470}
    if(id==='tailwind')a.v=p===0?1:-1;
    if(['devour','seal','current'].includes(id)){a.cid=cores[Math.floor(rand()*cores.length)].id;a.x=p?900:700;a.y=380}
    if(id==='crimson'){a.zone=['watch','core','vault'].sort((x,y)=>O.z[y]-O.z[x])[0]}
    const S2=apply(S,a);if(S2!==S){S=S2;const k=el+':'+id;stats.pw[k]=(stats.pw[k]||0)+1}}}
  let guard=0;
  while(S.phase==='play'&&S.turn===p&&guard++<3){
   const Pp=S.P[p];const specials=EL[el].wp.filter(w=>Pp.ammo[w]>0);
   const w=(specials.length&&rand()<0.55)?specials[Math.floor(rand()*specials.length)]:'boulder';
   const redir=(w==='bolt')?[34,p?140:1460,600]:null;
   const st=WP[w].straight;let best=null;
   for(let i=0;i<grid;i++)for(let j=0;j<grid;j++){const a0=st?-.3+.45*i/(grid-1):.25+1.05*i/(grid-1),pow=st?.2+.8*j/(grid-1):.4+.6*j/(grid-1),ang=p?Math.PI-a0:a0;
    const sim=runSim(S,p,w,ang,pow,redir);const sc=score(sim.ev,p);if(!best||sc>best.sc)best={sc,ang,pow}}
   for(const da of(st?[-.02,0,.02]:[-.05,0,.05]))for(const dp of[-.035,0,.035]){if(!da&&!dp)continue;const ang=best.ang+da,pow=Math.min(1,Math.max(.05,best.pow+dp));
    const sim=runSim(S,p,w,ang,pow,redir);const sc=score(sim.ev,p);if(sc>best.sc)best={sc,ang,pow}}
   const nz=noise*(1+1.0*Math.abs(S.wind))*(Pp.blind?1.8:Pp.z.watch<=0?1.3:1)*(Pp.shake?1.3:1);
   const ang=best.ang+gauss()*nz,pow=Math.min(1,Math.max(.05,best.pow+gauss()*nz));
   const sim=runSim(S,p,w,ang,pow,redir);
   for(const e of sim.ev)if(e.k==='react'){const k=el+':'+e.r;stats.react[k]=(stats.react[k]||0)+1}
   const S2=apply(S,{t:'shot',p,w,ang,pow,redir,out:sim.ev});
   if(S2===S){S=apply(S,{t:'timeout',p});break}
   S=S2}
 }
 let winner=null;if(S.phase!=='play')winner=S.rw;else winner=S.P[0].castle>=S.P[1].castle?0:1;
 return {winner,turns,hp:S.P.map(x=>x.castle),stats};
};
