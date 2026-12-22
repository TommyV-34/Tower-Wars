"""Kale Düellosu denge simülasyonu (insan modeliyle).

Kullanım (repo kökünde):
    python .claude/skills/oyun-incelemesi/scripts/denge.py insan            # insan-insan, tek raunt, tüm element çiftleri x 4 harita
    python .claude/skills/oyun-incelemesi/scripts/denge.py usta             # eski hassas model (karşılaştırma için)
    python .claude/skills/oyun-incelemesi/scripts/denge.py bot --seviye kolay   # insan (oyuncu 0) vs bot (oyuncu 1)
    python .claude/skills/oyun-incelemesi/scripts/denge.py seri             # tam seri: mağaza dahil, geri dönüş ve "biriktir" stratejisi
    python .claude/skills/oyun-incelemesi/scripts/denge.py yukseltme        # her yükseltmenin 1. seviye değeri
Seçenekler:
    --n 12            her eşleşme için maç sayısı
    --ayar "JS"       oyun yüklendikten sonra çalışacak deneme ayarı, ör. "__kd.PW.airshield.cost=70"
    --gurultu 0.11    insan modelinin nişan hatası
    --kaydet          sonucu .qa/denge_<mod>.json'a yazar ve bir önceki kayıtla farkını gösterir
    --harita buz,kul  yalnız bu haritalar (hızlı deneme)
    --chrome PATH     belirli bir tarayıcı (yoksa Playwright Chromium, o da yoksa Edge/Chrome)
"""
import argparse, asyncio, json, os, time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
HERE = os.path.dirname(os.path.abspath(__file__))
ELS = ['fire', 'water', 'earth', 'air']; MAPS = ['kul', 'buz', 'kanyon', 'firtina']
TR = {'fire': 'Ateş', 'water': 'Su', 'earth': 'Toprak', 'air': 'Hava', 'kul': 'Kül Vadisi', 'buz': 'Donmuş Geçit', 'kanyon': 'Kırık Kanyon', 'firtina': 'Fırtına Zirvesi'}
BOTMODEL = {'kolay': dict(noise=.09, grid=6, pw=.45), 'orta': dict(noise=.05, grid=8, pw=.7), 'zor': dict(noise=.025, grid=10, pw=.85)}


class BalanceServer(ThreadingHTTPServer):
    # Altı bağımsız sayfa görsellerini ve seslerini paralel ister.
    request_queue_size = 128


class Quiet(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass



async def launch(pw, chrome):
    tries = [dict(executable_path=chrome)] if chrome else []
    tries += [dict(), dict(channel="msedge"), dict(channel="chrome")]
    last = None
    for kw in tries:
        try: return await pw.chromium.launch(args=["--no-sandbox"], **kw)
        except Exception as e: last = e
    raise SystemExit("Tarayıcı açılamadı. 'python -m playwright install chromium' çalıştır. Son hata: %s" % last)


def jobs_for(a):
    H = dict(noise=a.gurultu, naive=True, tez=True, core=a.cekirdek, windErr=a.ruzgar)
    U = dict(noise=.03, naive=False, tez=True)
    pairs = [(x, y) for x in ELS for y in ELS if x != y]
    J = []
    if a.mod in ('insan', 'usta'):
        M = H if a.mod == 'insan' else U
        for mp in MAPS:
            for x, y in pairs: J.append(dict(kind='round', a=x, b=y, map=mp, models=[M, M], opts=dict(map=mp)))
    elif a.mod == 'bot':
        B = dict(BOTMODEL[a.seviye], naive=False, bot=True)
        for mp in MAPS:
            for x, y in pairs: J.append(dict(kind='round', a=x, b=y, map=mp, models=[H, B], opts=dict(map=mp), lvl=a.seviye))
    elif a.mod == 'yukseltme':
        UPS = ['hp', 'ammo', 'cost', 'dmg', 'energy']
        RARES = ['treasure', 'haggle', 'vanguard', 'resonance', 'luck', 'compass', 'last', 'vampire', 'hunter', 'sig_fire', 'sig_water', 'sig_earth', 'sig_air']
        items = a.ogeler.split(',') if a.ogeler else ['yok'] + UPS + RARES
        for up in items:
            sig = up.startswith('sig_') and up[4:]
            for mp in MAPS:
                for x, y in pairs:
                    if sig and x != sig: continue
                    o = dict(map=mp)
                    if up in UPS: o['up'] = [{up: 1}, None]
                    elif up != 'yok': o['rare'] = [{up: 1}, None]
                    J.append(dict(kind='round', a=x, b=y, map=mp, up=up, models=[H, H], opts=o))
    elif a.mod == 'nadir_seri':
        # ekonomi kartları tek rauntta ölçülemez: oyuncu 0 seriye kartla başlar, seri kazanma oranı
        items = a.ogeler.split(',') if a.ogeler else ['yok', 'treasure', 'hunter', 'haggle', 'last', 'vampire']
        for it in items:
            for k in range(a.n):
                J.append(dict(kind='series', grp=it, models=[H, H], opts=dict(policy=['oncelik', 'oncelik'], give=[None if it == 'yok' else it, None])))
    elif a.mod == 'tempo':
        # raunt süresi: insan modeli bota karşı tam seri (mağaza dahil); her raunt tur sayısı, harita ve raunt numarasıyla
        B = dict(BOTMODEL[a.seviye], naive=False, bot=True)
        for k in range(a.n * 4):
            J.append(dict(kind='series', grp='tempo', models=[H, B], opts=dict(policy=['oncelik', 'oncelik']), lvl=a.seviye))
    elif a.mod == 'seri':
        for k in range(48):
            J.append(dict(kind='series', grp='esit', models=[H, H], opts=dict(policy=['oncelik', 'oncelik'])))
            J.append(dict(kind='series', grp='biriktir', models=[H, H], opts=dict(policy=['biriktir', 'oncelik'])))
            J.append(dict(kind='series', grp='nadirsiz', models=[H, H], opts=dict(policy=['oncelik', 'oncelik'], rares=False)))
    return J


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mod', choices=['insan', 'usta', 'bot', 'seri', 'yukseltme', 'nadir_seri', 'tempo'])
    ap.add_argument('--seviye', default='kolay', choices=['kolay', 'orta', 'zor'])
    ap.add_argument('--n', type=int, default=12)
    ap.add_argument('--ayar', default='')
    ap.add_argument('--gurultu', type=float, default=.11)
    ap.add_argument('--cekirdek', type=float, default=.3, help='insan modelinin atışların ne kadarında çekirdek/küre aradığı')
    ap.add_argument('--ruzgar', type=float, default=.06, help='insan modelinin rüzgâr okuma hatası')
    ap.add_argument('--kaydet', action='store_true')
    ap.add_argument('--root', default='.')
    ap.add_argument('--chrome', default=None)
    ap.add_argument('--ogeler', default=None, help='yukseltme modunda yalnız bu öğeler, ör. yok,hp,vanguard')
    ap.add_argument('--harita', default=None, help='virgülle haritalar, ör. buz,kul (yalnız insan/usta/bot)')
    a = ap.parse_args()
    if a.harita:
        global MAPS; MAPS = [m for m in a.harita.split(',') if m in MAPS]
    from playwright.async_api import async_playwright
    simjs = open(os.path.join(HERE, 'sim_insan.js'), encoding='utf-8').read()
    # İşletim sistemi portu bağlarken seçer. İlk sayfadan önce sunucu dinlemede.
    srv = BalanceServer(('127.0.0.1', 0), partial(Quiet, directory=a.root))
    port = srv.server_port
    Thread(target=srv.serve_forever, daemon=True).start()
    try:
        async with async_playwright() as pw:
            b = await launch(pw, a.chrome)
            pages = []
            for _ in range(6):
                pg = await b.new_page(viewport={"width": 400, "height": 300})
                await pg.goto(f"http://127.0.0.1:{port}/game.html"); await pg.wait_for_timeout(400)
                await pg.add_script_tag(content=simjs)
                if a.ayar: await pg.evaluate(a.ayar)
                pages.append(pg)
            J = jobs_for(a); q = asyncio.Queue(); [q.put_nowait(j) for j in J]; res = []
            gercek_bot = await pages[0].evaluate("!!(window.__kd&&__kd.botShot)")

            async def worker(pg):
                while not q.empty():
                    j = q.get_nowait()
                    if j.get('lvl') and gercek_bot: await pg.evaluate(f"__kd.BOT.lvl='{j['lvl']}'")
                    if j['kind'] == 'round':
                        js = f"(()=>{{const r=[];for(let s=1;s<={a.n};s++)r.push(kdRound('{j['a']}','{j['b']}',s*17+101,{json.dumps(j['models'])},{json.dumps(j['opts'])}));return r}})()"
                    else:
                        ns = 1 if a.mod == 'nadir_seri' else 'Math.max(2,Math.round(%d/4))' % a.n
                        js = f"(()=>{{const r=[];for(let s=1;s<={ns};s++)r.push(kdSeries(s*31+{len(res)}*977+7,{json.dumps(j['models'])},{json.dumps(j['opts'])}));return r}})()"
                    res.append((j, await pg.evaluate(js)))
            t0 = time.time()
            await asyncio.gather(*[worker(p) for p in pages])
            await b.close()
    finally:
        srv.shutdown()
        srv.server_close()
    out = summarize(a, res, gercek_bot); out['sure_sn'] = round(time.time() - t0)
    show(a, out)
    if a.kaydet:
        os.makedirs(os.path.join(a.root, '.qa'), exist_ok=True)
        path = os.path.join(a.root, '.qa', f"denge_{a.mod}{'_'+a.seviye if a.mod=='bot' else ''}.json")
        if os.path.exists(path):
            old = json.load(open(path, encoding='utf-8')); print("\nÖnceki kayıtla fark:"); diff(old, out)
        json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print("kaydedildi:", path)


def pct(w, n): return round(100 * w / n, 1) if n else None


def summarize(a, res, gercek_bot):
    out = {'mod': a.mod, 'n': a.n, 'ayar': a.ayar, 'tarih': time.strftime('%Y-%m-%d %H:%M')}
    if a.mod in ('insan', 'usta', 'bot'):
        el = {e: [0, 0] for e in ELS}; mp = {m: {e: [0, 0] for e in ELS} for m in MAPS}
        first = [0, 0]; side0 = [0, 0]; turns = []; sh = re = hi = dm = 0
        for j, rs in res:
            for o in rs:
                w = o['winner']; x, y = j['a'], j['b']
                for e in (x, y): el[e][1] += 1; mp[j['map']][e][1] += 1
                we = x if w == 0 else y; el[we][0] += 1; mp[j['map']][we][0] += 1
                first[1] += 1; first[0] += w == o['firstShooter']; side0[1] += 1; side0[0] += w == 0
                turns.append(o['turns']); st = o['st']; sh += sum(st['shots']); re += sum(st['react']); hi += sum(st['hits']); dm += sum(st['dmg'])
        out['element'] = {e: pct(*el[e]) for e in ELS}
        out['harita'] = {m: {e: pct(*mp[m][e]) for e in ELS} for m in MAPS}
        out['ilk_atan'] = pct(*first); out['tur'] = round(sum(turns) / len(turns), 1)
        out['tepkime_atis'] = pct(re, sh); out['isabet'] = pct(hi, sh); out['hasar_atis'] = round(dm / max(1, sh), 1)
        if a.mod == 'bot': out['bot_kazanir'] = round(100 - pct(*side0), 1); out['gercek_bot'] = gercek_bot; out['seviye'] = a.seviye
    elif a.mod == 'yukseltme':
        u = {}
        for j, rs in res:
            for o in rs: u.setdefault(j['up'], [0, 0]); u[j['up']][1] += 1; u[j['up']][0] += o['winner'] == 0
        out['yukseltme'] = {k: pct(*v) for k, v in u.items()}
    elif a.mod == 'tempo':
        R = {}; M = {}; S = []
        for j, rs in res:
            for o in rs:
                S.append(o['turns'])
                for r in o.get('rl', []):
                    R.setdefault(r['round'], []).append(r['turns']); M.setdefault(r['map'], []).append(r['turns'])
                    M.setdefault((r['map'], r['round']), []).append(r['turns'])
        av = lambda v: round(sum(v) / len(v), 1) if v else None
        out['tempo'] = {'seri_tur': av(S), 'raunt': {k: av(v) for k, v in sorted(R.items())},
                        'harita': {m: av(M.get(m, [])) for m in MAPS},
                        'harita_raunt': {f'{m}/{r}': av(M.get((m, r), [])) for m in MAPS for r in (1, 2, 3)},
                        'en_uzun_raunt': max((t for v in R.values() for t in v), default=None),
                        'p90_raunt': {k: sorted(v)[int(len(v) * .9)] for k, v in sorted(R.items())},
                        'p90_harita': {m: sorted(M[m])[int(len(M[m]) * .9)] for m in MAPS if M.get(m)},
                        'uzun_oran': round(100 * sum(t > 36 for v in R.values() for t in v) / max(1, sum(len(v) for v in R.values())), 1)}
    elif a.mod in ('seri', 'nadir_seri'):
        g = {}
        for j, rs in res:
            for o in rs:
                d = g.setdefault(j['grp'], {'n': 0, 'r1_kaybeden_kazanir': 0, 'p0': 0, 'raunt': 0})
                d['n'] += 1; d['r1_kaybeden_kazanir'] += o['r1loser'] == o['winner']; d['p0'] += o['winner'] == 0; d['raunt'] += o['rounds']
        out['seri'] = {k: {'r1_kaybeden_seriyi_kazanir': pct(v['r1_kaybeden_kazanir'], v['n']), 'oyuncu0_kazanir': pct(v['p0'], v['n']),
                          'ort_raunt': round(v['raunt'] / v['n'], 2), 'n': v['n']} for k, v in g.items()}
    return out


def show(a, o):
    print(f"[{o['mod']}] n={o['n']} {o['sure_sn']} sn" + (f"  ayar: {o['ayar']}" if o['ayar'] else ''))
    if 'element' in o:
        print("Element  " + "  ".join(f"{TR[e]} %{o['element'][e]}" for e in ELS))
        for m in MAPS: print(f"  {TR[m]:16}" + "  ".join(f"{TR[e]} %{o['harita'][m][e]}" for e in ELS))
        print(f"İlk atan kazanır %{o['ilk_atan']} · raunt {o['tur']} tur · isabet %{o['isabet']} · atış başı hasar {o['hasar_atis']} · tepkimeli atış %{o['tepkime_atis']}")
        if 'bot_kazanir' in o: print(f"BOT ({o['seviye']}) KAZANIR %{o['bot_kazanir']}" + ("" if o['gercek_bot'] else "  (gerçek bot fonksiyonu yok, bot modeli kullanıldı)"))
    if 'yukseltme' in o:
        y = o['yukseltme']; b = y.get('yok')
        print("Yükseltmeli taraf kazanır" + (f" (yükseltmesiz %{b})" if b is not None else "") + ":")
        for k, v in y.items(): print(f"  {k:10} %{v}" + (f"  ({v-b:+.1f})" if b is not None and k != 'yok' else ''))
    if 'tempo' in o:
        t = o['tempo']; print(f"Seri ort. {t['seri_tur']} tur (iki taraf toplam) · raunt no'ya göre {t['raunt']} · en uzun {t['en_uzun_raunt']}")
        print("Harita: " + "  ".join(f"{TR[m]} {t['harita'][m]}" for m in MAPS))
        print(f"%90 raunt: {t['p90_raunt']} · %90 harita: {t['p90_harita']} · 36 turdan uzun raunt %{t['uzun_oran']}")
        print("Harita/raunt: " + "  ".join(f"{k} {v}" for k, v in t['harita_raunt'].items() if v))
    if 'seri' in o:
        for k, v in o['seri'].items(): print(f"  {k}: {v}")


def diff(old, new):
    def walk(a, b, path=''):
        if isinstance(b, dict):
            for k in b: walk(a.get(k) if isinstance(a, dict) else None, b[k], path + '.' + str(k))
        elif isinstance(b, (int, float)) and isinstance(a, (int, float)) and abs(b - a) >= 1:
            print(f"  {path[1:]}: {a} -> {b}")
    walk(old, new)


if __name__ == '__main__':
    asyncio.run(main())
