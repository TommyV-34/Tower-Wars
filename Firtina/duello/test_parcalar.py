"""Exercise the packaged range's fragment and core handling."""
from bak import pageFor, start, sync_playwright

check = """() => {
 const results=[];
 function expect(ok,why){if(!ok)throw Error(why)}
 for(const [el,w,n] of [['earth','spark',3],['water','spikes',3],['fire','lava',5]]){
  for(const delay of [0,10]){
   const d=openRange(el,'air'),[a,b]=d.cores;
   const sim=makeSim(d,0,w,.42,.55);
   // Wait for real fragments. Keep cores outside the launch arc until then.
   for(const c of d.cores)Object.assign(c,{x:-500,y:-500});
   while(!sim.done && sim.ps.filter(p=>p.live).length<n)simStep(sim);
   const parts=sim.ps.filter(p=>p.live);
   expect(parts.length===n,w+' split');
   // Separate paths so two different pieces cross two distinct cores.
   parts.forEach((p,i)=>Object.assign(p,{x:860,y:300+i*90,vx:600,vy:0}));
   const first=delay?1:0,other=1-first;
   Object.assign(a,{x:870,y:parts[first].y});
   Object.assign(b,{x:870+delay*10,y:parts[other].y});
   const untouched=JSON.stringify(b);
   simStep(sim);
   expect(parts[first].react===sim.rkey && !sim.reacted,w+' first pickup before impact');
   const touching=()=>Math.hypot(parts[other].x-b.x,parts[other].y-b.y)<sim.coreR+parts[other].hr;
   expect(touching()===(delay===0),w+' contact timing');
   for(let i=0;i<delay;i++)simStep(sim);
   expect(touching() && !sim.reacted,w+' second crossing before impact');
   while(!sim.done)simStep(sim);
   expect(parts.every((p,i)=>i===first||!p.react),w+' another piece charged');
   expect(sim.cored.size===1 && sim.cored.has(a.id),w+' wrong core');
   for(const list of [sim.ev,sim.fx]){
    expect(list.filter(e=>e.k==='fuse').length===1,w+' duplicate contact');
    expect(list.filter(e=>e.k==='react').length===1,w+' reaction count');
   }
   applyEvents(d,0,sim.ev);
   expect(!a.on && b.on && JSON.stringify(b)===untouched,w+' second core changed');
   const next=makeSim(d,0,w,.42,.55);
   Object.assign(next.ps[0],{x:b.x-10,y:b.y,vx:600,vy:0});
   simStep(next);
   expect(next.cored.has(b.id),w+' next shot blocked');
   results.push(w+' '+(delay?'later':'same step'));
  }
 }
 const d=openRange('earth','air'),sim=makeSim(d,0,'spark',.42,.55);
 Object.assign(d.cores[0],{x:sim.ps[0].x+10,y:sim.ps[0].y});
 while(!sim.done && sim.ps.length<4)simStep(sim);
 expect(sim.ps.length===4 && sim.ps.every(p=>p.react==='sand'),'pre-split inheritance');
 return results.concat('pre-split inheritance')
}"""

with sync_playwright() as pw:
    for browser,opts in [(pw.chromium,dict(channel='chromium')),(pw.webkit,{})]:
        b=browser.launch(**opts)
        p=pageFor(b)
        start(p)
        print(browser.name,p.evaluate(check),flush=True)
        b.close()
