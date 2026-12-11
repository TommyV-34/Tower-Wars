import asyncio,random
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kd_launch import launch
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await launch(p,["--no-sandbox"])
        pg=await b.new_page(viewport={"width":844,"height":390},device_scale_factor=2)
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)));pg.on("console",lambda m:m.type=="error" and '404' not in m.text and 'WebSocket' not in m.text and 'ERR_' not in m.text and errs.append(m.text))  # ağ hataları oyun hatası sayılmaz
        await pg.goto("http://127.0.0.1:8765/game.html");await pg.wait_for_timeout(500)
        await pg.fill("#nm","Faik");await pg.click("#bot");await pg.wait_for_timeout(300)
        if await pg.query_selector("#tskip"): await pg.click("#tskip");await pg.wait_for_timeout(300)  # first-visit tutorial offer
        await pg.screenshot(path="b_menu.png")
        await pg.click('[data-lv="zor"]');await pg.wait_for_timeout(500)
        box=await pg.eval_on_selector("#cv","e=>{const r=e.getBoundingClientRect();return[r.left,r.top,r.width,r.height]}")
        shots=0;botshots=0;shot_aim=False;last=None
        for it in range(2000):
            st=await pg.evaluate("({ph:__kd.S.phase,t:__kd.S.turn,a:__kd.S.phase==='draft'?__kd.S.picker:__kd.S.loser,el:__kd.S.el,r:__kd.S.ready,wins:__kd.S.wins,tn:__kd.S.turnNo,busy:!!(__kd.flying||__kd.animQ.length),intro:document.querySelector('#intro').classList.contains('on'),hp:__kd.S.P?__kd.S.P.map(x=>x.castle):null})")
            ph=st['ph']
            if await pg.query_selector('#fm.on'):
                await pg.click('#fm',position={'x':30,'y':30});await pg.wait_for_timeout(300);continue  # ilk maçın 'ilk kez' kartı
            if st['intro']:
                await pg.click('#ingo');await pg.wait_for_timeout(200);continue
            if ph=='draft' and st['a']==0:
                await pg.click('[data-e]:not([disabled])');await pg.wait_for_timeout(300);continue
            if ph=='mapchoice' and st['a']==0:
                await pg.click('#ce');await pg.wait_for_timeout(300);continue
            if ph=='shop' and not st['r'][0]:
                await pg.screenshot(path="b_shop.png");await pg.click('[data-r="0"]');await pg.wait_for_timeout(300);continue
            if ph=='over':
                print('OVER',st);await pg.screenshot(path="b_over.png");break
            if ph=='play' and st['t']==0 and not st['busy']:
                on=await pg.query_selector('#fire.on')
                if on:
                    x0,y0=box[0]+box[2]*.5,box[1]+box[3]*.45
                    sc=(await pg.evaluate("(()=>{const w=document.querySelector('#stage').clientWidth,A=__kd.AIMCFG;return A?Math.max(A.minPull,w*A.pull)/Math.max(150,w*.18):1})()"));await pg.mouse.move(x0,y0);await pg.mouse.down();await pg.mouse.move(x0-random.randint(50,90)*sc,y0+random.randint(40,80)*sc,steps=5);await pg.mouse.up()
                    await pg.wait_for_timeout(100);await pg.click('#fire');shots+=1;await pg.wait_for_timeout(400);continue
            if ph=='play' and st['t']==1 and not shot_aim:
                oa=await pg.evaluate("!!__kd.oppAim")
                if oa: await pg.screenshot(path="b_botaim.png");shot_aim=True
            if st!=last and ph=='play': last=st
            await pg.wait_for_timeout(250)
        print('human shots',shots,'state',await pg.evaluate("({ph:__kd.S.phase,wins:__kd.S.wins,round:__kd.S.round})"))
        print('feed',await pg.evaluate("__kd.S.feed.slice(-12).map(f=>f.t)"))
        print("ERR",errs)
        await b.close()
asyncio.run(main())
