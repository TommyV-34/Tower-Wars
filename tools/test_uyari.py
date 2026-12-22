"""Observe the actual warning sources and record warning + launch at game gain."""
import base64
import subprocess
import wave

import imageio_ffmpeg
import numpy as np
from test_aktarim import ROOT, CLOCK, START, PHONE, server, sync_playwright

OUT = ROOT / "Firtina/kontrol/uyari"
EXPECTED = {
    "kul": ["sky_kul1.mp3"],
    "buz": ["sky_buz1.mp3"],
    "kanyon": ["catirti.mp3", "dokuntu.mp3"],
    "firtina": ["strike4.mp3"],
}

# Identify the files actually decoded and played, not just the cue names.
TRACK = """
const rawFiles=new WeakMap();window.decodedFiles=new WeakMap();
const readBody=Response.prototype.arrayBuffer;
Response.prototype.arrayBuffer=async function(){
 const data=await readBody.call(this);
 rawFiles.set(data,this.url.split('/').pop());return data
};
const decode=AudioContext.prototype.decodeAudioData;
AudioContext.prototype.decodeAudioData=function(data,ok,no){
 const file=rawFiles.get(data);
 return decode.call(this,data,b=>{decodedFiles.set(b,file);ok(b)},no)
};
"""
RECORD = """async () => {
 // Let the game's own simulation, turn change and diffShow issue the warning.
 const check=(v,msg)=>{if(!v)throw Error(S.map+' '+msg)};
 const wait=ms=>new Promise(r=>setTimeout(r,ms));
 const stream=AC.createMediaStreamDestination(),chunks=[];
 // Keep the stream clock running even between disconnected sources.
 const silence=AC.createGain();silence.gain.value=0;GS.connect(silence);silence.connect(stream);
 const mic=new MediaRecorder(stream.stream,{mimeType:'audio/webm;codecs=opus',audioBitsPerSecond:160000});
 mic.ondataavailable=e=>chunks.push(e.data);
 const done=new Promise(resolve=>mic.onstop=resolve);
 const connect=AudioNode.prototype.connect,play=AudioBufferSourceNode.prototype.start;
 const stop=AudioBufferSourceNode.prototype.stop,ends=new Set();
 const warn=warningSound,effect=sfx,osc=tone;
 const parts=[],events=[],old=[],launches=[],pulses=[];
 let capture='',warnTime,shotTime;
 AudioNode.prototype.connect=function(dest,...args){
  // Copy only the two effects at their normal levels, before the master bus.
  if(capture&&dest===GS)connect.call(this,stream);
  return connect.call(this,dest,...args)
 };
 AudioBufferSourceNode.prototype.start=function(...args){
  const name=decodedFiles.get(this.buffer);
  if(name==='live_warn.mp3')old.push(name);
  if(capture==='warn'){parts.push([S.turnNo,name]);ends.add(this)}
  if(capture==='shot')launches.push(name);
  return play.apply(this,args)
 };
 AudioBufferSourceNode.prototype.stop=function(at){
  if(ends.delete(this))check(at-warnTime<=1.5,'scheduled end '+(at-warnTime));
  return stop.call(this,at)
 };
 tone=(...args)=>{
  if(args[1]===156&&args[2]===68)pulses.push(S.turnNo);
  if(capture==='warn'||(args[1]===293&&args[2]===278)||(args[1]===220&&args[2]===210))old.push(args[1]);
  return osc(...args)
 };
 sfx=(key,...args)=>{
  if(key==='live_warn')old.push(key);
  if(key==='launch'&&warnTime){capture='shot';shotTime=AC.currentTime}
  effect(key,...args);capture=''
 };
 warningSound=map=>{
  check(bq.some(b=>b.txt===LIVE[map].w),'missing banner');
  events.push(S.turnNo);
  if(!warnTime)warnTime=AC.currentTime;
  capture='warn';warn(map);capture=''
 };
 cancelAnimationFrame(energyV.raf);
 queueV=()=>{};
 const step=()=>frame(T0+50);
 const shoot=()=>fire({ang:S.turn?Math.PI-.1:.1,pow:.08});
 S.turnNo=13;shown=clone(S);shoot();
 for(let i=0;i<400&&flying;i++)step();
 check(S.turnNo===14&&!busy()&&events.length===1,'13th shot: '+events);
 diffShow(clone(S));diffShow(S);
 check(!pulses.length,'pulse at full HP');
 MUS.nextBeat=0;tensionPulse();
 check(!MUS.nextBeat,'disaster pulse');
 await wait(1600);
 check(!warningVoices.size,'warning longer than 1.5s');
 // Record a subsequent warning and a real launch without overlapping other audio.
 const show=(n,shots=1)=>{
  S=clone(S);S.turnNo=n;S.shotsLeft=shots;diffShow(S);diffShow(clone(S))
 };
 show(15);show(16);show(17,2);
 check(events.length===1,'unexpected intermediate warning');
 bq.length=0;
 mic.start();await wait(250);
 warnTime=null;show(17);
 await wait(1900);
 check(!warningVoices.size,'warning did not stop');
 shoot();check(!!flying,'missing launch');
 await wait(1150);
 mic.stop();await done;
 flying=null;
 show(18);show(19);
 const before=parts.length;
 setVol(0,100);bq.length=0;show(20);
 check(parts.length===before&&warningVoices.size===0,'muted warning');
 setVol(100,100);
 check(!ends.size,'missing scheduled stop');
 check(!pulses.length,'warning triggered pulse');
 check(!!MUS.active&&MUS.cur===S.map,'music not active');
 for(const hp of [51,50,49]){
  S.P[0].cmax=200;S.P[0].castle=hp;
  MUS.nextBeat=0;const count=pulses.length;tensionPulse();
  check(pulses.length-count===(hp<=50?1:0),'pulse threshold '+hp)
 }
 const data=await new Promise(resolve=>{
  const r=new FileReader();r.onload=()=>resolve(r.result.split(',')[1]);
  r.readAsDataURL(new Blob(chunks))
 });
 return {events,parts,launches,old,data,gap:shotTime-warnTime}
}"""


def save_audio(key, data, gap):
    sr = 48000
    pcm = subprocess.check_output([
        imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", "pipe:0",
        "-ac", "2", "-ar", str(sr), "-f", "s16le", "pipe:1"
    ], input=base64.b64decode(data))
    x = np.frombuffer(pcm, "<i2").reshape(-1, 2).astype(float) / 32768
    # Take the middle of the quiet gap between the two sounds.
    split = int((gap-.15)*sr)
    warning, shot = x[:split], x[split:]
    def loudest(a):
        blocks = a[:len(a)//4800*4800].reshape(-1, 9600)
        return np.sqrt(np.mean(blocks**2, axis=1).max())
    delta = 20*np.log10(loudest(warning)/loudest(shot))
    active = np.flatnonzero(abs(warning).max(axis=1) > .0005)
    seconds = (active[-1]-active[0])/sr
    assert .2 < seconds <= 1.5 and delta < -6, (seconds, delta)
    with wave.open(str(OUT / (key+".wav")), "wb") as f:
        f.setparams((2, 2, sr, 0, "NONE", ""))
        f.writeframes(pcm)
    print(key, "audible %.2fs, %.1f dB versus launch" % (seconds, delta))


def check_map(browser, url, key, files):
    pg = browser.new_page(**PHONE)
    errors, legacy = [], []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("request", lambda r: legacy.append(r.url) if "live_warn" in r.url else None)
    pg.add_init_script(CLOCK + TRACK)
    pg.goto(url)
    pg.evaluate(START, key)
    pg.wait_for_function("sceneReady() && sceneCover.hidden")
    pg.evaluate("() => {document.querySelector('#ingo')?.click();audio()}")
    pg.wait_for_function("""() => AC?.state==='running' && MUS.cur===S.map && SBUF.launch?.length===3 &&
     (S.map==='firtina'?!!ridgeAudio.strike.distant():S.map==='kanyon'?
      SBUF.catirti?.length&&SBUF.dokuntu?.length:SBUF['sky_'+S.map]?.length)""")
    result = pg.evaluate(RECORD)
    print(key, result["events"], result["parts"], result["launches"], result["old"], errors)
    assert result["events"] == [14, 17, 20]
    assert result["parts"] == [[n, f] for n in (14, 17) for f in files]
    assert len(result["launches"]) == 1 and result["launches"][0].startswith("launch")
    assert not errors and not legacy and not result["old"]
    save_audio(key, result["data"], result["gap"])
    pg.close()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with server() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chromium")
        for key, files in EXPECTED.items():
            check_map(browser, url, key, files)
        browser.close()
    print("UYARI OK")
