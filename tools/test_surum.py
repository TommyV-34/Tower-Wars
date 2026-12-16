"""Sürüm kontrolü: farklı KD_VER ile iki taraf bağlanınca maç başlamamalı, ikisinde de 'Sayfayı yenile' çıkmalı.
Yerel sunucu (8765) ve broker'lar (8883, 8884) açık olmalı; tools/tum_testler.py bunları açar."""
import asyncio, os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kd_launch import launch
from playwright.async_api import async_playwright
URL = "http://127.0.0.1:8765/game.html"


async def main():
    async with async_playwright() as p:
        b = await launch(p, ["--no-sandbox", "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests"])
        ctx = await b.new_context(viewport={"width": 844, "height": 390})
        await ctx.add_init_script("window.KD_MQTT_URLS=['ws://127.0.0.1:8883/mqtt','ws://127.0.0.1:8884/mqtt'];")
        A = await ctx.new_page(); B = await ctx.new_page(); errs = []
        for pg in (A, B): pg.on("pageerror", lambda e: errs.append(str(e)))


        async def other(route):
            r = await route.fetch(); body = await r.text()
            body = re.sub(r"const KD_VER=\d+;", "const KD_VER=999;", body)
            await route.fulfill(response=r, body=body)
        await B.route("**/game.html*", other)
        await A.add_init_script("localStorage['kd-name']='Faik'"); await A.goto(URL); await A.wait_for_timeout(800); await A.click("#friend"); await A.wait_for_timeout(200); await A.click("#host"); await A.wait_for_timeout(1200)
        code = await A.inner_text(".code")
        await B.add_init_script("localStorage['kd-name']='Berra'"); await B.goto(URL + "#" + code); await B.wait_for_timeout(900); await B.click("#go"); await B.wait_for_timeout(12000)
        sa = await A.evaluate("!!__kd.S"); sb = await B.evaluate("!!__kd.S")
        ta = await A.evaluate("!!document.querySelector('#vrl')"); tb = await B.evaluate("!!document.querySelector('#vrl')")
        print("A maç", sa, "B maç", sb, "A uyarı", ta, "B uyarı", tb)
        print("SURUM", "OK" if (not sa and not sb and ta and tb) else "HATA", errs)
        await b.close()
asyncio.run(main())
