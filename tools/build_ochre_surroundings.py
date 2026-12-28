"""Paints what surrounds the ochre robin with its own real dabs of paint: the background, some loose
dabs in front of it and four planes of grass.
Run from the project root, after build_world.py robin-ochre, one call per part (they can run together):
python tools/build_ochre_surroundings.py background | grass-far | grass-middle | grass-ground | grass-near"""
import sys
import numpy as np
from PIL import Image
from painting_tools import SIZE, blur, grow
from real_paint import CANVAS, OCHRE, WIDTH, paint
from ochre_dabs import BACKGROUND_DABS, COLORS, GRASS_DABS, bird, cut_all, layers, legs, painting, shape_mask, soft

OUTPUT = 'static/worlds/robin-ochre/'
random = np.random.default_rng(12)


def pick(dabs, chances):
    color = random.choice(list(chances), p=list(chances.values()))
    return dabs[color][random.integers(len(dabs[color]))]


def build_background():
    dabs = cut_all(BACKGROUND_DABS)
    known = ~(grow(shape_mask(layers['bird']) | shape_mask(layers['legs']), 14))
    green = (soft[..., 1] - soft[..., 2] > 58) & (soft[..., 1] > soft[..., 0] - 4) | (soft.mean(-1) < 90)
    green[:1100] = False
    known &= ~grow(green, 12)
    known[1415:, 8:100] = False
    background = Image.new('RGBA', (WIDTH, WIDTH), (*np.uint8(OCHRE), 255))

    # A bed of bare ochre strokes first, then all the colours over each other
    strokes = []
    for cell, chances, scale, share in (
        (104, {'bare': .8, 'orange': .2}, (1.3, 2.3), 1),
        (150, {'bare': .5, 'orange': .26, 'red': .13, 'white': .11}, (1.1, 1.9), .9),
    ):
        places = [(x, y) for x in range(0, WIDTH, cell) for y in range(0, WIDTH, cell)]
        random.shuffle(places)
        strokes += [(*random.normal(place, cell * .3), pick(dabs, chances), random.uniform(*scale),
            random.uniform(-40, 40) + random.choice([0, 180]), random.uniform(.93, 1.05), 0., random.random() < .5)
            for place in places if random.random() < share]
    paint(background, strokes, wrap=(True, True))

    # The painting itself stays in the middle
    mask = np.uint8(grow(known, -3)) * 255
    mask[:5] = mask[-5:] = mask[:, :5] = mask[:, -5:] = 0
    original = Image.fromarray(np.uint8(painting)).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS)
    background.paste(original, (CANVAS, CANVAS), Image.fromarray(np.uint8(blur(mask, 4))).resize((CANVAS, CANVAS)))
    background.convert('RGB').save(OUTPUT + 'background.webp', quality=88)

    chances = {'red': .2, 'white': .2, 'orange': .3, 'bare': .3}
    # Loose dabs in front, a few of them over the edge of the canvas
    loose, strokes = Image.new('RGBA', (WIDTH, WIDTH)), []
    for index in range(28):
        along, side = (index % 7 + random.uniform(.2, .8)) / 7 * CANVAS, index // 7
        x, y = [(along, 0), (along, CANVAS), (0, along), (CANVAS, along)][side]
        strokes.append((CANVAS + x, CANVAS + y, pick(dabs, chances), random.uniform(1, 1.6), random.uniform(-40, 40)))
    for _ in range(64):
        x, y = random.uniform(220, WIDTH - 220, 2)
        if max(abs(x - WIDTH / 2), abs(y - WIDTH / 2)) > CANVAS * .62:
            strokes.append((x, y, pick(dabs, chances), random.uniform(.9, 1.5), random.uniform(-50, 50)))
    paint(loose, strokes)
    loose.save(OUTPUT + 'dabs.webp', quality=86)


def build_grass(name, height, scale, top, haze, rows, light=1., gaps=0.):
    """One plane of grass: knife dabs below, upright blades along its edge."""
    dabs = cut_all(GRASS_DABS)
    plane, strokes = Image.new('RGBA', (WIDTH, height)), []
    step = 74 * scale
    wave = np.interp(np.arange(WIDTH), np.linspace(0, WIDTH, 13), random.uniform(-1, 1, 13)) * 46 * scale
    clumps = np.interp(np.arange(WIDTH), np.linspace(0, WIDTH, 17), random.uniform(0, 1, 17))
    for row in range(rows):
        depth = row / max(rows - 1, 1)
        for x in np.arange(-step, WIDTH + step, step):
            x += random.normal(0, step * .4)
            column = int(np.clip(x, 0, WIDTH - 1))
            if clumps[column] < gaps:
                continue
            y = top + wave[column] + row * 46 * scale + random.normal(0, 16 * scale)
            edge = row < 2
            blade = random.random() < (.5 if edge else .1)
            chances = {'lime': .5, 'dark': .5, 'olive': 0.} if blade else {'lime': 0., 'olive': .62, 'dark': .38}
            grown = scale * random.uniform(.8, 1.2) * (1 + depth * .35) * (1 if blade else 1.4)
            strokes.append((x, y - (40 * scale if blade else -30 * scale), pick(dabs, chances), grown,
                random.normal(0, 11 if blade else 30), light * random.uniform(.84, 1.1), haze, random.random() < .5))
    paint(plane, strokes)
    plane.save(f'{OUTPUT}{name}.webp', quality=86)


# Name: height, scale of the dabs, top, haze, rows, light
GRASS = {
    'grass-far': (420, .5, 90, .3, 15),
    'grass-middle': (480, .72, 130, .12, 11),
    'grass-ground': (1000, 1., 170, 0, 19),
    'grass-near': (620, 1.45, 260, 0, 6, .82),
}

for part in sys.argv[1:]:
    build_background() if part == 'background' else build_grass(part, *GRASS[part])
