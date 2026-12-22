from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,time,os
base=Path(__file__).resolve().parents[1]
out=base/'kontrol'/'akis'/'test'
out.mkdir(exist_ok=True,parents=True)
url=(base/'Duello.html').as_uri()
def pageFor(b,w=844,h=390,scale=1):
    page=b.new_page(viewport={'width':w,'height':h},device_scale_factor=scale,has_touch=True,is_mobile=True)
    page.set_default_timeout(6500)
    page.on("pageerror",lambda e:print('ERR',str(e)[:190],(e.stack or '')[:240],flush=True))
    page.on("console",lambda e:print(e.text[:185],flush=True) if e.type=='error' else None)
    page.goto(url,wait_until="domcontentloaded")
    page.wait_for_selector('#enterValley:enabled',timeout=18000)
    return page
def start(p,el='fire',mode='local'):
    p.tap('[data-school='+el+']')
    p.tap('#enterValley')
    p.wait_for_function("window.__kd.S?.phase==='play'")
    p.wait_for_timeout(550)
def snap(p,name):
    p.screenshot(path=out/(name+'.jpg'),quality=95)
def aim(p):
    r=p.locator('#cv').bounding_box()
    x,y=r['x']+r['width']*.57,r['y']+r['height']*.5
    m=p.mouse;m.move(x,y);m.down();m.move(x-125,y+85,steps=7);m.up()
if __name__=='__main__':
 with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chromium')
    p=pageFor(b,*([int(k) for k in sys.argv[1:]] or [844,390]))
    snap(p,'giris');start(p)
    snap(p,'ilk')
    print(p.evaluate("()=>[__kd.S.turn,__kd.S.wind,__kd.S.el,__kd.S.pups,__kd.S.cores]"))
    aim(p);p.wait_for_timeout(180);snap(p,'nisan')
    print(p.evaluate("[__kd.aimSet,document.querySelector('#fire').disabled]"))
    p.tap('#fire');p.wait_for_timeout(370);snap(p,'ucus');p.wait_for_timeout(2800)
    print(p.evaluate("[__kd.S.turnNo,__kd.S.phase]"))
    snap(p,'ikinci')
    b.close()
