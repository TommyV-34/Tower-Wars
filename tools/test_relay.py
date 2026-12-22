import asyncio, json, sys
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kd_launch import launch
from playwright.async_api import async_playwright

URL = "http://127.0.0.1:8765/game.html"
DROP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0

async def main():
    async with async_playwright() as p:
        b = await launch(p,["--no-sandbox","--disable-features=WebRtcHideLocalIpsWithMdns"])
        ctx = await b.new_context(viewport={"width": 844, "height": 390})
        await ctx.add_init_script("window.KD_MQTT_URLS=['ws://127.0.0.1:8883/mqtt','ws://127.0.0.1:8884/mqtt'];")
        A = await ctx.new_page(); B = await ctx.new_page()
        errs = []
        for n, pg in (("A", A), ("B", B)):
            pg.on("pageerror", lambda e, n=n: errs.append(n + " PAGEERR " + str(e)))
            pg.on("console", lambda m, n=n: errs.append(n + " " + m.text) if m.type == "error" else None)
            if pg is A:
                await pg.add_init_script("localStorage['kd-name']='Faik'")
                await pg.goto(URL)
        await A.wait_for_timeout(600)
        await A.click("#friend"); await A.wait_for_timeout(200); await A.click("#host")
        await A.wait_for_timeout(300)
        code = await A.inner_text(".code")
        await A.screenshot(path="r0_waitA.png")
        await A.screenshot(path="r0_wait.png")
        await B.add_init_script("localStorage['kd-name']='Berra'"); await B.goto(URL+"#"+code); await B.wait_for_timeout(800); await B.screenshot(path="r0_invite.png")
        await B.click("#go"); await A.click("#ready36"); await B.click("#ready36")
        await B.wait_for_timeout(1500)
        pages = {0: A, 1: B}
        async def st(pg):
            return await pg.evaluate("__kd.S&&({ph:__kd.S.phase,turn:__kd.S.turn,picker:__kd.S.picker,loser:__kd.S.loser,el:__kd.S.el,hp:__kd.S.P&&__kd.S.P.map(x=>x.castle),round:__kd.S.round,played:__kd.S.playedMaps,wins:__kd.S.wins,seq:__kd.NET.log.length,ready:__kd.S.ready})")
        print("A", await st(A)); print("B", await st(B))
        await B.screenshot(path="r1_draft_B.png")
        async def card_ready(page, selector):
            # A phase can be in the log while the last projectile, disaster
            # or card entrance is still playing on the other device.
            await page.wait_for_function(
                """sel => !__kd.busy() && document.querySelector(sel) &&
                   !document.querySelector('#ov > .card')?.getAnimations().some(
                      a=>a.playState==='running' && a.animationName==='entry')""",
                arg=selector, timeout=3000)
        turns = 0
        for step in range(3000):
            s = await st(A)
            if not s: await A.wait_for_timeout(300); continue
            ph = s["ph"]
            if ph != "play" and (await A.evaluate("__kd.busy()") or await B.evaluate("__kd.busy()")):
                await A.wait_for_timeout(250)
                continue
            if ph == "over": print("GAME OVER", s); break
            if ph == "draft":
                pg = pages[s["picker"]]
                el = [e for e in ["earth", "water", "fire", "air"] if e not in s["el"]][0]
                try: await pg.click(f'[data-e="{el}"]', timeout=3000)
                except Exception as e: print("draft click fail", e)
                await pg.wait_for_timeout(700); continue
            if ph == "mapchoice":
                pg = pages[s["loser"]]
                try: await pg.click("#cm", timeout=3000)
                except Exception as e: print("mc fail", e)
                await pg.wait_for_timeout(700); continue
            if ph == "mappick":
                pg = pages[s["loser"]]
                cards = pg.locator('[data-m]')
                await cards.first.wait_for(timeout=5000)
                maps = await cards.evaluate_all('els=>els.map(e=>e.dataset.m)')
                assert len(maps) == 5-s['round'] and not set(maps).intersection(s['played']), maps
                await card_ready(pg, "[data-m]")
                await cards.first.click(timeout=3000)
                await pg.wait_for_timeout(700); continue
            if ph == "shop":
                await A.wait_for_timeout(2200)
                for i, pg in pages.items():
                    if not s["ready"][i]:
                        try:
                            await card_ready(pg, f'[data-r="{i}"]')
                            ups = await pg.query_selector_all("[data-u]:not([disabled])")
                            if ups: await ups[0].click(); await pg.wait_for_timeout(500)
                            await card_ready(pg, f'[data-r="{i}"]')
                            await pg.click(f'[data-r="{i}"]', timeout=3000)
                        except Exception as e: print("shop fail", i, e)
                        await pg.wait_for_timeout(800)
                continue
            if ph == "play":
                assert len(set(s["played"])) == len(s["played"]) == s["round"], s
                pg = pages[s["turn"]]
                busy = await pg.evaluate("__kd.busy()")
                obusy = await pages[1 - s["turn"]].evaluate("__kd.busy()")
                if busy or obusy: await pg.wait_for_timeout(250); continue
                box = await pg.eval_on_selector("#cv", "e=>{const r=e.getBoundingClientRect();return[r.left,r.top,r.width,r.height]}")
                x0 = box[0] + box[2] * .5; y0 = box[1] + box[3] * .45
                dirx = -1 if s["turn"] == 0 else 1
                if turns % 4 == 1:
                    btns = await pg.query_selector_all('#row [data-w]:not([disabled])')
                    if len(btns) > 1: await btns[1].click()
                if turns % 5 == 2:
                    pw = await pg.query_selector_all('#row [data-pw]:not([disabled])')
                    if pw: await pw[-1].click(); await pg.wait_for_timeout(600)
                pull = (62 + (turns % 3) * 4) * (await pg.evaluate("(()=>{const w=document.querySelector('#stage').clientWidth,A=__kd.AIMCFG;return A?Math.max(A.minPull,w*A.pull)/Math.max(150,w*.18):1})()"))  # çekme mesafesi oyunun tam güç ayarına göre
                await pg.evaluate("document.getElementById('intro').classList.remove('on')");await pg.mouse.move(x0, y0); await pg.mouse.down()
                await pg.mouse.move(x0 + dirx * pull, y0 + pull, steps=5)
                await pg.mouse.up(); await pg.wait_for_timeout(150); await pg.click('#fire')
                turns += 1
                if turns == 3:
                    await pg.wait_for_timeout(900); await A.screenshot(path="r2_A.png"); await B.screenshot(path="r2_B.png")
                await pg.wait_for_timeout(600)
                continue
        await A.wait_for_timeout(3000)
        sa = await A.evaluate("JSON.stringify(__kd.S)"); sb = await B.evaluate("JSON.stringify(__kd.S)")
        print("turns", turns, "STATES EQUAL:", sa == sb)
        print("A", await st(A)); print("B", await st(B))
        await A.screenshot(path="r3_end_A.png"); await B.screenshot(path="r3_end_B.png")
        print("\n".join(errs[:20]))
        await b.close()

asyncio.run(main())
