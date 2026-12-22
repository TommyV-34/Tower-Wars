"""Kısa talim, seçim, erişilebilirlik ve alışveriş. İsteğe bağlı --webkit."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def complete(page, url):
    page.set_default_timeout(12000)
    page.goto(url)
    page.wait_for_function("__kd.S?.tut===1 && !!__kd.FM.cur")
    page.tap("#fm")
    page.evaluate("""()=>{
      const k=__kd;
      k.commit({t:'shot',p:k.S.turn,w:'boulder',ang:.7,pow:.8,
                out:[{k:'hit',s:1,d:400}]},true)
    }""")
    page.wait_for_selector("#jname")
    assert page.evaluate("!__kd.S && localStorage['kd-tut-1']==='1' && !localStorage['kd-tut-2']")
    page.reload()
    page.fill("#jname", "Deniz")
    page.tap(".jcta")
    page.tap("#tutb")
    page.wait_for_selector(".done[data-tl='1']")
    assert page.is_visible(".next[data-tl='2']")
    page.close()


def check(page, url):
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.set_default_timeout(12000)
    tap = page.tap
    read = page.evaluate
    wait = page.wait_for_function
    page.goto(url)
    wait("__kd.TUT.on && __kd.S.tut===1")
    tap("#skipWelcome")
    assert not read("localStorage['kd-tut-1']")
    page.fill("#jname", "Faik")
    tap("[data-crest=earth]")
    assert page.locator("#preview36 .cloth-earth strong").text_content() == "Faik"
    tap(".jcta")
    page.wait_for_selector("#bot")
    page.reload()
    assert read("!__kd.S && localStorage['kd-name']==='Faik'")
    assert page.is_visible("#profile .crest-earth")
    tap("#bot")
    tap("#ranked")
    assert page.inner_text(".notice36") == "Çok yakında!"
    tap("#back")
    tap("#soundMenu")
    tap(".pref36 button:nth-child(3)")
    tap(".opts button:nth-child(2)")
    assert read("localStorage['kd-readable']==='true'")
    tap(".pref36 button:nth-child(2)")
    tap(".opts button:nth-child(3)")
    assert read("__kd.QUAL.lv===0")
    tap(".opts button:nth-child(3)")
    tap("#bmc")
    tap("#tutb")
    tap("#quick")
    if read("!!(window.AudioContext || window.webkitAudioContext)"):
        wait("__kd.soundState === 'running' && __kd.MUS.cur === 'kul'")
        wait("""Object.entries({pull:3, launch:3, whoosh:1, ground:3, hit:3, big:3,
             fall:1, over:1, fuse:1, pup:1, buy:2, ui:2, shield:2, zap:2,
             pw_fire:1, pw_earth:1, pw_air:1, pw_water:1, sky_kul:1, react_magma:1,
             react_sand:1, react_freeze:1, react_firestorm:1, react_mud:1, react_steam:1}).every(([k,n]) =>
             __kd.SBUF[k]?.length===n && __kd.SBUF[k].every(b=>b.duration>0))""")
        assert read("!('zone' in __kd.SND) && !('zone' in __kd.SBUF)")
        assert read("Object.keys(__kd.SBUF).filter(k=>k.startsWith('sky_'))") == ["sky_kul"]
    else:
        print("Web Audio desteklenmiyor. Ses kontrolü atlandı.")
    assert read("__kd.S.tut===1 && __kd.TUT.quick && !__kd.FM.cur")
    tap("#mnu")
    tap("#allOptions")
    tap(".pref36 button:nth-child(4)")
    tap("#bmc")
    tap("#bmc")
    hp = read("__kd.S.P[1].castle")
    for i, ammo in enumerate(["boulder", "boulder", "flare", "boulder", "magma"]):
        if ammo != "boulder":
            assert page.locator("#fire").is_disabled()
            tap(f"[data-w={ammo}]")
        page.mouse.move(515, 165)
        page.mouse.down()
        page.mouse.move(479 if i == 0 else 367, 205, steps=8)
        page.mouse.up()
        tap("#fire")
        wait("!__kd.flying")
        if i == 0:
            assert read("__kd.TUT.miss && __kd.TUT.step===0")
            assert read("__kd.S.P[1].castle") == hp
        elif i < 4:
            assert read("__kd.TUT.step") == i
        if i == 2:
            assert read("__kd.S.cores.length===1")
    tap("#cmenu")
    assert read("!__kd.TUT.on && !__kd.TUT.quick && !__kd.S")
    assert read("!localStorage['kd-tut-1'] && localStorage['kd-quick']==='true'")
    page.set_viewport_size({"width": 667, "height": 375})
    tap("#friend")
    tap("#hot")
    tap("#startHot")
    assert not page.locator("[data-ability]").count()
    for element in ("water", "air", "earth", "fire"):
        tap(f"[data-e={element}]")
        assert page.locator("[data-ability]").count() == 6
    tap("[data-ability=devour]")
    assert "kristal" in page.locator(".decision").inner_text().lower()
    tap("#esec")
    assert page.locator("[data-e=fire]").is_disabled()
    tap("[data-e=earth]")
    tap("#esec")
    if page.is_visible("#skipVista"):
        tap("#skipVista")
    tap("#ingo")
    assert read("__kd.S.phase==='play' && !__kd.S.tut")
    # Tezgâh açıkken mermi değişimi, kart yerleşimi ve fiyatlar.
    read("""() => {
        localStorage['kd-fm-gold']='1';
        const s=__kd.S;
        s.turn=s.el.indexOf('fire');
        s.gold[s.turn]=300;
        Object.assign(s.P[s.turn],{castle:134,energy:45});
        __kd.ui()
    }""")
    tap("[data-tez]")
    assert page.locator("#pop [data-k=ammo]").is_disabled()
    tap("[data-w=flare]")
    assert page.locator("#pop.on small").all_text_contents() == ["4 → 5", "134 → 159", "45 → 75"]
    assert read("""Array.from(document.querySelectorAll('#pop button')).every(b=>{
        const r=b.getBoundingClientRect();
        return r.height>=44 && b.scrollWidth<=b.clientWidth &&
               r.bottom<document.querySelector('#fire').getBoundingClientRect().top
    })""")
    for item in ("ammo", "fix", "juice"):
        if not page.is_visible("#pop.on"):
            tap("[data-tez]")
        tap(f"#pop [data-k={item}]")
        assert not page.is_visible("#pop.on")
    assert read("""() => {
        const s=__kd.S,p=s.P[s.turn];
        return [s.gold[s.turn],p.ammo.flare,p.castle,p.energy]
    }""") == [80, 5, 159, 75]
    tap("[data-tez]")
    assert page.locator("#pop [data-k=fix]").is_disabled()
    tap("[data-tez]")
    # Sadece mağaza için sabit test verisi. İki oyuncunun da yeterli altını var.
    read("""() => {
        const s=__kd.S;
        Object.assign(s,{phase:'shop',gold:[400,400],rw:1,wins:[0,1],
                         offer:[['last','vampire'],['last','vampire']]});
        __kd.ui()
    }""")
    for level in (0, 1):
        before = read("JSON.stringify(__kd.S)")
        tap(".lookCost")
        assert page.locator(".focusGrid strong").count() == 12
        expect = "30 → 26" if level == 0 else "26 → 21"
        assert page.locator(".focusGrid strong").first.inner_text() == expect
        tap("#closeCost")
        assert read("JSON.stringify(__kd.S)") == before
        tap("[data-u=cost]")
        assert read("__kd.S.up[0].cost") == level + 1
    assert page.locator("[data-u=cost]").is_disabled()
    assert read("__kd.S.gold[0]") == 140
    assert not errors, errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--webkit", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    handler = partial(Quiet, directory=str(root))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        browser = (pw.webkit if args.webkit else pw.chromium).launch()
        try:
            page = browser.new_page(viewport={"width": 844, "height": 390},
                                    is_mobile=True, has_touch=True, device_scale_factor=2)
            url = f"http://127.0.0.1:{server.server_port}/game.html"
            complete(browser.new_page(viewport=dict(width=844, height=390), is_mobile=True, has_touch=True), url)
            check(page, url)
            print("AKADEMİ OK", browser.browser_type.name)
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    main()
