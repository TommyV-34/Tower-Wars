"""Alev Perdesi için döngüsel, saydam 8×4 karelik WebP üretir."""
from pathlib import Path
import numpy as np
from PIL import Image

W, H = 96, 320
y, x = np.mgrid[0:H, 0:W]
h = 1 - (y + .5) / H
x = 2 * (x + .5) / W - 1


def clip(a):
    return np.clip(a, 0, 1)


def frame(t):
    # Dalga boyları farklı, yukarı taşınan katmanlar. Tüm fazlar 2π'de birleşir.
    a = h * 11 - t * 2
    b = h * 25 - t * 4
    u = x + .09 * np.sin(a + x * 3) + .048 * np.sin(b + x * 5)
    u += .022 * np.sin(h * 132 - t * 13 + x * 13) * np.sin(h * 71 - t * 8 - x * 26)
    u += .037 * np.sin(h * 54 - t * 7 + x * 11) + .016 * np.sin(h * 99 - t * 9 - x * 18)
    noise = .5 + .24 * np.sin(22 * u + b) + .16 * np.cos(36 * u - a) + .1 * np.sin(60 * u - b)
    r = np.abs(u) / (.71 - .37 * h)
    tip = .86 + .10 * np.sin(8 * u + a) + .07 * np.sin(19 * u - b)
    edge = clip((tip - h) * 6) * clip((1 - h) * 10)
    burn = clip(1.1 - r + .75 * (noise - .5)) * edge
    veil = np.exp(-4 * x*x) * clip((1 - h) * 3)
    # Üç ayrı ateş dili soğuyan uçlara doğru incelir.
    strands = np.zeros_like(x)
    for j in (-1, 0, 1):
        d = u - .365 * j * (1 - .39*h) - .14 * np.sin(a + j * 2)
        strands += np.exp(-(d / (.068 - .041*h))**2) * clip(1.5 - h - abs(j)*.34) * edge
    heat = clip(.45 * burn + .49 * strands + .32 * (1 - h)**5 + .19 * noise)
    alpha = clip(.22 * veil + burn * .60 + strands * .89) * clip((1 - np.abs(x))*6)
    rgb = (clip(.66 + heat*.82), clip(.08 + heat**2*.83), clip(.018 + heat**4*.46))
    return Image.fromarray(np.uint8(255 * np.dstack((*rgb, alpha))))


if __name__ == '__main__':
    atlas = Image.new("RGBA", (8 * W, 4 * H))
    for i in range(32):
        atlas.paste(frame(i * np.pi / 16), (i % 8 * W, i // 8 * H))
    atlas.save(Path(__file__).resolve().parents[1] / "img/alev_perdesi.webp", quality=82, method=5, alpha_quality=78)
