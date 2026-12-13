# Ses hazırlama: art/ses/ altındaki kaynak seslerden oyunun snd/ klasörünü üretir.
# Seçim tools/ses_secim.json'da: {"hit": [{"src": "kenney_impact/Audio/impactPlank_medium_000.ogg", "kaynak": "Kenney Impact Sounds", "lisans": "CC0"}], ...}
# Anahtarlar oyundaki SND listesiyle aynı; müzik için muzik_menu, muzik_kul, muzik_buz, muzik_kanyon, muzik_firtina.
# Her efekt: baş/son sessizliği kırpılır, mono 44.1 kHz MP3 (80 kbps), ortalama seviye -20 dB'ye çekilir (tepe en fazla -1 dB).
# Müzik: stereo MP3 (128 kbps), ortalama -22 dB. Sonra snd/liste.json ve docs/SES_KAYNAKLARI.md yazılır.
# Kullanım: python tools/ses_hazirla.py   (ffmpeg: pip install imageio-ffmpeg)
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'art', 'ses')
OUT = os.path.join(ROOT, 'snd')
SEC = os.path.join(ROOT, 'tools', 'ses_secim.json')
DOC = os.path.join(ROOT, 'docs', 'SES_KAYNAKLARI.md')

try:
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
    FF = 'ffmpeg'


def mean_db(path, extra=()):
    r = subprocess.run([FF, '-hide_banner', '-i', path, *extra, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='ignore')
    m = re.search(r'mean_volume: (-?[\d.]+) dB', r.stderr); x = re.search(r'max_volume: (-?[\d.]+) dB', r.stderr)
    return (float(m.group(1)) if m else -30.0), (float(x.group(1)) if x else 0.0)


def conv(src, dst, music):
    trim = [] if music else ['-af', 'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse']
    tmp = dst + '.wav'
    subprocess.run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-i', src, *trim, '-ac', '1' if not music else '2', '-ar', '44100', tmp], check=True)
    mean, peak = mean_db(tmp)
    gain = (-22.0 if music else -20.0) - mean
    gain = min(gain, -1.0 - peak)  # tepe -1 dB'yi geçmesin
    subprocess.run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-i', tmp, '-af', f'volume={gain:.2f}dB',
                    '-codec:a', 'libmp3lame', '-b:a', '128k' if music else '80k', dst], check=True)
    os.remove(tmp)


def main():
    sec = json.load(open(SEC, encoding='utf-8'))
    os.makedirs(OUT, exist_ok=True)
    liste, rows, total = {}, [], 0
    for key, items in sec.items():
        if key.startswith('_'):
            continue
        music = key.startswith('muzik_')
        names = []
        for i, it in enumerate(items):
            src = os.path.join(SRC, it['src'])
            if not os.path.exists(src):
                print('YOK:', it['src']); continue
            name = f'{key}.mp3' if len(items) == 1 else f'{key}_{i + 1}.mp3'
            conv(src, os.path.join(OUT, name), music)
            names.append(name); total += os.path.getsize(os.path.join(OUT, name))
            rows.append((name, it.get('kaynak', ''), os.path.basename(it['src']), it.get('lisans', '')))
        if names:
            liste[key] = names
    # artık seçilmeyen eski dosyaları sil
    keep = {n for v in liste.values() for n in v}
    for f in os.listdir(OUT):
        if f.endswith('.mp3') and f not in keep:
            os.remove(os.path.join(OUT, f))
    json.dump(liste, open(os.path.join(OUT, 'liste.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(DOC, 'w', encoding='utf-8') as f:
        f.write('# Ses kaynakları\n\n`tools/ses_hazirla.py` yazar; elle düzenleme. Seçim `tools/ses_secim.json`, kaynak dosyalar `art/ses/`.\n\n')
        f.write('| Dosya | Kaynak | Orijinal ad | Lisans |\n|---|---|---|---|\n')
        for r in rows:
            f.write('| `snd/%s` | %s | %s | %s |\n' % r)
    sfx = sum(os.path.getsize(os.path.join(OUT, n)) for k, v in liste.items() if not k.startswith('muzik_') for n in v)
    print(f'{len(rows)} dosya · efektler {sfx / 1024:.0f} KB · toplam {total / 1024:.0f} KB')


if __name__ == '__main__':
    main()
