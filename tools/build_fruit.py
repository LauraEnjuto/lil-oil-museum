"""Splits the pears and apples into planes, and goes on past the canvas with its own strokes.
Run from the project root, one call per part (they can run together):
python tools/build_fruit.py background | table | near | pieces"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from painting_tools import SIZE, blur, grow, save_height, save_layer, save_loose_piece, shape_mask, spread_colors
from real_paint import CANVAS, WIDTH, paint

OUTPUT = 'static/worlds/fruit/'
flat = np.asarray(Image.open('paintings/fruit-flat.png').convert('RGB'), float)
# The canvas is wide: it goes in the middle of a square, to share the tools of the others
HEIGHT = flat.shape[0]
TOP = (SIZE - HEIGHT) // 2
painting = np.zeros((SIZE, SIZE, 3))
painting[TOP:TOP + HEIGHT] = flat
canvas = np.zeros((SIZE, SIZE), bool)
canvas[TOP + 8:TOP + HEIGHT - 8, 8:-8] = True
soft = blur(painting, 2)
light, warmth = soft.mean(-1), soft[..., 0] - soft[..., 2]
pale = (light > 135) & (warmth < 62)

# From near to far. Outlines in pixels of the painting
OUTLINES = {
    'apple-right': [(1010,445),(1050,418),(1100,405),(1155,407),(1200,425),(1235,460),(1255,500),(1262,545),(1255,590),(1235,625),(1205,655),(1160,672),(1110,679),(1060,674),(1020,650),(990,615),(974,570),(974,520),(985,480)],
    'apple-middle': [(745,440),(765,415),(800,390),(850,375),(900,385),(935,410),(958,445),(972,490),(972,540),(960,585),(935,615),(895,632),(850,638),(805,632),(765,610),(738,575),(722,530),(724,480)],
    'pear-front': [(412,450),(430,425),(460,414),(500,414),(540,424),(580,445),(615,465),(640,495),(665,530),(690,565),(720,597),(755,628),(782,640),(760,650),(700,655),(640,652),(590,660),(540,674),(490,676),(450,668),(415,645),(395,610),(390,580),(398,545),(412,515),(414,480)],
    'pear-left': [(380,264),(352,272),(330,300),(300,330),(262,362),(232,395),(205,430),(187,470),(183,520),(186,560),(196,595),(215,620),(250,640),(290,648),(340,650),(385,640),(402,610),(412,560),(415,500),(412,440),(425,405),(420,385),(408,360),(402,330),(396,290),(390,265)],
    'apple-top': [(504,310),(512,280),(530,255),(560,234),(600,223),(645,224),(690,242),(725,268),(752,300),(768,330),(772,360),(765,395),(745,430),(720,465),(695,485),(660,492),(620,480),(585,455),(550,430),(522,395),(508,355)],
    'behind': [(400,335),(430,322),(445,316),(465,322),(475,335),(510,345),(560,430),(660,485),(720,440),(800,400),(915,392),(945,390),(970,385),(980,376),(1000,378),(1012,392),(1040,400),(1056,412),(1040,460),(1010,640),(800,645),(700,625),(600,500),(480,430),(405,450)],
}
masks = {}
for name, shape in OUTLINES.items():
    drawn = shape_mask([[(x, y + TOP) for x, y in shape]])
    # The drawing is loose: near its edge the paint itself decides. Highlights inside are kept
    masks[name] = grow(drawn, -12) | grow(drawn, 5) & ~pale & ((light > 48) | drawn) & ((soft[..., 0] < 185) | (light < 120))
# The tip of the pear is one pale highlight
masks['pear-front'] |= shape_mask([[(x, y + TOP) for x, y in [(680,556),(720,597),(755,628),(782,640),(760,650),(690,653)]]])
fruit = np.any(list(masks.values()), 0)
zone = shape_mask([[(x, y + TOP) for x, y in [(95,590),(185,592),(225,626),(300,638),(400,632),(520,640),(700,630),(900,636),(1100,644),(1200,628),(1245,596),(1410,610),(1410,740),(1280,790),(700,835),(380,830),(95,760)]]])
cloth = zone & (~pale | grow(fruit, 4))
# Close the pale specks inside, open the loose hairs outside
cloth = grow(grow(cloth, 4), -4)
cloth = grow(grow(cloth, -2), 2)
masks['cloth'] = cloth

# Lowest row of its strokes, rows saved, top edge past the canvas
PARTS = {
    'background': (None, (0, WIDTH)),
    'table': (585, (1500, 2500)),
    'near': (815, (1660, 2700)),
}


def cut_patches(known, count, random):
    """Big pieces of the plain canvas with soft borders: here the paint is blended, there are no loose strokes."""
    ys, xs = np.nonzero(known)
    patches, colors = [], []
    for _ in range(count * 60):
        if len(patches) == count:
            break
        index, half = random.integers(len(xs)), int(random.uniform(70, 150))
        x, y = xs[index], ys[index]
        if min(x, y) < half or max(x, y) + half > SIZE:
            continue
        window = np.s_[y - half:y + half, x - half:x + half]
        rows, columns = np.mgrid[-1:1:half * 2j, -1:1:half * 2j]
        turn = np.arctan2(rows, columns)
        reach = .8 + sum(random.uniform(-.09, .09) * np.cos(turn * k + random.uniform(0, 6.3)) for k in (2, 3, 5))
        alpha = np.clip((reach - np.hypot(rows, columns)) / .42, 0, 1)
        if (alpha > 0)[~known[window]].any():
            continue
        alpha = alpha * alpha * (3 - 2 * alpha)
        patches.append(Image.fromarray(np.uint8(np.dstack([painting[window], alpha * 255]))))
        colors.append(painting[window][alpha > .5].mean(0))
    return patches, np.array(colors)


def build(name):
    random = np.random.default_rng(len(name) * 7)
    edge, (first, last) = PARTS[name]
    taken = grow(fruit | cloth, 9)
    # The signature must not be repeated
    signature = np.zeros_like(canvas)
    signature[TOP + 770:TOP + 872, 12:140] = True
    known = canvas & ~taken
    # Its green stains and the shade of the frame stay in their place: only plain canvas is used again
    even = np.stack([blur(np.where(known, painting[..., i], np.median(painting[known], 0)[i]), 10) for i in range(3)], -1)
    stains = grow(np.abs(even - np.median(even[known], 0)).max(-1) > 20, 6)
    unsigned = known & ~grow(signature, 4) & ~stains
    print('plain canvas:', round(unsigned.sum() / known.sum(), 2))
    strokes, colors = cut_patches(unsigned, 220, random)

    # The colours of the canvas, mirrored outwards and softened
    small = Image.fromarray(np.uint8(spread_colors(painting, unsigned))[TOP + 12:TOP + HEIGHT - 12]).resize((96, 55), Image.Resampling.BOX)
    plan = np.pad(np.asarray(small), ((117, 116), (96, 96), (0, 0)), 'symmetric')
    plan = np.asarray(Image.fromarray(plan).filter(ImageFilter.GaussianBlur(2.5)), float)
    # Plain: only a hint of its pinks and greens, so no stain is seen twice
    calm = np.median(plan, (0, 1))
    plan = calm + (plan - calm) * .3
    layer = Image.fromarray(np.uint8(plan)).resize((WIDTH, WIDTH), Image.Resampling.BICUBIC).convert('RGBA')

    rows, across = np.mgrid[0:WIDTH, 0:WIDTH]
    nodes = np.linspace(0, WIDTH, 40)
    line = np.zeros(40)
    if edge:
        line = CANVAS + (edge + TOP) / 1.5 + random.normal(0, 13, 40)
        # The far edge is only paint: under it there can't be holes
        solid = np.clip((rows - np.interp(across, nodes, line) - 50) / 40, 0, 1)
        layer.putalpha(Image.fromarray(np.uint8(solid * 255)))

    dabs = []
    for cell, scale in ((105, (1.7, 2.4)), (90, (1.2, 1.8))):
        places = [(x, y) for x in range(-40, WIDTH + 40, cell) for y in range(max(first - 60, 0), last + 60, cell)]
        random.shuffle(places)
        for place in places:
            x, y = random.normal(place, cell * .3)
            if edge and y < np.interp(x, nodes, line) + 40 * scale[0]:
                continue
            wanted = plan[int(np.clip(y / WIDTH * 288, 0, 287)), int(np.clip(x / WIDTH * 288, 0, 287))] + random.normal(0, 4)
            chosen = random.choice(np.argpartition(((colors - wanted) ** 2).sum(1), 14)[:14])
            shift = np.clip(wanted.mean() / colors[chosen].mean(), .88, 1.12)
            dabs.append((x, y, strokes[chosen], random.uniform(*scale), random.normal(0, 7) + random.choice([0, 180]), shift))
    print('pieces:', len(strokes))
    paint(layer, dabs)

    # The painting itself in the middle, with a ragged border so no straight line is left
    def ragged():
        return np.interp(np.arange(SIZE), np.linspace(0, SIZE, 70), random.uniform(10, 56, 70))
    ys, xs = np.mgrid[0:SIZE, 0:SIZE]
    own = known & (xs > ragged()[:, None]) & (xs < SIZE - ragged()[:, None])
    own &= (ys > TOP + ragged()) & (ys < TOP + HEIGHT - ragged())
    if edge:
        own &= ys > TOP + edge + ragged() * .8
    if name == 'table':
        own &= ~stains
    if name == 'near':
        own &= False
    # It is signed once, on the table
    own = own | signature & canvas if name == 'table' else own & ~grow(signature, 6)
    size = (CANVAS, CANVAS)
    own = np.asarray(Image.fromarray(np.uint8(blur(np.uint8(own) * 255, 3))).resize(size, Image.Resampling.LANCZOS), float)[..., None] / 255
    original = np.asarray(Image.fromarray(np.uint8(painting)).resize(size, Image.Resampling.LANCZOS), float)
    result = np.array(layer, float)
    middle = np.s_[CANVAS:CANVAS * 2, CANVAS:CANVAS * 2]
    result[middle][..., :3] = result[middle][..., :3] * (1 - own) + original * own
    result[middle][..., 3:] = np.maximum(result[middle][..., 3:], own * 255)
    result = Image.fromarray(np.uint8(np.clip(result, 0, 255))).crop((0, first, WIDTH, last))
    (result.convert('RGB') if name == 'background' else result).save(f'{OUTPUT}{name}.webp', quality=85)
    print(name, 'y:', round((SIZE / 2 - ((first + last) / 2 - CANVAS) * 1.5) / (HEIGHT / 2), 3))


def build_pieces():
    hidden = np.zeros_like(canvas)
    for name, mask in masks.items():
        save_layer(painting, f'{OUTPUT}{name}.webp', mask, grow(hidden, 3) & mask)
        hidden |= mask
    heights = []
    for name in OUTLINES:
        if name != 'behind':
            save_height(OUTPUT + 'volume.png', masks[name])
            heights.append(np.asarray(Image.open(OUTPUT + 'volume.png')))
    Image.fromarray(np.max(heights, 0)).save(OUTPUT + 'volume.png')
    save_loose_piece(painting, OUTPUT + 'petal.webp', [(x, y + TOP) for x, y in [(562,305),(590,298),(618,318),(626,345),(600,352),(578,332)]])


for part in sys.argv[1:]:
    build_pieces() if part == 'pieces' else build(part)
