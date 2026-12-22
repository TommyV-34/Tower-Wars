"""python tools/test_telefon_olcum.py [URL from Telefonda Ac.bat] [checks webkit chromium]."""
from contextlib import contextmanager
from ipaddress import ip_network
from threading import Thread
import json
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
from telefonda_ac import MAPS, OUT, STEPS, PhoneServer, validate
from oyunu_ac import PORT_FILE

PHONE = dict(viewport=dict(width=844, height=390), is_mobile=True, has_touch=True, device_scale_factor=2)
TEST = OUT / "kontrol"
PROFILE = {"kd-name": "Kontrol", "kd-profile": "1", "kd-plays": "17",
           "kd-career-v1": '{"xp":123,"level":4}', "kd-tut-done": "1"}
STORAGE = "()=>Object.fromEntries(Object.entries(window.localStorage))"


def open_phone(browser, url, name, errors):
    page = browser.new_page(**PHONE)
    page.on("pageerror", lambda e: errors.append(str(e)) or print("PAGEERROR", e))
    page.on("requestfailed", lambda r: print('Request failed', r.url, r.failure) if r.url.endswith('/sonuc') else None)
    page.on("response", lambda r: print("HTTP", r.status, r.url) if r.status>=400 else None)
    page.goto(url + "/game.html?fps=1")
    page.evaluate("v=>{window.localStorage.clear();Object.assign(window.localStorage,v)}", PROFILE)
    page.goto(url + "/game.html?olcum=1")
    page.wait_for_selector("#measureStart:enabled")
    assert page.evaluate(STORAGE)==PROFILE
    page.screenshot(path=TEST / (name+"-start.png"), scale="css")
    return page


def measure(browser, url, name):
    errors = []
    page = open_phone(browser, url, name, errors)
    files = []
    for run in (1, 2):
        page.click("#measureStart")
        start = time.monotonic()
        prev = ""
        while time.monotonic()-start < 1800:
            state = page.evaluate("""() => {
              const el=document.querySelector('#phoneBench');
              return [el.classList.contains('running'),el.dataset.map,el.dataset.step,
                      el.querySelector('h1').textContent,el.dataset.file]
            }""")
            running, key, step, title, filename = state
            if not running:
                assert title=="Bitti, telefonu bırakabilirsin", page.locator("#phoneBench").inner_text()
                break
            if prev != (key, step):
                print(name,run,key,step,round(time.monotonic()-start,1))
                prev = key, step
                if run==1 and key=='kul' and step=='idle':
                    page.screenshot(path=TEST/(name+"-play.png"), scale="css")
            page.wait_for_timeout(850)
        else:
            raise AssertionError("Ölçüm tamamlanmadı")
        assert page.evaluate(STORAGE)==PROFILE
        assert filename not in files and Path(filename).name==filename
        files.append(filename)
        report=json.loads((OUT/filename).read_text("utf8"))
        assert report["complete"] and report["device"]["run"]==run
        assert [m['map'] for m in report['maps']]==list(MAPS)
        for m in report['maps']:
            assert not m["errors"], m["errors"]
            assert m["loadMs"]>0 and m["downloadMB"]>=0
            assert m["sections"][1]["durationMs"]>=8000
            assert all(r['frames']>0 for r in m['sections'][1:])
            assert [r["name"] for r in m["sections"]]==list(STEPS)
            if name=='chromium':
                assert m['audio']['state']=='running' and m['audio']['launches']==14, m['audio']
            validate({k:v for k,v in m.items() if k not in ('loadMs','downloadMB')} | {"action":"map"})
        assert not errors,errors
        print("PASS",name,run,filename,"profile unchanged",flush=True)
        page.screenshot(path=TEST/(name+"-end.png"), scale="css")
    page.close()


def panel_lifetime(browser):
    with PhoneServer(("127.0.0.1",0),ip_network("127.0.0.0/8")) as site:
        Thread(target=site.serve_forever,daemon=True).start()
        try:
            tab=browser.new_page(viewport=dict(width=1260,height=920))
            tab.goto("http://"+site.host+"/")
            tab.wait_for_function("watch.readyState===1")
            assert site.panels==1 and site.deadline is None
            assert tab.locator('a').get_attribute('href')==site.link
            tab.screenshot(path=TEST/"pano.png")
            tab.reload()
            tab.wait_for_function("watch.readyState===1")
            other=browser.new_page()
            other.bring_to_front()
            tab.wait_for_timeout(6000)
            assert site.panels==1 and site.deadline is None
            tab.close()
            time.sleep(7)
            assert site.panels==0 and site.deadline is not None and site.deadline<time.monotonic()
            other.close()
            print('QR reload, background and closure OK')
        finally:
            site.shutdown()


def checks(browser, url):
    panel_lifetime(browser)
    api = browser.new_context().request
    for path, status in [('/',200),('/game.html',200),('/img/armalar.webp',200),
                         ('/tools/oyunu_ac.py',404),('/Firtina/duello/kur.py',404),
                         ('/AGENTS.md',404),('/.git/config',404),('/.qa/son_testler.json',404)]:
        r = api.get(url+path)
        print(path, r.status)
        assert r.status==status
        if path=='/':
            assert '<svg' in r.text() and url+'/game.html?olcum=1' in r.text()
    assert api.post(url+'/sonuc',data={}).status==403
    errors=[]
    page=open_phone(browser,url,"stop",errors)
    page.set_viewport_size(dict(width=390,height=844))
    assert page.get_by_text("Telefonu yatay çevir").is_visible()
    page.screenshot(path=TEST/"portrait.png",scale="css")
    page.set_viewport_size(PHONE["viewport"])
    token=page.evaluate("new URL(document.baseURI).pathname.split('/')[2]")
    headers={"Origin":url,"Content-Type":"application/json","X-Measurement":token}
    assert api.post(url+'/sonuc',data='{"other":true}',headers=headers).status==400
    assert api.post(url+'/sonuc',data='x'*17000,headers=headers).status==413
    page.click('#playNormal')
    page.wait_for_selector('#phoneFps')
    page.wait_for_selector('#bot')
    assert page.locator('#measureStart').count()==0
    page.screenshot(path=TEST/"normal.png", scale="css")
    page.goto(f"http://127.0.0.1:{int(PORT_FILE.read_text())}/game.html?olcum=1")
    page.wait_for_function("window.__kd && __kd.sceneStatus!==undefined")
    assert page.locator('#measureStart,#phoneFps,#phoneBench').count()==0
    print('LOCAL OK, validation OK')
    page.close()
    page=open_phone(browser,url,"stop",errors)
    paths=[]
    page.on("requestfailed", lambda r: print('Request failed', r.url, r.failure) if r.url.endswith('/sonuc') else None)
    page.on("response",lambda r: paths.append(r.text()) if r.url.endswith('/sonuc') and r.ok else None)
    page.click("#measureStart")
    page.wait_for_function("document.querySelector('#phoneBench').dataset.map==='buz'",timeout=480000)
    assert page.evaluate(STORAGE)==PROFILE
    page.close()
    time.sleep(1)
    report=json.loads((OUT/paths[0]).read_text("utf8"))
    assert not report["complete"] and report["maps"][0]["status"]=="complete"
    assert not errors, errors
    print("INTERRUPT PASS",paths[0])


@contextmanager
def endpoint(options):
    if options and options[0].startswith("http://"):
        yield "http://"+urlsplit(options.pop(0)).netloc
        return
    # Same server as the launcher, without depending on a desktop tab for CI.
    with PhoneServer(("127.0.0.1",0),ip_network("127.0.0.0/8")) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield "http://"+server.host
        finally:
            server.shutdown()


if __name__=="__main__":
    options=sys.argv[1:]
    TEST.mkdir(parents=True,exist_ok=True)
    with endpoint(options) as url, sync_playwright() as pw:
        for name in options or ["checks","webkit","chromium"]:
            browser=pw.webkit.launch() if name=="webkit" else pw.chromium.launch(channel="chromium")
            if name=="checks":
                checks(browser,url)
            else:
                measure(browser,url,name)
            browser.close()
