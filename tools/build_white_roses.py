"""Splits the white roses into planes, and goes on past the canvas with its own paint.
Run from the project root, one call per part (they can run together):
python tools/build_white_roses.py background | cloth | pieces"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from painting_tools import SIZE, blur, grow, save_height, save_layer, save_loose_piece, spread_colors
from real_paint import CANVAS, WIDTH, paint
from white_roses_shapes import EDGE, FOLDS, SIDE, canvas, cloth, light, masks, objects, painting, signature, table

OUTPUT = 'static/worlds/white-roses/'
os.makedirs(OUTPUT, exist_ok=True)
CELLS = 288


def shrink(mask, softness=1.5):
    return np.asarray(Image.fromarray(np.uint8(blur(np.uint8(mask) * 255, softness))).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)[..., None] / 255


def wide_mask(points, softness=0):
    image = Image.new('L', (WIDTH, WIDTH))
    ImageDraw.Draw(image).polygon([(CANVAS + (x + SIDE) / 1.5, CANVAS + y / 1.5) for x, y in points], fill=255)
    return np.asarray(image.filter(ImageFilter.GaussianBlur(softness)), float) / 255


def cut_grain(known, count, size, random, flow=None):
    """Pieces of brushwork with soft borders, without their colour: here the paint is blended, and any stain would be seen twice"""
    filled = spread_colors(painting, known)
    grain = np.clip(filled.mean(-1) / np.maximum(blur(filled, 16).mean(-1), 6), .6, 1.5) * 128
    # The borders of the folds would be seen as spots
    known = known & ~grow(np.abs(blur(grain, 3) / 128 - 1) > .09, 5)
    ys, xs = np.nonzero(known)
    pieces = []
    for _ in range(count * 80):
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
        piece = Image.fromarray(np.uint8(np.dstack([np.repeat(grain[window][..., None], 3, 2), alpha * 255])))
        pieces.append((piece, flow(x - SIDE, y) if flow else 0))
    return pieces


def cover(pieces, inside, random, cell, scale, turn, flow=None):
    """A whole layer of grain, 1 where it changes nothing. With `flow` the brushwork goes along the folds"""
    layer = Image.new('RGBA', (WIDTH, WIDTH), (128, 128, 128, 255))
    dabs = []
    for place in [(x, y) for x in range(-40, WIDTH + 40, cell) for y in range(-40, WIDTH + 40, cell)]:
        x, y = random.normal(place, cell * .25)
        if inside[int(np.clip(y, 0, WIDTH - 1)), int(np.clip(x, 0, WIDTH - 1))]:
            piece, angle = pieces[random.integers(len(pieces))]
            along = flow((x - CANVAS) * 1.5 - SIDE, (y - CANVAS) * 1.5) - angle if flow else 0
            dabs.append((x, y, piece, random.uniform(*scale), along + random.normal(0, turn) + random.choice([0, 180]), 1.))
    random.shuffle(dabs)
    paint(layer, dabs)
    return np.asarray(layer, float)[..., :1] / 128


def enlarge(plan):
    return np.asarray(Image.fromarray(np.uint8(np.clip(plan, 0, 255))).resize((WIDTH, WIDTH), Image.Resampling.BICUBIC), float)


def ragged_canvas(random, deepest):
    """The canvas with an uneven border, so no straight line is left"""
    def border():
        return np.interp(np.arange(SIZE), np.linspace(0, SIZE, 70), random.uniform(6, deepest, 70))
    ys, xs = np.mgrid[0:SIZE, 0:SIZE]
    return canvas & (xs > SIDE + 24 + border()[:, None]) & (xs < SIDE + 1196 - border()[:, None]) & (ys > 14 + border()) & (ys < 1526 - border())


def finish(layer, own, name, first=0, last=WIDTH, alpha=None):
    result = np.dstack([layer, np.full((WIDTH, WIDTH), 255.) if alpha is None else alpha * 255])
    middle = np.s_[CANVAS:CANVAS * 2, CANVAS:CANVAS * 2]
    original = np.asarray(Image.fromarray(np.uint8(painting)).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)
    result[middle][..., :3] = result[middle][..., :3] * (1 - own) + original * own
    image = Image.fromarray(np.uint8(np.clip(result, 0, 255))).crop((0, first, WIDTH, last))
    (image.convert('RGB') if name == 'background' else image).save(f'{OUTPUT}{name}.webp', quality=88)
    print(name, 'y:', round(-((first + last) / 2 - WIDTH / 2) / (CANVAS / 2), 3))


def build_background():
    random = np.random.default_rng(3)
    wall = canvas & ~grow(objects, 7) & ~grow(cloth, 8)
    # Its scratches and stains stay in their place: only plain wall is used again
    even = np.stack([blur(spread_colors(painting, wall)[..., i], 14) for i in range(3)], -1)
    plain = wall & ~grow(np.abs(painting.mean(-1) - even.mean(-1)) > 26, 5)
    pieces = cut_grain(plain, 120, (60, 135), random)
    print('background pieces:', len(pieces))
    small = Image.fromarray(np.uint8(spread_colors(painting, plain))[20:1500, SIDE + 40:SIDE + 1180]).resize((74, 96), Image.Resampling.BOX)
    inner = np.pad(np.asarray(small), ((96, 96), (107, 107), (0, 0)), 'symmetric')
    # Further from the canvas its colours melt into each other
    softer = blur(blur(inner, 20), 20)
    rows, across = np.mgrid[0:CELLS, 0:CELLS]
    far = np.maximum(np.maximum(100 - across, across - 188) / 45, np.maximum(100 - rows, rows - 188) / 45)
    share = np.clip(far, 0, 1)[..., None]
    plan = blur(inner, 4) * (1 - share) + softer * share
    layer = enlarge(plan) * cover(pieces, np.ones((WIDTH, WIDTH), bool), random, 95, (1.3, 2.), 6)
    finish(layer, shrink(wall & ragged_canvas(random, 60), 5), 'background')


def smooth(value):
    value = np.clip(value, 0, 1)
    return value * value * (3 - 2 * value)


def curve(points, steps=8):
    """Rounded line through the points (Catmull-Rom)"""
    p = np.array([points[0], *points, points[-1]], float)
    t = np.linspace(0, 1, steps, endpoint=False)[:, None]
    parts = [b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))) for a, b, c, d in zip(p, p[1:], p[2:], p[3:])]
    return np.vstack([*parts, p[-1:]])


def place_in_folds(across, rows):
    """Which fold each point is in: 0 on the first line of FOLDS, 1 on the second... and how far it is from the last one"""
    place, before = np.full(across.shape, -1.), None
    for index, (_, points) in enumerate(FOLDS):
        line = curve(points)
        distance = np.full(across.shape, np.inf)
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            dx, dy = bx - ax, by - ay
            t = np.clip(((across - ax) * dx + (rows - ay) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
            distance = np.minimum(distance, (across - ax - t * dx) ** 2 + (rows - ay - t * dy) ** 2)
        distance = np.sqrt(distance)
        # What is under the line: everything but the side of the wall
        size, reach = len(across), SIZE * 3
        shape = Image.new('L', (size, size))
        border = [(9000, line[0][1]), *line, (line[-1][0] - 1, -9000), (9000, -9000)]
        ImageDraw.Draw(shape).polygon([((x + SIDE + SIZE) * size / reach, (y + SIZE) * size / reach) for x, y in border], fill=255)
        under = np.asarray(shape) < 128
        if before is not None:
            inside = (place == index - 1) & ~under
            place[inside] = index - 1 + (before / np.maximum(before + distance, 1e-6))[inside]
        place[under] = index
        before = distance
    return place, np.where(place >= len(FOLDS) - 1, before, 0)


def build_cloth():
    """Hangs in folds on the left, comes down to the table and goes away to the right"""
    random = np.random.default_rng(8)
    # Rows of colour of the plan, in pixels of the painting
    cells = 1024
    rows, across = np.mgrid[0:cells, 0:cells] * (SIZE * 3 / cells) + SIZE * 1.5 / cells
    rows, across = rows - SIZE, across - SIZE - SIDE
    # The lines are smooth: measured on a smaller grid, it is much faster
    small = (np.arange(384) + .5) * (SIZE * 3 / 384) - SIZE
    place, past = [np.asarray(Image.fromarray(each.astype(np.float32)).resize((cells, cells), Image.Resampling.BICUBIC), float)
        for each in place_in_folds(*np.meshgrid(small - SIDE, small))]
    # Direction of the folds, in degrees
    down, right = np.gradient(np.asarray(Image.fromarray(place.astype(np.float32)).resize((128, 128), Image.Resampling.BOX)))
    angles = np.degrees(np.arctan2(right, down))

    def flow(x, y):
        row, column = np.clip([(y + SIZE) * 128 / SIZE / 3, (x + SIDE + SIZE) * 128 / SIZE / 3], 0, 127).astype(int)
        return angles[row, column] if x < 480 else -8.
    known = canvas & cloth & ~grow(objects, 6)
    hanging = known & ~grow(table, 8) & ~grow(signature, 6)
    ground = known & grow(table, -8)

    def color_at(x, y, half=14):
        return painting[y - half:y + half, x + SIDE - half:x + SIDE + half].mean((0, 1))
    bright, middle, dark, green = color_at(110, 900), color_at(230, 960), color_at(130, 1240), color_at(250, 1475)
    # Light of each fold: round on top, and falling quickly under the edges that lie over another one
    last = len(FOLDS) - 1
    fold = np.clip(place, 0, last - 1e-6)
    index, part = fold.astype(int), fold % 1
    lights = np.array([each for each, _ in FOLDS])
    rounded = np.where(lights[index] > lights[index + 1], part ** 1.7, part ** .75)
    tone = lights[index] + (lights[index + 1] - lights[index]) * smooth(rounded)
    # Small creases along the cloth, that come and go
    wander = blur(np.asarray(Image.fromarray(np.uint8(random.uniform(0, 255, (14, 14)))).resize((cells, cells), Image.Resampling.BICUBIC)), 12) / 255 - .5
    tone += .07 * np.sin(fold * 15 + wander * 5) * (.5 + wander) + wander * .22
    tone *= 1 - .3 * smooth((-across - 500) / 1200)
    tone = np.clip(tone, 0, 1.05)[..., None]
    folds = np.where(tone > .5, middle + (bright - middle) * (tone - .5) * 2, dark + (middle - dark) * tone * 2)
    # Next to the canvas each fold starts with the colour that it has at the border
    strip = np.s_[270:1440]
    border = blur(painting, 5)[strip, SIDE + 42:SIDE + 66].mean(1)
    column = int((54 + SIDE + SIZE) * cells / SIZE / 3)
    at_border = np.maximum.accumulate(np.interp(np.arange(270, 1440), rows[:, column], place[:, column]))
    going_on = np.stack([np.interp(place, at_border, border[:, i]) for i in range(3)], -1)
    leaving = smooth(np.hypot(np.minimum(across - 40, 0), np.maximum(300 - rows, 0)) / 620)[..., None]
    folds = going_on * (1 - leaving) + folds * leaving
    # To the right it goes on as it left the canvas
    filled = spread_colors(painting, known)
    right = np.clip(rows - (across - 1150) * .05, 0, 1510).astype(int)
    beyond = filled[right, SIDE + 1150]
    folds = np.where((across > 1150)[..., None], beyond, folds)
    # The table, down and to the left
    slope = np.interp(across, [-2000, 0, 100, 450, 700, 920, 1500, 3000], [1470, 1442, 1436, 1400, 1480, 1536, 1700, 2050])
    on_table = np.where(across < 100, np.clip(past / 12, 0, 1), np.clip((rows - slope) / 26 + .5, 0, 1))[..., None]
    lower = np.where(((rows > 1500) & (across > 450))[..., None], color_at(850, 1480) * .9, folds)
    # The cloth leaves its shadow on the table
    shadow = np.where(across < 60, .5 * np.exp(-past / 38) * smooth((60 - across) / 260), 0)[..., None]
    green = green * (1 - shadow)
    outside = lower * (1 - on_table) + green * (1 - .22 * np.clip((rows - 1536) / 700, 0, 1))[..., None] * on_table
    inner = filled[np.clip(rows, 20, 1515).astype(int), np.clip(across, 34, 1180).astype(int) + SIDE]
    # On the left the folds already leave with the colours of the border
    far = np.maximum(np.maximum((60 - across) / 40, (across - 1180) / 260), np.maximum(rows - 1515, 0) / 160)
    share = np.clip(far, 0, 1)[..., None]
    plan = inner * (1 - share) + outside * share
    plan = blur(plan, 1.8)

    shape = wide_mask(EDGE + [(3000,3400),(-1700,3400),(-1700,-1536)], 1.6)
    inside = np.asarray(Image.fromarray(np.uint8(shape * 255)).filter(ImageFilter.GaussianBlur(20))) > 60
    hung, laid = cut_grain(hanging, 120, (34, 85), random, flow), cut_grain(ground, 50, (18, 46), random)
    print('cloth pieces:', len(hung), 'table pieces:', len(laid))
    index = np.arange(WIDTH) * cells // WIDTH
    wide_table = (on_table[..., 0] > .5)[index][:, index]
    layer = enlarge(plan) * cover(hung, inside & ~wide_table, random, 58, (1.2, 1.9), 5, flow) * cover(laid, inside & wide_table, random, 44, (1.8, 2.6), 8)
    own = np.maximum(shrink(known & ragged_canvas(random, 50), 5), shrink(signature & canvas, 7))
    finish(layer, own, 'cloth', alpha=shape)


def build_pieces():
    hidden = np.zeros_like(canvas)
    heights = []
    for name, mask in masks.items():
        save_layer(painting, f'{OUTPUT}{name}.webp', mask, grow(hidden, 2) & mask, trim=0)
        hidden |= mask
        if name != 'leaves':
            save_height(OUTPUT + 'volume.png', mask)
            heights.append(np.asarray(Image.open(OUTPUT + 'volume.png')))
    Image.fromarray(np.max(heights, 0)).save(OUTPUT + 'volume.png')
    save_loose_piece(painting, OUTPUT + 'petal.webp', [(x + SIDE, y) for x, y in [(842,318),(858,302),(882,300),(894,316),(886,332),(862,336)]])


for part in sys.argv[1:]:
    {'background': build_background, 'cloth': build_cloth, 'pieces': build_pieces}[part]()
