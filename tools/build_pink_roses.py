"""Splits the roses into planes, and goes on past the canvas with its own paint.
Run from the project root, one call per part (they can run together):
python tools/build_pink_roses.py background | pieces | stem"""
import os
import sys
import numpy as np
from PIL import Image
from painting_tools import SIZE, blur, grow, save_height, save_loose_piece, spread_colors
from real_paint import CANVAS, WIDTH, paint
from pink_roses_shapes import SIDE, WIDE, canvas, masks, objects, order, painting, signature

OUTPUT = 'static/worlds/pink-roses/'
os.makedirs(OUTPUT, exist_ok=True)
# How far each piece goes on under the ones in front, so no gap opens when they move
UNDER = 34
# The stem goes on below the canvas
BELOW = 1000


def shrink(mask, softness=1.5):
    return np.asarray(Image.fromarray(np.uint8(blur(np.uint8(mask) * 255, softness))).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)[..., None] / 255


def cut_grain(known, count, size, random):
    """Pieces of brushwork with soft borders, without their colour: any stain would be seen twice"""
    filled = spread_colors(painting, known)
    grain = np.clip(filled.mean(-1) / np.maximum(blur(filled, 18).mean(-1), 6), .7, 1.35) * 128
    # Loose specks of thick white would be seen again and again
    known = known & ~grow(np.abs(blur(grain, 2) / 128 - 1) > .1, 4)
    ys, xs = np.nonzero(known)
    pieces = []
    for _ in range(count * 200):
        if len(pieces) == count:
            break
        index, half = random.integers(len(xs)), int(random.uniform(*size))
        x, y = xs[index], ys[index]
        if min(x, y) < half or max(x, y) + half > SIZE:
            continue
        window = np.s_[y - half:y + half, x - half:x + half]
        rows, columns = np.mgrid[-1:1:half * 2j, -1:1:half * 2j]
        turn = np.arctan2(rows, columns)
        reach = .85 + sum(random.uniform(-.07, .07) * np.cos(turn * k + random.uniform(0, 6.3)) for k in (2, 3, 5))
        alpha = np.clip((reach - np.hypot(rows, columns)) / .5, 0, 1)
        if (alpha > 0)[~known[window]].any():
            continue
        alpha = alpha * alpha * (3 - 2 * alpha)
        pieces.append(Image.fromarray(np.uint8(np.dstack([np.repeat(grain[window][..., None], 3, 2), alpha * 255]))))
    return pieces


def build_background():
    random = np.random.default_rng(11)
    wall = canvas & ~grow(objects, 9)
    unsigned = wall & ~signature
    pieces = cut_grain(unsigned, 120, (55, 125), random)
    print('background pieces:', len(pieces))
    # Each side goes on with the colours it has at the border, wandering in and out so they make no stripes
    small = Image.fromarray(np.uint8(spread_colors(painting, unsigned))[16:1524, SIDE + 16:SIDE + WIDE - 16]).resize((71, 98), Image.Resampling.BOX)
    small = blur(np.asarray(small), 1.5)
    rows, across = np.mgrid[0:288, 0:288].astype(float)
    away = np.hypot(np.maximum(np.maximum(108 - across, across - 178), 0), np.maximum(np.maximum(95 - rows, rows - 192), 0))
    share = np.clip(away / 40, 0, 1)

    def wander(cells):
        noise = Image.fromarray(np.uint8(random.uniform(0, 255, (cells, cells)))).resize((288, 288), Image.Resampling.BICUBIC)
        return blur(np.asarray(noise), 3) / 127.5 - 1
    down = np.clip(rows - 95 + share * (wander(9) * 34 + wander(22) * 14), 2, 95).astype(int)
    right = np.clip(across - 108, 0, 70)
    # Away from the border it takes its colours from further inside the canvas
    right = np.clip(right + share * (np.where(right < 35, 1, -1) * 14 + wander(9) * 26 + wander(22) * 12), 2, 68).astype(int)
    plan = blur(small[down, right], 3.5) * (1 + share * wander(12) * .05)[..., None]
    inside = np.pad(small, ((95, 95), (108, 109), (0, 0)), 'edge')
    plan = np.clip(np.where((away > 0)[..., None], plan, inside), 0, 255)
    plan = blur(plan, 1.5)
    layer = np.asarray(Image.fromarray(np.uint8(plan)).resize((WIDTH, WIDTH), Image.Resampling.BICUBIC), float)
    grain = Image.new('RGBA', (WIDTH, WIDTH), (128, 128, 128, 255))
    dabs = []
    for place in [(x, y) for x in range(-40, WIDTH + 40, 88) for y in range(-40, WIDTH + 40, 88)]:
        x, y = random.normal(place, 22)
        dabs.append((x, y, pieces[random.integers(len(pieces))], random.uniform(1.3, 2.), random.normal(0, 14) + random.choice([0, 180]), 1.))
    random.shuffle(dabs)
    paint(grain, dabs)
    layer = layer * np.asarray(grain, float)[..., :1] / 128

    # Uneven borders, so no straight line is left
    def border():
        return np.interp(np.arange(SIZE), np.linspace(0, SIZE, 60), random.uniform(8, 70, 60))
    ys, xs = np.mgrid[0:SIZE, 0:SIZE]
    ragged = (xs > SIDE + 16 + border()[:, None]) & (xs < SIDE + WIDE - 18 - border()[:, None]) & (ys > 16 + border()) & (ys < 1524 - border())
    own = np.maximum(shrink(wall & ragged, 6), shrink(signature & canvas, 6))
    middle = np.s_[CANVAS:CANVAS * 2, CANVAS:CANVAS * 2]
    original = np.asarray(Image.fromarray(np.uint8(painting)).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)
    layer[middle] = layer[middle] * (1 - own) + original * own
    Image.fromarray(np.uint8(np.clip(layer, 0, 255))).save(OUTPUT + 'background.webp', quality=88)


def cut(name):
    """The piece as it was painted, going on a little under the nearer ones with its own colours"""
    mask = masks[name]
    nearer = np.any([masks[other] for other in order[:order.index(name)]] or [np.zeros_like(canvas)], 0)
    # Not the thin sprigs, nor what only passes near another flower
    thick = grow(grow(mask, -8), 8)
    under = grow(thick, {'rose-left': 6, 'stem': 14}.get(name, UNDER)) & nearer
    # Well inside the flowers, or it would show past their edges when they move
    under &= grow(mask, 3) | grow(nearer | mask, -16)
    # No loose strands
    under &= grow(grow(mask | under, -13), 13)
    known = mask & ~grow(nearer, 5)
    filled = spread_colors(painting, known)
    weave = painting.mean(-1) - blur(painting, 5).mean(-1)
    filled = filled + np.where(under, np.clip(np.roll(weave, 40, 1), -9, 9), 0)[..., None]
    colors = np.where((mask & ~grow(nearer, 3))[..., None], painting, filled)
    return np.clip(colors, 0, 255), blur(np.uint8(mask | under) * 255, 1.2)


def build_pieces():
    heights = []
    for name in order:
        if name == 'stem':
            continue
        colors, alpha = cut(name)
        Image.fromarray(np.uint8(np.dstack([colors, alpha]))).save(f'{OUTPUT}{name}.webp', quality=92, exact=True)
        if name.startswith('rose') or name == 'bud':
            save_height(OUTPUT + 'volume.png', masks[name])
            heights.append(np.asarray(Image.open(OUTPUT + 'volume.png')))
    Image.fromarray(np.max(heights, 0)).save(OUTPUT + 'volume.png')
    save_loose_piece(painting, OUTPUT + 'petal.webp', [(x + SIDE, y) for x, y in [(697,1160),(706,1153),(718,1157),(729,1172),(735,1192),(727,1212),(708,1212),(697,1195)]])


def build_stem():
    colors, alpha = cut('stem')
    tall = np.zeros((SIZE + BELOW, SIZE, 4))
    tall[:SIZE] = np.dstack([colors, alpha])
    # Its last stretch, unrolled and laid back and forth along a line that goes on bending the same way
    first, last = 1345, 1512
    def middle(y):
        return np.interp(y, [1340, 1395, 1440, 1485, 1536], [852, 871, 883, 899, 910]) + SIDE
    for y in range(last - 14, SIZE + BELOW):
        back = (y - last) % (2 * (last - first))
        source = last - back if back <= last - first else first + back - (last - first)
        source = min(max(source, first), last)
        ahead = max(y - last, 0)
        center = middle(last) + ahead * .24 - ahead ** 2 * .00006
        columns = np.arange(-26, 27)
        row = np.dstack([colors, alpha])[source, np.round(middle(source) + columns).astype(int)]
        half = 12.5 + np.sin(y / 90) * 1.2 + np.sin(y / 37) * .6
        row[:, 3] = np.clip((half - np.abs(columns)) / 3 + .5, 0, 1) * 255
        place = np.round(center + columns).astype(int)
        share = np.clip((y - last + 14) / 14, 0, 1)
        tall[y, place] = tall[y, place] * (1 - share) + row * share
        if y >= last:
            tall[y, :place[0]] = tall[y, place[-1] + 1:] = 0
    Image.fromarray(np.uint8(tall)).save(OUTPUT + 'stem.webp', quality=92, exact=True)
    print('stem y:', round(-BELOW / SIZE, 3))


for part in sys.argv[1:]:
    {'background': build_background, 'pieces': build_pieces, 'stem': build_stem}[part]()
