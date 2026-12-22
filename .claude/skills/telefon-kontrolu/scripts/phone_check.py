"""Kale Düellosu telefon kontrolü.

Oyunu yerel bir sunucuda açar, iPhone ekran boyutlarında menüyü, element seçimini
ve savaş ekranını (bota karşı) dolaşır, ekran görüntüsü alır, görünen yazı
boyutlarını ve dokunma alanlarını ölçer. Eşiğin altında kalanları raporlar.

Kullanım (repo kökünde):
    python .claude/skills/telefon-kontrolu/scripts/phone_check.py
Seçenekler:
    --root .        oyun dosyalarının bulunduğu klasör (game.html burada)
    --out .qa       ekran görüntüleri ve raporun yazılacağı klasör
    --only i14      sadece bir cihaz (i14, se, max, dik)
    --chrome PATH   belirli bir Chrome/Chromium kullan (yoksa Playwright'ın kendi Chromium'u)

Çıkış kodu: eşik altında bulgu varsa 1, yoksa 0.
"""
import argparse, asyncio, json, os, socket, subprocess, sys, time

DEVICES = {
    "i14": dict(w=844, h=390, dpr=3, label="iPhone 14 yatay"),
    "se":  dict(w=667, h=375, dpr=2, label="iPhone SE yatay"),
    "max": dict(w=932, h=430, dpr=3, label="iPhone Pro Max yatay"),
    "dik": dict(w=390, h=844, dpr=3, label="iPhone 14 dik"),
}
MIN_FONT = 11.0      # CSS piksel, görünen boyut
MIN_TAP = 44         # CSS piksel
UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")

# Mağazaya atla: element seçimi bitmemişse bitirir, rakip kaleyi tek "atış" olayıyla yıkar, raunt arası mağazayı açar.
TO_SHOP_JS = r"""() => { const k = window.__kd; let S = k.S; if (!S) return false;
  for (let i = 0; i < 4 && S.phase === 'draft'; i++) { const e = Object.keys(k.EL).find(x => !S.el.includes(x)); S = k.apply(S, {t: 'el', p: S.picker, el: e}); }
  if (S.phase === 'play') { const p = S.turn; S = k.apply(S, {t: 'shot', p, w: 'boulder', ang: 0, pow: 0, out: [{k: 'hit', s: 1 - p, d: 999}]}); }
  S.gold = [400, 400]; k.S = S; k.ui(); return S.phase; }"""

# büyük patlama + tepkime anında 2,5 sn boyunca kare hızı (en kötü 0,5 sn'lik dilim ve ortalama), son kalite seviyesi
FPS_JS = r"""() => new Promise(res => { const k = window.__kd; if (!k || !k.fxTest) return res(null);
  // ısınma: 5 sn boyunca patlamalar; kalite seviyesi kendiliğinden ayarlanır. Sonra 2,5 sn ölçüm.
  const burst = () => k.fxTest(); for (let i = 0; i < 7; i++) setTimeout(burst, i * 700);
  setTimeout(() => {
  let n = 0, t0 = performance.now(), worst = 1e9, win = [];
  burst(); setTimeout(burst, 700); setTimeout(burst, 1400);
  const f = now => { n++; win.push(now); while (win.length && now - win[0] > 500) win.shift();
    if (now - t0 > 500) worst = Math.min(worst, win.length * 2);
    if (now - t0 < 2500) requestAnimationFrame(f); else res({ort: Math.round(n / ((now - t0) / 1000)), en_kotu: worst, kalite: k.QUAL.lv, parcacik: k.parts.length}); };
  requestAnimationFrame(f); }, 5200); })"""
FPS_MIN = 45

MEASURE_JS = r"""() => {
  const out = {small: [], taps: []};
  const vis = e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'
      && +cs.opacity > 0.05 && r.bottom > 0 && r.right > 0 && r.top < innerHeight && r.left < innerWidth; };
  const seen = new Set();
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) {
    const t = n.textContent.trim(); if (!t) continue; const e = n.parentElement; if (!e || !vis(e)) continue;
    let sc = e.getBoundingClientRect().width / (e.offsetWidth || 1); if (!isFinite(sc) || sc <= 0) sc = 1;
    const fs = parseFloat(getComputedStyle(e).fontSize) * sc;
    const key = t.slice(0, 30) + '|' + Math.round(fs * 2) / 2;
    if (fs < %MIN_FONT% && !seen.has(key)) { seen.add(key); out.small.push([Math.round(fs * 10) / 10, t.slice(0, 30)]); }
  }
  const sel = 'button,a,input,select,[role=button],[data-pw],[data-w],[data-u],[data-e],[data-lv],[onclick]';
  document.querySelectorAll(sel).forEach(e => { if (!vis(e)) return; const r = e.getBoundingClientRect();
    if (r.width < %MIN_TAP% || r.height < %MIN_TAP%) out.taps.push([
      e.id || e.dataset.pw || e.dataset.w || e.dataset.u || e.dataset.e || e.dataset.lv ||
      (e.textContent || '').trim().slice(0, 18) || e.tagName, Math.round(r.width), Math.round(r.height)]); });
  out.small.sort((a, b) => a[0] - b[0]);
  return out; }""".replace("%MIN_FONT%", str(MIN_FONT)).replace("%MIN_TAP%", str(MIN_TAP))


# Yasak bölgeler: iki kale, orta saha + atış yayının geçtiği gökyüzü (dünya y 200-590,
# x 200-1400), ATEŞ düğmesi. Hiçbir kart, bildirim, ipucu, düğme ya da balon bunlara binmemeli. HUD panelleri muaf.
COLLIDE_JS = r"""() => { const k = window.__kd; const cv = document.querySelector('#cv'); if (!k || !cv) return null;
  const c = cv.getBoundingClientRect(), K = c.width / 1600, out = [];
  const W = (x, y, w, h) => ({l: c.left + x * K, t: c.top + y * K, r: c.left + (x + w) * K, b: c.top + (y + h) * K});
  const zones = [];
  for (const s of [0, 1]) { const r = k.structRect(s); zones.push(['kale ' + (s ? 'sağ' : 'sol'), W(r.x - 12, r.y - 10, r.w + 46, r.h + 10)]); }
  zones.push(['orta saha / gökyüzü', W(200, 200, 1200, 390)]);
  const vis = e => { if (!e) return false; const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
    return r.width > 2 && r.height > 2 && cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05; };
  const fb = document.querySelector('#fire'); if (vis(fb) && fb.classList.contains('on')) zones.push(['ATEŞ', fb.getBoundingClientRect()]);
  const items = [];
  const add = (n, e) => { if (vis(e)) items.push([n, e.getBoundingClientRect(), e]); };
  document.querySelectorAll('#toasts > *').forEach(e => add('bildirim', e));
  add('ilk kez kartı', document.querySelector('#fm.on .fmc'));
  add('alt ipucu', document.querySelector('#act.on #hint'));
  add('menü düğmesi', document.querySelector('#corner'));
  add('balon', document.querySelector('#lp.on')); add('balon', document.querySelector('#hp.on'));
  add('bağlantı', document.querySelector('#net'));
  document.querySelectorAll('#act.on #row .grp').forEach(e => add('alt çubuk', e));
  for (const [n, r, e] of items) for (const [zn, z] of zones) {
    if (zn === 'ATEŞ' && e.closest && e.closest('#act')) continue;
    const ox = Math.min(r.right, z.r) - Math.max(r.left, z.l), oy = Math.min(r.bottom, z.b) - Math.max(r.top, z.t);
    if (ox > 2 && oy > 2) out.push([n, zn, Math.round(ox), Math.round(oy)]); }
  return out; }"""


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


async def fps_iphone11(b, url):
    ctx = await b.new_context(viewport={"width": 896, "height": 414}, device_scale_factor=2, is_mobile=True, has_touch=True, user_agent=UA)
    pg = await ctx.new_page(); await pg.add_init_script("localStorage['kd-name']='Faik'"); await pg.goto(url); await pg.wait_for_timeout(1000)
    try:
        await pg.click("#bot"); await pg.click("#classicMode")
        await pg.click('[data-lv="kolay"]'); await pg.wait_for_timeout(500)
        await pg.evaluate("()=>{const k=__kd;let S=k.S;for(let i=0;i<3&&S.phase==='draft';i++){const e=Object.keys(k.EL).find(x=>!S.el.includes(x));S=k.apply(S,{t:'el',p:S.picker,el:e})}k.S=S;k.ui()}")
        await pg.wait_for_timeout(800)
        if await pg.locator("#ingo").count(): await pg.click("#ingo")
        cdp = await ctx.new_cdp_session(pg); await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        return await pg.evaluate(FPS_JS)
    finally:
        await ctx.close()


async def run_device(pw, key, dev, url, out, chrome, report):
    from playwright.async_api import Error as PwError
    kw = {"args": ["--no-sandbox"]}
    if chrome: kw["executable_path"] = chrome
    b = await pw.chromium.launch(**kw)
    ctx = await b.new_context(viewport={"width": dev["w"], "height": dev["h"]}, device_scale_factor=dev["dpr"],
                              is_mobile=True, has_touch=True, user_agent=UA)
    pg = await ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    rep = {"cihaz": dev["label"], "ekranlar": {}, "hatalar": errors}

    async def snap(name):
        path = os.path.join(out, f"{key}_{name}.png")
        await pg.screenshot(path=path)
        m = await pg.evaluate(MEASURE_JS)
        rep["ekranlar"][name] = {"goruntu": path, "kucuk_yazi": m["small"][:25], "kucuk_dokunma": m["taps"][:25]}

    await pg.add_init_script("localStorage['kd-name']='Faik'"); await pg.goto(url); await pg.wait_for_timeout(1500)
    await snap("1_menu")
    portrait = dev["w"] < dev["h"]
    covered = await pg.evaluate("""() => { const b = document.querySelector('#bot'); if (!b) return true;
        const r = b.getBoundingClientRect(); if (!r.width) return true;
        const t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        return !(t && (t === b || b.contains(t))); }""")
    if portrait and covered:
        rep["not"] = "Dik ekranda menü kapalı (yan çevir ekranı). UI_UX_PLAN madde 11 bitene kadar beklenen durum."
        report[key] = rep; await b.close(); return
    try:
        await pg.locator("#bot").click(timeout=4000)
        await pg.wait_for_selector("#classicMode")
        await pg.wait_for_timeout(500)
        await snap("1b_modlar")
        await pg.click("#classicMode")
        await pg.wait_for_timeout(500)
        await snap("2_bot_secimi")
        await pg.locator('[data-lv="kolay"]').click(timeout=4000); await pg.wait_for_timeout(1200)
        if portrait:
            # Dik ekranda savaş yatay ister; element seçimine kadar bak.
            await snap("3_sonraki_ekran")
            await pg.evaluate(TO_SHOP_JS); await pg.wait_for_timeout(3500); await pg.evaluate("__kd.ui()"); await pg.wait_for_timeout(300)
            await snap("7_magaza")
        else:
            drafted = False
            for _ in range(60):
                st = await pg.evaluate("""() => { const S = window.__kd && __kd.S; if (!S) return {};
                    return {ph: S.phase, picker: S.picker, turn: S.turn,
                            intro: !!document.querySelector('#intro.on'),
                            loading: __kd.sceneStatus().loading, busy: __kd.busy()}; }""")
                if st.get("loading"):
                    await pg.wait_for_timeout(200)
                    continue
                if st.get("ph") == "draft" and st.get("picker") == 0:
                    if not drafted:
                        await snap("3_element_secimi"); drafted = True
                    await pg.locator("[data-e]:not([disabled])").first.click(timeout=3000)
                elif st.get("intro"):
                    # Tanıtım geçişinde Başla görünmez. Kartı açıldıktan sonra ölç.
                    await pg.wait_for_selector("#ingo", state="visible", timeout=3000)
                    await snap("4_raund_tanitim")
                    await pg.locator("#ingo").click(timeout=3000)
                elif st.get("ph") == "play" and st.get("turn") == 0 and not st.get("busy"):
                    break
                await pg.wait_for_timeout(500)
            await pg.wait_for_timeout(800)
            for _ in range(4):
                # ilk maçın "ilk kez" kartı (tezgâh) açıksa dokunarak kapat
                if await pg.locator("#fm.on").count(): await pg.locator("#fm").click(position={"x": 30, "y": 30}); await pg.wait_for_timeout(400)
            await snap("5_savas")
            cz = await pg.evaluate(COLLIDE_JS) or []
            await pg.evaluate("__kd.toastTest&&__kd.toastTest()"); await pg.wait_for_timeout(300)
            cz += await pg.evaluate(COLLIDE_JS) or []
            await pg.evaluate("__kd.fmTest&&__kd.fmTest()"); await pg.wait_for_timeout(500)
            await snap("5b_ilk_kez_karti")
            cz += await pg.evaluate(COLLIDE_JS) or []
            await pg.evaluate("__kd.fmClose&&__kd.fmClose()"); await pg.wait_for_timeout(300)
            # nişan alırken
            cv = await pg.eval_on_selector("#cv", "e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
            x0, y0 = cv[0] + cv[2] * .5, cv[1] + cv[3] * .45
            await pg.mouse.move(x0, y0); await pg.mouse.down(); await pg.mouse.move(x0 - 70, y0 + 50, steps=6)
            await pg.wait_for_timeout(200); await snap("6_nisan"); cz += await pg.evaluate(COLLIDE_JS) or []; await pg.mouse.up()
            rep["cakisma"] = [list(x) for x in {tuple(x[:2]): x for x in cz}.values()]
            # kare hızı: iPhone 11 ekranı (896x414, 2x), işlemci 4 kat yavaş, büyük patlama + tepkime sırasında
            if key == "i14":
                rep["fps"] = await fps_iphone11(b, url)
            await pg.evaluate(TO_SHOP_JS); await pg.wait_for_timeout(3500); await pg.evaluate("__kd.ui()"); await pg.wait_for_timeout(300)
            await snap("7_magaza")
            # mağaza kaydırmadan sığıyor mu: kartın altı ekranda mı
            fit = await pg.evaluate("""() => { const c = document.querySelector('#ov .card'); if (!c) return null;
                const o = document.querySelector('#ov'); return {kart: Math.round(c.scrollHeight), ekran: innerHeight, tasma: Math.max(0, Math.round(o.scrollHeight - o.clientHeight))}; }""")
            rep["magaza_sigma"] = fit
    except PwError as e:
        rep["akis_hatasi"] = str(e).splitlines()[0][:200] + " (seçiciler değişmiş olabilir, betiği güncelle)"
    report[key] = rep
    await b.close()


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=".qa")
    ap.add_argument("--only", choices=list(DEVICES))
    ap.add_argument("--chrome", default=os.environ.get("KD_CHROME"))
    a = ap.parse_args()
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        print("Playwright yok. Kur: pip install playwright && python -m playwright install chromium"); return 2
    os.makedirs(a.out, exist_ok=True)
    port = free_port()
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
                           cwd=a.root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    url = f"http://127.0.0.1:{port}/game.html"
    report = {}
    try:
        async with async_playwright() as pw:
            for key, dev in DEVICES.items():
                if a.only and key != a.only: continue
                await run_device(pw, key, dev, url, a.out, a.chrome, report)
    finally:
        srv.terminate()
    with open(os.path.join(a.out, "rapor.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    bad = 0
    for key, rep in report.items():
        print(f"\n== {rep['cihaz']} ==")
        if rep.get("not"): print("  NOT:", rep["not"])
        if rep.get("akis_hatasi"): print("  AKIŞ HATASI:", rep["akis_hatasi"]); bad += 1
        if rep["hatalar"]: print("  SAYFA HATASI:", rep["hatalar"][:3]); bad += 1
        if rep.get("fps"):
            f = rep["fps"]; ok = f["ort"] >= FPS_MIN
            print(f"  kare hızı (4x yavaş işlemci, büyük patlama): ort {f['ort']} · en kötü {f['en_kotu']} · kalite {f['kalite']} {'OK' if ok else '< ' + str(FPS_MIN)}")
            if not ok: bad += 1
        if rep.get("cakisma"):
            print("  YASAK BÖLGE ÇAKIŞMASI:"); bad += len(rep["cakisma"])
            for n, z, ox, oy in rep["cakisma"]: print(f"      {n} -> {z} ({ox}x{oy} px)")
        elif "cakisma" in rep: print("  yasak bölge çakışması: yok")
        for name, e in rep["ekranlar"].items():
            ks, kd = e["kucuk_yazi"], e["kucuk_dokunma"]
            bad += len(ks) + len(kd)
            flag = "OK" if not ks and not kd else f"{len(ks)} küçük yazı, {len(kd)} küçük buton"
            print(f"  {name}: {flag}  -> {e['goruntu']}")
            for fs, t in ks[:6]: print(f"      yazı {fs}px: {t}")
            for n, w, h in kd[:6]: print(f"      buton {w}x{h}: {n}")
    print(f"\nEşikler: yazı >= {MIN_FONT}px, dokunma >= {MIN_TAP}px. Rapor: {os.path.join(a.out, 'rapor.json')}")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
