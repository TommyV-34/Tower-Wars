// The log already contains the whole turn. Only the displayed snapshot waits
// for the actual contacts, including the staggered rocks and the second wave.
function beginDisaster(view,post){
 if(!view)return false;
 if(shown?.P)react(shown,view);
 shown=view;
 disaster={view,post,contacts:[false,false],elapsed:0};
 clearAim();pmode=null;closePop();hideLp();bar();
 if(NET.mode==='online')roomSave();
 return true
}
function impactSide(side){
 const e=disaster;
 if(!e||e.contacts[side])return;
 e.contacts[side]=true;
 const before=e.view,after=clone(before);
 after.P[side]=clone(e.post.P[side]);
 e.view=shown=after;
 // Do not apply the normal hit zoom on top of the approved map recoil.
 const loss=before.P[side].castle-after.P[side].castle;
 if(loss>0){
  const h=hitR[side].castle;
  h.hit=1;h.flash=1;
  damageCall(side,loss,impactY(1));
  if(!after.P[side].castle){
   h.fall={t:0,level:2,el:after.el[side],map:after.map,round:after.round};
   sfx('fall',false,XS(side,108))
  }
 }
 hud(after)
}
function tickDisaster(dt){
 const e=disaster;
 if(!e||paused||sceneLoading)return;
 if(!e.started){
  e.started=true;
  if(sceneReady()){
   switch(e.view.map){
    case 'firtina': startRidgeBolt(false);break;
    case 'kul': openCaldera(false);break;
    case 'buz': openFjord(false);break;
    case 'kanyon': openRift(false);break;
   }
  }else{
   e.simple=true;liveFx(e.view.map,e.post.liveHit.d);

  }
 }
 if(e.simple)e.elapsed+=dt
}
function finishDisaster(){
 const e=disaster;
 if(!e.started)return;
 if(e.simple){if(e.elapsed<2.3||!e.contacts.every(Boolean))return}
 else if(trialV||eruptionV||surgeV||riftEvent)return;
 disaster=null;clockKey='';
 if(NET.mode==='online')roomSave();
 if(e.post.phase==='play')firstDisaster(e.view.map);
 if(e.post.phase!=='play'&&!animQ.length){
  if(e.post.phase==='over')startTriumph(e.post);
  else delayOverlay()
 }
 ui()
}
