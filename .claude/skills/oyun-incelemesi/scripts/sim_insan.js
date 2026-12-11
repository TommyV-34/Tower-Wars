// Kale Düellosu — denge simülasyonu (sayfaya enjekte edilir, window.__kd kullanır).
// İki oyuncu modeli var:
//  - "insan": en iyi atışı bilir ama üstüne gürültü ekler. Atışların M.core kadarında çekirdek/küre de arar (yoksa naive).
//    Rüzgârı kusursuz okumaz: rüzgâr arttıkça ayrıca M.windErr kadar hata ekler (Fırtına Pusulası bunu azaltır).
//  - "usta" : çekirdekten geçen yolu bilerek arar, gürültü düşük (eski tools/sim_bot2.js'in oyuncusu).
// Gerçek bot: window.__kd.botShot / __kd.botPower varsa (Aşama 1'de dışarı açılacak) bot tarafı (oyuncu 1) onları kullanır.
// Kurallar değişince (yeni aksiyon, yeni mağaza öğesi, telafi) bu dosyayı da güncelle: hep apply() üzerinden oyna, kuralı burada kopyalama.
(function(){
const K=()=>window.__kd;
function lcg(seed){let r=((seed>>>0)%233280+233280)%233280;return()=>{r=(r*9301+49297)%233280;return r/233280}}
function gaussOf(rand){return()=>{let u=0,v=0;while(!u)u=rand();while(!v)v=rand();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v)}}
function runSim(S,p,w,ang,pow,redir){const k=K(),sim=k.makeSim(S,p,w,ang,pow,redir);let n=0;while(!sim.done&&n++<1500)k.simStep(sim);return sim}
function score(ev,p,naive){let sc=0;for(const e of ev){
 if(e.k==='hit'||e.k==='splash'||e.k==='flare')sc+=(e.s===p?-1.2:1)*(+e.d||0);
 else if(e.k==='dome')sc+=(+e.d||0)*.6;else if(e.k==='pup')sc+=naive?0:6;else if(e.k==='obs')sc+=.25*Math.min(+e.d||0,40);
 else if(e.k==='strip')sc+=20;else if(e.k==='reflect')sc-=10;
 else if(!naive&&e.k==='react')sc+=e.r==='firestorm'?14:e.r==='magma'?18:16;else if(!naive&&e.k==='fuse')sc+=3}return sc}
// one player's model decision for one shot
function modelShot(S,p,M,rand,gauss){const k=K(),el=S.el[p],P=S.P[p];const naive=M.naive&&!(M.core&&rand()<M.core);
 const specials=k.EL[el].wp.filter(w=>P.ammo[w]>0);
 const w=(specials.length&&rand()<(M.sp??.55))?specials[Math.floor(rand()*specials.length)]:'boulder';
 const redir=k.WP[w].redirect?[34,p?140:1460,600]:null,st=k.WP[w].straight,g=M.grid??9;let best=null;
 for(let i=0;i<g;i++)for(let j=0;j<g;j++){const a0=st?-.3+.45*i/(g-1):.25+1.05*i/(g-1),pow=st?.2+.8*j/(g-1):.4+.6*j/(g-1),ang=p?Math.PI-a0:a0;
  const sc=score(runSim(S,p,w,ang,pow,redir).ev,p,naive);if(!best||sc>best.sc)best={sc,ang,pow}}
 for(const da of(st?[-.02,0,.02]:[-.05,0,.05]))for(const dp of[-.035,0,.035]){if(!da&&!dp)continue;const ang=best.ang+da,pow=Math.min(1,Math.max(.05,best.pow+dp));
  const sc=score(runSim(S,p,w,ang,pow,redir).ev,p,naive);if(sc>best.sc)best={sc,ang,pow}}
 const wm=k.hasR?(k.hasR(S,p,'compass')?k.CFG.rare.compass.mul:1):1,nz=(M.noise??.1)*(1+Math.abs(S.wind)*wm)*(P.blind?1.8:P.z.watch<=0?1.3:1)*(P.shake?1.3:1);
 const we=(M.windErr||0)*Math.abs(S.wind)*wm*(st?0:1);
 const ea=we?gauss()*we:0,ep=we?gauss()*we:0;
 return{w,redir,ang:best.ang+gauss()*nz+ea,pow:Math.min(1,Math.max(.05,best.pow+gauss()*nz+ep))}}
function modelPower(S,p,M,rand){const k=K(),P=S.P[p],O=S.P[1-p],el=S.el[p],cores=S.cores.filter(c=>c.on);
 if(rand()>=(M.pw??.75)||P.frozen||S.powerUsed)return null;
 const ok=k.EL[el].pw.filter(id=>P.energy>=k.costOf(S,p,id)&&!(['devour','seal','current'].includes(id)&&!cores.length)&&!(id==='frost'&&P.dome&&P.dome.hp>30)&&!(id==='airshield'&&P.windWall)&&!(id==='curtain'&&P.curtain>0)&&!(id==='rain'&&P.heals.length));
 if(!ok.length)return null;const id=ok[Math.floor(rand()*ok.length)],a={t:'power',p,id};
 if(id==='skystone'){a.x=p?1000:600;a.y=470}
 if(id==='tailwind')a.v=p===0?1:-1;
 if(['devour','seal','current'].includes(id)){a.cid=cores[Math.floor(rand()*cores.length)].id;a.x=p?900:700;a.y=380}
 if(id==='crimson')a.zone=['watch','core','vault'].sort((x,y)=>O.z[y]-O.z[x])[0];
 return a}
// play one whole turn for player p; returns new state. stats updated in st.
function playTurn(S,p,M,rand,gauss,st){const k=K();
 // tezgâh: onarım (model.tez = true)
 if(M.tez&&S.P[p].castle<S.P[p].cmax*.5){const S2=k.apply(S,{t:'buy',p,item:'fix'});if(S2!==S){S=S2;st.buys[p]++}}
 if(M.bot&&k.botPower&&p===1){const a=k.botPower(S);if(a&&(!k.valid||k.valid(S,a))&&Math.random()<(k.BOTL&&k.BOT?k.BOTL[k.BOT.lvl].pw:.7)){const S2=k.apply(S,a);if(S2!==S){S=S2;st.pw[p]++}}}
 else{const a=modelPower(S,p,M,rand);if(a){const S2=k.apply(S,a);if(S2!==S){S=S2;st.pw[p]++}}}
 let guard=0;
 while(S.phase==='play'&&S.turn===p&&guard++<3){
  let A;if(M.bot&&k.botShot&&p===1){A=k.botShot(S)}else A=modelShot(S,p,M,rand,gauss);
  let w=A.w;if(w!=='boulder'&&!(S.P[p].ammo[w]>0))w='boulder';
  const sim=runSim(S,p,w,A.ang,A.pow,A.redir),before=S.P[1-p].castle;
  st.shots[p]++;if(sim.ev.some(e=>e.k==='react'))st.react[p]++;
  const S2=k.apply(S,{t:'shot',p,w,ang:A.ang,pow:A.pow,redir:A.redir,out:sim.ev});
  if(S2===S){S=k.apply(S,{t:'timeout',p});break}
  S=S2;const dd=before-S.P[1-p].castle;if(dd>0){st.hits[p]++;st.dmg[p]+=dd}}
 return S}
const newStats=()=>({shots:[0,0],hits:[0,0],react:[0,0],dmg:[0,0],pw:[0,0],buys:[0,0]});
// Tek raunt. models=[M0,M1]. opts.map, opts.up=[{},{}]
window.kdRound=function(elA,elB,seed,models,opts){const k=K();opts=opts||{};
 let S=k.newSeries(seed,['A','B']);S.map=opts.map||'kul';
 if(opts.up)for(const p of[0,1])if(opts.up[p])Object.assign(S.up[p],opts.up[p]);
 if(opts.rare)for(const p of[0,1])if(opts.rare[p])Object.assign(S.rare[p],opts.rare[p]);
 S.first=seed%2;S.picker=S.first;const pick=[elA,elB];
 S=k.apply(S,{t:'el',p:S.picker,el:pick[S.picker]});S=k.apply(S,{t:'el',p:S.picker,el:pick[S.picker]});
 const firstShooter=S.turn,rand=lcg(seed*7+3),gauss=gaussOf(rand),st=newStats();let turns=0;
 while(S.phase==='play'&&turns<150){turns++;S=playTurn(S,S.turn,models[S.turn],rand,gauss,st)}
 const winner=S.phase!=='play'?S.rw:(S.P[0].castle>=S.P[1].castle?0:1);
 return{winner,turns,firstShooter,st}};
// Tam seri: mağaza, avantaj seçimi, element seçimi dahil. shopPolicy: 'oncelik' (liste sırasıyla alır) ya da 'biriktir' (1. raunt arası hiçbir şey almaz).
window.kdSeries=function(seed,models,opts){const k=K();opts=opts||{};const rand=lcg(seed*13+5),gauss=gaussOf(rand);
 let S=k.newSeries(seed,['A','B']);if(opts.give)for(const p of[0,1])if(opts.give[p])S.rare[p][opts.give[p]]=1;const st=newStats();let turns=0,r1loser=null,guard=0,cur=null;const rl=[];
 const pol=opts.policy||['oncelik','oncelik'],prio=opts.prio||['hp','energy','dmg','cost','ammo'];
 const pickEl=(S,p)=>{const free=k.EL?Object.keys(k.EL).filter(e=>!S.el.includes(e)):[];const pref=(models[p].pref||[]).filter(e=>free.includes(e));return pref[0]||free[Math.floor(rand()*free.length)]};
 while(S.phase!=='over'&&guard++<2000){
  if(S.phase==='draft'){S=k.apply(S,{t:'el',p:S.picker,el:pickEl(S,S.picker)});continue}
  if(S.phase==='mapchoice'){S=k.apply(S,{t:'mapchoice',p:S.loser,c:(models[S.loser].mapchoice||'map')});continue}
  if(S.phase==='mappick'){const p=S.loser;S=k.apply(S,{t:'map',p,map:models[p].map||['kul','buz','kanyon','firtina'][Math.floor(rand()*4)]});continue}
  if(S.phase==='shop'){if(r1loser==null)r1loser=S.loser;
   for(const p of[0,1]){if(S.ready[p])continue;
    if(!(pol[p]==='biriktir'&&S.round===1)){const pr=(opts.rares===false?[]:(S.offer?S.offer[p]:[])).concat(prio);for(let n=0;n<8;n++){const k2=pr.find(x=>k.apply(S,{t:'up',p,k:x})!==S);if(!k2)break;S=k.apply(S,{t:'up',p,k:k2});st.buys[p]++}}
    S=k.apply(S,{t:'ready',p})}continue}
  if(S.phase==='play'){if(!cur||cur.round!==S.round){cur={round:S.round,map:S.map,turns:0,cmax:[S.P[0].cmax,S.P[1].cmax],el:S.el.slice()};rl.push(cur)}turns++;cur.turns++;S=playTurn(S,S.turn,models[S.turn],rand,gauss,st);if(S.phase!=='play')cur.winner=S.rw;continue}
  break}
 const winner=S.wins[0]>S.wins[1]?0:1;
 return{winner,rounds:S.round,turns,r1loser,st,rare:S.rare,rl}};
})();
