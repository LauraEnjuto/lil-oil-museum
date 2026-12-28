"""Splits the kiss into planes, and goes on past the canvas with its own strokes and flowers.
Run from the project root, one call per part (they can run together):
python tools/build_kiss.py background | gold | meadow | near | pieces"""
import os
import sys
import numpy as np
from PIL import Image, ImageFilter
from kiss_shapes import SIDE, WIDE, canvas, couple, ground, light, meadow, painting, signature, vines
from painting_tools import SIZE, blur, grow, save_height, save_layer, save_loose_piece, spread_colors
from real_paint import CANVAS, WIDTH, cut_strokes, paint

OUTPUT = 'static/worlds/the-kiss/'
os.makedirs(OUTPUT, exist_ok=True)
wall = canvas & ~grow(couple | ground, 7)
SIDES = (SIDE + 6, SIDE + WIDE - 6)


def shrink(mask, softness=1.5):
    return np.asarray(Image.fromarray(np.uint8(blur(np.uint8(mask) * 255, softness))).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)[..., None] / 255


def to_wide(x, y):
    return CANVAS + (x + SIDE) / 1.5, CANVAS + y / 1.5


def ragged_canvas(random, deepest=56):
    """The canvas with an uneven border, so no straight line is left"""
    def border():
        return np.interp(np.arange(SIZE), np.linspace(0, SIZE, 70), random.uniform(10, deepest, 70))
    ys, xs = np.mgrid[0:SIZE, 0:SIZE]
    return (xs > SIDE + border()[:, None]) & (xs < SIDE + WIDE - border()[:, None]) & (ys > border()) & (ys < SIZE - border())


def put_original(layer, own):
    result = np.array(layer, float)
    middle = np.s_[CANVAS:CANVAS * 2, CANVAS:CANVAS * 2]
    original = np.asarray(Image.fromarray(np.uint8(painting)).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)
    result[middle][..., :3] = result[middle][..., :3] * (1 - own) + original * own
    result[middle][..., 3:] = np.maximum(result[middle][..., 3:], own * 255)
    return result


def save(result, name, first, last):
    image = Image.fromarray(np.uint8(np.clip(result, 0, 255))).crop((0, first, WIDTH, last))
    (image.convert('RGB') if name == 'background' else image).save(f'{OUTPUT}{name}.webp', quality=86)
    print(name, 'y:', round(-((first + last) / 2 - WIDTH / 2) / (CANVAS / 2), 3))


def build_background():
    random = np.random.default_rng(11)
    unsigned = wall & ~grow(signature, 6)
    strokes, colors = cut_strokes(painting, unsigned, 420, 35, 45, random, (34, 90), SIDES, (8, SIZE - 6))
    small = Image.fromarray(np.uint8(spread_colors(painting, unsigned))[:, SIDE + 10:SIDE + WIDE - 10]).resize((63, 96), Image.Resampling.BOX)
    plan = np.pad(np.asarray(small), ((96, 96), (113, 112), (0, 0)), 'symmetric')
    plan = np.asarray(Image.fromarray(plan).filter(ImageFilter.GaussianBlur(2)), float)
    layer = Image.fromarray(np.uint8(plan)).resize((WIDTH, WIDTH), Image.Resampling.BICUBIC).convert('RGBA')
    dabs = []
    for cell, scale in ((84, (1.7, 2.4)), (60, (1.1, 1.7))):
        places = [(x, y) for x in range(-40, WIDTH + 40, cell) for y in range(-40, WIDTH + 40, cell)]
        random.shuffle(places)
        for place in places:
            x, y = random.normal(place, cell * .3)
            wanted = plan[int(np.clip(y / WIDTH * 288, 0, 287)), int(np.clip(x / WIDTH * 288, 0, 287))] + random.normal(0, 16)
            chosen = random.choice(np.argpartition(((colors - wanted) ** 2).sum(1), 14)[:14])
            shift = np.clip(wanted.mean() / colors[chosen].mean(), .88, 1.12)
            dabs.append((x, y, strokes[chosen], random.uniform(*scale), random.normal(0, 16) + random.choice([0, 180]), shift))
    print('background strokes:', len(strokes))
    paint(layer, dabs)
    own = np.maximum(shrink(wall & ragged_canvas(random), 3), shrink(grow(signature, -3) & canvas, 5))
    save(put_original(layer, own), 'background', 0, WIDTH)


def build_gold():
    """The brightest dabs of the wall, loose in the air around the canvas: never in front of it"""
    random = np.random.default_rng(5)
    bright = grow(wall & ~grow(signature, 6) & (light > 104), 3) & wall
    strokes, colors = cut_strokes(painting, bright, 130, 35, 50, random, (16, 46), SIDES, (8, SIZE - 6))
    print('gold strokes:', len(strokes))
    layer = Image.new('RGBA', (WIDTH, WIDTH))
    left, top = to_wide(-60, -50)
    right, bottom = to_wide(WIDE + 60, SIZE + 50)
    dabs = []
    while len(dabs) < 620:
        # In drifts, not evenly spread
        center = random.uniform(0, WIDTH, 2)
        for x, y in random.normal(center, (120, 75), (random.integers(4, 13), 2)):
            if not (left < x < right and top < y < bottom):
                dabs.append((x, y, strokes[random.integers(len(strokes))], random.uniform(.7, 1.45), random.normal(0, 25), random.uniform(1.05, 1.3)))
    paint(layer, dabs)
    save(np.array(layer, float), 'gold', 0, WIDTH)


def cut_flowers(known, count, size, tall, random):
    """Pieces of the meadow with a broken edge, big enough to keep whole flowers"""
    ys, xs = np.nonzero(known)
    pieces = []
    for _ in range(count * 200):
        if len(pieces) == count:
            break
        index, half = random.integers(len(xs)), int(random.uniform(*size))
        high = int(half * tall)
        x, y = xs[index], ys[index]
        if y + high > SIZE or y < high or x < half:
            continue
        window = np.s_[y - high:y + high, x - half:x + half]
        rows, across = np.mgrid[-1:1:high * 2j, -1:1:half * 2j]
        turn = np.arctan2(rows, across)
        reach = .84 + sum(random.uniform(-.07, .07) * np.cos(turn * k + random.uniform(0, 6.3)) for k in (2, 3, 5, 8))
        alpha = np.clip((reach - np.hypot(rows, across)) / .16, 0, 1)
        if ((alpha > 0) & ~known[window]).sum() > 0:
            continue
        pieces.append(Image.fromarray(np.uint8(np.dstack([painting[window], alpha * 255]))))
    return pieces


def build_meadow(name):
    random = np.random.default_rng(len(name) * 7)
    near = name == 'near'
    inner = canvas & meadow
    inner &= grow(inner, -3)
    flowery = inner & ~grow(vines, -4)
    flowers = cut_flowers(flowery, 90, (34, 74), .8, random)
    hanging = cut_flowers(inner & grow(vines, -3), 60, (30, 52), 1.7, random)
    print(name, 'flowers:', len(flowers), 'vines:', len(hanging))

    rows, across = np.mgrid[0:WIDTH, 0:WIDTH].astype(np.float32)
    rows, across = (rows - CANVAS) * 1.5, (across - CANVAS) * 1.5 - SIDE
    nodes = np.linspace(-SIZE - SIDE, SIZE * 2, 56)
    wobble = random.normal(0, 1, 56)
    if near:
        top = np.interp(nodes, [-1800, -900, -300, 300, 900], [1500, 1590, 1640, 1660, 1720]) + wobble * 16
        end = [(1500, 790), (1800, 800), (2300, 815), (3072, 790)]
    else:
        top = np.interp(nodes, [-1800, -1100, -500, 0, 240, 480, 800, 890], [1240, 1270, 1345, 1330, 1310, 1370, 1300, 1290]) + wobble * 12 * ((nodes < -40) | (nodes > 900))
        # It ends in the air on the right, as it was painted
        end = [(1290, 868), (1390, 888), (1490, 878), (1536, 876), (1800, 872), (2300, 850), (3072, 820)]
    levels = np.linspace(1200, 3072, 60)
    rim = np.interp(levels, *zip(*end)) + random.normal(0, 9, 60) * (levels > 1560)

    dark = np.median(painting[inner & (light < 70)], 0)
    solid = (rows > np.interp(across, nodes, top) + 34) & (across < np.interp(rows, levels, rim) - 95)
    layer = np.zeros((WIDTH, WIDTH, 4), np.uint8)
    layer[..., :3] = dark
    layer[..., 3] = solid * 255
    layer = Image.fromarray(layer)

    dabs = []
    first, last = (1980, 2950) if near else (1800, 2950)
    for cell, scale in ((52, (1.5, 2.1)), (40, (1.2, 1.6))) if near else ((42, (1.15, 1.5)), (34, (.95, 1.2))):
        places = [(x, y) for x in range(-40, 1840, cell) for y in range(first, last + 80, cell)]
        random.shuffle(places)
        for place in places:
            x, y = random.normal(place, cell * .28)
            column, row = (x - CANVAS) * 1.5 - SIDE, (y - CANVAS) * 1.5
            size = random.uniform(*scale)
            falls = column > 470 + random.normal(0, 30)
            if row < np.interp(column, nodes, top) + 26 * size or column > np.interp(row, levels, rim) - (12 if falls else 26) * size:
                continue
            piece = hanging[random.integers(len(hanging))] if falls else flowers[random.integers(len(flowers))]
            # The vines always hang straight down
            turn = random.normal(0, 4) if falls else random.uniform(0, 360)
            dabs.append((x, y, piece, size, turn, random.uniform(.88, 1.06)))
    paint(layer, dabs)
    if near:
        return save(np.array(layer, float), name, 1950, 2900)

    # On the canvas it has its own shape, plus what the couple hides
    result = np.array(layer, float)
    middle = np.s_[CANVAS:CANVAS * 2, CANVAS:CANVAS * 2]
    within = ragged_canvas(random, 40)
    hold = shrink(within, 2)
    behind = couple & (np.arange(SIZE)[:, None] > 1318) & ~grow(~(couple | ground), 8)
    result[middle][..., 3:] *= shrink(meadow | behind) * hold + 1 - hold
    save(put_original(result, shrink(meadow & within, 1.2)), name, 1780, 2900)


def build_pieces():
    save_layer(painting, OUTPUT + 'couple.webp', couple, np.zeros_like(couple), trim=0)
    save_height(OUTPUT + 'volume.png', couple)
    save_loose_piece(painting, OUTPUT + 'petal.webp', [(x + SIDE, y) for x, y in [(22,128),(38,120),(56,132),(58,156),(44,170),(26,158)]])


for part in sys.argv[1:]:
    {'background': build_background, 'gold': build_gold, 'pieces': build_pieces}.get(part, lambda: build_meadow(part))()
