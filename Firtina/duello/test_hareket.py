"""Re-render and check with python dortlu_film.py hareket. Run alone to review existing clips."""
from pathlib import Path
import sys
import imageio_ffmpeg as ff
import numpy as np

def check(path):
    frames = ff.read_frames(str(path), pix_fmt='gray', bits_per_pixel=8)
    meta = next(frames)
    assert meta['size'] == (1280, 720) and meta['fps'] == 30, meta
    prev = None
    still = 0
    changes = []
    spikes = []
    tracks = [[], []]
    # The four fixed scenes have different impact windows. Test the two
    # towers independently so a missing second impact cannot pass unnoticed.
    first, last, threshold = {
        'buz': (117, 155, 16), 'kul': (103, 132, 15),
        'firtina': (85, 102, 30), 'kanyon': (110, 138, 12)
    }[path.stem]
    towers = []
    source = []
    for i, frame in enumerate(frames, 1):
        y = np.frombuffer(frame, dtype=np.uint8).reshape(720, 1280)
        sample = y[::4, ::4].astype('int16')
        assert sample.std() > 10, (path, i, 'blank')
        if prev is not None:
            delta = abs(sample - prev).mean()
            changes.append((round(float(delta), 2), i))
            still = still + 1 if delta < .03 else 0
            assert still < 3, (path, i, 'frozen')
        prev = sample
        if i == 30:
            resting = y.astype('int16')
        if i >= 50:
            def difference(box):
                return float(np.mean(abs(y[box] - resting[box])))
            towers.append((i, difference(np.s_[335:625, :165]),
                           difference(np.s_[335:625, -165:])))
            if 60 <= i <= 98 and path.stem in ('kul', 'kanyon'):
                area = np.s_[:230, 285:594] if path.stem == 'kul' else np.s_[200:525, 767:1090]
                source.append(difference(area))
        if path.stem != 'buz':
            continue
        # The clip triggers the first disaster at frame 31. Compare both ship-to-shore
        # corridors before recoil moves the camera at frame 117.
        if i == 45:
            baseline = y.astype('int16')
        if 64 <= i <= 115:
            count = 0
            for side, step in enumerate((1, -1)):
                region = y[453:570, ::step][:, 169:415].astype('int16')
                # One-pixel horizontal noise makes adjacent rows reverse sharply.
                high = abs(2 * region[1:-1] - region[:-2] - region[2:])
                count += int((high > 74).sum())
                diff = abs(region - baseline[453:570, ::step][:, 169:415])
                weight = np.maximum(diff - 30, 0).sum(axis=0)
                pos = np.average(np.arange(region.shape[1]), weights=weight + .01)
                tracks[side].append((pos, weight.sum()))
            spikes.append((count, i))
    assert len(changes) == 224, (path, len(changes))
    print(path.stem, '225 frames, peak changes', sorted(changes, reverse=True)[:3])
    if spikes:
        print('Peak isolated pixels in wave corridors', max(spikes))
        assert max(spikes)[0] < 1000, ('horizontal noise', max(spikes))
        for side, track in enumerate(tracks):
            x, mass = np.array(track).T
            assert mass.max() > 100000 and x[:12].mean() - x[-8:].mean() > 40, ('missing or stationary wave', side)
    if source:
        assert np.median(source) > (11 if path.stem == 'kul' else 27), (path, 'missing eruption or slide')
    for side in (1, 2):
        peak = max(row[side] for row in towers if first <= row[0] <= last)
        tail = np.mean([row[side] for row in towers[-12:]])
        assert peak > threshold and tail < peak * .48, (path, side, 'impact or recovery', peak, tail)

if __name__ == '__main__':
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'kontrol' / 'kesit'
    for key in ('buz', 'kul', 'firtina', 'kanyon'):
        check(root / (key + '.mp4'))
