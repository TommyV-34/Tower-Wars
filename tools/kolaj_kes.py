# Pembe zeminli kolajları (art/kaynak) kesip oyunun görsel yuvalarına koyar. Gerekli: pip install pillow numpy scipy
# Kullanım: python tools/kolaj_kes.py   (hangi kaynak varsa onu işler; sonunda WebP'ye çevirir)
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'art', 'kaynak')
IMG = os.path.join(ROOT, 'img')
P = np.array([255, 0, 255], np.float32)


def load(name):
    for ext in ('.png', '.jpeg', '.jpg'):
        f = os.path.join(SRC, name + ext)
        if os.path.exists(f): return np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    return None


def alpha_of(im):
    pink = np.minimum(im[..., 0], im[..., 2]) - im[..., 1]
    return np.clip((215 - pink) / (215 - 120), 0, 1)


def cut(im, box, min_px=300, edge=10):
    """box=(x0,y0,x1,y1) hücresindeki nesneyi saydam RGBA olarak, sıkı kırpılmış döndürür."""
    x0, y0, x1, y1 = box
    # zeminin gerçek rengi (jpeg'de tam #FF00FF değil): hücrenin kenar şeridinin ortancası
    e = np.concatenate([im[y0:y0 + 6, x0:x1].reshape(-1, 3), im[y1 - 6:y1, x0:x1].reshape(-1, 3)])
    BG = np.median(e[(np.minimum(e[:, 0], e[:, 2]) - e[:, 1]) > 150], axis=0) if ((np.minimum(e[:, 0], e[:, 2]) - e[:, 1]) > 150).any() else P
    sub = im[y0:y1, x0:x1].copy(); a = alpha_of(sub)
    lab, n = ndimage.label(a > .5)
    if n:
        sizes = ndimage.sum(a > .5, lab, range(1, n + 1))
        keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > min_px])
    else: keep = a > .5
    keep = ndimage.binary_dilation(keep, iterations=5)
    a = a * keep
    aa = np.clip(a, 1e-3, 1)[..., None]
    sub = np.where(aa < .999, (sub - (1 - aa) * BG) / aa, sub); sub = np.clip(sub, 0, 255)
    # zemine yakın (kenar, duman, parıltı) pikseller: pembe tonu sök. İçerideki mor (kristal vb.) korunur.
    near = ndimage.distance_transform_edt(a > .5) < edge
    mn = np.minimum(sub[..., 0], sub[..., 2]); ex = np.clip(mn - sub[..., 1] - np.where(near | (a < .9), 6, 30), 0, None) * (near | (a < .999))
    sub[..., 0] -= ex; sub[..., 2] -= ex
    a[a < .04] = 0
    ys, xs = np.where(a > 0)
    rgba = np.dstack([sub, a * 255]).astype(np.uint8)[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return Image.fromarray(rgba, 'RGBA')


def square(t, size, pad=.05):
    s = max(t.size); p = int(s * pad); S = s + 2 * p
    c = Image.new('RGBA', (S, S), (0, 0, 0, 0)); c.paste(t, ((S - t.size[0]) // 2, (S - t.size[1]) // 2))
    return c.resize((size, size), Image.LANCZOS)


def grid(im, cols, rows):
    H, W, _ = im.shape
    return [(c * W // cols, r * H // rows, (c + 1) * W // cols, (r + 1) * H // rows) for r in range(rows) for c in range(cols)]


def save(img, *path):
    f = os.path.join(IMG, *path); os.makedirs(os.path.dirname(f), exist_ok=True); img.save(f, optimize=True); print('  ', os.path.relpath(f, ROOT))


def main():
    im = load('pu')
    if im is not None:
        print('pu'); keys = ['gold', 'crate', 'repair', 'rage', 'shield', 'charge', 'mystery']
        for k, b in zip(keys, grid(im, 4, 2)): save(square(cut(im, b), 160), 'pu', k + '.png')
    im = load('zayif')
    if im is not None:
        print('zayif'); keys = ['watch', 'core', 'vault', 'watch_kirik', 'core_kirik', 'vault_kirik']
        for k, b in zip(keys, grid(im, 3, 2)): save(square(cut(im, b), 128, .02), 'zone', k + '.png')
    im = load('sutun')
    if im is not None:
        # üç hal aynı ölçekte, tabana hizalı: sağlam halin yüksekliği 512 px olur
        print('sutun'); parts = [cut(im, b) for b in grid(im, 3, 1)]
        sc = 512 / parts[0].size[1]; W = max(int(p.size[0] * sc) for p in parts)
        for k, t in zip(['kanyon_sutun', 'kanyon_sutun_catlak', 'kanyon_sutun_kirik'], parts):
            t = t.resize((max(1, int(t.size[0] * sc)), max(1, int(t.size[1] * sc))), Image.LANCZOS)
            c = Image.new('RGBA', (W, 512), (0, 0, 0, 0)); c.paste(t, ((W - t.size[0]) // 2, 512 - t.size[1])); save(c, k + '.png')
    im = load('mancinik')
    if im is not None:
        # yan yana iki parça: gövde (solda), kol (sağda, yatay; dönme göbeği sol ucunda, kepçe sağda)
        print('mancinik'); g, k = [cut(im, b) for b in grid(im, 2, 1)]
        save(g.resize((256, max(1, int(256 * g.size[1] / g.size[0]))), Image.LANCZOS), 'parca', 'mancinik_govde.png')
        save(k.resize((384, max(1, int(384 * k.size[1] / k.size[0]))), Image.LANCZOS), 'parca', 'mancinik_kol.png')
    im = load('kristal')
    if im is not None:
        # yan yana dört kristal: Ateş, Su, Toprak, Hava; hepsi aynı yüksekliğe
        print('kristal')
        for e, b in zip(('fire', 'water', 'earth', 'air'), grid(im, 4, 1)):
            t = cut(im, b); save(t.resize((max(1, int(t.size[0] * 192 / t.size[1])), 192), Image.LANCZOS), 'parca', 'kristal_' + e + '.png')
    im = load('kubbe')
    if im is not None:
        # siyah zemin, 2x2: kubbe dokusu, çatlak 1 / çatlak 2, çatlak 3. Oyunda ekran karışımıyla çizilir (siyah görünmez).
        print('kubbe')
        for name, (x0, y0, x1, y1) in zip(('kubbe', 'kubbe_catlak1', 'kubbe_catlak2', 'kubbe_catlak3'), grid(im, 2, 2)):
            sub = im[y0 + 4:y1 - 4, x0 + 4:x1 - 4]; m = sub.max(axis=2) > 18
            ys, xs = np.where(m)
            t = Image.fromarray(sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8), 'RGB')
            save(t.resize((512, 256), Image.LANCZOS), 'parca', name + '.png')
    for el in ('fire', 'water', 'earth', 'air'):
        im = load('kale_' + el)
        if im is None: continue
        # hasarlı haller asıl kale resmiyle aynı çerçeveye oturur: genişlik ve taban hizası asıl resimden
        print('kale_' + el); bp = os.path.join(SRC, 'img', 'castle_' + el + '.png'); base = Image.open(bp if os.path.exists(bp) else os.path.join(IMG, 'castle_' + el + '.png')).convert('RGBA')
        bb = base.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()
        parts = [cut(im, b, 2000, 60) for b in grid(im, 2, 1)]
        sc = (bb[2] - bb[0]) / parts[0].size[0]
        for k, t in zip(('hasar', 'yikik'), parts):
            t = t.resize((max(1, int(t.size[0] * sc)), max(1, int(t.size[1] * sc))), Image.LANCZOS)
            c = Image.new('RGBA', base.size, (0, 0, 0, 0)); cx = (bb[0] + bb[2]) // 2
            c.alpha_composite(t, (max(0, cx - t.size[0] // 2), max(0, bb[3] - t.size[1]))); save(c, 'castle_' + el + '_' + k + '.png')
    for ext in ('.jpeg', '.jpg', '.png'):
        f = os.path.join(SRC, 'menu_bg' + ext)
        if os.path.exists(f):
            print('menu_bg'); m = Image.open(f).convert('RGB'); m = m.resize((1600, int(1600 * m.size[1] / m.size[0])), Image.LANCZOS)
            m.save(os.path.join(IMG, 'menu_bg.jpg'), quality=80, optimize=True, progressive=True); print('   img/menu_bg.jpg'); break


if __name__ == '__main__':
    main()
    # oyun WebP kullanır: yeni kesilenleri dönüştür, orijinaller art/kaynak/img'ye
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import webp_yap; webp_yap.convert_all()
