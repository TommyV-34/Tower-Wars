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
        data = subprocess.run([FF, "-v", "error", "-i", "-", "-f", "f32le", "-ac", "1",
                               "-ar", str(SR), "-"], input=raw, capture_output=True, check=True)
        x = np.frombuffer(data.stdout, dtype="<f4")
        start = np.flatnonzero(abs(x) > .02 * max(abs(x)))[0]
        return x[max(0, start - 180):]
    raise KeyError(name)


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
        m = Mix(.23)
        m.add("wood_hammer_01", .72, 1.19, hi=4600)
        m.add("lock_open_01", .59, 1.27, .008, cut=.025*i, length=.1, hi=8300)
        m.save(f"ui{i}", .08, .76)
        m = Mix(.95)
        m.add(f"bfh1_glass_hit_0{i}", .62, .79)
        m.add("bfh1_glass_falling_01", .29, 1.12, .03, length=.26)
        m.save("fuse1" if i == 1 else "pup1", .35, .84)


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    mechanism()
    masonry()
    details()
