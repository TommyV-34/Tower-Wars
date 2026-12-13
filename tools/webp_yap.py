# img/ altındaki PNG/JPG'leri WebP yapar: oyunda gösterildikleri en büyük boyutun ~2 katına küçültür,
# orijinali art/kaynak/img/ altına (aynı alt klasörle) taşır. Ana ekran simgesi (icon-180.png) PNG kalır.
# kolaj_kes.py iş bitince bunu kendisi çağırır. Elle: python tools/webp_yap.py
import os, shutil
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'img')
KAYNAK = os.path.join(ROOT, 'art', 'kaynak', 'img')
KEEP = {'icon-180.png'}

# en uzun kenar için üst sınır (px). Yol öneki eşleşir; ilk eşleşen kazanır. None: boyuta dokunma.
LIMIT = [('map_', None), ('menu_bg', None), ('castle_', ('h', 360)), ('kanyon_sutun', ('h', 320)),
         ('shop/', 200), ('ic/', 128), ('pu/', 128), ('pr/', 128), ('zone/', 96), ('parca/', 512),
         ('ui_fire', 256), ('ui_medal', 160), ('', 256)]


def limit(rel):
    for pre, v in LIMIT:
        if rel.startswith(pre):
            return v


def convert(path):
    rel = os.path.relpath(path, IMG).replace('\\', '/')
    im = Image.open(path)
    im = im.convert('RGBA') if im.mode in ('RGBA', 'LA', 'P') else im.convert('RGB')
    lim = limit(rel)
    if lim:
        w, h = im.size
        if isinstance(lim, tuple):
            k = lim[1] / h
        else:
            k = lim / max(w, h)
        if k < 1:
            im = im.resize((max(1, round(w * k)), max(1, round(h * k))), Image.LANCZOS)
    dst = os.path.splitext(path)[0] + '.webp'
    q = 80 if im.mode == 'RGB' else 85
    im.save(dst, 'WEBP', quality=q, method=6)
    arch = os.path.join(KAYNAK, rel)
    os.makedirs(os.path.dirname(arch), exist_ok=True)
    shutil.move(path, arch)
    return os.path.getsize(arch), os.path.getsize(dst)


def convert_all():
    before = after = n = 0
    for r, _, fs in os.walk(IMG):
        for f in fs:
            if f in KEEP or not f.lower().endswith(('.png', '.jpg', '.jpeg')):
                continue
            b, a = convert(os.path.join(r, f)); before += b; after += a; n += 1
    if n:
        print(f'WebP: {n} dosya, {before / 1048576:.1f} MB -> {after / 1048576:.1f} MB')
    return before, after, n


if __name__ == '__main__':
    convert_all()
