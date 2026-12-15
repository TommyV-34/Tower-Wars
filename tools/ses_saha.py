"""Kale Düellosu saha kayıtları. python tools/ses_saha.py
numpy, scipy ve imageio-ffmpeg gerekir. docs/SES_KAYNAKLARI.md içindeki CC0 arşivlerini açmadan
art/ses/field altına koy. Müzik ve eski seçki bu işlemden bağımsızdır.
"""
from functools import lru_cache
from pathlib import Path
import subprocess
import zipfile

import imageio_ffmpeg
import numpy as np
from scipy import signal

from ses_hazirla import FIELD_SOURCES

ROOT = Path(__file__).resolve().parents[1]
SRC, DEST = ROOT / "art/ses/field", ROOT / "snd/field"
SR = 44100
FF = imageio_ffmpeg.get_ffmpeg_exe()


def samples(s):
    return int(s * SR)


@lru_cache(None)
def source(name):
    if name.startswith("rpg/"):
        return decode((SRC.parent / "kenney_rpg-audio/Audio" / (name[4:]+".ogg")).read_bytes())
    for path in FIELD_SOURCES:
        if path.endswith(".zip"):
            with zipfile.ZipFile(SRC / path) as z:
                file = next((n for n in z.namelist() if Path(n).stem == name), None)
                if not file:
                    continue
                raw = z.read(file)
        elif Path(path).stem == name:
            raw = (SRC / path).read_bytes()
        else:
            continue
        return decode(raw)
    raise KeyError(name)


def decode(raw):
    data = subprocess.run([FF, "-v", "error", "-i", "-", "-f", "f32le", "-ac", "1",
                           "-ar", str(SR), "-"], input=raw, capture_output=True, check=True)
    x = np.frombuffer(data.stdout, dtype="<f4")
    start = np.flatnonzero(abs(x) > .02 * max(abs(x)))[0]
    return x[max(0, start - 180):]


def band(x, lo, hi):
    return signal.sosfilt(signal.butter(2, (lo, hi), "bandpass", fs=SR, output="sos"), x)


def fade(x, a, b):
    for part, seconds in ((x, a), (x[::-1], b)):
        n = min(len(x), samples(seconds))
        part[:n] *= np.sin(np.linspace(0, np.pi/2, n))**2


class Mix:
    def __init__(self, seconds):
        self.y = np.zeros(samples(seconds))

    def add(self, name, level=1, rate=1, at=0, cut=0, length=None, lo=55, hi=12800, attack=.002, tail=.06, reverse=False):
        x = source(name)[samples(cut):]
        if length:
            x = x[:samples(length)]
        if reverse:
            x = x[::-1]
        x = signal.resample_poly(x, 100, round(100*rate))
        x = band(x, lo, hi)[:len(self.y)-samples(at)]
        # Katmanları en güçlü 40 ms'ye göre eşleştir. Kısa çıtırtılar ezilmesin.
        rms = np.sqrt(np.max(signal.fftconvolve(x*x, np.ones(1764)/1764)))
        fade(x, attack, tail)
        self.y[samples(at):samples(at)+len(x)] += x * (level / rms)

    def save(self, name, space=.15, drive=1., loop=False):
        y = self.y
        if space:
            # Koyu, kısa yansımalar. Hacim çevrimdışı pişirilir.
            rng = np.random.default_rng(718)
            t = np.arange(samples(.78))/SR
            ir = band(rng.normal(size=len(t)), 150, 4200) * np.exp(-t*8)
            ir[:samples(.039)] = 0
            ir /= np.linalg.norm(ir)
            for delay, gain in ((.032,.49), (.074,.37), (.136,.29), (.221,.18)):
                ir[samples(delay)] += gain
            room = signal.fftconvolve(y, ir)[:len(y)]
            y += room * (space * np.linalg.norm(y) / np.linalg.norm(room))
        if loop:
            n = samples(.35)
            theta = np.linspace(0, np.pi/2, n)
            y[:n] = y[-n:]*np.cos(theta) + y[:n]*np.sin(theta)
            y = np.roll(y[:-n], -n)
        else:
            fade(y, .001, min(.18, len(y)/SR*.20))
        y = band(y, 52, 15000)
        rms = np.sqrt(np.max(signal.fftconvolve(y*y, np.ones(4410)/4410)))
        y = .89 * np.tanh(y * (.255 * drive / rms))
        subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                        "-i", "-", "-codec:a", "libmp3lame", "-b:a", "128k", DEST / (name+".mp3")],
                       input=y.astype("<f4").tobytes(), check=True)


def mechanism():
    for i, cut in enumerate((.08,.69,1.35), 1):
        m = Mix(.82)
        m.add("tree_creak", 1.2, .76, cut=cut, attack=.012, hi=7400)
        m.add("wood_squeak_0"+str(1+i%2), .18, .52, .042, hi=2900)
        m.add("wood_cracking_0"+str(i), .09, .56, .18, hi=4200)
        m.save(f"pull{i}", .09, .84)
        m = Mix(.84)
        m.add("lock_open_01", .37, .91, length=.1)
        m.add("wood_cracking_0"+str(i), .52, .88, .015)
        m.add("wood_slam_0"+str(i), .62, .58, .046, hi=3300)
        m.add("wood_hammer_0"+str(1+i%2), 1, .69, .079)
        m.add("wood_squeak_02", .34, 1.38, .035, hi=4200)
        m.add("bang_07", .36, .74, .01, cut=.26, length=.26, hi=2850, attack=.096, tail=.24)
        m.add("bfh1_wood_falling_01", .13, .67, .143)
        m.save(f"launch{i}", .21)
    # Sürekli hava akışı için kaydın ilk darbesini at, iki kuyruğu çaprazla.
    m = Mix(1.6)
    m.add("bang_04", .8, .47, cut=.23, hi=3500)
    m.add("bang_07", .76, .42, cut=.19, reverse=True, hi=4500)
    m.save("whoosh1", 0, loop=True)


def masonry():
    for i, blast in enumerate(("04","02","07"), 1):
        m = Mix(1.28)
        m.add("bfh1_rock_hit_01", 1, .65+.04*i)
        m.add("bang_03", .68, .68, .008, hi=850)
        m.add(f"bfh1_rock_breaking_0{i}", .8, .68, .017)
        m.add(f"bfh1_rock_falling_0{i+2}", .38, .55, .081)
        m.add(f"bfh1_rock_falling_0{i+5}", .15, .63, .212)
        m.save(f"hit{i}", .24)
        m = Mix(1.49)
        m.add("bang_"+blast, .87, .68, hi=2400)
        m.add("bfh1_rock_breaking_02", .55, .47, .023, hi=4600)
        m.add(f"bfh1_rock_falling_0{i}", .21, .45, .161, hi=5000)
        m.save(f"ground{i}", .23)
        m = Mix(1.97)
        m.add("bang_"+blast, 1, .74)
        m.add("bang_03", .85, .5, .025, hi=1600)
        m.add(f"bfh1_rock_breaking_0{i}", .72, .62, .028)
        m.add("wood_breaking_01", .43, .53, .093)
        m.add("bang_05", .22, .49, .186, hi=1450)
        m.add(f"bfh1_rock_falling_0{i+1}", .46, .4, .174)
        m.add(f"bfh1_rock_falling_0{i+5}", .19, .54, .389)
        m.save(f"big{i}", .30, 1.16)
    m = Mix(1.38)
    m.add("bfh1_wood_breaking_04", 1., .6)
    m.add("bfh1_rock_breaking_01", .96, .58, .045)
    m.add("bfh1_glass_breaking_02", .32, .51, .118)
    m.add("bfh1_rock_falling_04", .43, .51, .24)
    m.save("zone1", .22)
    m = Mix(3.14)
    for i, at in enumerate((0, .13, .36, .63, .79, 1.18, 1.67)):
        m.add(f"bfh1_rock_falling_0{i+1}", .63-i*.062, .37+.067*(i%4), at)
        m.add(f"bfh1_rock_breaking_0{1+i%3}", .58-i*.076, .33+.05*(i%3), at+.049)
    m.add("tree_creak", .46, .48, cut=.5, length=.45)
    m.add("bang_03", .77, .39, .14, hi=1150)
    m.add("bang_07", .52, .45, .58, hi=1500)
    m.save("fall1", .32, 1.12)


def details():
    m = Mix(1.58)
    m.add("bfh1_glass_falling_02", .45, .44, length=.16, reverse=True, attack=.13)
    m.add("bfh1_glass_breaking_03", .77, .46, .256)
    m.add("bang_04", .87, .57, .25, hi=2100)
    m.add("bfh1_glass_hit_01", .49, .7, .27)
    m.save("over1", .36)
    for i in (1, 2):
        m = Mix(.83)
        m.add(f"keys_0{i}", .62, .8, .023, length=.3)
        m.add("bfh1_metal_falling_02", .32, 1.2, .088, hi=6600)
        m.add("wood_hammer_02", .6, .88)
        m.save(f"buy{i}", .14)
        m = Mix(.14)
        m.add("rpg/dropLeather", .7, .89+.05*i, attack=.009, hi=1200, tail=.10)
        m.add("rpg/cloth"+str(i+1), .41, 1.12, attack=.014, hi=1650, tail=.11)
        m.save(f"ui{i}", .035, .48)
        m = Mix(.95)
        m.add(f"bfh1_glass_hit_0{i}", .62, .79)
        m.add("bfh1_glass_falling_01", .29, 1.12, .03, length=.26)
        m.save("fuse1" if i == 1 else "pup1", .35, .84)


def wash(m, level, at, length, attack, lo, hi, seed):
    """Rüzgâr, buhar ve su köpüğü için yavaşça dalgalanan geniş bant."""
    rng = np.random.default_rng(seed)
    t = np.arange(samples(length))/SR
    x = band(rng.normal(size=len(t)), lo, hi)
    x *= level / np.std(x)
    x *= .83 + .13*np.sin(t*14.3) + .08*np.sin(t*35.7)
    fade(x, attack, length-attack)
    m.y[samples(at):samples(at)+len(x)] += x


def droplets(m, at, spread, count, seed, depth=1):
    rng = np.random.default_rng(seed)
    for i in range(count):
        f = rng.uniform(280, 1630) * depth
        k = samples(at+spread*rng.random()**1.65)
        t = np.arange(samples(.118)) / SR
        x = np.sin(2*np.pi*f*(t+5.3*t*t))*np.exp(-t*(50+f*.058))
        fade(x, .0015, .025)
        m.y[k:k+len(x)] += x*rng.uniform(.06,.35)


def elements():
    # Elementin doğuşu, ardından tepkime ve etrafta bıraktığı ses.
    m = Mix(1.48)
    m.add("bang_07", .54, .78, cut=.19, length=.23, reverse=True, attack=.16)
    m.add("bang_02", .8, .63, .14, hi=1750)
    m.add("wood_cracking_02", .27, .64, .21)
    m.add("fw_03", .19, .69, .31, hi=5700)
    wash(m, .56, 0, 1.25, .17, 85, 710, 14)
    m.save("pw_fire1", .23)
    m = Mix(1.63)
    wash(m, .52, 0, 1.36, .31, 140, 1560, 68)
    wash(m, .18, .13, 1.1, .19, 1800, 5100, 67)
    droplets(m, .02, 1.05, 230, 87)
    m.add("bfh1_glass_falling_01", .18, .55, .34, hi=6800)
    m.add("bfh1_glass_hit_01", .21, .39, .46, hi=5500)
    m.save("pw_water1", .32)
    m = Mix(1.75)
    m.add("bfh1_rock_breaking_03", .73, .4)
    m.add("bang_03", .53, .46, .063, hi=640)
    m.add("bfh1_rock_hit_01", .87, .42, .17)
    m.add("bfh1_rock_falling_03", .42, .44, .24)
    m.add("bfh1_rock_falling_05", .27, .59, .4)
    m.save("pw_earth1", .24)
    m = Mix(1.6)
    for i, (at, freq) in enumerate(((0,310),(.13,640),(.32,1390))):
        wash(m, .43-i*.09, at, 1.04, .27, freq*.53, freq, i)
    m.add("rpg/cloth3", .28, .63, .18, hi=4200)
    m.add("bang_07", .4, .7, .2, cut=.16, hi=1400, attack=.08)
    m.save("pw_air1", .29)

    for i in (1, 2):
        m = Mix(1.18)
        m.add(f"bfh1_glass_hit_0{i}", .63, .56, hi=5600)
        m.add("wood_hammer_01", .53, .48, hi=820)
        m.add(f"bfh1_glass_breaking_0{i}", .24, .47, .078, hi=4900)
        m.save(f"shield{i}", .35)
        m = Mix(1.36)
        m.add(f"wood_cracking_0{i}", .89, 1.05, hi=7000)
        m.add("bang_04", .58, .73, .039, hi=3400)
        m.add(f"wood_cracking_0{i+1}", .46, .87, .081)
        m.add("bang_03", .31, .6, .105, hi=950)
        m.save(f"zap{i}", .34)
    m = Mix(1.82)
    wash(m, .61, 0, 1.63, .048, 1340, 5680, 310)
    wash(m, .51, .04, 1.35, .33, 280, 1650, 312)
    droplets(m, .25, .85, 190, 321)
    m.save("react_steam1", .15)
    m = Mix(1.83)
    droplets(m, .04, 1.42, 150, 57, .42)
    m.add("bfh1_rock_breaking_02", .36, .48, hi=2400)
    m.add("fw_03", .34, .45, .08, hi=3800)
    wash(m, .28, 0, 1.6, .22, 80, 510, 82)
    m.save("react_magma1", .2)
    m = Mix(1.73)
    wash(m, .65, 0, 1.54, .29, 110, 1990, 87)
    m.add("fw_05", .28, .59, .15, hi=6500)
    m.add("bang_07", .53, .56, .27, hi=2900)
    m.save("react_firestorm1", .22)
    m = Mix(1.3)
    droplets(m, 0, .78, 238, 7, .46)
    m.add("rpg/cloth2", .47, .51, hi=1300)
    m.add("bfh1_rock_breaking_03", .29, .68, .1, hi=1800)
    wash(m, .43, .13, .77, .085, 95, 850, 91)
    m.save("react_mud1", .14)
    m = Mix(1.56)
    m.add("bfh1_glass_falling_02", .41, .54, length=.19, reverse=True, attack=.18)
    m.add("bfh1_glass_breaking_01", .62, .57, .22, hi=6800)
    m.add("bfh1_glass_breaking_03", .42, .89, .32, hi=7200)
    m.add("wood_cracking_02", .57, .44, .26)
    m.save("react_freeze1", .37)
    m = Mix(1.91)
    wash(m, .43, 0, 1.73, .42, 290, 1400, 8)
    m.add("bfh1_rock_falling_03", .27, 1.67, .1)
    m.add("rpg/cloth3", .32, .48, .26)
    m.add("bfh1_rock_breaking_01", .29, 1.16, .34)
    wash(m, .28, .16, 1.42, .81, 560, 3300, 286)
    m.save("react_sand1", .18)


def skies():
    m = Mix(3.9)
    m.add("bang_07", .46, .34, .1, hi=760, attack=.16)
    m.add("fw_03", .22, .32, .21, hi=2700)
    wash(m, .42, 0, 3.78, .57, 62, 446, 6)
    m.save("sky_kul1", .3)
    m = Mix(4.2)
    m.add("bang_03", .7, .42, .29, hi=910, attack=.076)
    m.add("bang_04", .53, .31, .61, hi=770, attack=.11)
    wash(m, .19, 0, 4.1, .54, 120, 1820, 812)
    m.save("sky_firtina1", .34)
    m = Mix(3.75)
    wash(m, .35, 0, 3.6, .85, 189, 720, 134)
    m.add("bfh1_rock_falling_03", .43, .52, .63, hi=2600)
    m.add("bfh1_rock_falling_06", .23, .6, 1.12, hi=1800)
    m.save("sky_kanyon1", .4)
    m = Mix(3.8)
    wash(m, .36, 0, 3.69, 1.24, 410, 1240, 151)
    wash(m, .18, .3, 2.96, 1.16, 840, 895, 172)
    m.add("bfh1_glass_falling_02", .23, .36, .82, hi=3300)
    m.add("wood_cracking_01", .34, .32, 1.14, hi=2900)
    m.save("sky_buz1", .32)



if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    mechanism()
    masonry()
    details()
    elements()
    skies()
