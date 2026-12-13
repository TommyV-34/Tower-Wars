# Hazır kütüphanelerde bulunmayan doğa ve büyü seslerini kodla üretir (telifsiz, CC0 sayılır).
# Çıktı: art/ses/uretim/<ad>.wav  ->  tools/ses_secim.json'dan seçilir, tools/ses_hazirla.py MP3'e çevirir.
# Kullanım: python tools/ses_uret.py
import os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'art', 'ses', 'uretim')
rng = np.random.default_rng(7)


def t(d): return np.arange(int(SR * d)) / SR
def noise(d): return rng.standard_normal(int(SR * d))
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def env(n, a, r, curve=2.0):
    e = np.ones(n); na = max(1, int(SR * a)); e[:na] = np.linspace(0, 1, na)
    tail = np.linspace(1, 0, n - na) ** curve; e[na:] = tail; return e
def sweep_lp(x, f0, f1):
    # parça parça süpürülen alçak geçiren
    out = np.zeros_like(x); k = 2048
    for i in range(0, len(x), k):
        f = f0 + (f1 - f0) * i / len(x); out[i:i + k] = lp(x[i:i + k + 0], max(40, f))
    return out
def crackle(d, rate, lo=1500, hi=6000):
    n = int(SR * d); x = np.zeros(n)
    for _ in range(int(rate * d)):
        p = rng.integers(0, n - 400); L = rng.integers(40, 300)
        x[p:p + L] += rng.standard_normal(L) * np.linspace(1, 0, L) * rng.uniform(.3, 1)
    return bp(x, lo, hi)
def tone(f, d, typ='sine'):
    ph = 2 * np.pi * np.cumsum(np.full(int(SR * d), f) if np.isscalar(f) else f) / SR
    return np.sin(ph)
def norm(x, peak=.9): return x / (np.max(np.abs(x)) + 1e-9) * peak
def save(name, x):
    os.makedirs(OUT, exist_ok=True); x = norm(x)
    fade = int(SR * .01); x[-fade:] *= np.linspace(1, 0, fade)
    wavfile.write(os.path.join(OUT, name + '.wav'), SR, (x * 32767).astype(np.int16))


def main():
    # uçuş: kısa, alçalan hava sesi
    d = .7; n = noise(d); save('whoosh', bp(n, 300, 2400) * env(len(n), .25, 0, 1.5) * .8)
    # buhar: tıslayan yükselen bulut
    d = 1.3; n = hp(noise(d), 2500); save('steam', n * env(len(n), .06, 0, 1.6) + .3 * lp(noise(d), 300) * env(len(n), .02, 0, 3))
    # magma: alçak gümbürtü + kabarcık + çıtırtı
    d = 1.5; x = lp(noise(d), 160, 4) * 2.5
    bub = np.zeros(int(SR * d))
    for _ in range(14):
        p = rng.integers(0, len(bub) - 6000); f = rng.uniform(90, 220); L = rng.integers(2500, 6000)
        bub[p:p + L] += np.sin(2 * np.pi * np.cumsum(np.linspace(f, f * 1.8, L)) / SR) * np.linspace(1, 0, L) ** 2
    save('magma', (x + .5 * bub + .6 * crackle(d, 40)) * env(int(SR * d), .03, 0, 1.3))
    # ateş fırtınası: uğuldayan alev ve çıtırtı
    d = 1.6; r = bp(noise(d), 120, 900) * (1 + .5 * np.sin(2 * np.pi * 5 * t(d)))
    save('firestorm', (r + .8 * crackle(d, 90, 2000, 7000)) * env(int(SR * d), .15, 0, 1.4))
    # çamur: ıslak ağır şapırtı
    d = .8; sp = lp(noise(d), 500, 4) * env(int(SR * d), .005, 0, 4) * 3
    gl = np.sin(2 * np.pi * np.cumsum(np.linspace(180, 70, int(SR * d))) / SR) * env(int(SR * d), .01, 0, 3)
    save('mud', sp + .6 * gl)
    # don: kristal çatırtı + parıltı
    d = 1.4; cr = crackle(d, 60, 3000, 9000) * env(int(SR * d), .01, 0, 1.5)
    sh = sum(tone(f, d) * rng.uniform(.2, .5) for f in (1760, 2349, 2637, 3520)) * env(int(SR * d), .02, 0, 2.5) * .25
    save('freeze', cr + sh)
    # kum fırtınası: savrulan rüzgâr
    d = 1.8; w = bp(noise(d), 400, 3000); m = .6 + .4 * np.sin(2 * np.pi * 1.3 * t(d) + 1)
    save('sand', w * m * env(int(SR * d), .35, 0, 1.2) + .4 * hp(noise(d), 5000) * env(int(SR * d), .1, 0, 2))
    # aşırı yükleme: yükselen güç dalgası + akor
    d = 1.2; f = np.linspace(110, 330, int(SR * d))
    ch = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in (1, 1.5, 2, 3))
    save('over', ch * env(int(SR * d), .5, 0, 1.2) * .6 + .5 * bp(noise(d), 800, 4000) * env(int(SR * d), .6, 0, 1))
    # zayıf nokta kırıldı: taş/cam kırılışı
    d = 1.0; br = hp(noise(d), 1200) * env(int(SR * d), .002, 0, 6) * 2
    pings = sum(tone(fq, d) * env(int(SR * d), .001, 0, 5) * .3 for fq in (1320, 1870, 2490))
    save('zone', br + lp(noise(d), 200) * env(int(SR * d), .005, 0, 4) * 2 + pings + .6 * crackle(d, 50, 1500, 6000) * env(int(SR * d), .0, 0, 2))
    # harita uyarısı: uğursuz alçak uğultu, yükselen
    d = 2.0; f = np.linspace(55, 82, int(SR * d))
    dr = np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    save('warn', dr * env(int(SR * d), 1.2, 0, 1.5) * (1 + .3 * np.sin(2 * np.pi * 3 * t(d))))
    # volkan: derin patlama + uzun gümbürtü + kül çıtırtısı
    d = 2.6; bo = lp(noise(d), 120, 4) * env(int(SR * d), .01, 0, 2.2) * 4
    save('volcano', bo + .5 * bp(noise(d), 200, 1200) * env(int(SR * d), .05, 0, 2) + .5 * crackle(d, 70) * env(int(SR * d), .3, 0, 1))
    # deprem: alt titreşim + kaya tıkırtıları
    d = 2.4; ru = lp(noise(d), 70, 4) * 6 * (1 + .6 * np.sin(2 * np.pi * 7 * t(d))) * env(int(SR * d), .3, 0, 1.4)
    rk = np.zeros(int(SR * d))
    for _ in range(22):
        p = rng.integers(0, len(rk) - 3000); L = rng.integers(600, 2500)
        rk[p:p + L] += bp(rng.standard_normal(L), 400, 2500) * np.linspace(1, 0, L) ** 2 * rng.uniform(.3, 1)
    save('quake', ru + rk * .8)
    # buzlu dalga: kabarıp kırılan dalga
    d = 2.4; wv = noise(d); n = len(wv); e = np.concatenate([np.linspace(0, 1, n // 2) ** 2, np.linspace(1, 0, n - n // 2) ** 1.5])
    save('wave', sweep_lp(wv, 300, 3000) * e + .4 * crackle(d, 40, 3000, 8000) * e)
    # yıldırım: keskin çatırtı + uzun gök gürültüsü
    d = 2.6; cr = hp(noise(d), 1500) * env(int(SR * d), .001, 0, 14) * 3
    rb = lp(noise(d), 180, 4) * env(int(SR * d), .08, 0, 1.6) * 3.5 * (1 + .4 * np.sin(2 * np.pi * 2.3 * t(d)))
    save('thunder', cr + rb)
    print('üretildi:', OUT)


if __name__ == '__main__':
    main()
