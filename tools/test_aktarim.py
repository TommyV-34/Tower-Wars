"""Yerel sahne, seri ve çarpışma kontrolleri. python tools/test_aktarim.py"""
import contextlib
import http.server
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
MAPS = ('firtina', 'kul', 'buz', 'kanyon')
PHONE = dict(viewport=dict(width=844, height=390), has_touch=True, is_mobile=True, device_scale_factor=2)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, *args):
        pass


@contextlib.contextmanager
def server():
    class LocalServer(http.server.ThreadingHTTPServer):
        request_queue_size = 128
    with LocalServer(('127.0.0.1', 0), Handler) as srv:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            yield f'http://127.0.0.1:{srv.server_port}/game.html'
        finally:
            srv.shutdown()


# A fixed display clock drives the same frame, fire, simulation and commit path.
# No wall-clock waiting or synthetic hit records. Check both towers on every frame.
CLOCK = """
localStorage['kd-name']='Faik';
for(const k of ['gold','live','pup','mystery','core','draft'])localStorage['kd-fm-'+k]='1';

"""
START = """map=>{
 const seed=Array.from({length:200},(_,i)=>i+1).find(i=>newSeries(i,['A','B']).map===map);
 commit({t:'init',seed,names:['Faik','Berra']});
 for(const el of ['fire','earth'])commit({t:'el',p:S.picker,el});
 $('#ingo')?.click()
}"""
DISASTERS = """kill=>{
 cancelAnimationFrame(energyV.raf);
 const oldQueue=queueV;queueV=()=>{};
 const check=(ok,msg)=>{if(!ok)throw Error(S.map+' '+S.turnNo+' '+msg)};
 const hp=d=>d.P.map(p=>p.castle),log=[];
 const play=cue,bolt=ridgeAudio.thunderclap;
 let sounds=[];
 // Observe the same calls that schedule the recorded impacts. The second
 // shore uses Web Audio's exact 77 ms delay, independent of display rate.
 cue=(map,key,...args)=>{
  if(disaster&&/^(block|surf)/.test(key))sounds.push([disaster.contacts.slice(),args[2]?.delay||0]);
  return play(map,key,...args)
 };
 ridgeAudio.thunderclap=(hit,...args)=>{
  if(disaster&&hit)sounds.push([disaster.contacts.slice(),0]);
  return bolt(hit,...args)
 };
 const step=()=>{if(FM.cur)fmClose();frame(T0+50)};
 if(kill){S.turnNo=14;S.P[0].castle=2}
 for(let n=kill?14:1;n<=(kill?14:20);n++){
  const before=hp(S);
  check(!busy()&&S.phase==='play'&&S.turnNo===n,'not ready');
  fire({ang:S.turn?Math.PI-.1:.1,pow:.08});
  check(flying,'no shot');
  let limit=400;
  while(flying&&limit-->0)step();
  check(limit>0&&S.turnNo===n+1,'flight');
  const expected=[14,17,20].includes(n);
  check(!!disaster===expected,'schedule');
  if(!expected){check(!S.liveHit,'unexpected damage');continue}
  const e=disaster,after=hp(S),timer=clockStart;
  check(e.view.phase==='play'&&e.post.liveHit.n===n+1,'snapshot');
  const stamps=[null,null];sounds=[];
  limit=320;
  while(disaster&&limit-->0){
   check(!triumph&&!$('#ov.on')&&busy()&&!$('#fire.on'),'early overlay or input');
   check(clockStart===timer,'timer advanced');
   check(!BOT.aiming,'bot moved');
   const age=trialV?.t??eruptionV?.age??surgeV?.age??riftEvent?.age??-10;
   const times={kul:[1.97,2.14],firtina:[1.84,1.84],buz:[2.10,2.177],kanyon:[2.05,2.05]}[S.map];
   for(const s of [0,1]){
    const hit=age>=times[s],want=hit?after[s]:before[s];
    check(e.contacts[s]===hit&&D().P[s].castle===want,'impact '+s+' '+age+' '+JSON.stringify([e.contacts,hp(D()),want]));
    check(+document.querySelector('[data-s="'+s+'"] strong').firstChild.data===want,'HUD');
    if(hit&&stamps[s]===null){
     check(floats.some(f=>f.dmg&&f.wall===s&&f.amount===before[s]-want),'damage number');
     stamps[s]=+age.toFixed(3)
    }
   }
   step()
  }
  check(limit>0&&stamps.every(x=>x!==null)&&!busy(),'event end');
  check(hp(D()).join()===after.join(),'final hp');
  const stagger=S.map==='kul'||S.map==='buz';
  check(sounds.length===(stagger?2:1)&&sounds[0][0][0],'audio '+JSON.stringify(sounds));
  if(S.map==='kul')check(!sounds[0][0][1]&&sounds[1][0][1],'second rock');
  else if(S.map==='buz')check(sounds[1][1]===.077,'second shore');
  else check(sounds[0][0][1],'simultaneous impact');
  log.push({n,before,after,stamps})
 }
 if(kill)check(S.phase==='shop'&&S.P[0].castle===0&&overDelay>performance.now(),'collapse');
 cue=play;ridgeAudio.thunderclap=bolt;queueV=oldQueue;queueV();return log
}"""
# Full series use calculated shot events, as sent by the shooting client.
# Accelerate only the wait between shots. A separate test covers every flight frame.
SERIES = """async ([map,bot])=>{
 const ready=async()=>{while(sceneLoading||!sceneCover.hidden)await new Promise(requestAnimationFrame);check(sceneReady(),"scene")};
 const result=[];
 const check=(ok,m)=>{if(!ok)throw Error(map+' '+S.round+' '+S.turnNo+' '+m)};
 const schools=['fire','water','earth','air'];
 BOT.lvl='zor';
 const pick=i=>{for(let j=0;j<2;j++){const p=S.picker;commit({t:'el',p,el:schools[(i+p)%4]})}};
 for(let i=0;i<4;i++){
  NET.bot=bot;BOT.busy=false;
  const seed=Array.from({length:200},(_,j)=>j+1).find(n=>newSeries(n,['A','B']).map===map);
  commit({t:'init',seed,names:['Faik',bot?'Bot':'Berra']});pick(i);await ready();
  check(S.phase==='play'&&S.map===map&&!sceneLoading,'start');
  render(S,T0/1000,.02,.02);$('#ingo')?.click();
  let count=0;
  for(;S.phase==='play'&&count<80;count++){
   const p=S.turn;
   let a;
   if(p&&bot)a=botShot(S);
   else{
    let best=-Infinity;
    for(const w of ['boulder',...EL[S.el[p]].wp.filter(w=>S.P[p].ammo[w])]){
     for(let u=0;u<10;u++)for(let v=0;v<7;v++){
      const t=WP[w].straight?-.28+.05*u:.22+.11*u,ang=p?Math.PI-t:t,pow=.52+.08*v;
      const events=botRun(S,p,w,ang,pow).ev;
      const val=events.reduce((z,e)=>z+((e.s!==p?1:-1)*(e.d||0)*(e.k==='obs'?.1:1)),0);
      if(val>best){best=val;a={w,ang,pow}}
     }
    }
   }
   const sim=botRun(S,p,a.w,a.ang,a.pow,a.redir);
   check(sim.done,'simulation');commit({t:'shot',p,...a,out:sim.ev},true);
   for(let n=0;disaster&&n<180;n++)render(D(),T0/1000,.05,.05);
   check(!disaster,'disaster stuck')
  }
  check(S.phase==='shop','shop');
  const winner=S.rw;
  for(const p of [0,1])commit({t:'ready',p});
  check(S.phase==='mapchoice','map choice');
  commit({t:'mapchoice',p:S.loser,c:'el'});pick(i);await ready();
  check(S.phase==='play'&&S.round===2&&S.map!==map,'round 2');
  result.push([schools[i],count,winner,S.map]);
  NET.bot=false
 }
 return result
}"""


def open_game(browser, url, errors):
    page = browser.new_page(**PHONE)
    page.on('pageerror', lambda e: errors.append(e.stack))
    page.add_init_script(CLOCK)
    page.goto(url)
    return page


def start(page, key):
    page.evaluate(START, key)
    page.wait_for_function('!sceneLoading && sceneCover.hidden')
    assert page.evaluate('sceneReady()'), key


if __name__ == '__main__':
    with server() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chromium')
        errors = []
        for key in MAPS:
            for kill in [False, True]:
                if 'series' in sys.argv:
                    continue
                pg = open_game(browser, url, errors)
                start(pg, key)
                print('B', key, pg.evaluate(DISASTERS, kill), flush=True)
                pg.close()
                assert not errors, errors
            if 'events' not in sys.argv:
                for bot in [False, True]:
                    pg = open_game(browser, url, errors)
                    start(pg, key)
                    print('A', key, 'bot' if bot else 'local', pg.evaluate(SERIES, [key, bot]), flush=True)
                    pg.close()
                    assert not errors, errors
        browser.close()
        print('PASS', errors)
