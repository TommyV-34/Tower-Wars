let trialV=null,eruptionV=null,surgeV=null,riftEvent=null,ashHeat=0;
const iceHit=2.10,frostV={storm:0,awake:0,age:-10,drift:0,last:0};
const groveV={storm:0,awake:0,age:-10,damage:0,level:0,last:0,warning:0,wind:0,nextBird:1.1,pebble:0,clock:0};
function rush(at,hz,gain,seconds){
 if(soundDirty||!AC||!GS||muted)return;
 const src=AC.createBufferSource(),filter=AC.createBiquadFilter(),g=AC.createGain();
 src.buffer=noiseBed();src.loop=true;
 filter.type='bandpass';filter.frequency.setValueAtTime(hz,at);filter.frequency.exponentialRampToValueAtTime(hz*.29,at+seconds);
 filter.Q.value=.63;g.gain.setValueAtTime(.0001,at);g.gain.exponentialRampToValueAtTime(gain,at+.035);g.gain.exponentialRampToValueAtTime(.0001,at+seconds);
 src.connect(filter);filter.connect(g);g.connect(GS);startVoice('rush',src,at);src.stop(at+seconds+.03)
}
window.valleyState=()=>({lab:!!D()?.range,lv:QUAL.lv,calm:gentle,aim:!!(aimSet||drag),scale:DPR*K,phone:phoneV,long:energyV.spent>=90,action:intenseV(),gy,thunder:ridgeAudio.strike,rainSound:ridgeAudio.rainSound,crackX:quakePos(),heat:ashHeat,winter:frostV,grove:groveV});
function loadOre(A,pulse=true){
 const b=$('#fire'),pow=Math.round(unitV(A?.pow||0)*100);
 if(b._pow!==pow){b.style.setProperty('--load',pow/100);b._pow=pow}
 b.classList.toggle('fullOre',pow===100&&(pulse||b.classList.contains('fullOre')))
}
function hud(d){
 const h=$('#hud');
 if(!d?.P||d.phase!=='play'){h.innerHTML='';h._markup=null;return}
 const flank=i=>{
   const p=d.P[i],el=d.el[i],col=elShade(el),on=d.turn===i;
   const icons=statuses(p).slice(0,3).map(f=>'<i style="color:'+SCOL[f.i]+'">'+ico(f.i)+'</i>').join('');
   return '<div class="pl plateV '+(i?'rightV ':'')+(on?'upV':'')+'" data-s="'+i+'" style="--tint:'+col+'"><i class="crest crest-'+el+'"></i><div class="readV">'+
   '<div class="lineV"><b>'+esc(d.names[i])+'</b><span>'+icons+'</span><strong>'+p.castle+'<small> / '+p.cmax+'</small></strong></div>'+
   '<div class="meterV"><i style="width:'+(p.castle>0?'max(3px,'+p.castle/p.cmax*100+'%)':'0')+'"></i></div>'+
   (d.range?'':'<div class="stockV">'+(d.tut?'':'<b>◆ '+d.gold[i]+'</b>')+(d.tut===1?'':'<b>ϟ '+p.energy+'</b>')+'<span>'+('●'.repeat(d.wins[i]))+'</span></div>')+'</div></div>'
 };
 const el=mapEl(d),name=EL[el].n;
 const rangeHud=flank(0)+'<div class="windV"><div class="arrowV"><b>'+name+'</b>⇄</div>'+
 '<div class="clockV"><img alt="" data-gem="'+el+'"></div><div class="orderV"><b>'+d.stats[0].shots[0]+'</b>Atış</div>'+
 '<button id="cycleCore" aria-label="Çekirdeği değiştir · '+name+'" title="Çekirdeği değiştir"></button></div>'+flank(1);
 const w=Math.round(Math.abs(d.wind)*10);
 const markup=d.range?rangeHud:flank(0)+'<div class="windV"><div class="arrowV"><b>'+ (w?w+(d.wind<0?' ←':' →'):'—')+'</b>'+(w?(d.wind<0?'Sola':'Sağa'):'Durgun')+'</div>'+
 '<div id="tmb" class="clockV"><span id="tmt"></span></div><div class="orderV"><b>'+d.round+'</b>Raunt</div></div>'+flank(1);
 if(h._markup!==markup){
  const old=h._hp||[];h.innerHTML=markup;h._markup=markup;
  if(d.range)h.querySelector('[data-gem]').src=coreMark(el);
  if(d.range)h.querySelector('#cycleCore').onclick=changeCore;
  h._hp=d.P.map((o,i)=>{
    if(o.castle<old[i]){
      const plate=h.querySelector('[data-s="'+i+'"]');
      plate.style.setProperty('--old',old[i]/o.cmax*100+'%');plate.classList.add('hitV')
    }
    return o.castle
  })
 }
}
