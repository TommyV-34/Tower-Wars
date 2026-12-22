"""Arka plan senaryoları (Aşama 8):
1) Bota karşı: sayfa gizlenince oyun durur, dönünce "Devam" çıkar.
2) Çevrim içi: misafir giderse oda sahibi "Rakip bağlantıyı kaybetti" + sayaç görür; uzun ayrılıkta "Beklemeye devam et / Maçı bitir".
3) Oda sahibi giderse misafir "Oda sahibinin dönmesi bekleniyor" görür; oda sahibi sayfayı yeniden açıp menüdeki "Dön" kartıyla
   aynı odaya döner, durum günlükten eşitlenir.
Yerel broker'lar (8883, 8884) ve 8765'teki sunucu gerekir (tum_testler.py açar). Sonunda "ARKA PLAN OK" yazar.
"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kd_launch import launch
from playwright.async_api import async_playwright

URL = "http://127.0.0.1:8765/game.html"
INIT = "window.KD_MQTT_URLS=['ws://127.0.0.1:8883/mqtt','ws://127.0.0.1:8884/mqtt'];"
HIDE = "Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))"
SHOW = "Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))"
ST = "__kd.S&&JSON.stringify({ph:__kd.S.phase,turn:__kd.S.turn,hp:__kd.S.P&&__kd.S.P.map(x=>x.castle),seq:__kd.NET.log.length})"


async def main():
    ok = True; errs = []
    async with async_playwright() as p:
        b = await launch(p, ["--no-sandbox"])
        # ---- 1) bota karşı: gizle / göster ----
        ctx = await b.new_context(viewport={"width": 844, "height": 390})
        pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append("solo " + str(e)))
        await pg.add_init_script("localStorage['kd-name']='Faik'"); await pg.goto(URL); await pg.wait_for_timeout(700)
        await pg.click("#bot"); await pg.click("#classicMode")
        await pg.click('[data-lv="kolay"]'); await pg.wait_for_timeout(500)
        await pg.evaluate("()=>{const k=__kd;let S=k.S;S=k.apply(S,{t:'el',p:S.picker,el:'fire'});S=k.apply(S,{t:'el',p:S.picker,el:'water'});k.S=S;k.ui()}")
        await pg.wait_for_timeout(600); await pg.evaluate(HIDE); await pg.wait_for_timeout(300)
        paused = await pg.evaluate("document.querySelector('#bm').classList.contains('on')")
        await pg.evaluate(SHOW); await pg.wait_for_timeout(200)
        cont = await pg.locator("#bmc").count()
        if cont: await pg.click("#bmc")
        resumed = not await pg.evaluate("document.querySelector('#bm').classList.contains('on')")
        print("solo: gizlenince durdu", paused, "· Devam var", bool(cont), "· devam etti", resumed)
        ok = ok and paused and bool(cont) and resumed
        await ctx.close()

        # ---- 2) ve 3) çevrim içi ----
        # iki ayrı telefon: ayrı bağlam, ayrı yerel kayıt
        cA = await b.new_context(viewport={"width": 844, "height": 390}); await cA.add_init_script(INIT)
        cB = await b.new_context(viewport={"width": 844, "height": 390}); await cB.add_init_script(INIT)
        A = await cA.new_page(); B = await cB.new_page()
        for n, q in (("A", A), ("B", B)): q.on("pageerror", lambda e, n=n: errs.append(n + " " + str(e)))
        await A.add_init_script("localStorage['kd-name']='Faik'"); await A.goto(URL); await A.wait_for_timeout(800); await A.click("#friend"); await A.wait_for_timeout(200); await A.click("#host"); await A.wait_for_timeout(1200)
        code = await A.inner_text(".code"); print("oda kodu", code)
        ok = ok and len(code) == 6 and "-" not in code
        await B.add_init_script("localStorage['kd-name']='Berra'"); await B.goto(URL + "#" + code); await B.wait_for_timeout(900); await B.click("#go"); await A.click("#ready36"); await B.click("#ready36"); await B.wait_for_timeout(2500)
        # elementleri seç (ilk dokunuş seçer, ikinci onaylar)
        for e in ("fire", "water"):
            pk = await A.evaluate("__kd.S.picker"); q = {0: A, 1: B}[pk]
            await q.click(f'[data-e="{e}"]'); await q.wait_for_timeout(200)
            if await q.locator("#esec").count(): await q.click("#esec")
            else: await q.click(f'[data-e="{e}"]')
            await q.wait_for_timeout(1200)
        # The departure clock starts in a running match, after both loads.
        for q in (A, B):
            await q.wait_for_function("__kd.S?.phase==='play' && !__kd.busy()")
        assert await A.evaluate(ST) == await B.evaluate(ST)
        print("başladı A", await A.evaluate(ST), "B", await B.evaluate(ST))
        # misafir gider
        await B.close(); await A.evaluate("__kd.NETCFG.wait=6"); await A.wait_for_timeout(14000)
        net = await A.inner_text("#net"); print("A görüyor:", net.replace("\n", " | "))
        lost = "kaybetti" in net
        await A.wait_for_timeout(2000); longc = await A.locator("#nwait").count() and await A.locator("#nend").count()
        print("uzun ayrılık seçenekleri", bool(longc))
        ok = ok and lost and bool(longc)
        if longc: await A.click("#nwait")
        # misafir döner (aynı link)
        B = await cB.new_page(); B.on("pageerror", lambda e: errs.append("B2 " + str(e)))
        await B.add_init_script("localStorage['kd-name']='Berra'"); await B.goto(URL + "#" + code); await B.wait_for_timeout(900); await B.click("#go"); await B.wait_for_timeout(3500)
        eq1 = await A.evaluate("JSON.stringify(__kd.S)") == await B.evaluate("JSON.stringify(__kd.S)")
        print("misafir döndü, eşit", eq1); ok = ok and eq1
        # oda sahibi gider
        await A.close(); await B.wait_for_timeout(14000)
        netb = await B.inner_text("#net"); print("B görüyor:", netb.replace("\n", " | "))
        ok = ok and "Oda sahibinin" in netb
        # oda sahibi sayfayı yeniden açar, "Dön" kartıyla döner
        A = await cA.new_page(); A.on("pageerror", lambda e: errs.append("A2 " + str(e)))
        await A.add_init_script("localStorage['kd-name']='Faik'"); await A.goto(URL); await A.wait_for_timeout(1500)
        has = await A.locator("#rgo").count(); print("devam kartı", bool(has)); ok = ok and bool(has)
        if has: await A.click("#rgo")
        await A.wait_for_timeout(4000)
        sa = await A.evaluate("JSON.stringify(__kd.S)"); sb = await B.evaluate("JSON.stringify(__kd.S)")
        print("oda sahibi döndü, eşit", sa == sb, "A", await A.evaluate(ST), "B", await B.evaluate(ST)); ok = ok and sa == sb
        await b.close()
    print("HATALAR", errs)
    print("ARKA PLAN OK" if ok and not errs else "ARKA PLAN KALDI")

asyncio.run(main())
