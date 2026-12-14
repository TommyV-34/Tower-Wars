"""Temiz ekran görüntüleri (tasarım çalışması için).

Öğreticinin 3 bölümünü sırayla açar; "ilk kez" kartlarını görüntü almadan kapatır,
sonra yazısız savaş sahnesi, nişan (parmak çemberi), uçuş ve isabet anlarını çeker.
Ayrıca ana menü ve öğretici bölüm listesi.

Kullanım (repo kökünde):
    python tools/ekran_al.py                      # iPhone 14 yatay, 3x
    python tools/ekran_al.py --boyut 932x430 --out tasarim/ekranlar/ogretici_932
Çıktı varsayılan: tasarim/ekranlar/ogretici/*.png
"""
import argparse, asyncio, math, os, socket, subprocess, sys, time


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


async def launch(pw):
    for kw in [dict(), dict(channel="msedge"), dict(channel="chrome")]:
        try: return await pw.chromium.launch(args=["--no-sandbox"], **kw)
        except Exception: pass
    raise SystemExit("Tarayıcı açılamadı. 'python -m playwright install chromium' çalıştır.")


async def vis(pg, sel):
    L = pg.locator(sel)
    return await L.count() > 0 and await L.first.is_visible()


async def close_cards(pg):
    for _ in range(20):
        if not await vis(pg, '#fm.on'): return
        await pg.wait_for_timeout(350)
        if await vis(pg, '#fm.on'): await pg.locator('#fm').click(position={'x': 30, 'y': 30})
        await pg.wait_for_timeout(450)


async def wait_turn(pg, ms=20000):
    t = time.time()
    while (time.time() - t) * 1000 < ms:
        await close_cards(pg)
        if await vis(pg, '#fire.on'):
            await pg.wait_for_timeout(500)
            if not await vis(pg, '#fm.on'): return True
        await pg.wait_for_timeout(250)
    return False


async def level(pg, out, lv, port):
    await pg.goto(f"http://127.0.0.1:{port}/game.html")
    await pg.evaluate(f"(()=>{{for(let i=1;i<{lv};i++)localStorage.setItem('kd-tut-'+i,'1')}})()")
    await pg.reload(); await pg.wait_for_timeout(1500)
    await pg.locator('#tutb').first.click(); await pg.wait_for_timeout(500)
    if lv == 1: await pg.screenshot(path=os.path.join(out, '01_ogretici_bolumler.png'))
    await pg.locator(f'[data-tl="{lv}"]').first.click(); await pg.wait_for_timeout(1500)
    if not await wait_turn(pg): print(f"bölüm {lv}: sıra gelmedi"); return
    p = lambda n: os.path.join(out, f"b{lv}_{n}.png")
    await pg.screenshot(path=p('1_sahne'))
    box = await pg.locator('#cv').bounding_box(); sx, sy = box['x'] + box['width'] * .5, box['y'] + box['height'] * .55
    base = await pg.evaluate("(()=>{const w=document.querySelector('#stage').clientWidth,A=__kd.AIMCFG;return Math.max(A.minPull,w*A.pull)})()")
    ang, pw_ = .75, .8; L = pw_ * base; ex = sx - math.cos(ang) * L; ey = sy + math.sin(ang) * L
    await pg.mouse.move(sx, sy); await pg.mouse.down()
    for k in range(1, 11): await pg.mouse.move(sx + (ex - sx) * k / 10, sy + (ey - sy) * k / 10); await pg.wait_for_timeout(20)
    await pg.wait_for_timeout(250); await pg.screenshot(path=p('2_nisan'))
    await pg.mouse.up(); await pg.wait_for_timeout(200); await close_cards(pg)
    await pg.locator('#fire').first.click(); await pg.wait_for_timeout(650); await pg.screenshot(path=p('3_ucus'))
    await pg.wait_for_timeout(900); await pg.screenshot(path=p('4_isabet'))
    await pg.wait_for_timeout(2500); await close_cards(pg); await pg.wait_for_timeout(600); await pg.screenshot(path=p('5_sonra'))


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--boyut', default='844x390'); ap.add_argument('--olcek', type=float, default=3)
    ap.add_argument('--out', default=os.path.join('tasarim', 'ekranlar', 'ogretici'))
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); w, h = map(int, a.boyut.split('x'))
    from playwright.async_api import async_playwright
    port = free_port(); srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
                                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0); errs = []
    try:
        async with async_playwright() as pw:
            b = await launch(pw)
            ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=a.olcek, is_mobile=True, has_touch=True)
            pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(f"http://127.0.0.1:{port}/game.html"); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=os.path.join(a.out, '00_menu.png'))
            for lv in (1, 2, 3): await level(pg, a.out, lv, port)
            await b.close()
    finally:
        srv.terminate()
    print("hatalar:", errs or "yok", "· görüntüler:", a.out)


if __name__ == '__main__':
    asyncio.run(main())
