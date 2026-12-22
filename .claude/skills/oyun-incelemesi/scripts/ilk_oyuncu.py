"""Kale Düellosu "ilk kez oynayan oyuncu" turu.

Oyunu iPhone 14 yatay boyutunda, gerçek dokunma/sürükleme ile oynar:
  1) Temiz tarayıcı (hiç oynamamış oyuncu) ile menü -> öğretici, öğreticiyi baştan sona geçer.
  2) Sonra bota karşı tam bir seri oynar (insan gibi hatalı nişan, ATEŞ butonuyla).
Her ekran değişiminde görüntü alır; bildirimleri, sayfa hatalarını, raunt sürelerini ve skoru yazar.

Kullanım (repo kökünde):
    python .claude/skills/oyun-incelemesi/scripts/ilk_oyuncu.py --seviye kolay
Seçenekler: --seviye kolay|orta|zor  --element air|fire|water|earth  --sadece ogretici|seri  --gurultu 0.11  --chrome PATH
Çıktı: .qa/ilk_oyuncu/*.png ve .qa/ilk_oyuncu/rapor.json

Arayüzü değiştirdiysen aşağıdaki SEL sözlüğünü güncelle. Betik bir adımda takılırsa "TAKILDI" yazar ve o anın görüntüsünü bırakır.
"""
import argparse, asyncio, json, math, os, random, socket, subprocess, sys, time

SEL = dict(name='#nm', bot='#bot', tut_menu='#tutb', tut_offer_go='#tgo', tut_offer_skip='#tskip', level='[data-lv="{lv}"]',
           element='[data-e="{e}"]', element_confirm='#esec', intro_go='#ingo', fire_on='#fire.on', fire='#fire', canvas='#cv',
           coach_next='#cnext', coach_done='#cdone', ammo_slots='#row [data-w]:not([disabled])', shop_ready='[data-r="0"]',
           shop_up='[data-u="{k}"]:not([disabled])', mapchoice_map='#cm', map_pick='[data-m="{m}"]', over_menu='#mm')

AIM_JS = """(noise)=>{const K=__kd,S=K.S,p=0,w=window.__w||'boulder';let best=null;const st=K.WP[w].straight;
 for(let i=0;i<9;i++)for(let j=0;j<9;j++){const ang=st?-.3+.45*i/8:.25+1.05*i/8,pow=st?.2+.8*j/8:.4+.6*j/8;const sim=K.makeSim(S,p,w,ang,pow,null);let n=0;while(!sim.done&&n++<1500)K.simStep(sim);
  let sc=0;for(const e of sim.ev){if(e.k==='hit'||e.k==='splash'||e.k==='flare')sc+=(e.s===p?-1.2:1)*e.d;else if(e.k==='dome')sc+=e.d*.6}if(!best||sc>best.sc)best={sc,ang,pow}}
 const g=()=>{let u=0,v=0;while(!u)u=Math.random();while(!v)v=Math.random();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v)};
 const nz=noise*(1+Math.abs(S.wind));return{ang:best.ang+g()*nz,pow:Math.max(.08,Math.min(1,best.pow+g()*nz))}}"""
STATE_JS = """()=>{const S=__kd.S;if(!S)return null;return{ph:S.phase,turn:S.turn,round:S.round,picker:S.picker,loser:S.loser,el:S.el,map:S.map,
 wins:S.wins,turnNo:S.turnNo,busy:!!(__kd.flying||__kd.animQ.length),hp:S.P?S.P.map(x=>x.castle):null,gold:S.gold,ready:S.ready}}"""
TOAST_JS = """()=>{const box=document.querySelector('#toasts');if(!box)return;new MutationObserver(()=>{const t=box.textContent;
 if(t)(window.__toasts=window.__toasts||[]).push([Math.round(performance.now()/1000),t])}).observe(box,{childList:true,subtree:true})}"""


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


async def launch(pw, chrome):
    tries = ([dict(executable_path=chrome)] if chrome else []) + [dict(), dict(channel="msedge"), dict(channel="chrome")]
    for kw in tries:
        try: return await pw.chromium.launch(args=["--no-sandbox"], **kw)
        except Exception: pass
    raise SystemExit("Tarayıcı açılamadı. 'python -m playwright install chromium' çalıştır.")


class Run:
    def __init__(s, pg, out, a): s.pg, s.out, s.a, s.n, s.log, s.cards = pg, out, a, 0, [], []

    async def shot(s, name):
        s.n += 1; p = os.path.join(s.out, f"{s.n:02d}_{name}.png"); await s.pg.screenshot(path=p); return p

    async def has(s, sel):
        L = s.pg.locator(sel)
        return await L.count() > 0 and await L.first.is_visible()

    async def tap(s, sel):
        if await s.has(sel): await s.pg.locator(sel).first.click(timeout=5000); await s.pg.wait_for_timeout(350); return True
        return False

    async def close_card(s):
        # "ilk kez" kartı açıksa kaydedip dokunarak kapatır
        last = None
        while await s.has('#fm.on'):
            await s.pg.wait_for_timeout(300)  # kart 250 ms dokunuşa kapalı (yanlışlıkla geçmesin)
            if not await s.has('#fm.on'): break
            txt = (await s.pg.inner_text('#fm .fmc')).split(chr(10))[0]
            if txt != last: s.cards.append(txt[:90]); await s.shot('ilk_kez')
            last = txt
            await s.pg.locator('#fm').click(position={'x': 30, 'y': 30}); await s.pg.wait_for_timeout(400)

    async def repair(s):
        # canı yarının altındaysa tezgâhtan onarım alır (öğreticide gösterilen)
        pg = s.pg
        ok = await pg.evaluate("(()=>{const S=__kd.S,P=S.P[0];return P.castle<P.cmax*.5&&S.gold[0]>=__kd.TEZ.fix.c})()")
        if not ok: return
        if await s.tap('[data-tez]'): await s.tap('#pop [data-k="fix"]:not([disabled])'); await pg.wait_for_timeout(300)

    async def use_power(s, always=False):
        # yeni oyuncu da öğreticide öğrendiği gibi ara sıra hedef gerektirmeyen bir güç kullanır (KULLAN)
        pg = s.pg
        if not always and random.random() > .6: return
        ids = [i for i in ['curtain', 'crimson', 'frost', 'rain', 'quake', 'magnet', 'airshield'] if await s.has(f'[data-pw="{i}"]:not([disabled])')]
        if not ids: return
        await pg.locator(f'[data-pw="{random.choice(ids)}"]').first.click(); await pg.wait_for_timeout(300)
        await s.close_card()
        await s.tap('#fire.on:not([disabled])'); await pg.wait_for_timeout(1600)

    async def aim_fire(s):
        await s.close_card()
        if not await s.has(SEL['fire_on']): return
        pg = s.pg; wsel = 'boulder'; slots = pg.locator(SEL['ammo_slots']); c = await slots.count()
        if c > 1 and random.random() < .5:
            i = random.randint(1, c - 1); wsel = await slots.nth(i).get_attribute('data-w') or 'boulder'; await slots.nth(i).click(); await pg.wait_for_timeout(400); await s.close_card()
        await pg.evaluate(f"window.__w='{wsel}'"); A = await pg.evaluate(AIM_JS, s.a.gurultu)
        box = await pg.locator(SEL['canvas']).bounding_box(); sx, sy = box['x'] + box['width'] * .5, box['y'] + box['height'] * .55
        base = await pg.evaluate("(()=>{const w=document.querySelector('#stage').clientWidth,A=__kd.AIMCFG;return A?Math.max(A.minPull,w*A.pull):Math.max(150,w*.18)})()")
        L = A['pow'] * base; ex = sx - math.cos(A['ang']) * L; ey = sy + math.sin(A['ang']) * L
        await pg.mouse.move(sx, sy); await pg.mouse.down()
        for k in range(1, 9): await pg.mouse.move(sx + (ex - sx) * k / 8, sy + (ey - sy) * k / 8); await pg.wait_for_timeout(15)
        await pg.mouse.up(); await pg.wait_for_timeout(120); await s.tap(SEL['fire'])


async def tutorial(r, rep):
    # Öğretici: menü -> Öğretici -> 3 bölüm (her biri öğretici bota karşı tek raunt). "İlk kez" kartları dokunarak kapanır.
    pg = r.pg; t0 = time.time(); cards = []; parts = []
    if not await r.tap(SEL['tut_menu']): rep['hatalar'].append('Öğretici düğmesi bulunamadı'); return
    if not await r.tap('[data-tl="1"]'): rep['hatalar'].append('Bölüm 1 düğmesi bulunamadı'); return
    await pg.wait_for_timeout(1200); await r.shot('ogretici_baslangic'); lv = 1; lvt = time.time(); shots = 0
    while time.time() - t0 < 900:
        if await r.has('#fm.on'):
            txt = (await pg.inner_text('#fm .fmc')).split(chr(10))[0]
            cards.append([lv, round(time.time() - lvt), txt[:90]]); await r.shot(f'ilk_kez_b{lv}')
            await pg.locator('#fm').click(position={'x': 30, 'y': 30}); await pg.wait_for_timeout(400); continue
        if await r.has('#cnextlv') or await r.has(SEL['coach_done']):
            st = await pg.evaluate(STATE_JS)
            parts.append({'bolum': lv, 'sure_sn': round(time.time() - lvt), 'skor': st['wins'] if st else None, 'oyuncu_atis': shots})
            await r.shot(f'bolum{lv}_son')
            if await r.has('#cnextlv'): await r.tap('#cnextlv'); lv += 1; lvt = time.time(); shots = 0; await pg.wait_for_timeout(1200); continue
            await r.tap(SEL['coach_done']); break
        st = await pg.evaluate(STATE_JS)
        if st and st['ph'] == 'play' and st['turn'] == 0 and not st['busy'] and await r.has(SEL['fire_on']):
            if lv >= 2: await r.use_power()
            if await r.has('#fm.on'): continue
            for _ in range(20):
                if await r.has(SEL['fire_on']): break
                await pg.wait_for_timeout(200)
            if not await r.has(SEL['fire_on']): continue
            await r.aim_fire(); shots += 1; await pg.wait_for_timeout(1500); continue
        await pg.wait_for_timeout(300)
    else:
        rep['hatalar'].append('TAKILDI: öğretici 900 sn içinde bitmedi'); await r.shot('TAKILDI_ogretici')
    eco = await pg.evaluate("(()=>{const t=document.body.innerText;return /altın|Tezgâh|mağaza/i.test(t)})()")
    rep['ogretici'] = {'sure_sn': round(time.time() - t0), 'bolumler': parts, 'ilk_kez_kartlari': cards, 'arayuz_kartlari': r.cards}


async def series(r, rep):
    pg = r.pg; a = r.a; t0 = time.time(); lastph = None; rounds = []; cur = None
    if await r.has(SEL['name']): await pg.fill(SEL['name'], 'Yeni')
    if await r.tap(SEL['bot']): await r.tap('#classicMode')
    if not await r.tap(SEL['level'].format(lv=a.seviye)):
        rep['hatalar'].append('Bot seviyesi bulunamadı'); return
    await pg.wait_for_timeout(800)
    while time.time() - t0 < 1200:
        if await r.has('#fm.on'): await r.close_card(); continue
        st = await pg.evaluate(STATE_JS)
        if st is None: await pg.wait_for_timeout(300); continue
        key = st['ph'] + str(st['round'])
        if key != lastph:
            lastph = key; await pg.wait_for_timeout(900); await r.shot(f"{st['ph']}_r{st['round']}")
            if cur and st['ph'] != 'play': cur['sure_sn'] = round(time.time() - cur['t']); cur['skor'] = st['wins']; cur.pop('t'); rounds.append(cur); cur = None
            if st['ph'] == 'play': cur = {'raunt': st['round'], 'harita': st['map'], 'elementler': st['el'], 'oyuncu_atis': 0, 't': time.time()}
        ph = st['ph']
        if ph == 'draft' and st['picker'] == 0:
            for e in [a.element, 'air', 'fire', 'water', 'earth']:
                if e not in st['el'] and await r.tap(SEL['element'].format(e=e)): await r.tap(SEL['element_confirm']); break
            continue
        if ph == 'mapchoice' and st['loser'] == 0:
            await r.tap(SEL['mapchoice_map']); continue
        if ph == 'mappick' and st['loser'] == 0:
            if not await r.tap(SEL['map_pick'].format(m='firtina')): await r.tap('[data-m]:not([disabled])')
            continue
        if ph == 'shop':
            await pg.wait_for_timeout(2000)
            if not st['ready'][0] and await r.has(SEL['shop_ready']):
                await r.shot('magaza'); await r.tap(SEL['shop_up'].format(k='hp')); await r.tap(SEL['shop_ready'])
            continue
        if ph == 'over':
            await pg.wait_for_timeout(2500); await r.shot('oyun_sonu'); rep['seri'] = {'skor': st['wins'], 'kazanan': 'oyuncu' if st['wins'][0] > st['wins'][1] else 'bot'}; break
        if ph == 'play':
            if await r.tap(SEL['intro_go']): continue
            if st['turn'] == 0 and not st['busy'] and await r.has(SEL['fire_on']):
                if st['turnNo'] <= 2: await r.shot(f"nisan_t{st['turnNo']}_r{st['round']}")
                await r.repair(); await r.use_power()
                st2 = await pg.evaluate(STATE_JS)
                if not (st2 and st2['ph'] == 'play' and st2['turn'] == 0): continue
                for _ in range(20):
                    if await r.has(SEL['fire_on']): break
                    await pg.wait_for_timeout(200)
                await r.aim_fire(); cur['oyuncu_atis'] += 1; await pg.wait_for_timeout(1200); continue
        await pg.wait_for_timeout(250)
    else:
        rep['hatalar'].append('TAKILDI: seri 20 dk içinde bitmedi'); await r.shot('TAKILDI_seri')
    rep['rauntlar'] = rounds; rep['seri_sure_sn'] = round(time.time() - t0); rep['seri_kartlari'] = r.cards


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seviye', default='kolay'); ap.add_argument('--element', default='fire')
    ap.add_argument('--sadece', default=None, choices=[None, 'ogretici', 'seri']); ap.add_argument('--gurultu', type=float, default=.11)
    ap.add_argument('--root', default='.'); ap.add_argument('--out', default=os.path.join('.qa', 'ilk_oyuncu')); ap.add_argument('--chrome', default=None)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    from playwright.async_api import async_playwright
    port = free_port(); srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=a.root,
                                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0); rep = {'seviye': a.seviye, 'hatalar': []}
    try:
        async with async_playwright() as pw:
            b = await launch(pw, a.chrome)
            ctx = await b.new_context(viewport={"width": 844, "height": 390}, device_scale_factor=2, is_mobile=True, has_touch=True)
            pg = await ctx.new_page(); pg.on("pageerror", lambda e: rep['hatalar'].append(str(e)))
            # Kayıtlı profil ile Akademi'nin üç tam bölümüne menüden gir.
            await pg.add_init_script("localStorage['kd-profile']='1'")
            await pg.goto(f"http://127.0.0.1:{port}/game.html"); await pg.wait_for_timeout(1500); await pg.evaluate(TOAST_JS)
            r = Run(pg, a.out, a); await r.shot('menu')
            if a.sadece in (None, 'ogretici'): await tutorial(r, rep)
            if a.sadece in (None, 'seri'):
                await pg.wait_for_timeout(800); await series(r, rep)
            rep['bildirimler'] = await pg.evaluate("window.__toasts||[]")
            rep['bildirim_sayisi'] = len(rep['bildirimler'])
            await b.close()
    finally:
        srv.terminate()
    json.dump(rep, open(os.path.join(a.out, 'rapor.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != 'bildirimler'}, ensure_ascii=False, indent=1))
    print("bildirim sayısı:", len(rep.get('bildirimler', [])), "· görüntüler:", a.out)


if __name__ == '__main__':
    asyncio.run(main())
