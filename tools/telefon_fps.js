// Normal game, only on the phone server. Use the game's rendered-frame counter.
{
 const fps=document.createElement('output');
 fps.id='phoneFps';
 fps.style.cssText='position:fixed;pointer-events:none;z-index:2147483646;right:max(5px,env(safe-area-inset-right));top:max(5px,env(safe-area-inset-top));font:600 12px system-ui;background:#050919bb;color:white;padding:2px 5px;border-radius:4px';
 document.body.append(fps);
 let then=performance.now(),frames=0;
 function update(t){
  frames++;
  if(t-then>=1000){
   const inMatch=window.__kd?.S?.phase==='play'&&window.__kd.sceneStatus;
   fps.textContent=(inMatch?__kd.sceneStatus().fps:Math.round(frames*1000/(t-then)))+' FPS';
   then=t;frames=0
  }
  requestAnimationFrame(update)
 }
 fps.textContent='— FPS';requestAnimationFrame(update)
}
