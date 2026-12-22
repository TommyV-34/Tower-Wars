"""Capture the real master and the two game canvases without HUD."""
import base64,json,sys,subprocess as sp,io
from pathlib import Path
import imageio_ffmpeg as ff
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
out=base/'kontrol/dortlu'
maps=['firtina','kul','buz','kanyon']
ffmpeg=[ff.get_ffmpeg_exe(),'-v','error','-y']
inject="""window.qa={
 state:()=>[trialV?.t??eruptionV?.age??surgeV?.age??riftEvent?.age??null,tempest.fallback,QUAL.lv],
 init(){QUAL.lv=2;QUAL.auto=false;resize();S.turnNo=14;bar()},
 step(n){
  for(let i=0;i<n;i++)frame(T0+1000/30);
  return this.state()
 },
 picture(){
  const cv2=this.cv??=Object.assign(document.createElement('canvas'),{width:1280,height:720});
  const ctx=cv2.getContext('2d'),m=new DOMMatrix(world.style.transform==='none'?'':world.style.transform);
  ctx.setTransform(m.a,m.b,m.c,m.d,m.e*1280/world.clientWidth,m.f*720/world.clientHeight);
  ctx.drawImage(world,0,0,1280,720);ctx.resetTransform();ctx.drawImage(cv,0,0,1280,720);
  return cv2.toDataURL('image/jpeg',.96).split(',')[1]
 },
 async record(){
  const dst=AC.createMediaStreamDestination();master.connect(dst);
  const rec=new MediaRecorder(dst.stream,{mimeType:'audio/webm;codecs=opus',audioBitsPerSecond:192000});
  const data=[];rec.ondataavailable=e=>data.push(e.data);
  const done=new Promise(ok=>rec.onstop=ok);rec.start();
  let begin=AC.currentTime;
  S.turnNo=14;let triggered=false;
  while(AC.currentTime-begin<10.6){
   if(!triggered&&AC.currentTime-begin>=4){S.turnNo=15;triggered=true}
   await new Promise(requestAnimationFrame)
  }
  rec.stop();await done;master.disconnect(dst);
  const f=new FileReader(),read=new Promise(ok=>f.onload=()=>ok(f.result.split(',')[1]));
  f.readAsDataURL(new Blob(data));return read
 }
};bootValley();"""
def run(b,key,version,record=False):
 src=(out/'once/Duello.html' if version=='once' else base/'Duello.html').read_text('utf8')
 src=src.replace('bootValley();',inject)
 if not record:
  src=src.replace('function queueV(){','function queueV(){if(gate.hidden)return;').replace('preserveDrawingBuffer:false','preserveDrawingBuffer:true')
 p=b.new_page(viewport={'width':1280,'height':720})
 p.add_init_script('let randQa=758;Math.random=()=>((randQa=(Math.imul(randQa,1664525)+1013904223)>>>0)/4294967296)')
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('console',lambda m:print(m.text[:250],flush=True) if m.type in ['warning','error'] and not any(t in m.text for t in ['readback','GPU stall']) else None)
 p.route('https://efekt.test/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'))
 p.goto('https://efekt.test/#'+key)
 p.wait_for_selector('#enterValley:enabled',timeout=20000)
 p.click('#enterValley')
 p.wait_for_function("__kd.MUS.cur==='"+key+"'&&__kd.soundState==='running'")
 if record:
  (out/(key+'.webm')).write_bytes(base64.b64decode(p.evaluate('qa.record()')))
  assert not errors,errors
  print(key,'sound',p.evaluate('qa.state()'),flush=True)
  p.close();return
 p.evaluate('qa.init();qa.step(90)')
 movie=version=='sonra'
 if movie:
  proc=sp.Popen(ffmpeg+['-f','mjpeg','-r','30','-i','pipe:0','-ss','3','-i',str(out/(key+'.webm')),'-t','7.5','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-af','afade=t=in:d=0.12,afade=t=out:st=7.28:d=0.2','-c:a','aac','-b:a','192k','-ar','48000',str(out/(key+'.mp4'))],stdin=sp.PIPE)
 steps=[1,30,57,74,87,95,103,114,142,200,225]
 last=0
 try:
  for j in (range(1,226) if movie else steps):
   if last==30:p.evaluate('__kd.S.turnNo=15')
   state=p.evaluate('n=>qa.step(n)',j-last);last=j
   assert not errors and state[1]==False,(errors,state)
   data=base64.b64decode(p.evaluate('qa.picture()'))
   if movie:proc.stdin.write(data)
   if j in steps:(out/version/(key+str(j)+'.jpg')).write_bytes(data)
 finally:
  if movie:
   proc.stdin.close();assert proc.wait()==0
  p.close()
 print(key,version,flush=True)
 if movie:
  from test_hareket import check
  check(out/(key+'.mp4'))
def compare():
 for key in maps:
  mse=[]
  for old in (out/'once').glob(key+'*.jpg'):
   new=out/'sonra'/old.name
   a,b=[np.asarray(Image.open(z),dtype=float) for z in (old,new)]
   mse.append(np.mean(abs(a-b)))
  print(key,'mean absolute error',np.round([np.mean(mse),max(mse)],3),flush=True)
 combine()
def combine():
 files=[arg for key in maps for arg in ('-i',str(out/(key+'.mp4')))]
 sp.run(ffmpeg+files+['-filter_complex',''.join(f'[{j}:v][{j}:a]' for j in range(4))+'concat=n=4:v=1:a=1[v][a]','-map','[v]','-map','[a]','-c:v','libx264','-crf','16','-preset','fast','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out/'Dort-Harita.mp4')],check=True)
if __name__=='__main__':
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chromium')
  for mode in sys.argv[1:] or ['ses','once','sonra','birles']:
   if mode=='hareket':
    original=out
    out=base/'kontrol'/'kesit'
    (out/'sonra').mkdir(parents=True,exist_ok=True)
    try:
     for key in maps:
      run(b,key,'ses',True)
      run(b,key,'sonra')
     combine()
    finally:
     out=original
    continue
   if mode=='birles':compare();continue
   for key in maps:run(b,key,mode,mode=='ses')
  b.close()
