"""Goes on with the branch of the pink robin past the canvas, with its own bark and leaves.
Run from the project root, after build_robin_pink_layers.py."""
import numpy as np
from PIL import Image, ImageDraw
from painting_tools import SIZE, blur, grow

# The piece of world it covers, in pixels of the painting: left, top, width, height
LEFT, TOP, WIDTH, HEIGHT = 600, 1000, 2500, 1000
random = np.random.default_rng(5)
painting = np.asarray(Image.open('paintings/robin-pink-flat.png').convert('RGB'), float)

# Stretches of clean bark: upper and lower edge
BARK = [
    ([(492,972),(560,1012),(620,1048),(700,1100)], [(440,1078),(500,1112),(570,1150),(655,1196)]),
    ([(4,752),(45,768),(110,792),(200,803),(232,818)], [(0,874),(60,888),(130,908),(180,934),(205,944)]),
]
LEAVES = [
    [(205,950),(240,815),(250,790),(290,758),(318,758),(335,800),(350,860),(335,930),(310,1010),(275,1010)],
    [(815,1150),(825,1130),(865,1085),(860,1040),(890,1080),(925,1105),(940,1160),(945,1205),(915,1215),(870,1262)],
    [(10,1083),(40,1040),(100,990),(190,955),(240,965),(300,1020),(270,1045),(210,1080),(100,1065)],
]


def along(points, steps):
    points = np.array(points, float)
    distance = np.r_[0, np.hypot(*np.diff(points, axis=0).T).cumsum()]
    at = np.linspace(0, distance[-1], steps)
    return np.stack([np.interp(at, distance, points[:, axis]) for axis in (0, 1)], -1)


def sample(image, x, y):
    """Bilinear reading of an image."""
    x, y = np.clip(x, 0, image.shape[1] - 1.01), np.clip(y, 0, image.shape[0] - 1.01)
    left, top = x.astype(int), y.astype(int)
    fx, fy = (x - left)[..., None], (y - top)[..., None]
    upper = image[top, left] * (1 - fx) + image[top, left + 1] * fx
    lower = image[top + 1, left] * (1 - fx) + image[top + 1, left + 1] * fx
    return upper * (1 - fy) + lower * fy


def straighten(edges, length=330, thickness=130):
    upper, lower = (along(edge, length)[None] for edge in edges)
    across = np.linspace(.05, .95, thickness)[:, None, None]
    points = upper * (1 - across) + lower * across
    return sample(painting, points[..., 0], points[..., 1])


# One long straight strip of bark; the stretches overlap with a ragged edge, like strokes
pieces = [straighten(edges) for edges in BARK]
OVERLAP = 70
strip = pieces[0]
for index in range(1, 11):
    piece = pieces[index % 2]
    if index % 4 > 1:
        piece = piece[:, ::-1]
    piece = np.clip(piece * random.uniform(.9, 1.06), 0, 255)
    ragged = np.interp(np.arange(130), np.linspace(0, 130, 15), random.uniform(12, OVERLAP - 12, 15))[:, None]
    mix = np.clip((np.arange(OVERLAP)[None] - ragged) / 5 + .5, 0, 1)[..., None]
    joint = strip[:, -OVERLAP:] * (1 - mix) + piece[:, :OVERLAP] * mix
    strip = np.concatenate([strip[:, :-OVERLAP], joint, piece[:, OVERLAP:]], 1)

# It leaves the canvas with the slope of the branch, then flattens and gets thinner
xs = np.linspace(655, 3140, 900)
t = (xs - 655) / 2485
slope = np.interp(xs, [655, 760, 900, 1150, 1700, 2300, 3140], [.56, .5, .3, .24, .33, .22, .3])
middle = 1147 + np.r_[0, np.cumsum(slope[:-1] * np.diff(xs))]
half = 61 - 26 * t
length = np.r_[0, np.hypot(np.diff(xs), np.diff(middle)).cumsum()]

columns, rows = np.meshgrid(np.arange(WIDTH) + LEFT, np.arange(HEIGHT) + TOP)
tilt = np.arctan(np.interp(columns, xs, slope))
offset = (rows - np.interp(columns, xs, middle)) * np.cos(tilt)
# The strip runs perpendicular to the branch
foot = columns + offset * np.sin(tilt)
run = np.interp(foot, xs, length)
thick = np.interp(foot, xs, half)
bumps = np.interp(run, np.linspace(0, length[-1], 120), random.normal(0, 2.6, 120))
color = sample(strip, run, (offset / thick * .5 + .5) * 129)
alpha = np.clip((thick + bumps - np.abs(offset)) / 1.6 + .5, 0, 1) * (foot > 715)
branch = Image.fromarray(np.uint8(np.dstack([color, alpha * 255])), 'RGBA')


soft = blur(painting, 2)


def leaf(outline):
    mask = Image.new('L', (SIZE, SIZE))
    ImageDraw.Draw(mask).polygon(outline, fill=255)
    # Only the red paint, without the bark and the background around it
    red = blur(np.uint8((soft[..., 0] - soft[..., 1] > 20) & (np.asarray(mask) > 127)) * 255, 4) > 140
    red = grow(grow(grow(red, 4), -10), 6)
    mask = Image.fromarray(np.uint8(red) * 255)
    box = mask.getbbox()
    piece = Image.fromarray(np.uint8(np.dstack([painting, blur(np.asarray(mask, float), 1.4)])), 'RGBA')
    return piece.crop(box)


leaves = [leaf(outline) for outline in LEAVES]
# Leaf, place along the branch, side (-1 above), scale, angle, mirrored
for index, x, side, scale, angle, mirror in (
    (1, 1185, -1, .95, -22, False), (2, 1370, 1, .95, 38, True), (0, 1640, -1, .8, -30, True),
    (2, 1900, 1, .85, 48, True), (1, 2110, -1, .9, -34, False), (0, 2420, -1, .75, -18, False), (2, 2640, 1, .75, 30, True),
):
    piece = leaves[index]
    if mirror:
        piece = piece.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    piece = piece.resize((int(piece.width * scale), int(piece.height * scale)), Image.Resampling.LANCZOS)
    piece = piece.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    y = np.interp(x, xs, middle) + side * (np.interp(x, xs, half) + piece.height * .24)
    branch.alpha_composite(piece, (int(x - LEFT - piece.width / 2), int(y - TOP - piece.height / 2)))

branch.resize((2048, 819), Image.Resampling.LANCZOS).save('static/worlds/robin-pink/branch-end.webp', quality=90)
