"""Splits the autumn stream into planes, each one going on past the canvas with its own strokes.
Run from the project root, one call per plane (they can run together):
python tools/build_autumn.py background | meadow | trunks | canopy | bank | stream | cascade | rocks | leaf"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from painting_tools import SIZE, blur, grow, save_loose_piece, shape_mask, spread_colors
from real_paint import CANVAS, WIDTH, cut_strokes, paint

OUTPUT = 'static/worlds/autumn/'
flat = np.asarray(Image.open('paintings/autumn-flat.png').convert('RGB'), float)
# The canvas is upright: it goes in the middle of a square, to share the tools of the robins
SIDE = (SIZE - flat.shape[1]) // 2
painting = np.zeros((SIZE, SIZE, 3))
painting[:, SIDE:SIDE + flat.shape[1]] = flat
canvas = np.zeros((SIZE, SIZE), bool)
canvas[12:-6, SIDE + 6:SIDE + flat.shape[1] - 14] = True
soft = blur(painting, 3)

# From near to far. Outlines in pixels of the painting
OUTLINES = {
    'rocks': [
        [(850,1115),(960,1040),(1050,1018),(1146,1015),(1146,1536),(735,1536),(790,1480),(800,1400),(880,1330),(890,1300),(780,1275),(800,1250),(870,1212)],
        [(578,1392),(600,1345),(640,1315),(720,1290),(830,1295),(880,1325),(850,1380),(800,1400),(790,1470),(730,1492),(610,1465),(580,1430)],
    ],
    'cascade': [[(0,1210),(75,1195),(140,1120),(190,1100),(290,1130),(305,1090),(360,1080),(370,1105),(480,1105),(520,1125),(640,1115),(860,1125),(1146,1110),(1146,1536),(0,1536)]],
    'stream': [[(0,1010),(240,1005),(480,985),(560,955),(700,960),(960,1010),(1146,1015),(1146,1300),(0,1300)]],
    'bank': [[(0,975),(170,985),(270,900),(330,845),(520,838),(600,892),(680,850),(810,862),(880,862),(1000,828),(1146,822),(1146,1100),(0,1100)]],
    'canopy': [[(0,0),(1146,0),(1146,480),(990,480),(900,520),(800,525),(740,540),(690,500),(640,470),(790,400),(780,350),(720,330),(660,370),(590,340),(480,350),(600,400),(560,440),(540,490),(420,455),(345,440),(290,480),(250,540),(160,560),(60,575),(0,600)]],
    'trunks': [
        [(95,605),(135,590),(150,480),(295,470),(312,425),(328,425),(318,520),(290,610),(287,770),(272,780),(303,905),(230,880),(110,838),(120,785),(95,782)],
        [(792,520),(795,400),(850,430),(862,640),(880,780),(902,835),(780,838),(790,700)],
    ],
    'meadow': [[(0,625),(90,640),(290,670),(400,690),(600,705),(780,770),(900,760),(1146,745),(1146,960),(0,1040)]],
}
NAMES = list(OUTLINES)
masks = {name: shape_mask([[(x + SIDE, y) for x, y in shape] for shape in shapes]) & (grow(canvas, 20)) for name, shapes in OUTLINES.items()}
# The sky is seen through the leaves
sky = (soft[..., 2] > 118) | (soft[..., 2] > soft[..., 0] * .8)
masks['canopy'] &= ~grow(sky, 1)

# Brush direction and change, size of the strokes, height of its top edge past the canvas (None: all), bottom, saved rows
PLANES = {
    'background': ((60, 40), (50, 120), None, 3072, (0, 3072)),
    'meadow': ((-6, 14), (50, 120), ([(-1536, 740), (195, 640), (1341, 755), (3072, 700)], 32), 1250, (1440, 1960)),
    'canopy': ((50, 60), (45, 105), None, 470, (300, 1500)),
    'bank': ((8, 26), (50, 120), ([(-1536, 850), (195, 965), (1341, 830), (3072, 890)], 32), 1200, (1550, 1900)),
    'stream': ((2, 7), (60, 150), ([(195, 1005), (1341, 1015)], 12), 1420, (1660, 2100)),
    'cascade': ((2, 8), (60, 150), ([(-1536, 1130), (195, 1195), (1341, 1110), (3072, 1150)], 24), 2700, (1730, 2830)),
    'rocks': ((10, 30), (60, 140), ([(1341, 1020), (1900, 1130), (2500, 1330), (3072, 1500)], 45), 2700, (1690, 2830)),
}


# Where worlds.js repeats the trunks: their tops need leaves in front
TRUNKS = np.array([-806, -230, 1858, 2458])


def build(name):
    random = np.random.default_rng(len(name) * 7)
    (angle, spread), size, edge, bottom, (first, last) = PLANES[name]
    index = NAMES.index(name) if name in NAMES else len(NAMES)
    nearer = np.any([masks[other] for other in NAMES[:index]], 0) if index else np.zeros_like(canvas)
    region = masks.get(name, canvas)
    known = region & ~grow(nearer, 5) & canvas
    # The signature must not be repeated
    unsigned = known.copy()
    unsigned[1405:1530, SIDE + 10:SIDE + 185] = False
    strokes, colors = cut_strokes(painting, unsigned, 330, angle, spread, random, size, (SIDE + 6, SIDE + flat.shape[1] - 14))

    small = np.asarray(Image.fromarray(np.uint8(spread_colors(painting, unsigned))).resize((96, 96), Image.Resampling.BOX))
    plan = np.pad(small, ((96, 96), (0, 0), (0, 0)), 'edge')
    plan = np.pad(plan, ((0, 0), (96, 96), (0, 0)), 'symmetric')
    plan = np.asarray(Image.fromarray(plan).filter(ImageFilter.GaussianBlur(3)), float)

    # Its edge past the canvas, in pixels of the square
    columns = np.linspace(-SIZE, SIZE * 2, 34)
    line = None
    if edge:
        heights = np.interp(columns, *zip(*edge[0])) + random.normal(0, edge[1], 34) * (np.abs(columns - SIZE / 2) > SIZE * .45)
        line = (columns, heights)
    if name == 'canopy':
        line = (columns, 455 + random.normal(0, 75, 34))
    layer = Image.fromarray(np.uint8(plan)).resize((WIDTH, WIDTH), Image.Resampling.BICUBIC).convert('RGBA')
    if name in ('background', 'canopy'):
        layer.putalpha(255 if name == 'background' else 0)
    else:
        # Well under its edge there can't be holes
        rows, across = np.mgrid[0:WIDTH, 0:WIDTH]
        depth = (rows - CANVAS) * 1.5 - np.interp((across - CANVAS) * 1.5, *line)
        solid = (depth > 150) & ((rows - CANVAS) * 1.5 < bottom)
        if name == 'rocks':
            solid &= (across - CANVAS) * 1.5 > SIDE + 1000
        layer.putalpha(Image.fromarray(np.uint8(solid) * 255))

    dabs = []
    for cell, scale in ((92, (1.7, 2.5)), (78, (1.1, 1.7))):
        places = [(x, y) for x in range(-40, WIDTH + 40, cell) for y in range(first - 60, last + 60, cell)]
        random.shuffle(places)
        for place in places:
            x, y = random.normal(place, cell * .3)
            across, down = (x - CANVAS) * 1.5, (y - CANVAS) * 1.5
            limit = 0 if line is None else np.interp(across, *line)
            inside = SIDE + 190 < across < SIDE + flat.shape[1] - 190
            if name == 'canopy':
                # Loose leaves towards its lower edge, with gaps for the sky
                crown = not inside and np.abs(TRUNKS - across).min() < 150
                if crown and down < 540:
                    pass
                elif down > limit or not inside and random.random() < .1 + .5 * max(1 - (limit - down) / 260, 0):
                    continue
            elif down > bottom or line and not inside and down < limit + 45 * scale[0]:
                continue
            # Nothing on the left: only the rocks of the painting and their neighbours
            if name == 'rocks' and across < SIDE + 860:
                continue
            wanted = plan[int(np.clip(y / WIDTH * 288, 0, 287)), int(np.clip(x / WIDTH * 288, 0, 287))] + random.normal(0, 13)
            nearest = np.argpartition(((colors - wanted) ** 2).sum(1), 14)[:14]
            chosen = random.choice(nearest)
            shift = np.clip(wanted.mean() / colors[chosen].mean(), .85, 1.12)
            dabs.append((x, y, strokes[chosen], random.uniform(*scale), random.normal(0, spread * .4) + random.choice([0, 180]), shift))
    paint(layer, dabs)

    result = np.array(layer, float)
    middle = np.s_[CANVAS:CANVAS * 2, CANVAS:CANVAS * 2]

    def shrink(mask, softness=1.5):
        return np.asarray(Image.fromarray(np.uint8(blur(np.uint8(mask) * 255, softness))).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)[..., None] / 255
    # On the canvas it has its own shape, plus what the nearer planes hide
    # The strokes from outside come in a little over its sides, so no straight line is left
    ragged = [np.interp(np.arange(SIZE), np.linspace(0, SIZE, 70), random.uniform(4, 62, 70))[:, None] for _ in range(2)]
    place = np.arange(SIZE)[None] - SIDE
    sides = (place > ragged[0]) & (place < flat.shape[1] - ragged[1])
    top = np.interp(np.arange(SIZE), np.linspace(0, SIZE, 70), random.uniform(8, 60, 70))
    bottom_edge = np.interp(np.arange(SIZE), np.linspace(0, SIZE, 70), random.uniform(8, 60, 70))
    sides &= (np.arange(SIZE)[:, None] > top) & (np.arange(SIZE)[:, None] < SIZE - bottom_edge)
    if name != 'background':
        within = shrink(sides, 2)
        result[middle][..., 3:] *= shrink(region | nearer) * within + 1 - within
    original = np.asarray(Image.fromarray(np.uint8(painting)).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)
    own = shrink(known & sides, 3)
    result[middle][..., :3] = result[middle][..., :3] * (1 - own) + original * own
    result[middle][..., 3:] = np.maximum(result[middle][..., 3:], shrink(known & sides) * 255)
    result = Image.fromarray(np.uint8(np.clip(result, 0, 255)), 'RGBA').crop((0, first, WIDTH, last))
    (result.convert('RGB') if name == 'background' else result).save(f'{OUTPUT}{name}.webp', quality=85)
    print(name, 'y:', round(-((first + last) / 2 - 1536) / 512, 3))


def build_trunks():
    """The trunks go up behind the leaves, and apart from the canvas they are used again"""
    region = masks['trunks']
    hidden = np.any([masks[other] for other in NAMES[:NAMES.index('trunks')]], 0)
    known = region & ~grow(hidden, 3)
    bark = known & (soft[..., 0] < 150)
    colors = np.where(bark[..., None], painting, spread_colors(painting, bark))
    alpha = blur(np.uint8(region) * 255, 1.5)
    for name, half in (('trunk-left', np.s_[380:940, 270:540]), ('trunk-right', np.s_[380:860, 960:1110])):
        piece = np.dstack([colors, alpha])[half]
        Image.fromarray(np.uint8(piece), 'RGBA').save(f'{OUTPUT}{name}.webp', quality=88)


for part in sys.argv[1:]:
    if part == 'trunks':
        build_trunks()
    elif part == 'leaf':
        save_loose_piece(painting, OUTPUT + 'petal.webp', [(x + SIDE, y) for x, y in [(560,272),(600,255),(650,262),(684,292),(640,306),(585,300)]])
    else:
        build(part)
