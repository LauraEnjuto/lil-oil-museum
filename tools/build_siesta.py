"""Splits the siesta into planes, and goes on past the canvas with its own strokes.
Run from the project root, one call per part (they can run together):
python tools/build_siesta.py background | bush | grass | sheet | flowers | pieces"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from painting_tools import SIZE, blur, grow, save_layer, save_loose_piece, shape_mask, spread_colors
from real_paint import CANVAS, WIDTH, cut_strokes, paint

OUTPUT = 'static/worlds/siesta/'
flat = np.asarray(Image.open('paintings/siesta-flat.png').convert('RGB'), float)
# The canvas is wide: it goes in the middle of a square, to share the tools of the others
HEIGHT = flat.shape[0]
TOP = (SIZE - HEIGHT) // 2
painting = np.zeros((SIZE, SIZE, 3))
painting[TOP:TOP + HEIGHT] = flat
canvas = np.zeros((SIZE, SIZE), bool)
canvas[TOP + 10:TOP + HEIGHT - 8, 8:-8] = True
soft = blur(painting, 1.5)
light = soft.mean(-1)
red, green, blue = np.moveaxis(soft, -1, 0)


def outline(*points):
    return shape_mask([[(x, y + TOP) for x, y in points]])


# The figure: near its edge the paint itself decides, except where skin and pink cloth are alike
drawn = outline(
    (1035,390),(1000,378),(1003,350),(1030,310),(1060,275),(1095,258),(1130,255),(1165,268),(1200,262),(1215,278),(1240,300),(1265,335),(1300,365),(1325,390),(1380,420),(1345,440),(1300,445),(1275,432),
    (1272,455),(1285,500),(1292,560),(1290,610),(1285,638),(1240,628),(1180,600),(1145,575),(1125,557),(1080,560),(1010,570),(950,580),(910,610),(880,640),(855,680),(835,712),(790,742),(740,745),(690,735),(655,715),
    (620,695),(575,655),(540,620),(500,590),(470,568),(452,600),(445,660),(455,705),(420,730),(395,755),(370,785),(345,790),(335,780),(300,830),(270,862),(270,880),(235,905),(215,940),(185,970),(140,968),(140,945),
    (180,905),(205,870),(240,800),(280,720),(310,650),(340,600),(375,550),(395,520),(398,450),(405,380),(410,325),(440,312),(480,322),(520,350),(570,395),(620,445),(655,490),(700,460),(745,448),(780,465),(790,490),
    (830,460),(880,430),(910,400),(930,382),(980,375))
columns = np.arange(SIZE)[None]
skin = (red - blue > 20) | (light < 62)
figure = grow(drawn, -9) | grow(drawn, 7) & skin & (columns < 960) | drawn & (columns >= 960) | grow(drawn, 14) & (light < 60) & (columns > 1090)
figure |= drawn & outline((625,530),(690,450),(800,440),(800,600),(740,600))
figure = grow(grow(figure, 2), -2)
figure = grow(grow(figure, -2), 2)
# Better a thread of cloth around her than a bite in her outline
figure |= grow(drawn, 4) | grow(drawn, 14) & grow(drawn & (red - blue > 20), 14) & (red - blue > 6) & (columns < 960)
figure |= grow(drawn, 18) & (light < 85) & (columns > 1090) & outline((1090,240),(1400,240),(1400,460),(1090,460))
figure = grow(grow(figure, 3), -3)

# Flowers at the front: everything there that isn't blue cloth
zone = outline((440,1257),(440,1030),(590,1020),(625,1070),(625,1257)) | outline((720,1257),(720,1170),(800,1110),(980,1130),(980,1020),(1130,970),(1130,880),(1190,840),(1262,860),(1290,935),(1335,900),(1335,850),(1400,815),(1480,830),(1536,900),(1536,1257))
pink = (red - green > 28) & (red - blue > -6)
leaves = (green - blue > 6) | (light < 66) & (blue - red < 22) | grow((green - blue > 6) | (light < 60), 6) & (light < 120) & (blue - red < 28)
# The petals in the light are almost white, like the cloth: they count next to the pink ones
petals = grow(grow(pink, 9), -9) | grow(pink, 13) & (light > 135) & (blue - red < 30)
flowers = zone & (petals | leaves)
flowers = grow(grow(flowers, 2), -2)
flowers = grow(grow(flowers, -1), 3) & zone & canvas

shaft = outline((10,205),(22,205),(98,385),(162,540),(205,548),(203,566),(150,566),(142,540),(84,390))
canopy = outline((0,80),(60,78),(130,110),(200,122),(270,133),(322,136),(337,175),(349,210),(344,262),(336,302),(290,328),(232,358),(192,388),(150,402),(112,422),(62,442),(40,467),(0,468))
parasol = canopy | shaft

sheet = outline(
    (0,515),(45,552),(100,520),(180,490),(210,482),(205,455),(255,425),(265,385),(290,370),(330,398),(385,378),(410,385),(520,340),(550,325),(560,295),(620,265),(690,240),(740,208),(830,203),(900,210),(1000,215),
    (1035,170),(1080,145),(1130,170),(1200,200),(1240,235),(1300,265),(1350,300),(1440,335),(1490,370),(1536,374),(1536,1257),(0,1257)) | flowers
lime = (light > 105) & (green - blue > 45)
bush = outline(
    (598,0),(605,45),(640,62),(585,88),(578,125),(610,150),(700,158),(760,125),(765,160),(810,205),(900,215),(1010,222),(1090,160),(1250,240),(1536,380),(1536,0)) & ~(lime & (columns < 800) & ~grow((red - green > 12), 6))
bush = grow(grow(bush, 2), -2)
bush = grow(grow(bush, -2), 2)
shade = outline((0,455),(60,435),(190,380),(335,300),(350,275),(395,290),(410,325),(400,390),(290,375),(260,425),(210,475),(100,525),(45,556),(0,520))
signature = outline((0,1195),(150,1195),(150,1257),(0,1257))
# Its own piece of cloth, uneven so no box is seen around it
signed = outline((0,1186),(40,1172),(95,1184),(140,1176),(172,1196),(163,1222),(180,1257),(0,1257)) & canvas

# From near to far
ORDER = {'flowers': flowers, 'parasol': parasol, 'figure': figure, 'sheet': sheet, 'grass': shade, 'bush': bush}
NAMES = list(ORDER)

# The sheet ends on the grass, a little past the canvas
SPREAD = [(0,515),(-230,560),(-420,640),(-600,790),(-690,960),(-640,1200),(-560,1420),(-300,1600),(200,1700),(900,1680),(1500,1720),(2000,1560),(2230,1280),(2260,980),(2130,730),(1950,540),(1760,425),(1536,374),(1300,300),(1000,260),(400,420)]


def wide_mask(points, softness=0):
    from PIL import ImageDraw
    image = Image.new('L', (WIDTH, WIDTH))
    ImageDraw.Draw(image).polygon([(CANVAS + x / 1.5, CANVAS + (y + TOP) / 1.5) for x, y in points], fill=255)
    return np.asarray(image.filter(ImageFilter.GaussianBlur(softness)), float) / 255


# Brush direction and change, size of the strokes, saved rows
PLANES = {
    'background': ((8, 26), (40, 95), (0, WIDTH)),
    'bush': ((40, 60), (32, 80), (300, 1700)),
    'grass': ((25, 45), (36, 85), (1200, 2650)),
    'sheet': ((-22, 24), (60, 150), (1150, 2350)),
}


def shrink(mask, softness=1.5):
    return np.asarray(Image.fromarray(np.uint8(blur(np.uint8(mask) * 255, softness))).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)[..., None] / 255


def height_of(first, last):
    return round((SIZE / 2 - ((first + last) / 2 - CANVAS) * 1.5) / (HEIGHT / 2), 3)


def build(name):
    random = np.random.default_rng(len(name) * 7)
    (angle, spread), size, (first, last) = PLANES[name]
    index = NAMES.index(name) if name in NAMES else len(NAMES)
    region = ORDER.get(name, canvas) & canvas
    nearer = np.any([ORDER[other] for other in NAMES[:index]], 0)
    known = region & ~grow(nearer, 5)
    source = known & ~grow(signature, 6)
    if name == 'grass':
        # Its own patch is small: the meadow lends its strokes
        source = canvas & ~grow(np.any([ORDER[other] for other in NAMES if other != 'grass'], 0), 5)
    strokes, colors = cut_strokes(painting, source, 300, angle, spread, random, size, (6, SIZE - 6), (TOP + 8, TOP + HEIGHT - 6))
    print(name, 'strokes:', len(strokes))

    # Colours outside, mirrored outwards and softened. In thirds of 96, like the canvas
    filled = spread_colors(painting, source)[TOP + 14:TOP + HEIGHT - 12]
    small = Image.fromarray(np.uint8(filled)).resize((96, 78), Image.Resampling.BOX)
    plan = np.pad(np.asarray(small), ((105, 105), (96, 96), (0, 0)), 'symmetric')
    plan = np.asarray(Image.fromarray(plan).filter(ImageFilter.GaussianBlur(2.2)), float)
    if name == 'grass':
        # Sunny, and dark only next to the sheet, where it gives shade
        noise = Image.fromarray(np.uint8(random.integers(0, 256, (18, 18)))).resize((288, 288), Image.Resampling.BICUBIC)
        noise = np.asarray(noise, float)[..., None] / 255
        sunny = np.array([150., 158., 62.]) * (.72 + .4 * noise)
        near = np.asarray(Image.fromarray(np.uint8(wide_mask(SPREAD, 45) * 255)).resize((288, 288), Image.Resampling.BOX), float)[..., None] / 255
        plan = sunny * (1 - np.clip(near * 1.5, 0, .72))
    look = Image.fromarray(np.uint8(plan)).resize((WIDTH, WIDTH), Image.Resampling.BICUBIC).convert('RGBA')

    # Where it is painted past the canvas
    rows, across = np.mgrid[0:WIDTH, 0:WIDTH]
    rows, across = (rows - CANVAS) * 1.5 - TOP, (across - CANVAS) * 1.5
    nodes = np.linspace(-SIZE, SIZE * 2, 60)
    wobble = random.normal(0, 1, 60)
    if name == 'background':
        inside = np.ones((WIDTH, WIDTH))
    elif name == 'sheet':
        inside = wide_mask(SPREAD)
    elif name == 'grass':
        line = np.interp(nodes, [-1536, -300, 0, 400, 1536, 1900, 3072], [250, 300, 330, 430, 470, 440, 330]) + wobble * 16
        inside = (rows > np.interp(across, nodes, line)) * 1.
    else:
        # The rose bush climbs above the canvas and goes on to the right
        left = np.interp(rows, nodes, np.interp(nodes, [-1536, -700, 0, 200, 400], [820, 480, 640, 900, 1050]) + wobble * 45)
        inside = ((across > left) & (rows < 560)) * 1.
    solid = grow(inside > .5, -38) if name != 'background' else inside > 0
    look.putalpha(Image.fromarray(np.uint8(solid) * 255))

    dabs = []
    for cell, scale in ((84, (1.6, 2.3)), (66, (1., 1.6))):
        places = [(x, y) for x in range(-40, WIDTH + 40, cell) for y in range(max(first - 60, 0), last + 60, cell)]
        random.shuffle(places)
        for place in places:
            x, y = random.normal(place, cell * .3)
            spot = np.clip(int(y), 0, WIDTH - 1), np.clip(int(x), 0, WIDTH - 1)
            if inside[spot] < .5:
                continue
            wanted = plan[int(np.clip(y / WIDTH * 288, 0, 287)), int(np.clip(x / WIDTH * 288, 0, 287))] + random.normal(0, 9)
            chosen = random.choice(np.argpartition(((colors - wanted) ** 2).sum(1), 12)[:12])
            shift = np.clip(wanted.mean() / colors[chosen].mean(), .72 if name == 'grass' else .87, 1.12)
            dabs.append((x, y, strokes[chosen], random.uniform(*scale), random.normal(0, spread * .4) + random.choice([0, 180]), shift))
    paint(look, dabs)

    # The painting itself in the middle, with a ragged border so no straight line is left
    def ragged():
        return np.interp(np.arange(SIZE), np.linspace(0, SIZE, 70), random.uniform(8, 110 if name == 'sheet' else 60, 70))
    ys, xs = np.mgrid[0:SIZE, 0:SIZE]
    within = (xs > ragged()[:, None]) & (xs < SIZE - ragged()[:, None]) & (ys > TOP + ragged()) & (ys < TOP + HEIGHT - ragged())
    if name == 'sheet':
        within &= ~signature
    result = np.array(look, float)
    middle = np.s_[CANVAS:CANVAS * 2, CANVAS:CANVAS * 2]
    if name != 'background':
        # On the canvas it has its own shape, plus what the nearer planes hide
        hold = shrink(within, 2)
        result[middle][..., 3:] *= shrink(region | nearer) * hold + 1 - hold
    own = shrink(known & within, 2.5)
    if name == 'sheet':
        own = np.maximum(own, shrink(signed, 7))
    original = np.asarray(Image.fromarray(np.uint8(painting)).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)
    result[middle][..., :3] = result[middle][..., :3] * (1 - own) + original * own
    result[middle][..., 3:] = np.maximum(result[middle][..., 3:], shrink(known & within) * 255)
    result = Image.fromarray(np.uint8(np.clip(result, 0, 255))).crop((0, first, WIDTH, last))
    (result.convert('RGB') if name == 'background' else result).save(f'{OUTPUT}{name}.webp', quality=86)
    print(name, 'y:', height_of(first, last))


def build_flowers():
    """The oleanders as they were painted. Past the canvas they grow on to both sides, over leaves of the rose bush"""
    random = np.random.default_rng(5)
    first, last = 1500, 2250
    visible = grow(flowers, -2)
    colors = np.where(flowers[..., None], painting, spread_colors(painting, visible))
    # The canvas cut some leaves: they end unevenly instead of in a straight line
    ends = SIZE - 9 - np.interp(np.arange(SIZE), np.linspace(0, SIZE, 90), random.uniform(0, 22, 90))[:, None]
    alpha = blur(np.uint8(flowers & (columns < ends)) * 255, 1.1)
    cut = Image.fromarray(np.uint8(np.dstack([colors, alpha]))).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS)
    right = cut.crop((480, 0, CANVAS - 6, CANVAS))
    turned = right.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    layer = Image.new('RGBA', (WIDTH, WIDTH))

    def place(piece, x, y=0):
        layer.alpha_composite(piece.crop((max(-CANVAS - x, 0), 0, piece.width, piece.height)), (max(CANVAS + x, 0), CANVAS + y))
    # The next ones begin behind the last of the canvas
    place(right, -1150, 20)
    place(turned, -640, 20)
    place(right, CANVAS + 500, 34)
    place(right, CANVAS - 34, 14)
    place(cut, 0)

    strokes, _ = cut_strokes(painting, bush & canvas & (red - green < 5) & ~grow(sheet | figure, 5), 160, 70, 22, random, (30, 62))
    # They start where the canvas ends: nothing painted is covered
    end = CANVAS + (HEIGHT + TOP) / 1.5
    dabs = []
    for row in range(8):
        for x in range(-40, WIDTH + 40, 22):
            piece, scale = strokes[random.integers(len(strokes))], random.uniform(1.2, 2.1)
            top = end - 16 + row * 34 + random.uniform(0, 26)
            dabs.append((x + random.normal(0, 14), top + max(piece.size) * scale / 4.4, piece, scale, random.normal(0, 16) + random.choice([0, 180]), random.uniform(.9, 1.25)))
    paint(layer, dabs)
    layer.crop((0, first, WIDTH, last)).save(OUTPUT + 'flowers.webp', quality=92)
    print('flowers y:', height_of(first, last))


def build_parasol():
    """The canvas cut it. It is tilted, and its pole is its axis: the missing side is this one, turned over across the pole"""
    from PIL import ImageDraw
    line = Image.new('L', (SIZE, SIZE))
    ImageDraw.Draw(line).line([(x, y + TOP) for x, y in [(12,215),(15,227),(50,300),(100,405),(125,465),(145,515),(155,550)]], fill=255, width=8, joint='curve')
    pole = (np.asarray(line) > 0) | outline((149,540),(160,551),(180,549),(202,553),(200,562),(172,567),(150,563))
    # The lace decides its own edge: neither meadow nor shade
    lace = (blue > red - 12) & (green - blue < 14) & (light > 92)
    cup = grow(canopy, -9) | grow(canopy, 7) & lace
    cup = grow(grow(cup, 2), -2)
    cup = grow(grow(cup, -3), 3)
    clean = cup & ~grow(pole, 2) & canvas
    colors = np.where(clean[..., None], painting, spread_colors(painting, clean))
    image = np.dstack([colors, blur(np.uint8(cup | (columns < 12) & grow(cup, 12)) * 255, 1.2)])

    left, right, top, bottom = -270, 360, 50, 580
    ys, xs = np.mgrid[top:bottom, left:right].astype(float)
    hub, edge = np.array([10., 205.]), 14
    axis = np.array([90., 200.]) / np.hypot(90, 200)
    along = (xs - hub[0]) * axis[0] + (ys - hub[1]) * axis[1]
    beside = (xs - hub[0]) * axis[1] - (ys - hub[1]) * axis[0]
    outside = xs < edge
    over = outside & (beside < 0)
    x = np.where(over, 2 * (hub[0] + along * axis[0]) - xs, xs)
    y = np.where(over, 2 * (hub[1] + along * axis[1]) - ys, ys)
    x = np.where(x < edge, 2 * edge - x, x)

    def sample(x, y):
        # Between pixels
        y, x = np.clip(y + TOP, 0, SIZE - 2), np.clip(x, 0, SIZE - 2)
        row, column = y.astype(int), x.astype(int)
        dy, dx = (y - row)[..., None], (x - column)[..., None]
        return (image[row, column] * (1 - dx) + image[row, column + 1] * dx) * (1 - dy) + (image[row + 1, column] * (1 - dx) + image[row + 1, column + 1] * dx) * dy
    whole = sample(x, y)
    # The panel in the light goes on as far as its next rib, down to the same edge
    beyond = edge - xs
    lit = sample(edge + beyond, ys - .84 * beyond * np.clip((ys - hub[1]) / 290, 0, 1))
    rib = (xs - hub[0]) + (ys - hub[1]) * 88 / 293
    share = (np.clip(rib / 5 + .5, 0, 1) * (beyond > 0) * (ys > hub[1]))[..., None]
    whole = whole * (1 - share) + lit * share
    thread = np.clip(1.6 - np.abs(rib), 0, 1) * (ys > hub[1] + 12) * (ys < hub[1] + 235) * .75
    whole[..., :3] = whole[..., :3] * (1 - thread[..., None]) + np.array([74., 96., 106.]) * thread[..., None]
    Image.fromarray(np.uint8(np.clip(whole, 0, 255))).save(OUTPUT + 'parasol.webp', quality=92)

    # Only its own paint: dark over the cloth, blue over the shade
    height = np.arange(SIZE)[:, None] - TOP
    known = pole & canvas & np.where(height < 400, light < blur(light, 10) - 8, blue > red + 8)
    stick = np.dstack([np.where(known[..., None], painting, spread_colors(painting, known)), blur(np.uint8(pole) * 255, 1)])
    frame = Image.new('RGBA', (right - left, bottom - top))
    frame.paste(Image.fromarray(np.uint8(stick)).crop((0, top + TOP, right, bottom + TOP)), (-left, 0))
    frame.save(OUTPUT + 'pole.webp', quality=92)


def build_pieces():
    save_layer(painting, OUTPUT + 'figure.webp', figure, flowers & figure)
    build_parasol()
    save_loose_piece(painting, OUTPUT + 'petal.webp', [(x, y + TOP) for x, y in [(1413,192),(1430,187),(1447,195),(1446,207),(1425,210)]])


if __name__ == '__main__':
    for part in sys.argv[1:]:
        {'pieces': build_pieces, 'flowers': build_flowers}.get(part, lambda: build(part))()
