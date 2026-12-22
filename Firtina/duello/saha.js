// Only the standalone test page starts a range session.
let rebuildIn=0;
let domeWait=0;
function wantsDome(d){
 return d.coreEl===d.el[0]&&(d.coreEl==='earth'||d.coreEl==='water')
}
function practiceDome(d){
 domeWait=0;
 const target=d.P[1];
 if(target.dome?.sample)target.dome=null;
 if(!target.dome&&target.castle>0&&wantsDome(d)){
  target.dome={k:'ice',hp:60,max:60,sample:true}
 }
}
function prepareRangeShot(){
 // The passive target never takes its own turn. Hold the one-turn effects
 // until the next launch, then give the next demonstration a clear stage.
 const d=clone(S);
 d.P[1].blind=d.P[1].mud=0;
 if(wantsDome(d)&&!d.P[1].dome)practiceDome(d);
 S=shown=d
}

function openRange(el,coreEl='air',map='firtina'){
 const seed=(Math.random()*4294967296)>>>0;
 let d=apply(null,{t:'init',seed,quickMap:map,names:['Sen','Hedef kale']});
 d.first=d.picker=1;
 const choices=[el,({fire:'earth',earth:'fire',water:'air',air:'water'})[el]];
 for(let i=0;i<2;i++)d=apply(d,{t:'el',p:d.picker,el:choices[d.picker]});
 d.range=true;d.coreEl=coreEl;d.pups=[];
 // The two starting positions in the approved ash valley composition.
 if(map==='kul'||map==='buz'||map==='kanyon'){
  Object.assign(d.cores[0],{x:984,y:331});
  Object.assign(d.cores[1],{x:885,y:554})
 }
 d.P[1]=initP(d,1);
 practiceDome(d);
 stockRange(d);
 return d
}
function stockRange(d){
 const p=d.P[0];
 d.wind=0;d.windLock=null;
 p.energy=CFG.energy.max;p.castle=p.cmax;p.double=false;
 d.turn=0;d.powerUsed=false;d.shotsLeft=1;
 for(const c of d.cores)if(!c.on)placeCore(d,c)
}
function apply(s,a){
 if(!s?.range)return applyDuel(s,a);
 if(a.p!==0||!['power','shot'].includes(a.t))return s;
 const d=applyDuel(s,a);
 if(d===s)return s;
 // Resolve the target's burn tick before returning to the shooter.
 // Return control before publishing the state, without a second action.
 if(a.t==='shot'){
  const p=d.P[0];
  if(p.curtain>0)p.curtain--;
  d.P[1].shake=0;
 }
 stockRange(d);
 return d
}
function changeCore(){
 if(!S?.range||paused||busy()||drag||pmode)return;
 audio();sfx('ui');hpHide();
 const d=clone(S);
 d.coreEl=coreOrder[(coreOrder.indexOf(d.coreEl)+1)%coreOrder.length];
 d.P[1].blind=d.P[1].mud=0;
 practiceDome(d);
 S=shown=d;ui()
}
function changeSchool(){
 if(paused||busy()||drag||!S?.range)return;
 audio();sfx('ui');
 school=S.el[1];clearNorth();
 const d=clone(S);
 d.windLock=null;d.el.reverse();d.P=[initP(d,0),initP(d,1)];d.obs=d.obs.filter(o=>o.k==='pillar');
 practiceDome(d);
 for(const c of d.cores)c.seal=null;
 stockRange(d);
 sel.w='boulder';hintT=0;pmode=null;closePop();hideLp();hpHide();
 if(aimSet)aimSet.w=sel.w;
 resetStageFx();myth.birth.clear();
 Object.assign(myth,{wounds:[],ash:[],rifts:[],scars:[],lastObs:[],lastCores:[]});
 rebuildIn=0;S=shown=d;feedShown=d.fi;ui()
}
function restoreRange(){
 if(!S?.range||S.P[1].castle>0)return;
 const d=clone(S);
 d.P[1]=initP(d,1);
 practiceDome(d);
 hitR[1].castle={hit:0,flash:0};
 myth.ash[1]={};myth.wounds[1]=null;myth.rifts=[];
 myth.birth.delete('quake1');
 rebuildIn=0;S=shown=d;ui()
}
function tickRange(dt){
 if(paused||busy())return;
 if(wantsDome(S)&&S.P[1].castle>0&&!S.P[1].dome&&(domeWait+=dt)>2.5){
  const d=clone(S);practiceDome(d);myth.birth.set('frost1',myth.clock);
  S=shown=d;ui()
 }
 if(S.P[1].castle>0){rebuildIn=0;return}
 rebuildIn+=dt;
 if(rebuildIn>=1.35)restoreRange()
}
