"""Paints what surrounds the blue and pink robins with real strokes cut out of their own backgrounds,
each one where its colour suits the light of the painting. Run from the project root, after the layers:
python tools/build_blended_surroundings.py robin-blue | robin-pink"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from painting_tools import SIZE, blur, grow, shape_mask, spread_colors
from real_paint import CANVAS, WIDTH, cut_strokes, paint
from robin_pink_shapes import BIRD, BLOSSOM, BRANCH, FLOWERS
from world_shapes import WORLDS

STROKES = 520
random = np.random.default_rng(8)
name = sys.argv[1]
OUTPUT = f'static/worlds/{name}/'
# Direction of the brush and how much it changes
shapes, (angle, spread) = {
    'robin-blue': (sum(WORLDS['robin-blue']['layers'].values(), []), (66, 16)),
    'robin-pink': (BIRD + BRANCH + FLOWERS + BLOSSOM, (48, 26)),
}[name]

painting = np.asarray(Image.open(f'paintings/{name}-flat.png').convert('RGB'), float)
known = ~grow(shape_mask(shapes), 17)
known[1375:1515, 8:120] = False


def light_plan():
    """The soft colours of the painting, going on past its edges. The two sides meet, to be repeated."""
    colors = np.uint8(spread_colors(painting, known))
    small = np.asarray(Image.fromarray(colors).resize((96, 96), Image.Resampling.BOX), float)
    wide = np.pad(small, ((0, 0), (96, 96), (0, 0)), 'symmetric')
    # Upwards and downwards it goes on as the last third of the canvas, not as its edge
    wide = np.pad(wide, ((96, 96), (0, 0), (0, 0)), 'symmetric')
    soft = np.asarray(Image.fromarray(np.uint8(wide)).filter(ImageFilter.GaussianBlur(5)), float)
    meet = np.clip(1 - np.minimum(np.arange(288), 287 - np.arange(288)) / 40, 0, 1)[None, :, None]
    ends = (soft[:, :1] + soft[:, -1:]) / 2
    return soft * (1 - meet) + ends * meet


strokes, colors = cut_strokes(painting, known, STROKES, angle, spread, random)
plan = light_plan()


def choose(x, y, scale, variety=14):
    """A stroke whose colour suits that place."""
    wanted = plan[int(np.clip(y / WIDTH * 288, 0, 287)), int(x / WIDTH * 288) % 288] + random.normal(0, 15)
    nearest = np.argpartition(((colors - wanted) ** 2).sum(1), variety)[:variety]
    index = random.choice(nearest)
    shift = np.clip(wanted.mean() / colors[index].mean(), .88, 1.12)
    return (x, y, strokes[index], random.uniform(*scale), random.normal(0, 13) + random.choice([0, 180]), shift)


background = Image.fromarray(np.uint8(plan)).resize((WIDTH, WIDTH), Image.Resampling.BICUBIC).convert('RGBA')
bed = []
for cell, scale in ((112, (2.1, 3.1)), (104, (1.3, 2.1))):
    places = [(x, y) for x in range(0, WIDTH, cell) for y in range(0, WIDTH + cell, cell)]
    random.shuffle(places)
    bed += [choose(*random.normal(place, cell * .3), scale) for place in places]
paint(background, bed, wrap=(True, False))

# The painting itself stays in the middle
mask = np.uint8(grow(known, -3)) * 255
mask[:6] = mask[-6:] = mask[:, :6] = mask[:, -6:] = 0
original = Image.fromarray(np.uint8(painting)).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS)
background.paste(original, (CANVAS, CANVAS), Image.fromarray(np.uint8(blur(mask, 6))).resize((CANVAS, CANVAS)))
background.convert('RGB').save(OUTPUT + 'background.webp', quality=87)

# Loose strokes in front, a few of them over the edge of the canvas
loose, dabs = Image.new('RGBA', (WIDTH, WIDTH)), []
for index in range(32):
    along, side = CANVAS + (index % 8 + random.uniform(.2, .8)) / 8 * CANVAS, index // 8
    dabs.append(choose(*[(along, CANVAS), (along, CANVAS * 2), (CANVAS, along), (CANVAS * 2, along)][side], (1.2, 1.9)))
for _ in range(110):
    x, y = random.uniform(220, WIDTH - 220, 2)
    if max(abs(x - WIDTH / 2), abs(y - WIDTH / 2)) > CANVAS * .6:
        dabs.append(choose(x, y, (1.1, 1.9)))
paint(loose, dabs)
loose.save(OUTPUT + 'dabs.webp', quality=86)
