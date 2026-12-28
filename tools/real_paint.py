"""Painting with pieces cut out of the real paintings. Shared by the build_*_surroundings.py scripts."""
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageEnhance
from painting_tools import SIZE, blur

# The surroundings are three canvases wide
CANVAS = 1024
WIDTH = CANVAS * 3
OCHRE = np.array([200., 168., 108.])


def prepare(dab, scale, angle, light=1., haze=0., flip=False):
    """Turns, resizes and tints a dab."""
    scale *= CANVAS / SIZE
    dab = dab.resize((max(int(dab.width * scale), 2), max(int(dab.height * scale), 2)), Image.Resampling.LANCZOS)
    if flip:
        dab = dab.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    dab = dab.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    alpha = dab.getchannel('A')
    dab = ImageEnhance.Brightness(dab.convert('RGB')).enhance(light)
    if haze:
        dab = Image.blend(dab, Image.new('RGB', dab.size, tuple(np.uint8(OCHRE))), haze)
    dab.putalpha(alpha)
    return dab


def paint(target, dabs, wrap=(False, False)):
    """Presses the dabs in order, each one centred at its x, y: a list of (x, y, *look)."""
    across, down = ((0, WIDTH, -WIDTH) if each else (0,) for each in wrap)
    with ThreadPoolExecutor(4) as pool:
        for (x, y, *_), dab in zip(dabs, pool.map(lambda each: prepare(*each[2:]), dabs)):
            # What goes out on one side comes in on the other, so the image can be repeated
            for left, top in [(int(x - dab.width / 2) + dx, int(y - dab.height / 2) + dy) for dx in across for dy in down]:
                crop = (max(-left, 0), max(-top, 0), dab.width, dab.height)
                if crop[0] < crop[2] and crop[1] < crop[3] and left < target.width and top < target.height:
                    target.alpha_composite(dab.crop(crop), (max(left, 0), max(top, 0)))


def cut_strokes(painting, known, count, angle, spread, random, size=(64, 150), sides=(0, SIZE), ends=(0, SIZE)):
    """Brushstrokes from the known part of a painting, with their average colour. `sides` and `ends`: where the canvas starts and stops, across and down."""
    light = painting.mean(-1)
    grain = (light - blur(light, 8)) * 2.6
    inner = np.zeros_like(known)
    inner[ends[0] + 4:ends[1] - 4, sides[0] + 4:sides[1] - 4] = True
    ys, xs = np.nonzero(known)
    strokes, colors = [], []
    for _ in range(count * 40):
        if len(strokes) == count:
            break
        index = random.integers(len(xs))
        half = int(random.uniform(*size))
        x, y = xs[index], ys[index]
        left, top = max(x - half, 0), max(y - half, 0)
        window = np.s_[top:min(y + half, SIZE), left:min(x + half, SIZE)]
        rows, columns = np.mgrid[window]
        turn = np.radians(random.normal(angle, spread))
        run = ((columns - x) * np.cos(turn) - (rows - y) * np.sin(turn)) / half
        side = ((columns - x) * np.sin(turn) + (rows - y) * np.cos(turn)) / half
        width = random.uniform(.3, .5)
        # The brush lifts unevenly, and each bristle leaves the canvas at its own point
        tips = [np.interp(side, np.linspace(-1, 1, 13), random.uniform(.72, .96, 13))
            + np.interp(side, np.linspace(-1, 1, 110), random.normal(0, .022, 110)) for _ in range(2)]
        bristles = np.where(run > 0, *tips)
        shape = np.minimum((bristles - np.abs(run)) * 260 + grain[window] * .6, (width - np.abs(side)) * 300 + grain[window])
        mask = (shape > 0) & known[window]
        # The edge of the canvas would leave a straight cut
        if (mask & ~inner[window]).any() or mask.sum() < half * half * width * 2.2:
            continue
        mask = blur(np.uint8(mask) * 255, 2) > 128
        piece = np.dstack([painting[window], blur(np.uint8(mask) * 255, 1.6)])
        strokes.append(Image.fromarray(np.uint8(piece), 'RGBA'))
        colors.append(painting[window][mask].mean(0))
    return strokes, np.array(colors)
