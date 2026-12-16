"""Sprint 3.5 için yerel telefon, Hızlı Düello ve iki tarayıcıyla rövanş testleri.

Depo kökünden python tools/test_sprint35.py [--webkit] çalıştırılır.
"""
import json
from pathlib import Path
import socket
import subprocess
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            # Sayfa yenilenirken tarayıcı eski ekranın indirmelerini iptal eder.
            return


def map_checks(page):
    page.evaluate("""()=>{
      const {apply}=__kd;
      for(const choice of ['random','kul','kanyon','firtina','buz']){
        let d=apply(null,{t:'init',seed:45,quickMap:choice,names:['A','B']});
        for(let i=0;i<64;i++){
          const old=d.map;
          for(const el of ['water','earth'])d=apply(d,{t:'el',p:d.picker,el});
          d=apply(d,{t:'shot',p:d.turn,w:'boulder',out:[{k:'hit',s:1-d.turn,d:400}]});
          if(d.phase!=='over'||d.round!==1)throw Error('Hızlı maç uzadı');
          const a={t:'rematch',seed:i,p:0}, next=apply(d,a);
          if(JSON.stringify(next)!==JSON.stringify(apply(d,a)))throw Error('Farklı durum');
          if(choice==='random'?next.map===old:next.map!==choice)throw Error('Yanlış harita');
          d=next
        }
      }
    }""")


def enter_arena(page):
    if page.is_visible("#skipVista"):
        page.tap("#skipVista")
    if page.is_visible("#ingo"):
        page.tap("#ingo")


def local_match(page, url):
    page.add_init_script("localStorage['kd-name']='Faik'")
    page.goto(url)
    map_checks(page)
    page.tap("#bot")
    page.tap("#quickMode")
    assert page.input_value("#menuMap") == "random"
    page.select_option("#menuMap", "buz")
    assert page.input_value("#menuMap") == "buz"
    page.tap("#back")
    page.tap("#quickMode")
    assert page.input_value("#menuMap") == "random"
    page.select_option("#menuMap", "buz")
    page.tap("[data-lv=kolay]")
    assert page.evaluate("__kd.S.map==='buz' && __kd.S.quickMap==='buz' && !!__kd.NET.bot")
    page.reload()
    page.tap("#bot")
    page.tap("#classicMode")
    assert not page.is_visible("#menuMap")
    page.tap("#back")
    page.tap("#back")
    page.tap("#friend")
    page.tap("#hot")
    assert page.get_attribute('[data-format=""]', "aria-pressed") == "true"
    page.tap("[data-format=random]")
    page.select_option("#menuMap", "kul")
    page.tap("#startHot")
    assert page.evaluate("__kd.S.map==='kul' && __kd.S.quickMap==='kul'")
    for el in ("fire", "water"):
        page.tap(f"[data-e={el}]")
        page.tap("#esec")
    enter_arena(page)
    # Düşük canlı hedef ile gerçek mermi uçuşunu ve son isabeti çalıştır.
    page.evaluate("""()=>{
      const k=__kd,s=k.S,p=s.turn;
      s.P[1-p].castle=12;s.wind=0;
      for(let i=0;i<35;i++){
        const ang=p?Math.PI-.45-i*.02:.45+i*.02;
        for(let j=0;j<=25;j++){
          const pow=.50+j*.02,sim=k.makeSim(s,p,'boulder',ang,pow);
          while(!sim.done)k.simStep(sim);
          if(k.apply(s,{t:'shot',w:'boulder',ang,pow,out:sim.ev,p}).phase==='over'){
            k.fire({ang,pow});return
          }
        }
      }
      throw Error('Atış bulunamadı')
    }""")
    page.wait_for_selector("#triumph")
    page.wait_for_selector("#triumph.reveal")
    page.wait_for_selector("#report")
    assert page.evaluate("__kd.S.phase==='over' && __kd.S.round===1")
    page.tap("#watch")
    page.tap("#skipFilm")
    page.tap("#rm")
    assert page.evaluate("__kd.S.map==='kul' && __kd.S.phase==='draft'")
    page.reload()
    page.tap("#profile")
    page.tap("nav [data-tab='2']")
    page.tap("[data-class='1']")
    page.tap("[data-rival]")
    assert page.locator(".contest>div").count() == 7
    assert page.locator(".outcomes i").count() == 1
    page.tap("[data-class='0']")
    assert page.locator(".jempty").count() == 1
    print("Harita havuzu, bot, aynı cihaz, son isabet, tekrar ve profil geçti", flush=True)


def online(pages, url):
    host, guest = pages
    host.add_init_script("localStorage['kd-name']='Faik'")
    host.goto(url)
    host.tap("#friend")
    host.tap("#host")
    guest.goto(url + "#" + host.inner_text(".code"))
    guest.fill("#jname", "Berra")
    guest.tap("[data-crest=water]")
    guest.tap(".jcta")
    guest.wait_for_selector("#ready36:enabled")
    assert not guest.is_visible("#menuMap")
    guest.tap("#ready36")
    host.wait_for_selector(".lit")
    assert not host.evaluate("__kd.S")
    host.tap("[data-format=random]")
    host.select_option("#menuMap", "buz")
    guest.wait_for_selector("#chosenMode:has-text('Donmuş Geçit')")
    assert guest.get_attribute("#ready36","aria-pressed") == "false"
    guest.tap("#ready36")
    host.wait_for_selector(".lit")
    host.reload()
    host.tap("#rgo")
    host.wait_for_selector("#ready36:enabled")
    guest.wait_for_selector("#ready36[aria-pressed=false]:enabled")
    assert not host.evaluate("__kd.S") and not guest.evaluate("__kd.S")
    assert host.input_value("#menuMap") == "buz"
    host.select_option("#menuMap", "random")
    guest.wait_for_selector("#chosenMode:has-text('Rastgele')")
    host.tap("#ready36")
    guest.wait_for_selector(".lit")
    assert not guest.evaluate("__kd.S")
    guest.tap("#ready36")
    for page in pages:
        page.wait_for_function("__kd.S?.phase==='draft'")
        assert page.evaluate("__kd.NET.log.filter(a=>a.t==='init').length===1")
        page.tap("#rivalIntro")

    def action(who, kind, **attrs):
        seq = host.evaluate("__kd.NET.log.length") + 1
        pages[who].evaluate("a=>__kd.send(a,{animated:true})", dict(t=kind, p=who, **attrs))
        for page in pages:
            page.wait_for_function(f"__kd.NET.log.length==={seq}")

    for winner in (0, 1):
        if winner:
            guest.tap("#rm")
            for page in pages:
                page.wait_for_function("__kd.S.ready[1]")
            guest.tap("#rm")
            for page in pages:
                page.wait_for_function("!__kd.S.ready[1]")
            host.tap("#rm")
            guest.wait_for_function("__kd.S.ready[0]")
            guest.tap("#rm")
            for page in pages:
                page.wait_for_function("__kd.S.phase==='draft'")
                assert not page.is_visible("#rivalIntro")
                assert page.evaluate("__kd.S.map") != previous
        previous = host.evaluate("__kd.S.map")
        assert host.evaluate("__kd.S.quickMap==='random'")
        for el in ("water", "fire"):
            action(host.evaluate("__kd.S.picker"), "el", el=el)
        for page in pages:
            enter_arena(page)
        # Sabit isabet olayı iki istemcide aynı sonucu ve karşılıklı kaydı vermeli.
        action(host.evaluate("__kd.S.turn"), "shot", w="boulder", ang=.7, pow=.8,
               out=[dict(k="hit", s=1-winner, zone="core", d=400)])
        for i, page in enumerate(pages):
            page.tap("#triumph")
            if i == 1 and winner == 0:
                page.wait_for_selector("#suggestLesson")
            page.tap("#report")
            assert page.locator(".jround").count() == 2
            page.tap("#jback")
            data = page.evaluate("JSON.parse(localStorage['kd-career-v1'])")
            assert data["online"]["n"] == 0
            quick = data["duels"]
            assert quick["online"]["n"] == winner + 1
            assert quick["past"][0]["won"] == (i == winner)
            assert quick["rivals"][0]["name"] == ("Faik" if i else "Berra")
        assert host.evaluate("__kd.S") == guest.evaluate("__kd.S")
    print("Çevrim içi hazır olma, vazgeçme, rövanş ve skorlar geçti", flush=True)


def run():
    procs, urls, errors = [], [], []
    with ThreadingHTTPServer(("127.0.0.1", 0), Quiet) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/game.html"
        try:
            for _ in range(2):
                with socket.socket() as sock:
                    sock.bind(("127.0.0.1", 0))
                    port = sock.getsockname()[1]
                procs.append(subprocess.Popen(["node", "broker.js", str(port)], cwd=ROOT / "tools/broker"))
                urls.append(f"ws://127.0.0.1:{port}/mqtt")
            with sync_playwright() as p:
                engine = p.webkit if "--webkit" in sys.argv else p.chromium
                browser = engine.launch()
                pages = []
                for _ in range(3):
                    page = browser.new_page(viewport=dict(width=844, height=390), is_mobile=True, has_touch=True)
                    page.set_default_timeout(15000)
                    page.on("pageerror", lambda err: errors.append(str(err)))
                    page.add_init_script("localStorage['kd-fm-gold']='1';window.KD_MQTT_URLS=" + json.dumps(urls))
                    pages.append(page)
                local_match(pages[0], url)
                online(pages[1:], url)
                assert not errors, errors
                print("SPRINT 3.5 OK", engine.name)
                browser.close()
        finally:
            server.shutdown()
            for proc in procs:
                proc.terminate()
                proc.wait(timeout=5)


if __name__ == "__main__":
    run()
