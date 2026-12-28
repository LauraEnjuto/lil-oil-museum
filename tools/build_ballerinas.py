"""Splits the ballerinas into planes, and goes on past the canvas with its own paint.
Run from the project root, one call per part (they can run together):
python tools/build_ballerinas.py background | curtain | floor | pieces"""
import os
import sys
import numpy as np
from PIL import Image, ImageFilter
from painting_tools import SIZE, blur, grow, save_height, save_loose_piece, spread_colors
from real_paint import CANVAS, WIDTH, paint
from ballerinas_shapes import CURTAIN, FLOOR, SIDE, WIDE, blue, canvas, curtain, floor, gap, girls, painting, pink, signature

OUTPUT = 'static/worlds/ballerinas/'
os.makedirs(OUTPUT, exist_ok=True)
MIDDLE = np.s_[CANVAS:CANVAS * 2, CANVAS:CANVAS * 2]
# Of each pixel of the wide images, in pixels of the canvas
ROWS, ACROSS = np.mgrid[0:WIDTH, 0:WIDTH].astype(np.float32)
ROWS, ACROSS = (ROWS - CANVAS) * 1.5, (ACROSS - CANVAS) * 1.5 - SIDE


def smooth(value):
    value = np.clip(value, 0, 1)
    return value * value * (3 - 2 * value)


def shrink(mask, softness=1.5):
    return np.asarray(Image.fromarray(np.uint8(blur(np.uint8(mask) * 255, softness))).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)[..., None] / 255


def noise(random, cells, size, softness=3):
    """From -1 to 1, in smooth waves"""
    image = Image.fromarray(np.uint8(random.uniform(0, 255, (cells, cells)))).resize((size, size), Image.Resampling.BICUBIC)
    return blur(np.asarray(image), softness) / 127.5 - 1


def cut_grain(known, count, size, random, reach=45, tall=1., strength=.75, loud=.3):
    """Big pieces of brushwork with soft borders. They keep what sets them apart from the colours around, not the colours"""
    filled = spread_colors(painting, known)
    grain = filled / np.maximum(blur(filled, reach), 8)
    # Loose specks of another colour would be seen again and again, like confetti
    known = known & ~grow(np.abs(blur(grain * 100, 3) / 100 - 1).max(-1) > loud, 3)
    even = grain.mean(-1, keepdims=True)
    grain = np.clip(1 + (even - 1 + (grain - even) * .6) * strength, .6, 1.5) * 128
    ys, xs = np.nonzero(known)
    pieces = []
    for _ in range(count * 300):
        if len(pieces) == count:
            break
        index, half = random.integers(len(xs)), int(random.uniform(*size))
        high = int(half * tall)
        x, y = xs[index], ys[index]
        if x < half or y < high or x + half > SIZE or y + high > SIZE:
            continue
        window = np.s_[y - high:y + high, x - half:x + half]
        rows, columns = np.mgrid[-1:1:high * 2j, -1:1:half * 2j]
        turn = np.arctan2(rows, columns)
        edge = .85 + sum(random.uniform(-.07, .07) * np.cos(turn * k + random.uniform(0, 6.3)) for k in (2, 3, 5))
        alpha = smooth((edge - np.hypot(rows, columns)) / .4)
        if (alpha > 0)[~known[window]].any():
            continue
        pieces.append(Image.fromarray(np.uint8(np.dstack([grain[window], alpha * 255]))))
    return pieces


def cover(pieces, random, cell, scale, turn, first=0):
    layer = Image.new('RGBA', (WIDTH, WIDTH), (128, 128, 128, 255))
    dabs = []
    for place in [(x, y) for x in range(-40, WIDTH + 40, cell[0]) for y in range(first, WIDTH + 40, cell[1])]:
        x, y = random.normal(place, (cell[0] * .25, cell[1] * .25))
        dabs.append((x, y, pieces[random.integers(len(pieces))], random.uniform(*scale), random.normal(0, turn) + random.choice([0, 180]), 1., 0., bool(random.integers(2))))
    random.shuffle(dabs)
    paint(layer, dabs)
    return np.asarray(layer, float)[..., :3] / 128


def ragged(random, deepest):
    """The canvas with an uneven border, so no straight line is left"""
    def border():
        return np.interp(np.arange(SIZE), np.linspace(0, SIZE, 60), random.uniform(4, deepest, 60))
    ys, xs = np.mgrid[0:SIZE, 0:SIZE]
    return canvas & (xs > SIDE + 12 + border()[:, None]) & (xs < SIDE + WIDE - 20 - border()[:, None]) & (ys > 16 + border()) & (ys < 1524 - border())


def put_original(layer, own, colors=painting):
    original = np.asarray(Image.fromarray(np.uint8(colors)).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)
    layer[MIDDLE] = layer[MIDDLE] * (1 - own) + original * own
    return layer


def save(layer, name, alpha=None, first=0, last=WIDTH):
    if alpha is not None:
        layer = np.dstack([layer, alpha * 255])
    Image.fromarray(np.uint8(np.clip(layer, 0, 255))).crop((0, first, WIDTH, last)).save(f'{OUTPUT}{name}.webp', quality=88)
    print(name, 'y:', round(-((first + last) / 2 - WIDTH / 2) / (CANVAS / 2), 3))


def enlarge(plan):
    return np.asarray(Image.fromarray(np.uint8(np.clip(plan, 0, 255))).resize((WIDTH, WIDTH), Image.Resampling.BICUBIC), float)


def going_on(filled, random, top, bottom, left, right, reach=60, calm=1.):
    """The colours of a part of the canvas, going on past it: they start as they are at the border and wander from there"""
    cells = 384
    rows, across = np.mgrid[0:cells, 0:cells] * (SIZE * 3 / cells) + SIZE * 1.5 / cells
    rows, across = rows - SIZE, across - SIZE - SIDE
    away = np.hypot(np.maximum(np.maximum(left - across, across - right), 0), np.maximum(np.maximum(top - rows, rows - bottom), 0))
    share = np.clip(away / 420, 0, 1)
    down = rows + share * (noise(random, 9, cells) * 420 + noise(random, 24, cells) * 200) * calm
    side = np.clip(across, left, right)
    # Away from the border they come from further inside
    side = side + share * (np.where(side < (left + right) / 2, 1, -1) * reach * 2 + noise(random, 9, cells) * reach * 4 + noise(random, 24, cells) * reach * 2)
    down, side = bounce(down, top, bottom), bounce(side, left, right)
    softened = blur(filled, 9)
    plan = softened[down.astype(int), side.astype(int) + SIDE]
    return blur(plan, 2.2) * (1 + share * noise(random, 12, cells) * .06)[..., None]


def build_background():
    random = np.random.default_rng(16)
    wall = canvas & ~grow(girls | curtain, 7) & ~grow(floor, -12)
    plain = wall & ~grow(gap, 12) & ~grow(floor, 6)
    filled = spread_colors(painting, plain)
    dark = spread_colors(painting, wall & grow(gap, -8) & ~grow(floor, 4))
    pieces = cut_grain(plain, 130, (50, 120), random)
    print('background pieces:', len(pieces))
    # The gap is only behind the girls: it goes up, but not to the sides
    plan = going_on(filled, random, 16, 1000, 14, 850)
    grain = cover(pieces, random, (84, 84), (1.4, 2.2), 14)
    layer = enlarge(plan) * grain
    # Behind the girls, the wall and the gap each with their own colours
    behind = np.where(blur(np.uint8(gap) * 255, 5)[..., None] > 127, dark, filled)
    edge = blur(np.uint8(gap) * 255, 4)[..., None] / 255
    behind = filled * (1 - edge) + dark * edge
    hold = shrink(canvas & ~grow(floor, -40) & ragged(random, 60), 7)
    inner = np.asarray(Image.fromarray(np.uint8(behind)).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float) * grain[MIDDLE]
    layer[MIDDLE] = layer[MIDDLE] * (1 - hold) + inner * hold
    # Above the canvas the gap goes on, as dark as it leaves it
    strip = np.median(painting[70:135, SIDE + 415:SIDE + 575], 0)
    strip = np.asarray(Image.fromarray(np.uint8(strip[None])).resize((107, 1), Image.Resampling.BOX), float)
    high, left = CANVAS + 60, CANVAS + round((415 + SIDE) / 1.5)
    lean = np.interp(np.arange(high), np.linspace(0, high, 50), random.normal(0, 1.6, 50))
    column = np.arange(107)
    fade = smooth(np.minimum(column, 106 - column) / 14)[None, :, None] * smooth((high - np.arange(high)) / 50)[:, None, None]
    rolled = strip[0][np.clip(np.round(column + lean[:, None]).astype(int), 0, 106)] * grain[:high, left:left + 107]
    layer[:high, left:left + 107] = layer[:high, left:left + 107] * (1 - fade) + rolled * fade
    own = shrink(wall & (ragged(random, 60) | grow(gap, 10) & canvas), 3)
    save(put_original(layer, own), 'background')


def bounce(value, low, high):
    return high - np.abs((value - low) % (2 * (high - low)) - (high - low))


def build_curtain():
    """Each fold goes on past the canvas along its own slant, and hangs straighter the further it is. So does the ruffle"""
    random = np.random.default_rng(4)
    known = grow(curtain, 3) & canvas & ~grow(girls, 3)
    filled = spread_colors(painting, known)
    points = np.array(CURTAIN, float)
    edge = np.interp(ROWS, [-1536, *points[:, 1], 1700], [1330, *points[:, 0], 990])
    last = WIDE - 24
    beyond = np.maximum(ACROSS - last, 0)

    def waves(cells, softness=5):
        return np.asarray(Image.fromarray(noise(random, cells, 512, softness).astype(np.float32)).resize((WIDTH, WIDTH), Image.Resampling.BICUBIC))
    slow, quick = waves(6), waves(16)
    border = blur(filled, 1.5)[:, SIDE + last - 10:SIDE + last + 1].mean(1)
    calm = np.stack([np.convolve(np.pad(border[:, i], 60, 'edge'), np.hanning(121) / np.hanning(121).sum(), 'valid') for i in range(3)], -1)

    def folds(low, high, start, pace):
        """Colour of the fold that passes through each point, read where it leaves the canvas"""
        away = smooth(beyond / 900)
        place = start + (ROWS - start) * (1 - .8 * away) + beyond * pace + (slow * 190 + quick * 30) * smooth(beyond / 350)
        place = bounce(place, low, high)
        first = place.astype(int)
        part = (place - first)[..., None]
        # The thin lines of the border melt away, or they would come back again and again like a printed cloth
        melt = smooth(beyond / 260)[..., None] * (.8 + .2 * quick[..., None])
        exact = border[first] * (1 - part) + border[np.minimum(first + 1, SIZE - 1)] * part
        return (exact * (1 - melt) + calm[first] * melt) * (1 + .13 * slow * smooth(beyond / 300))[..., None]
    upper, lower = folds(95, 745, 500, 1.5), folds(905, 1140, 1000, .75)
    # Its pink is only a touch on the canvas: spread over so much cloth it would take all the attention
    lower += (border[905:1140].mean(0) * 1.12 - lower) * (.55 * smooth(beyond / 260))[..., None]
    # The ruffle where the upper cloth ends: it goes up, and then on in waves
    line = 800 - 190 * (1 - np.exp(-beyond / 330)) + slow * 34 * smooth(beyond / 250)
    share = smooth((ROWS - line) / 16 + .5)[..., None]
    layer = upper * (1 - share) + lower * share
    layer *= 1 - (.22 * np.exp(-np.maximum(ROWS - line - 50, 0) / 60) * smooth((ROWS - line) / 60) * smooth(beyond / 60))[..., None]
    (ax, ay), (bx, by) = (872, 893), (last - 6, 802)
    length = np.hypot(bx - ax, by - ay)
    # It changes size as it goes, so its waves are never the same
    along = bounce(length - beyond * .8 - quick * 40 * smooth(beyond / 150), 0, length)
    over = (ROWS - line) / (1.15 + slow * .3)
    x = ax + (bx - ax) * along / length + 0 * over
    y = ay + (by - ay) * along / length + over
    ruffle = filled[np.clip(y, 20, 1150).astype(int), np.clip(x, 850, last).astype(int) + SIDE]
    band = (smooth((62 - np.abs(over)) / 26))[..., None]
    layer = layer * (1 - band) + ruffle * band

    grain = cover(cut_grain(known, 60, (15, 34), random, 12, 1.3, .8, .22), random, (40, 48), (1.5, 2.4), 9, 0)
    layer *= 1 + (grain - 1) * smooth(beyond / 40)[..., None]
    foot = 1166 + smooth(beyond / 200) * quick * 6
    alpha = smooth((ACROSS - edge + 3) / 5 + .5) * smooth((foot - ROWS) / 5 + .5)
    within = (ACROSS <= last)[..., None]
    inner = np.zeros_like(layer)
    inner[MIDDLE] = np.asarray(Image.fromarray(np.uint8(filled)).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)
    layer = np.where(within & (ROWS > 0)[..., None], inner, layer)
    save(layer, 'curtain', alpha, 0, 1920)


def build_floor():
    random = np.random.default_rng(9)
    known = canvas & grow(floor, 3) & ~grow(girls, 5)
    plain = known & grow(floor, -4) & ~grow(signature, 4)
    filled = spread_colors(painting, plain)
    pieces = cut_grain(plain, 90, (60, 150), random, 30, .3, .8, .45)
    print('floor pieces:', len(pieces))
    plan = going_on(filled, random, 1255, 1512, 16, 990, 90, .35)
    # The strokes of the floor lie flat
    plan = np.asarray(Image.fromarray(np.uint8(np.clip(plan, 0, 255))).resize((26, 384), Image.Resampling.BOX).resize((384, 384), Image.Resampling.BICUBIC), float) * .85 + plan * .15
    plan = plan * .6 + plan.mean((0, 1)) * .4
    grain = cover(pieces, random, (110, 42), (1.5, 2.5), 2, 1700)
    layer = enlarge(plan) * grain
    inner = np.asarray(Image.fromarray(np.uint8(filled)).resize((CANVAS, CANVAS), Image.Resampling.LANCZOS), float)
    inner = inner * (1 + (grain[MIDDLE] - 1) * .7)
    hold = shrink(canvas & ragged(random, 60), 7)
    layer[MIDDLE] = layer[MIDDLE] * (1 - hold) + inner * hold
    xs, ys = np.array(FLOOR, float).T
    nodes = np.linspace(80, 1900, 24)
    away = np.concatenate([-nodes[::-1], xs, WIDE + nodes])
    tops = np.concatenate([1216 + random.normal(0, 5, 24), ys, 1164 + random.normal(0, 4, 24)])
    alpha = smooth((ROWS - np.interp(ACROSS, away, tops)) / 6 + .5)
    # Under the curtain it is in the shade
    layer *= 1 - (.45 * np.exp(-np.maximum(ROWS - 1166, 0) / 40) * smooth((ACROSS - 1000) / 60))[..., None]
    shape = np.maximum(shrink(known & ragged(random, 60), 3), shrink(signature & canvas, 5))
    put_original(layer, shape)
    save(layer, 'floor', alpha, 1760, WIDTH)


def build_pieces():
    heights = []
    for name, mask in {'pink': pink, 'blue': blue}.items():
        # The blue one goes on under the pink tutu, so no gap opens when they move
        under = grow(blue, 30) & grow(pink, -3) & (np.arange(SIZE)[:, None] > 470) & (np.arange(SIZE)[:, None] < 770) if name == 'blue' else np.zeros_like(mask)
        colors = np.where((mask & ~grow(pink, 2))[..., None] if name == 'blue' else mask[..., None], painting, spread_colors(painting, grow(mask, -3) & ~(grow(pink, 4) if name == 'blue' else under)))
        weave = painting.mean(-1) - blur(painting, 5).mean(-1)
        colors = colors + np.where(under, np.clip(np.roll(weave, 60, 1), -14, 14), 0)[..., None]
        alpha = blur(np.uint8(mask | under | grow(mask, 3) & pink) * 255, 1.1) if name == 'blue' else blur(np.uint8(mask) * 255, 1.1)
        Image.fromarray(np.uint8(np.clip(np.dstack([colors, alpha]), 0, 255))).save(f'{OUTPUT}{name}.webp', quality=92, exact=True)
        save_height(OUTPUT + 'volume.png', mask)
        heights.append(np.asarray(Image.open(OUTPUT + 'volume.png')))
    Image.fromarray(np.max(heights, 0)).save(OUTPUT + 'volume.png')
    # A loose dab of the white of her tutu
    save_loose_piece(painting, OUTPUT + 'petal.webp', [(x + SIDE, y) for x, y in [(348,641),(360,636),(370,645),(373,660),(366,670),(354,664),(347,654)]])


for part in sys.argv[1:]:
    {'background': build_background, 'curtain': build_curtain, 'floor': build_floor, 'pieces': build_pieces}[part]()
