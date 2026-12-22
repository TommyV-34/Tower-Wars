import asyncio
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kd_launch import launch
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await launch(p,["--no-sandbox"])
        pg=await b.new_page(viewport={"width":844,"height":390},device_scale_factor=2)
        errs=[];pg.on("pageerror",lambda e:errs.append(str(e)));pg.on("console",lambda m:m.type=="error" and errs.append(m.text))
        # Görsel önbellek hem Image hem Canvas kullanır. Geçersiz kaynak
        # ölçüleri drawImage çağrısında sessizce görünmez kalelere yol açar.
        await pg.add_init_script("""{
            const proto=CanvasRenderingContext2D.prototype, draw=proto.drawImage;
            proto.drawImage=function(image,...coords){
                if(!coords.every(Number.isFinite))throw Error('Geçersiz çizim ölçüsü: '+coords);
                return draw.call(this,image,...coords)
            };
        }""")
        await pg.add_init_script("localStorage['kd-name']='Faik'"); await pg.goto("http://127.0.0.1:8765/game.html");await pg.wait_for_timeout(500)
        await pg.click("#friend");await pg.wait_for_timeout(200);await pg.click("#hot"); await pg.click("#startHot");await pg.wait_for_timeout(300)
        await pg.screenshot(path="v_draft0.png")
        await pg.click('[data-e="fire"]');await pg.click('#esec');await pg.wait_for_timeout(200);await pg.click('[data-e="water"]');await pg.click('#esec');await pg.wait_for_timeout(700)
        await pg.screenshot(path="v_intro.png")
        await pg.click("#ingo");await pg.wait_for_timeout(600)
        await pg.screenshot(path="v_game.png")
        info=await pg.evaluate("({map:__kd.S.map,turn:__kd.S.turn,el:__kd.S.el,cores:__kd.S.cores,wind:__kd.S.wind,en:__kd.S.P.map(x=>x.energy)})");print(info)
        box=await pg.eval_on_selector("#cv","e=>{const r=e.getBoundingClientRect();return[r.left,r.top,r.width,r.height]}")
        W=lambda x,y:(box[0]+x/1600*box[2],box[1]+y/900*box[3])
        # each player's turn: try a targeting power and screenshot
        for step in range(4):
            for _ in range(3):
                if await pg.query_selector('#fm.on'): await pg.click('#fm',position={'x':30,'y':30});await pg.wait_for_timeout(300)
            if step == 2:
                await pg.evaluate("__kd.QUAL.auto=false;__kd.QUAL.lv=0;window.dispatchEvent(new Event('resize'))")
            S=await pg.evaluate("({t:__kd.S.turn,el:__kd.S.el[__kd.S.turn],cores:__kd.S.cores.filter(c=>c.on),en:__kd.S.P[__kd.S.turn].energy})")
            el=S['el'];pid={'fire':['devour','crimson','curtain'],'water':['current','frost','rain']}[el][step//2%3]
            btn=await pg.query_selector(f'[data-pw="{pid}"]')
            cls=await btn.get_attribute('class') if btn else None
            print('step',step,el,pid,S['en'],cls)
            if btn and await btn.is_enabled():
                await btn.click();await pg.wait_for_timeout(250)
                await pg.screenshot(path=f"v_mode_{pid}.png")
                if pid in('devour','current') and S['cores']:
                    c=S['cores'][0];await pg.mouse.click(*W(c['x'],c['y']));await pg.wait_for_timeout(250)
                    if pid=='current':await pg.mouse.click(*W(800,300));await pg.wait_for_timeout(250)
                    await pg.screenshot(path=f"v_mode_{pid}2.png")
                if pid=='crimson':
                    assert await pg.evaluate("__kd.pmode?.simple && __kd.pmode.id==='crimson'")
                    assert not await pg.query_selector('[data-z]')
                    assert await pg.is_enabled('#fire')
                    await pg.screenshot(path=f"v_mode_{pid}2.png")
                if await pg.evaluate("!!__kd.pmode()") if False else await pg.query_selector('#fire.on:not([disabled])'):
                    await pg.click('#fire');await pg.wait_for_timeout(500)
                await pg.screenshot(path=f"v_after_{pid}.png")
            # aim & shoot
            await pg.wait_for_function('!__kd.flying&&!__kd.animQ.length',timeout=15000);await pg.wait_for_timeout(300)
            print('cores',await pg.evaluate('__kd.S.cores.map(c=>[c.id,c.x,c.y,c.on])'))
            x0,y0=box[0]+box[2]*.5,box[1]+box[3]*.45;d=-1 if S['t']==0 else 1
            # Kart bazen önceki animasyon bittikten sonra, tam sürükleme
            # başlarken açılıyor. Sadece bu durumda hareketi yeniden dene.
            for _ in range(3):
                if await pg.query_selector('#fm.on'):
                    await pg.click('#fm',position={'x':30,'y':30})
                    await pg.wait_for_timeout(300)
                await pg.mouse.move(x0,y0);await pg.mouse.down();await pg.mouse.move(x0+d*70,y0+55,steps=6);await pg.wait_for_timeout(100)
                await pg.screenshot(path=f"v_aim{step}.png");await pg.mouse.up();await pg.wait_for_timeout(200)
                if not await pg.query_selector('#fm.on'): break
            assert await pg.is_enabled('#fire'), 'Nişan sonrası ATEŞ etkinleşmedi'
            t0=await pg.evaluate('__kd.S.turnNo')
            await pg.click('#fire');await pg.wait_for_timeout(700);await pg.screenshot(path=f"v_fly{step}.png")
            # Ekonomi kartı uçuş sürerken de çıkıp oyunu durdurabilir.
            done=f'__kd.S.turnNo>{t0}&&!__kd.flying&&!__kd.animQ.length'
            for _ in range(4):
                await pg.wait_for_function(f"({done})||document.querySelector('#fm.on')",timeout=25000)
                if await pg.query_selector('#fm.on'):
                    await pg.click('#fm',position={'x':30,'y':30})
                else:
                    break
            await pg.wait_for_function(done,timeout=25000)
            await pg.wait_for_timeout(500)
        # force a reaction banner via a crafted shot
        await pg.screenshot(path="v_end.png")
        print(await pg.evaluate("__kd.S.feed.slice(-8).map(f=>f.t)"))
        print("ERR",errs)
        await b.close()
        assert not errs, errs
asyncio.run(main())
