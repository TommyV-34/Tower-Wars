"""Yerel profil, seri geçmişi, ödül ve yeniden bağlanma kontrolleri."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / ".qa" / "profil"


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


# Denetimli hasar olaylarıyla üç raundu kısa tut. Üretimdeki commit ve apply çalışır.
SERIES = """([seed, role, mode])=>{
 const k=__kd,c=a=>k.commit(a,true);
 k.NET.mode=mode;k.NET.role=role;
 c({t:'init',seed,names:['Faik','Berra']});
 for(let r=1;r<=3;r++){
  if(r>1){
   c({t:'ready',p:0});c({t:'ready',p:1});
   c({t:'mapchoice',p:k.S.loser,c:'el'})
  }
  for(const el of ['fire','water'])c({t:'el',p:k.S.picker,el});
  const p=k.S.turn,s=r===1?0:1;
  c({t:'shot',p,w:'boulder',ang:.7,pow:.8,out:[{k:'hit',s,d:400,zone:'core'}]})
 }
 return k.S.wins
}"""


def run(p):
    browser = p.webkit if "--webkit" in sys.argv else p.chromium
    b = browser.launch()
    pg = b.new_page(viewport={"width": 844, "height": 390}, device_scale_factor=2,
                    is_mobile=True, has_touch=True)
    pg.set_default_timeout(7000)
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.add_init_script("localStorage.setItem('kd-fm-gold','1')")
    pg.add_init_script("localStorage['kd-name']='Faik'")
    pg.goto(f"http://127.0.0.1:{server.server_port}/game.html")
    ev = pg.evaluate

    def tap(selector):
        pg.locator(selector).first.tap()
        pg.wait_for_timeout(110)

    def snap(tag):
        pg.wait_for_timeout(300)
        pg.screenshot(path=OUT / (browser.name + "-" + tag + ".png"), scale="css")
        assert ev("""()=>Array.from(document.querySelectorAll('.journal,.pages,.journal header'))
                     .every(x=>x.scrollWidth<=x.clientWidth+1)"""), tag

    def saved():
        return ev("JSON.parse(localStorage['kd-career-v1']||'null')")

    snap("menu")
    tap("#profile")
    snap("profil")
    tap("#editProfile")
    pg.fill("#jname", "Faik")
    pg.fill("#jpartner", "Berra")
    tap("[data-crest=water]")
    tap(".jcta")
    assert saved()["crest"] == "water"
    tap("#jback")
    tap("#friend")
    tap("#hot")
    tap("#startHot")
    assert ev("__kd.S.names") == ["Faik", "Berra"]
    pg.reload()
    assert saved()["all"]["n"] == 0
    assert ev(SERIES, [193, 0, "local"]) == [2, 1]
    pg.wait_for_selector("#report")
    snap("sonuc")
    tap("#report")
    snap("rapor")
    assert pg.locator(".jround").count() == 4
    assert saved()["hot"]["w"] == 1 and saved()["back"] == 1
    tap("#jback")
    tap("#rm")
    assert ev("__kd.S.phase") == "draft"
    pg.reload()
    for _ in range(2):
        assert ev(SERIES, [615, 1, "online"]) == [2, 1]
        pg.reload()
    data = saved()
    assert data["online"]["n"] == 1 and data["online"]["w"] == 0
    assert data["all"]["n"] == 2 and data["past"][0]["p"] == 1
    tap("#profile")
    tap("[data-tab='3']")
    tap("[data-award='0']")
    assert saved()["title"] == 0
    for w, h in [(844, 390), (667, 375), (390, 844), (320, 568)]:
        pg.set_viewport_size({"width": w, "height": h})
        for i in (0, 3, 2, 1):
            tap(f"nav [data-tab='{i}']")
            snap(f"{w}-{i}")
        tap("[data-match='0']")
        assert pg.locator(".jscore").inner_text().startswith("Berra")
        snap(f"{w}-detail")
        tap("#jback")
    assert not errors, errors
    print(browser.name, "PROFİL OK", flush=True)
    b.close()


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    with ThreadingHTTPServer(("127.0.0.1", 0), Quiet) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as pw:
            run(pw)
        server.shutdown()
