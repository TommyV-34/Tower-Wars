"""Measure the four cuts in actual rendered pixels on both HUD tracks."""
from io import BytesIO
from math import tan, radians, ceil
from PIL import Image, ImageChops
from test_aktarim import ROOT, CLOCK, START, PHONE, server, sync_playwright

OUT = ROOT / "Firtina/kontrol/can_bari"
SCALE = PHONE["device_scale_factor"]
GEOMETRY = """() => Array.from(document.querySelectorAll('.meterV'), m => {
 const r=m.getBoundingClientRect(),i=m.querySelector('i'),box=i.getBoundingClientRect();
 return [(r.left+r.right)/2,(r.top+r.bottom)/2,parseFloat(getComputedStyle(m).width),
         (box.left+box.right)/2,parseFloat(getComputedStyle(i).width),r.bottom]
})"""


def cuts(diff, side, bar, health, maximum):
    x, y, w, center, fill, _ = bar
    direction = 1 if side else -1
    want = max(3, health / maximum * w) if health else 0
    assert abs(fill - want) < .05, (bar, health, maximum)
    assert abs(center - x - direction * (w - fill) / 2) < .1, bar
    # Account for the slanted frame and measure only the center scanline.
    row = int(y * SCALE)
    mid = x * SCALE + direction * tan(radians(18)) * (row + .5 - y * SCALE)
    groups = []
    for col in range(int(mid - w*SCALE/2)-2, ceil(mid + w*SCALE/2)+2):
        if max(diff.getpixel((col, row))) < 3:
            continue
        if not groups or col != groups[-1][-1]+1:
            groups.append([])
        groups[-1].append(col)
    assert len(groups) == 4, (health, maximum, side, groups)
    found = [(g[0]+g[-1]+1)/2 for g in groups]
    for i, pos in enumerate(found, 1):
        assert abs(pos - (mid + (i/5-.5)*w*SCALE)) <= 1.5, (pos, bar)
    return found


def measure(pg):
    pg.evaluate("cancelAnimationFrame(energyV.raf)")
    baseline = None
    for maximum in (200, 208, 266):
        for hp in dict.fromkeys([maximum, 200, 160, 147, 60, 10, 1, 0]):
            pg.evaluate("""([hp,max])=>{
                for(const p of S.P){p.cmax=max;p.castle=hp}
                hud(S)
            }""", [hp, maximum])
            pg.wait_for_function("""() => [...document.querySelectorAll('.meterV')]
                .every(m => !m.getAnimations({subtree:true}).some(a=>a.playState==='running'))""")
            bars = pg.evaluate(GEOMETRY)
            assert len(bars) == 2
            clip = dict(x=0, y=0, width=PHONE["viewport"]["width"],
                        height=ceil(max(b[-1] for b in bars))+26)
            raw = pg.screenshot(clip=clip)
            (OUT / f"{maximum}-{hp}.png").write_bytes(raw)
            clean = pg.screenshot(clip=clip, style=".meterV::before,.meterV::after,.meterV i::after{visibility:hidden!important}")
            diff = ImageChops.difference(Image.open(BytesIO(raw)).convert("RGB"),
                                         Image.open(BytesIO(clean)).convert("RGB"))
            positions = [cuts(diff, i, b, hp, maximum) for i, b in enumerate(bars)]
            if baseline is None:
                baseline = positions
            assert positions == baseline, (hp, maximum, positions, baseline)
            print(f"{hp}/{maximum}", positions, "fill px", [b[4] for b in bars])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with server() as url, sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chromium")
        pg = browser.new_page(**PHONE)
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.add_init_script(CLOCK)
        pg.goto(url)
        pg.evaluate(START, "kul")
        pg.wait_for_function("sceneReady() && sceneCover.hidden")
        pg.evaluate("document.querySelector('#ingo')?.click()")
        pg.evaluate("document.fonts.ready")
        measure(pg)
        assert not errors, errors
        print("CAN BARI OK")
        browser.close()
