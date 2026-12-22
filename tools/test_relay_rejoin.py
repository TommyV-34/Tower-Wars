import asyncio
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kd_launch import launch
from playwright.async_api import async_playwright
URL="http://127.0.0.1:8765/game.html"
async def main():
    async with async_playwright() as p:
        b=await launch(p,["--no-sandbox","--disable-features=WebRtcHideLocalIpsWithMdns"])
        ctx=await b.new_context(viewport={"width":844,"height":390})
        await ctx.add_init_script("window.KD_MQTT_URLS=['ws://127.0.0.1:8883/mqtt','ws://127.0.0.1:8899/mqtt'];")
        A=await ctx.new_page();B=await ctx.new_page();errs=[]
        for n,pg in (("A",A),("B",B)): pg.on("pageerror",lambda e,n=n:print(n,e.stack) or errs.append(n+str(e)))
        await A.add_init_script("localStorage['kd-name']='Faik'"); await A.goto(URL);await A.wait_for_timeout(800);await A.click("#friend");await A.wait_for_timeout(200);await A.click("#host");await A.wait_for_timeout(1200)
        code=await A.inner_text(".code")
        async def join():
            await B.add_init_script("localStorage['kd-name']='Berra'"); await B.goto(URL+"#"+code);await B.wait_for_timeout(900);await B.click("#go"); await A.click("#ready36"); await B.click("#ready36");await B.wait_for_timeout(2500)
        await join()
        S=lambda pg: pg.evaluate("__kd.S&&({ph:__kd.S.phase,picker:__kd.S.picker,turn:__kd.S.turn,seq:__kd.NET.log.length})")
        s=await S(A); pg={0:A,1:B}[s['picker']]; await pg.click('[data-e="fire"]'); await pg.click('#esec'); await pg.wait_for_timeout(800)
        s=await S(A); pg={0:A,1:B}[s['picker']]; await pg.click('[data-e="water"]'); await pg.click('#esec'); await pg.wait_for_timeout(1200)
        # The two devices load and animate independently. Pick the next
        # shooter only after both displays have reached the SAME log entry.
        async def synced(seq):
            async def ready(page):
                await page.wait_for_function(
                    "n => __kd.NET.log.length >= n && !__kd.busy()", arg=seq, timeout=15000)
            await asyncio.gather(ready(A),ready(B))
            sa,sb=await S(A),await S(B)
            assert sa==sb and sa["seq"]==seq and sa["ph"]=="play", (sa,sb,errs)
            assert not errs,errs
        await synced(3)
        for pg in (A,B):
            if await pg.locator('#intro.on').count():
                await pg.click('#ingo',timeout=15000)
        for i in range(4):
            s=await S(A); pg={0:A,1:B}[s['turn']]
            box=await pg.eval_on_selector("#cv","e=>{const r=e.getBoundingClientRect();return[r.left,r.top,r.width,r.height]}")
            x0=box[0]+box[2]*.5;y0=box[1]+box[3]*.45;d=-1 if s['turn']==0 else 1
            await pg.wait_for_selector('#fire.on',timeout=15000);await pg.mouse.move(x0,y0);await pg.mouse.down();sc=(await pg.evaluate("(()=>{const w=document.querySelector('#stage').clientWidth,A=__kd.AIMCFG;return A?Math.max(A.minPull,w*A.pull)/Math.max(150,w*.18):1})()"));await pg.mouse.move(x0+d*65*sc,y0+65*sc,steps=5);await pg.mouse.up();await pg.wait_for_timeout(150);print('DBG',s,await pg.evaluate("({fire:document.getElementById('fire').className,turn:__kd.S.turn,role:__kd.NET.role,fl:!!__kd.flying,aq:__kd.animQ.length,pend:__kd.NET.pend.size,ph:__kd.S.phase})"));await pg.click('#fire')
            for _ in range(40):
                if (await S(A))["seq"]>s["seq"] and (await S(B))["seq"]>s["seq"] and not await A.evaluate("__kd.busy()") and not await B.evaluate("__kd.busy()"): break
                await A.wait_for_timeout(250)
            await A.wait_for_timeout(500)
            await synced(i+4)
        print("before reload A",await S(A),"B",await S(B))
        await B.reload();await B.wait_for_timeout(900);await B.click("#go");await B.wait_for_timeout(2500)
        await A.wait_for_timeout(3000)
        await synced(7)
        print("after rejoin A",await S(A),"B",await S(B))
        sa=await A.evaluate("JSON.stringify(__kd.S)");sb=await B.evaluate("JSON.stringify(__kd.S)")
        print("EQUAL",sa==sb); await B.screenshot(path="r4_rejoin.png"); print(errs)
        await b.close()
asyncio.run(main())
