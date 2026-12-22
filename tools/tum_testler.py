"""Bütün testleri sırayla koşar ve GEÇTİ / KALDI yazar.

Kullanım (repo kökünde):  python tools/tum_testler.py [--hizli]
- Yerel sunucuyu (8765) ve iki yerel MQTT broker'ını (8883, 8884) kendisi açar.
- Testlerin ekran görüntüleri .qa/testler/ altına düşer.
- telefon-kontrolu bulgu sayısı .qa/telefon_taban.json ile karşılaştırılır; artarsa KALDI.
--hizli: telefon-kontrolu yalnız i14, denge duman testi atlanır.
Çıkış kodu: hepsi geçerse 0.
"""
import json, os, subprocess, sys, time, re
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QA = os.path.join(ROOT, '.qa'); OUT = os.path.join(QA, 'testler')
PY = sys.executable


def run(cmd, cwd=OUT, timeout=1500):
    t = time.time()
    print('Başladı', os.path.basename(cmd[1]), flush=True)
    try:
        env = dict(os.environ, PYTHONIOENCODING='utf-8')
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout, env=env)
        if r.returncode:
            print((r.stdout + r.stderr)[-1000:], flush=True)
        return r.returncode, r.stdout + r.stderr, round(time.time() - t)
    except subprocess.TimeoutExpired as e:
        return -1, 'ZAMAN AŞIMI ' + str(e), round(time.time() - t)


def main():
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass
    hizli = '--hizli' in sys.argv
    os.makedirs(OUT, exist_ok=True)
    # Two cold browsers can request dozens of textures and sounds together.
    class LocalServer(ThreadingHTTPServer):
        request_queue_size = 128

    class StaticFiles(SimpleHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def log_message(self, fmt, *args):
            pass

    httpd = LocalServer(('127.0.0.1', 8765), partial(StaticFiles, directory=ROOT))
    Thread(target=httpd.serve_forever, daemon=True).start()
    procs = []
    bdir = os.path.join(ROOT, 'tools', 'broker')
    for port in ('8883', '8884'):
        procs.append(subprocess.Popen(['node', 'broker.js', port], cwd=bdir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    time.sleep(1.5)
    res = []
    try:
        T = os.path.join(ROOT, 'tools')
        code, out, sec = run([PY, os.path.join(T, 'test_rules2.py')])
        ok = 'errs 0' in out and 'PAGEERRORS []' in out
        res.append(('test_rules2', ok, sec, out))
        code, out, sec = run([PY, os.path.join(T, 'test_bot.py')])
        ok = 'OVER' in out and 'ERR []' in out
        res.append(('test_bot', ok, sec, out))
        code, out, sec = run([PY, os.path.join(T, 'test_relay.py')])
        ok = 'STATES EQUAL: True' in out and 'GAME OVER' in out and 'PAGEERR' not in out
        res.append(('test_relay', ok, sec, out))
        code, out, sec = run([PY, os.path.join(T, 'test_relay_rejoin.py')])
        ok = 'EQUAL True' in out and out.rstrip().endswith('[]')
        res.append(('test_relay_rejoin', ok, sec, out))
        code, out, sec = run([PY, os.path.join(T, 'test_surum.py')])
        res.append(('test_surum', 'SURUM OK' in out, sec, out))
        code, out, sec = run([PY, os.path.join(T, 'test_arka_plan.py')])
        res.append(('test_arka_plan', 'ARKA PLAN OK' in out, sec, out))
        pc = os.path.join(ROOT, '.claude', 'skills', 'telefon-kontrolu', 'scripts', 'phone_check.py')
        args = [PY, pc, '--root', ROOT, '--out', os.path.join(QA, 'telefon')] + (['--only', 'i14'] if hizli else [])
        code, out, sec = run(args, cwd=ROOT)
        rp = os.path.join(QA, 'telefon', 'rapor.json'); n = None
        if os.path.exists(rp):
            rep = json.load(open(rp, encoding='utf-8'))
            n = count_findings(rep)
        base_p = os.path.join(QA, 'telefon_taban.json')
        base = json.load(open(base_p, encoding='utf-8')) if os.path.exists(base_p) else None
        ok = 'AKIŞ HATASI' not in out and n is not None
        msg = f'bulgu {n}'
        if ok and not hizli:
            if base is None: json.dump({'bulgu': n}, open(base_p, 'w')); msg += ' (taban kaydedildi)'
            elif n > base['bulgu']: ok = False; msg += f' > taban {base["bulgu"]}'
            else: msg += f' (taban {base["bulgu"]})'
        res.append(('telefon-kontrolu', ok, sec, msg + '\n' + out[-3000:]))
        if not hizli:
            dg = os.path.join(ROOT, '.claude', 'skills', 'oyun-incelemesi', 'scripts', 'denge.py')
            code, out, sec = run([PY, dg, 'insan', '--n', '2'], cwd=ROOT)
            ok = code == 0 and 'Element' in out
            res.append(('oyun-incelemesi (duman)', ok, sec, out))
    finally:
        httpd.shutdown()
        httpd.server_close()
        for p in procs: p.terminate()
    allok = True
    for name, ok, sec, out in res:
        print(f"{'GEÇTİ' if ok else 'KALDI'}  {name}  ({sec} sn)")
        if not ok: allok = False; print('   ' + out[-2500:].replace('\n', '\n   '))
    json.dump([(n, o, s) for n, o, s, _ in res], open(os.path.join(QA, 'son_testler.json'), 'w'))
    for n, o, s, out in res: open(os.path.join(OUT, n.split()[0] + '.log'), 'w', encoding='utf-8').write(out)
    print('HEPSİ GEÇTİ' if allok else 'BAŞARISIZ TEST VAR')
    sys.exit(0 if allok else 1)


def count_findings(rep):
    n = 0
    def walk(x):
        nonlocal n
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ('kucuk_yazi', 'kucuk_dokunma') and isinstance(v, list): n += len(v)
                else: walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(rep); return n


if __name__ == '__main__':
    main()
