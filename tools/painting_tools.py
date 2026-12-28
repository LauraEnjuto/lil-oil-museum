"""Tools shared by the scripts that split a painting into layers."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SIZE = 1536
random = np.random.default_rng(26)


def shape_mask(shapes):
    image = Image.new('L', (SIZE, SIZE))
    for shape in shapes:
        ImageDraw.Draw(image).polygon(shape, fill=255)
    return np.asarray(image) > 127


def blur(array, radius):
    return np.asarray(Image.fromarray(np.uint8(np.clip(array, 0, 255))).filter(ImageFilter.GaussianBlur(radius)), float)


def grow(mask, pixels):
    """Grows the mask, or shrinks it when negative, with sums over a square window."""
    if pixels < 0:
        return ~grow(~mask, -pixels)
    height, width = mask.shape
    sums = np.pad(mask.astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    top, bottom = np.clip(np.arange(height) - pixels, 0, None), np.clip(np.arange(height) + pixels + 1, None, height)
    left, right = np.clip(np.arange(width) - pixels, 0, None), np.clip(np.arange(width) + pixels + 1, None, width)
    rows = sums[bottom] - sums[top]
    return rows[:, right] - rows[:, left] > 0


def spread_colors(colors, known):
    """Fills unknown pixels with the colours around them (pull-push pyramid)."""
    levels = [(colors * known[..., None], known.astype(float))]
    while levels[-1][1].shape[0] > 3:
        color, weight = levels[-1]
        half = weight.shape[0] // 2
        weight = weight[:half * 2, :half * 2].reshape(half, 2, half, 2).sum((1, 3))
        color = color[:half * 2, :half * 2].reshape(half, 2, half, 2, 3).sum((1, 3))
        scale = np.minimum(weight, 1) / np.maximum(weight, 1e-6)
        levels.append((color * scale[..., None], np.minimum(weight, 1)))
    color, weight = levels[-1]
    average = color.sum((0, 1)) / weight.sum()
    result = color + average * (1 - weight[..., None])
    for color, weight in reversed(levels[:-1]):
        size = weight.shape[0]
        channels = [np.asarray(Image.fromarray(result[..., i].astype(np.float32)).resize((size, size), Image.Resampling.BICUBIC)) for i in range(3)]
        result = color + np.stack(channels, -1) * (1 - weight[..., None])
    return np.clip(result, 0, 255)


def paint_strokes(base, hole, count, length, width, covered=None, angle=(48, 24)):
    """Covers the hole with loose bristle strokes tinted with the colours underneath."""
    canvas = Image.fromarray(np.uint8(base))
    ys, xs = np.nonzero(hole)
    for index in random.integers(0, len(xs), count):
        x, y = int(xs[index]), int(ys[index])
        w, l = int(width * random.uniform(.6, 1.3)), int(length * random.uniform(.6, 1.4))
        # Bristles run along the stroke and dry out towards its end
        bristles = np.repeat(random.normal(0, 1, (w, 1)), l, 1)
        bristles = np.asarray(Image.fromarray(np.uint8(np.clip(bristles * 40 + 128, 0, 255))).filter(ImageFilter.GaussianBlur(1.1)), float) / 255 - .5
        u, v = np.linspace(-1, 1, l)[None], np.linspace(-1, 1, w)[:, None]
        alpha = np.clip((1 - np.abs(u) ** 5 - np.abs(v) ** 4) * 4 + bristles * 2.2, 0, 1) * .88
        color = base[y, x] + random.normal(0, 11) + random.normal(0, 5, 3)
        stroke = np.dstack([np.clip(color + bristles[..., None] * 60, 0, 255), alpha * 255])
        stroke = Image.fromarray(np.uint8(stroke), 'RGBA').rotate(random.normal(*angle), Image.Resampling.BICUBIC, expand=True)
        corner = (x - stroke.width // 2, y - stroke.height // 2)
        canvas.paste(stroke, corner, stroke)
        if covered:
            covered.paste(255, (*corner, corner[0] + stroke.width, corner[1] + stroke.height), stroke)
    return np.asarray(canvas, float)


def save_layer(painting, path, mask, hidden, trim=1):
    visible = grow(mask & ~hidden, -3)
    colors = np.where(visible[..., None], painting, spread_colors(painting, visible))
    # Paint over the smooth patches, so they don't look like smudges
    patch = mask & ~visible & grow(hidden, 2)
    if patch.sum() > 400:
        colors = paint_strokes(colors, patch, int(patch.sum() / 90) + 40, 46, 13)
        colors = np.where(visible[..., None], painting, colors)
    alpha = blur(np.uint8(grow(mask, -trim)) * 255, 1.4)
    Image.fromarray(np.uint8(np.dstack([colors, alpha])), 'RGBA').save(path, quality=92, exact=True)


def save_height(path, bird):
    """Plump height map for the bird."""
    height = sum(blur(np.uint8(bird) * 255, radius) for radius in (20, 50, 100, 160)) / 4
    height = height / height.max() * blur(np.uint8(bird) * 255, 6)
    Image.fromarray(np.uint8(height)).resize((512, 512)).save(path)


def save_loose_piece(painting, path, outline):
    """One loose dab of paint, for the falling ones."""
    piece = Image.new('L', (SIZE, SIZE))
    ImageDraw.Draw(piece).polygon(outline, fill=255)
    left, top, right, bottom = piece.getbbox()
    piece = np.dstack([painting, np.asarray(piece.filter(ImageFilter.GaussianBlur(2)))])
    piece = piece[max(top - 10, 0):bottom + 10, max(left - 10, 0):right + 10]
    Image.fromarray(np.uint8(piece), 'RGBA').save(path, quality=92, exact=True)


def save_background(painting, path, hole, angle=(48, 24), contrast=1.25, color=.3):
    """Paints the hole left by the shapes, and goes on past the canvas."""
    # Smooth colours first, then big strokes, then smaller ones
    background = np.where(hole[..., None], spread_colors(painting, ~hole), painting)
    strokes = paint_strokes(background, hole, 420, 190, 74, angle=angle)
    strokes = paint_strokes(strokes, hole, 520, 120, 40, angle=angle)
    canvas_weave = painting[0:384, 1152:1536] - blur(painting, 6)[0:384, 1152:1536]
    strokes += np.tile(canvas_weave.mean(-1, keepdims=True), (4, 4, 1)) * .35
    edge = blur(np.uint8(hole) * 255, 5)[..., None] / 255
    background = painting * (1 - edge) + strokes * edge
    background = Image.fromarray(np.uint8(np.clip(background, 0, 255)))

    # Three times wider: the colours go on past the canvas, painted with loose strokes.
    # Painted at half size (it is far away), with the sharp original on top in the middle.
    HALF = 512
    small = np.asarray(background.resize((HALF, HALF), Image.Resampling.LANCZOS), float)
    wide = np.pad(small, ((HALF, HALF), (HALF, HALF), (0, 0)), 'symmetric')
    soft = Image.fromarray(np.uint8(wide)).resize((96, 96), Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(2.5))
    soft = np.asarray(soft.resize((HALF * 3, HALF * 3), Image.Resampling.BICUBIC), float)
    soft = np.clip(soft.mean() + (soft - soft.mean()) * contrast + (soft - soft.mean(-1, keepdims=True)) * color, 0, 255)
    outside = np.ones(wide.shape[:2], bool)
    outside[HALF:-HALF, HALF:-HALF] = False
    covered = Image.fromarray(np.uint8(outside) * 255)
    painted = paint_strokes(np.where(outside[..., None], soft, wide), outside, 2200, 130, 50, covered, angle)
    painted = paint_strokes(painted, outside, 2600, 75, 25, covered, angle)
    painted = Image.fromarray(np.uint8(painted)).resize((HALF * 6, HALF * 6), Image.Resampling.BICUBIC)
    sharp = Image.new('RGB', painted.size)
    sharp.paste(background.resize((HALF * 2, HALF * 2), Image.Resampling.LANCZOS), (HALF * 2, HALF * 2))
    covered = covered.resize(painted.size, Image.Resampling.BICUBIC)
    Image.composite(painted, sharp, covered).save(path, quality=86)
