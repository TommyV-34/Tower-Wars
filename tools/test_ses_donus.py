"""python tools/test_ses_donus.py — iOS lifecycle with Chromium audio nodes."""
import json
import socket
import subprocess
import wave

from array import array
from test_aktarim import CLOCK, PHONE, ROOT, START, server, sync_playwright
from test_telefon_olcum import OUT, endpoint

UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 CriOS/131 Mobile Safari/604.1'
# Real decoding, graph and rendering. Only the OS interruptions and promises are fake.
FAKE = """
Object.defineProperty(navigator,'platform',{value:'iPhone'});
const counts=window.counts={refs:[],made:0,closed:0,awaiting:0,hidden:0,starts:[]};
const nativeStart=AudioBufferSourceNode.prototype.start;
AudioBufferSourceNode.prototype.start=function(...args){
 if(document.hidden)counts.hidden++;
 const name=Object.keys(SBUF).find(k=>SBUF[k].includes(this.buffer))||
    (MUS.cache?.buf===this.buffer?'music':loopBed?.buf===this.buffer?'map':'other');
 counts.refs.push([this.context.id,new WeakRef(this)]);
 counts.starts.push([this.context.id,name]);
 return nativeStart.apply(this,args)
};
window.AudioContext=class FakeContext extends AudioContext {
 constructor(){
  super();this.id=++counts.made;counts.refs.push([this.id,new WeakRef(this)]);
  if(counts.hangNext){this.forced='suspended';this.hang=true;counts.hangNext=false}
 }
 get state(){return this.forced||super.state}
 resume(){
  const done=super.resume();
  if(!this.hang)return done;
  this.forced=null;counts.awaiting++;return new Promise(()=>{})
 }
 suspend(){
  if(this.recording){
   this.requested=performance.now()-this.hideAt;
   return new Promise(resolve=>setTimeout(()=>resolve(super.suspend()),180))
  }
  return super.suspend()
 }
 close(){
  this.forced=null;
  return super.close().then(()=>counts.closed++)
 }
};
window.visibility=hidden=>{
 Object.defineProperty(document,'hidden',{configurable:true,value:hidden});
 document.dispatchEvent(new Event('visibilitychange'))
};
"""
READY = """() => AC?.state==='running'&&!soundDirty&&MUS.active?.n.context===AC&&
 fieldLoop?.src.context===AC&&SBUF.launch?.length===3&&!paused"""
INTERRUPT = """mode=>{
 window.before={id:AC.id,track:MUS.active.n.buffer,bed:fieldLoop.src.buffer,
  sample:SBUF.launch[0],turn:S.turnNo};
 if(mode==='running')outputGate.disconnect();
 if(mode==='hang')counts.hangNext=true;
 if(mode==='interrupted'||mode==='suspended'){
  AC.forced=mode;AC.dispatchEvent(new Event('statechange'));
  if(!soundDirty)throw Error('unnoticed '+mode)
 }
 visibility(true);
 before.position=MUS.positions.buz
}"""
CHECK = """shoot=>{
 const nodes=Array.from(voices.keys());
 if(AC.id!==before.id+1||nodes.some(n=>n.context!==AC))throw Error('old graph');
 if(MUS.active.n.buffer!==before.track||fieldLoop.src.buffer!==before.bed||
    SBUF.launch[0]!==before.sample)throw Error('new buffers');
 if(Math.abs(MUS.active.offset-before.position)>.001)throw Error('offset');
 if(nodes.filter(n=>n.loop&&n.buffer===before.track).length!==1||
    nodes.filter(n=>n.loop&&n.buffer===before.bed).length!==1)throw Error('overlap');
 if(GS.gain.value!==.25||GM.gain.value!==.0625)throw Error('volume');
 if(shoot)fire({ang:S.turn?Math.PI-.1:.1,pow:.08});
 const names=counts.starts.filter(([id])=>id===AC.id).map(x=>x[1]);
 if(!names.includes('music')||!names.includes('map')||(shoot&&!names.includes('launch')))
    throw Error(names);
 return names
}"""


def phone(browser, url, errors, init=''):
    page = browser.new_page(**PHONE, user_agent=UA)
    page.on('pageerror', lambda e: errors.append(str(e)) or print('PAGE ERROR', e))
    page.add_init_script(CLOCK + FAKE + init)
    page.goto(url)
    page.wait_for_function("window.__kd && typeof ridgeAudio!=='undefined' && !!document.querySelector('#bot')")
    return page


def battle(page):
    page.evaluate(START, 'buz')
    page.wait_for_function('sceneReady() && sceneCover.hidden')
    page.evaluate("()=>{$('#ingo')?.click();audio();setVol(50,25)}")
    page.wait_for_function(READY)


def cycles(page):
    requests = []
    page.on('request', lambda r: requests.append(r.url) if '.mp3' in r.url else None)
    for i, mode in enumerate(['suspended', 'interrupted', 'running', 'hang'] + ['running']*6):
        page.evaluate(INTERRUPT, mode)
        page.wait_for_timeout(100)
        page.evaluate("visibility(false)")
        assert page.evaluate("paused && soundDirty && AC.id===before.id && S.turnNo===before.turn")
        page.tap('#bmc')
        page.wait_for_function(READY, timeout=9000)
        page.wait_for_function('counts.made-counts.closed===1')
        names = page.evaluate(CHECK, i < 4)
        if i < 4:
            print('A', mode, names)
            page.wait_for_function('S.turnNo>before.turn && !busy()')
    totals = page.evaluate('[counts.made,counts.closed,counts.awaiting,counts.hidden]')
    assert totals == [11,10,1,0], totals
    assert not requests, requests
    cdp = page.context.new_cdp_session(page)
    page.wait_for_timeout(550)
    cdp.send('HeapProfiler.collectGarbage')
    held = page.evaluate('counts.refs.filter(([i,r])=>i!==AC.id&&r.deref()).map(([i,r])=>[i,r.deref().constructor.name])')
    assert not held, held
    cdp.detach()
    print('B 10 returns, created/closed/hung resume/hidden starts', totals, 'mp3 requests', len(requests))
    page.evaluate("""()=>{
     const send=(type,y,target=cv)=>target.dispatchEvent(new PointerEvent(type,
      {bubbles:true,pointerType:'touch',pointerId:7,clientX:390,clientY:y}));
     const n=counts.starts.length;
     send('pointerdown',innerHeight-2);send('pointermove',210);send('pointercancel',190);
     send('pointerdown',innerHeight-3,$('#fire'));send('pointermove',170);
     send('pointercancel',160);$('#fire').click();
     if(drag||tap||flying||counts.starts.length!==n)throw Error('edge gesture')
    }""")


def record_exit(page):
    # Monitor the actual post-compressor output, keeping the fake device open
    # briefly after the suspend request to catch even a delayed sound.
    data = page.evaluate("""async()=>{
     const source=`registerProcessor('capture',class extends AudioWorkletProcessor{
      process(inputs){
       const x=inputs[0][0];
       if(x)this.port.postMessage([currentFrame,x]);
       return true
      }
     })`;
     const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));
     await AC.audioWorklet.addModule(url);URL.revokeObjectURL(url);
     const recorder=new AudioWorkletNode(AC,'capture'),out=[],rate=AC.sampleRate;
     outputGate.connect(recorder);recorder.connect(AC.destination);
     recorder.port.onmessage=({data:[i,x]})=>out.push([i,...x]);
     const delay=ms=>new Promise(r=>setTimeout(r,ms));
     await delay(850);sfx('launch');await delay(100);
     // An already queued impact must also be cancelled before it starts.
     const queued=AC.createBufferSource();queued.buffer=SBUF.launch[0];queued.connect(GS);
     startVoice('launch',queued,AC.currentTime+.035);
     AC.recording=true;AC.hideAt=performance.now();
     const cut=Math.round(AC.currentTime*rate),starts=counts.starts.length;
     visibility(true);sfx('launch');musicTick();ridgeAudio.sync(S.map);
     warningSound(S.map);tone(AC.currentTime,440,330,.1,.5);
     await delay(500);
     const samples=out.flatMap(row=>row.slice(1));
     return {cut:cut-out[0][0],rate,ms:AC.requested,state:AC.state,
      starts:counts.starts.length-starts,hidden:counts.hidden,samples}
    }""")
    raw = data.pop('samples')
    pos, hz = data['cut'], data['rate']
    path = ROOT / '.qa/telefon_olcum/kontrol/ses-cikis.wav'
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), 'wb') as out:
        out.setparams((1, 2, hz, 0, 'NONE', ''))
        out.writeframes(array('h', (int(max(-1, min(1, x))*32767) for x in raw)).tobytes())
    assert pos > hz*.3 and len(raw)-pos > hz*.15, data
    last = max(i for i, x in enumerate(raw) if abs(x) > 1/32767)
    tail = 1000*(last-pos)/hz
    print('C', path.name, data, 'last audible sample ms', round(tail, 1))
    assert 40 < tail < 65 and data['state']=='suspended'
    assert data['starts']==data['hidden']==0
    assert not any(raw[pos+int(.07*hz):])


def remaining_maps(browser, url, errors):
    # Interrupt playback without hiding the page. Each map must reuse its beds.
    for key in ('kul', 'kanyon', 'firtina'):
        page = phone(browser, url, errors)
        page.evaluate(START, key)
        page.wait_for_function('sceneReady() && sceneCover.hidden')
        page.evaluate("()=>{$('#ingo')?.click();audio()}")
        loops = """()=>AC.state==='running' && MUS.cur===S.map &&
            (S.map==='firtina'?Array.from(voices.keys()).filter(n=>n.loop).length>=3:
             fieldLoop?.src.context===AC)"""
        page.wait_for_function(loops)
        page.evaluate("""()=>{
          window.beds=Array.from(voices.keys()).filter(n=>n.loop).map(n=>n.buffer);
          AC.forced='interrupted';AC.dispatchEvent(new Event('statechange'))
        }""")
        assert page.evaluate("!document.hidden && soundDirty && !paused")
        page.touchscreen.tap(402, 174)
        page.wait_for_function(loops)
        assert page.evaluate("""AC.id===2&&beds.every(b=>Array.from(voices.keys())
            .some(n=>n.context===AC&&n.buffer===b))"""), key
        print('visible interruption', key, 'music and beds OK')
        page.close()


def desktop(browser, url, errors):
    page = browser.new_page()
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script(CLOCK)
    page.goto(url)
    page.wait_for_selector('#bot')
    page.mouse.click(8, 220)
    page.wait_for_function("MUS.cur==='menu' && AC.state==='running'")
    page.evaluate("window.previous=AC;dispatchEvent(new Event('pagehide'))")
    page.wait_for_function("AC.state==='suspended'")
    page.evaluate("dispatchEvent(new Event('pageshow'))")
    page.wait_for_function("AC.state==='running'")
    assert page.evaluate('AC===previous&&!iosSound&&!outputGate')
    assert '/ses' not in page.evaluate('audio.toString()')
    assert 'X-Measurement' not in page.content()
    page.close()
    print('desktop original context, no phone logger')


def pause_match(page, solo):
    before = page.evaluate('S')
    page.wait_for_function('!!clockKey && !busy()')
    page.evaluate("""()=>{
      window.timerBefore=clockStart;
      window.oldID=AC.id;
      visibility(true)
    }""")
    page.wait_for_timeout(500)
    assert page.evaluate("paused") == solo
    assert page.evaluate("clockStart===timerBefore && !!$('#bmc')")
    page.evaluate("""()=>{
     const elapsed=performance.now()-energyV.away;
     visibility(false);
     if(Math.abs(clockStart-timerBefore-elapsed)>30)throw Error('timer');
    }""")
    page.tap('#bmc')
    page.wait_for_function("AC.id===oldID+1 && !paused && !soundDirty && AC.state==='running'")
    assert page.evaluate("S") == before


def bot(browser, url, errors):
    page = phone(browser, url, errors)
    page.tap('#bot')
    page.tap('#classicMode')
    page.tap('[data-lv="kolay"]')
    page.wait_for_function("S?.phase==='draft' && S.picker===0")
    page.tap('[data-e]:not([disabled])')
    page.tap('#esec')
    page.wait_for_function("S?.phase==='play' && sceneReady()")
    page.evaluate("$('#ingo')?.click()")
    page.wait_for_function("NET.bot && S.turn===0 && !busy()")
    pause_match(page, True)
    page.evaluate('setVol(0,0)')
    pause_match(page, True)
    assert page.evaluate("muted && !VOL.m && !GS.gain.value && !GM.gain.value && !fieldLoop && !MUS.active")
    print('D bot pause, clock, state and mute OK')
    page.close()


def online(browser, url, errors):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    broker = subprocess.Popen(['node', 'broker.js', str(port)], cwd=ROOT/'tools/broker')
    try:
        init = f"window.KD_MQTT_URLS=['ws://127.0.0.1:{port}/mqtt'];"
        a = phone(browser, url, errors, init)
        a.tap('#friend')
        a.tap('#host')
        code = a.inner_text('.code')
        b = phone(browser, url, errors, init+"localStorage['kd-name']='Ziyaretçi';")
        b.tap('#friend')
        b.fill('#code', code)
        b.tap('#go')
        for page in (a,b):
            page.tap('#ready36')
        for i, school in enumerate(['fire','earth']):
            for page in (a,b):
                page.wait_for_function('n=>NET.log.length===n', arg=i+1)
            p = (a,b)[a.evaluate('S.picker')]
            p.tap(f'[data-e="{school}"]')
            p.tap('#esec')
        for page in (a,b):
            page.wait_for_function("S?.phase==='play' && !busy()")
            page.evaluate("$('#ingo')?.click()")
        pause_match(b, False)
        assert a.evaluate('S') == b.evaluate('S')
        p = (a,b)[a.evaluate('S.turn')]
        p.evaluate("fire({ang:S.turn?Math.PI-.1:.1,pow:.08})")
        for page in (a,b):
            page.wait_for_function("S.turnNo===2 && !busy()")
        assert a.evaluate('S') == b.evaluate('S')
        print('D online unpaused, clock and both states equal after shot')
        a.close()
        b.close()
    finally:
        broker.terminate()
        broker.wait()


def menu_log(browser, errors):
    with endpoint([]) as url:
        api = browser.new_context()
        response = api.request.get(url+'/game.html?olcum=1')
        assert 'X-Measurement' in response.text() and 'return+3s' in response.text()
        token = response.text().split('<base href="/s/')[1].split('/')[0]
        headers = {'Origin':url, 'Content-Type':'application/json', 'X-Measurement':token}
        assert api.request.post(url+'/ses', data={}).status == 403
        assert api.request.post(url+'/ses', data={'events':[]}, headers=headers).status == 400
        assert api.request.post(url+'/ses', data='x'*17000, headers=headers).status == 413
        assert api.request.get(url+'/tools/telefon_ses.js').status == 404
        api.close()
        page = phone(browser, url+'/game.html?fps=1', errors)
        page.touchscreen.tap(6, 230)
        page.wait_for_function("MUS.cur==='menu' && AC.state==='running'")
        page.evaluate("""()=>{
          for(let i=0;i<105;i++)dispatchEvent(new Event('focus'));
          dispatchEvent(new Event('blur'));dispatchEvent(new Event('focus'))
        }""")
        assert page.evaluate("!document.hidden && soundDirty")
        with page.expect_response('**/ses',timeout=8000) as saved:
            page.touchscreen.tap(6, 230)
        assert saved.value.ok
        path = OUT / saved.value.text()
        assert json.loads(path.read_text('utf8'))['seq']==1
        page.wait_for_function("MUS.cur==='menu' && AC.id===2 && AC.state==='running'")
        with page.expect_response('**/ses',timeout=8000) as saved:
            page.evaluate('visibility(true);visibility(false)')
        assert saved.value.ok
        report = json.loads(path.read_text('utf8'))
        events = report['events']
        assert len(events)==100 and report['seq']==2
        assert {'visible','hidden','blur','focus','renew','return+3s','play muzik_menu'} <= {e[1] for e in events}
        assert any(row[-1] is True for row in events)
        assert any(row[-1] is False for row in events)
        print('D menu blur/focus, renew, return+3s OK', path.name, len(events))
        page.close()


def main():
    with server() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chromium')
        errors = []
        page = phone(browser, url, errors)
        battle(page)
        cycles(page)
        record_exit(page)
        page.close()
        remaining_maps(browser, url, errors)
        desktop(browser, url, errors)
        menu_log(browser, errors)
        bot(browser, url, errors)
        online(browser, url, errors)
        assert not errors, errors
        browser.close()


if __name__ == '__main__':
    main()
