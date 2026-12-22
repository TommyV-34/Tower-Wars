"""Build the game textures from local PNG originals, without touching the source art.

The procedural PNGs are the uncompressed outputs of hacim, gelgit, ocak and
lav_akisi. The card PNGs come from the original Blender render. Neither these
inputs nor Pillow are needed to play or to run duello/kur.py.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "Firtina/duello"
REVIEW = ART.parent / "kontrol"
QUALITY = dict(
    daylight=89, night=90, nearIsle=81, farIsle=80, tinyIsle=80, stone=82, city=83,
    oracle=88, vadi=89, burc=91, cephane=85, brass=85, relics=91, cast=91, metal=85,
    blast=80, kutup=90, pusula=88, kemer=84, cekirdek=86, bilesim=83, bazalt=83,
    puskuru=81, icePlate=87, seaSpray=81, breaker=81, iceNight=84, fay=87,
    yarma=87, toprakTozu=80, sutunlar=84, lavaField=79, kopuk=80, ocak=80,
    yelve=79, poyraz=78, bulut=78, girdap=80, cephe=78, curuf=79, tac=81, kil=78, kor=80,
)
FINE = set("burc relics kutup oracle fay yarma bazalt metal icePlate daylight night cast".split())
SOFT = set("seaSpray toprakTozu puskuru blast breaker bazalt".split())
VOLUMES = set("bulut cephe curuf girdap kil kopuk kor lavaField ocak poyraz tac yelve".split())
SKY = dict(daylight="vadi", night="gece", nearIsle="ada0", farIsle="ada1",
           tinyIsle="ada2", stone="kopru", city="kemerler")
ALIASES = dict(brass="pirinc", relics="hazine", cast="efsane", metal="dokum",
               blast="kirilma", icePlate="liman", seaSpray="serpinti",
               breaker="dalga", iceNight="liman_gece")

# Original indices used by stampV, northNames, the HUD and reaction sprites.
PARTS = {
    "burc": dict(fire=[0], earth=[1]),
    "kutup": dict(water=[0], air=[1]),
    "cephane": dict(base=[0, 9], fire=[4, 5, 6], earth=[1, 2, 3]),
    "vadi": dict(air=[0], fire=[2, 3, 4], earth=[1, 6, 7]),
    "pusula": dict(water=[0, 1, 2, 6, 7, 8], air=[3, 4, 5, 9, 10, 11], ice=[1]),
    "cast": dict(fire=[2], earth=[3]),
    "cekirdek": dict(fire=[0], water=[1], earth=[2]),
    "bilesim": dict(magma=[0], mud=[1], over_earth=[2], over_water=[3]),
    "relics": dict(base=[8]),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--effects", type=Path, default=REVIEW / "indirme/kaynak")
    parser.add_argument("--renders", type=Path, default=ROOT / ".qa/sahne/render")
    parser.add_argument("--output", type=Path, default=ART / "doku")
    args = parser.parse_args()
    out = args.output
    parts = out / "parca"
    src = {k: ART / (ALIASES.get(k, k) + ".png") for k in QUALITY}
    src.update({k: ART.parent / "sahne" / (v + ".png") for k, v in SKY.items()})
    src.update({k: args.effects / (k + ".png") for k in VOLUMES})
    src["oracle"] = REVIEW / "kul-konsept/Volkan-Referans.png"
    maps = ["kul", "buz", "kanyon", "firtina"]
    cards = [args.renders / f"{k}_{layer}.png" for k in maps for layer in ("ufuk", "sur")]
    missing = [str(p) for p in [*src.values(), *cards] if not p.is_file()]
    if missing:
        parser.error("Eksik PNG kaynakları\n" + "\n".join(missing))
    source = (ART / "kalem.js").read_text("utf8")
    atlas = {k: json.loads(v) for k, v in re.findall(r"^ (\w+):(\[\[.*?\]\])", source, re.M)}
    atlas.update(burc=[[0, 0, 623, 1254], [623, 0, 631, 1254]],
                 kutup=[[0, 0, 632, 1254], [632, 0, 622, 1254]])
    parts.mkdir(parents=True, exist_ok=True)

    def encode(key):
        im = Image.open(src[key]).convert("RGBA")
        soft = key in VOLUMES or key in SOFT
        alpha = (85 if soft else 98) if key in FINE else (72 if soft else 88)
        im.save(out / f"{key}.webp", quality=QUALITY[key], alpha_quality=alpha, method=6)
        for group, slots in PARTS.get(key, {}).items():
            # Keep coordinates and transparent gutters intact for the canvas compositor.
            tile = Image.new("RGBA", im.size)
            pad = 0 if key in ("burc", "kutup") else 3
            for i in slots:
                x, y, w, h = atlas[key][i]
                box = x-pad, y-pad, x+w+pad, y+h+pad
                tile.paste(im.crop(box), box)
            tile.save(parts / f"{key}-{group}.webp", quality=QUALITY[key],
                      alpha_quality=97 if key in FINE else 88, method=6)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(encode, QUALITY))
    for key in maps:
        # Match the existing card's shipped resolution, independent of the larger render.
        im = Image.open(args.renders / f"{key}_ufuk.png").convert("RGB")
        with Image.open(ROOT / f"img/sahne/{key}_ufuk.webp") as old:
            im = im.resize(old.size, Image.Resampling.LANCZOS)
        im.save(parts / f"{key}-kart.webp", quality=78, method=6)
        im = Image.open(args.renders / f"{key}_sur.png").convert("RGBA")
        im.paste((0, 0, 0, 0), (0, im.height//4, im.width, im.height))
        im.save(parts / f"{key}-arma.webp", quality=80, method=6)


if __name__ == "__main__":
    main()
