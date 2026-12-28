"""Splits the autumn stream into a floor that lies down, the trees that stand on it and the wall of
hills behind, each one going on past the canvas. Run from the project root: python tools/build_autumn.py
autumn-flat.png is the painting with the colour of the lamp taken out; autumn-clear.png is the same
without the two big trees nor the signature, so there is a whole meadow behind them."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from painting_tools import SIZE, blur, grow, save_loose_piece, shape_mask

OUTPUT = 'static/worlds/autumn/'
W, H = 1146, 1536
HALF = H / 2
# Pixels painted on each side, above and below the canvas
SIDE, UP, DOWN = round(HALF * 3 - W / 2), 600, 400
random = np.random.default_rng(11)

painting = np.asarray(Image.open('paintings/autumn-flat.png').convert('RGB'), float)
clear = np.asarray(Image.open('paintings/autumn-clear.png').convert('RGB'), float)


def outline(*shapes):
    return shape_mask(shapes)[:, :W]


def soft_noise(shape, size, amount):
    """Slow random waves, `size` pixels long."""
    small = random.normal(0, 1, (shape[0] // size + 4, shape[1] // size + 4)).astype(np.float32)
    big = Image.fromarray(small).resize((shape[1] + size * 2, shape[0] + size * 2), Image.Resampling.BICUBIC)
    return np.asarray(big)[size:size + shape[0], size:size + shape[1]] * amount


def bounce(place, first, last):
    """Goes back and forth between two columns."""
    span = last - first
    place = np.abs(place) % (2 * span)
    return first + np.where(place > span, 2 * span - place, place)


def sample(image, x, y):
    x, y = np.clip(x, 0, W - 1.001), np.clip(np.abs(y), 0, None)
    y = np.where(y > H - 1, 2 * (H - 1) - y, y)
    y = np.clip(y, 0, H - 1.001)
    i, j = x.astype(int), y.astype(int)
    a, b = (x - i)[..., None], (y - j)[..., None]
    return (image[j, i] * (1 - a) + image[j, i + 1] * a) * (1 - b) + (image[j + 1, i] * (1 - a) + image[j + 1, i + 1] * a) * b


def ramp(value, start, end):
    amount = np.clip((value - start) / (end - start), 0, 1)
    return amount * amount * (3 - 2 * amount)


def widen(image):
    """The banks go on: water and grass on the left, rocks on the right. Bent, so no mirror is noticed."""
    rows, columns = np.mgrid[-UP:H + DOWN, -SIDE:W + SIDE].astype(float)
    out = np.maximum(np.maximum(-columns, columns - W + 1), 0)
    free = ramp(out, 0, 300)
    across = soft_noise(rows.shape, 330, 45) * free
    y = rows + soft_noise(rows.shape, 380, 26) * free
    ragged = soft_noise(rows.shape, 45, 26) + soft_noise(rows.shape, 150, 26)

    def join(near, far, start, end):
        amount = ramp(out + ragged, start, end)[..., None]
        return near * (1 - amount) + far * amount

    result = sample(image, columns, y)
    # Just past the canvas what touches its edge, turned round, and soon another piece of the same painting
    left = columns < 0
    water = sample(image, 555 - bounce((out - 45) / 1.15 + across, 0, 555), y - 22 * free)
    result = np.where(left[..., None], join(sample(image, out / 1.1, y), water, 20, 75), result)
    # The hills, without the trees that were in front
    hills = sample(image, bounce(out / 1.2 + across, 350, 1120), y)
    amount = (ramp(out + ragged, 10, 70) * (1 - ramp(rows, 655, 735)) * left)[..., None]
    result = result * (1 - amount) + hills * amount

    # On the right, only what is a rock at each height
    first = np.interp(rows + ragged * .7, [0, 742, 743, 850, 1010, 1190, 1310, 1380, H], [350, 350, 905, 905, 935, 905, 800, 640, 640])
    rocks = sample(image, first + bounce((out - 30) / 1.25 + across, 0, W - 1 - first), y + 18 * free)
    return np.where((columns >= W)[..., None], join(sample(image, W - 1 - out, y), rocks, 12, 60), result)


def save(name, layer, top, bottom, size=(3072, None), quality=88):
    """Rows measured on the canvas."""
    layer = layer[top + UP:bottom + UP]
    image = Image.fromarray(np.uint8(np.clip(layer, 0, 255) + .5))
    image = image.resize((size[0], round(layer.shape[0] * size[0] / layer.shape[1])), Image.Resampling.LANCZOS)
    image.save(f'{OUTPUT}{name}.webp', quality=quality)
    print(name, 'y:', round((HALF - (top + bottom) / 2) / HALF, 4), image.size)


# The fill behind the left tree ends in a straight line: the paint on its left comes in over it
edge = np.arange(82, 163)
over = (1 - ramp(edge[None] - 82 + soft_noise((160, 81), 18, 14), 10, 60))[..., None]
clear[545:705, 82:163] = clear[545:705, 82:163] * (1 - over) + clear[545:705, 163 - edge] * over

# The meadow and all that is in front of it: only one sheet, so nothing in it can come loose
floor = outline([(0, 628), (90, 640), (200, 662), (290, 690), (400, 692), (600, 706), (700, 728), (780, 752), (900, 754), (1010, 742), (W, 738), (W, H), (0, H)])
world = widen(np.dstack([clear, blur(np.uint8(floor) * 255, 3)]))
save('background', world[..., :3], -UP, H + DOWN)
ground = world.copy()
ground[UP + 900:, :, 3] = 255
save('ground', ground, 600, H + DOWN)

# The leaves
crown = outline([(0, 0), (W, 0), (W, 480), (990, 480), (900, 520), (800, 525), (740, 540), (690, 500), (640, 470), (790, 400), (780, 350), (720, 330), (660, 370), (590, 340), (480, 350), (600, 400), (560, 440), (540, 490), (420, 455), (345, 440), (290, 480), (250, 540), (160, 560), (60, 575), (0, 600)])
soft = blur(painting, 3)
sky = (soft[..., 2] > 150) | (soft[..., 2] > soft[..., 0] * .88)
crown &= ~grow(sky, 5)
leaves = np.dstack([painting, blur(np.uint8(crown) * 255, 1.4)])
canopy = Image.new('RGBA', (W + SIDE * 2, UP + 700))
source = Image.fromarray(np.uint8(leaves))
spots = [(x, y) for x in range(-SIDE, W + SIDE + 1, 105) for y in range(-UP, 440, 95) if not (150 < x < W - 150 and y > 100)]
random.shuffle(spots)
for x, y in spots:
    radius = random.uniform(115, 190)
    turns = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    edge = radius * (1 + np.convolve(random.normal(0, .3, 44), [.25, .5, .25], 'same')[2:42])
    piece = int(radius * 1.7)
    shape = Image.new('L', (piece * 2, piece * 2))
    ImageDraw.Draw(shape).polygon([(piece + np.cos(t) * e * 1.15, piece + np.sin(t) * e * .8) for t, e in zip(turns, edge)], fill=255)
    shape = np.asarray(shape.filter(ImageFilter.GaussianBlur(3)), float) / 255
    middle = (random.uniform(200, W - 200), random.uniform(170, 390))
    corner = (int(middle[0] - piece), int(middle[1] - piece))
    dab = np.array(source.crop((*corner, corner[0] + piece * 2, corner[1] + piece * 2)), float)
    dab[..., 3] *= shape
    dab = Image.fromarray(np.uint8(dab))
    if random.random() < .5:
        dab = dab.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    place = (int(x + SIDE + random.normal(0, 25) - piece), int(y + UP + random.normal(0, 30) - piece))
    crop = (max(-place[0], 0), max(-place[1], 0), dab.width, dab.height)
    if crop[0] < crop[2] and crop[1] < crop[3] and max(place[0], 0) < canopy.width:
        canopy.alpha_composite(dab.crop(crop), (max(place[0], 0), max(place[1], 0)))
canopy = np.array(canopy, float)
# On the canvas, its own leaves and gaps; its sides melt into the rest
reach = np.minimum(np.minimum(np.arange(W), W - 1 - np.arange(W))[None], np.arange(700)[:, None])
own = ramp(reach + soft_noise((700, W), 40, 12), 8, 60)[..., None]
inside = np.s_[UP:UP + 700, SIDE:SIDE + W]
canopy[inside] = canopy[inside] * (1 - own) + leaves[:700] * own
save('canopy', canopy, -UP, 700)

# The trees, down to where their roots go into the grass
TRUNKS = {
    'trunk-left': ((60, 380, 380, 930), [(95, 600), (135, 590), (150, 480), (295, 470), (308, 415), (330, 415), (318, 520), (292, 610), (287, 770), (296, 850), (310, 905), (270, 893), (225, 872), (170, 845), (112, 832), (118, 785), (95, 782)]),
    'trunk-right': ((760, 340, 930, 850), [(790, 420), (790, 345), (825, 410), (855, 430), (868, 640), (885, 760), (904, 832), (850, 829), (786, 824), (795, 700), (805, 600)]),
}
for name, ((left, top, right, bottom), shape) in TRUNKS.items():
    alpha = blur(np.uint8(outline(shape)) * 255, 1.8)
    # The grass climbs a little over the roots
    fade = 1 - ramp(np.mgrid[0:H, 0:W][0] + soft_noise((H, W), 12, 9), bottom - 38, bottom - 12)
    piece = np.dstack([painting, alpha * fade])[top:bottom, left:right]
    Image.fromarray(np.uint8(piece)).save(f'{OUTPUT}{name}.webp', quality=90)
    print(name, dict(x=round(((left + right) / 2 - W / 2) / HALF, 4), y=round((HALF - (top + bottom) / 2) / HALF, 4), size=round((right - left) / 2 / HALF, 4)))

square = np.pad(painting, ((0, 0), (0, SIZE - W), (0, 0)))
save_loose_piece(square, OUTPUT + 'petal.webp', [(560, 262), (600, 245), (650, 252), (684, 283), (640, 297), (585, 291)])
wall = Image.fromarray(np.uint8(painting))
wall.save('static/paintings/autumn.webp', quality=92)
wall.thumbnail((320, 320), Image.Resampling.LANCZOS)
wall.save('static/paintings/small/autumn.webp', quality=84)
