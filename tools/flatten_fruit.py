"""Straightens the photo of the pears and apples and evens out its light (run from the project root).
Two lights met on this canvas: the yellow lamp of the room and, inside a slanted rectangle, a paler one.
First the strips with only the lamp are matched to the rest, then the lamp is taken out of the whole."""
import numpy as np
from PIL import Image, ImageFilter
from flatten_framed import straighten

PHOTO = 'paintings/originals/photo_13_2026-12-21_21-05-57.jpg'
CORNERS = [(175, 202), (1110, 217), (1093, 744), (187, 732)]
WIDTH, HEIGHT = 1536, 882
# The cream mount of the frame is the reference: how much each channel has to grow
LAMP = np.array([1., 1.15, 2.12])
BRIGHTNESS = 1.42

photo = straighten(Image.open(PHOTO).convert('RGB'), CORNERS, (WIDTH, HEIGHT))
linear = np.maximum((np.asarray(photo, float) / 255) ** 2.2, .0004)
rows, columns = np.mgrid[0:HEIGHT, 0:WIDTH].astype(float)

# Plain canvas, without the fruit, the cloth or the signature
plain = np.ones((HEIGHT, WIDTH), bool)
plain[215:720, 170:1400] = False
plain[600:, 105:1290] = False
plain[765:870, 15:130] = False
tones = np.log(linear)

# How far each pixel is past the edge of the pale light, on the right and at the top
past = [columns - (1410 - .1443 * (rows - 120)), 36 + .0145 * (columns - 300) - rows]


def crossing(distance, use):
    """From 0 to 1 across the edge, as it really fades in the photo, and the change of each channel."""
    centers = np.arange(-60, 61, 4)
    profile = np.array([np.median(tones[use & (np.abs(distance - c) < 4)], 0) for c in centers])
    inside, outside = profile[centers < -28].mean(0), profile[(centers > 20) & (centers < 45)].mean(0)
    amount = np.clip((profile.mean(1) - inside.mean()) / (outside.mean() - inside.mean()), 0, 1)
    amount[centers < -28], amount[centers > 24] = 0, 1
    return np.interp(distance, centers, np.maximum.accumulate(amount)), inside - outside


right, change = crossing(past[0], plain & (rows > 90) | (rows > 230) & (rows < 600) & (columns > 1300))
# The frame shades the top strip as well: its change comes from the right side
top = 1 / (1 + np.exp(-(past[1] - 1) / 2.6))
print('pale light / lamp:', np.exp(change).round(2))
tones += (1 - (1 - right) * (1 - top))[..., None] * change

# The frame shades the borders and the lamp falls off: a smooth surface over the plain canvas
x, y = columns / WIDTH * 2 - 1, rows / HEIGHT * 2 - 1
borders = [columns, WIDTH - columns, rows, HEIGHT - rows]
surface = [np.ones_like(x), x, y, x * x, y * y, x * y] + [np.exp(-side / reach) for side in borders for reach in (14, 60)]
surface = np.stack(surface, -1)
# The shade of the frame is also yellower, so each channel has its own; in the middle only the light changes
light = tones @ [.3, .6, .1]
middle = np.s_[330:560, 300:1200]
use = plain.copy()
for _ in range(4):
    fit = np.linalg.lstsq(surface[use][::7], light[use][::7], rcond=None)[0]
    left = light - surface @ fit
    use = plain & (np.abs(left) < 2 * left[use].std())
shade = surface @ fit
tones -= np.clip(shade - np.median(shade[middle]), -1.3, .3)[..., None] * .92
near = np.exp(-np.min(borders, 0) / 30)[..., None]
for channel in range(3):
    fit = np.linalg.lstsq(surface[plain][::7], (tones[..., channel] - tones @ [.3, .6, .1])[plain][::7], rcond=None)[0]
    tint = surface @ fit
    tones[..., channel] -= (tint - np.median(tint[60:200, 300:1200])) * near[..., 0]

# What is left of the edge of the light: a thin line, taken out stretch by stretch
for distance, along, length in ((past[0], rows, HEIGHT), (past[1], columns, WIDTH)):
    steps, middles = np.arange(-24, 25, 2), np.linspace(0, length, 9)
    lines = np.zeros((9, len(steps), 3))
    for i, center in enumerate(middles):
        stretch = plain & (np.abs(along - center) < length / 9) & (np.abs(distance) < 27)
        profile = np.array([np.median(tones[stretch & (np.abs(distance - step) < 2)], 0) if (stretch & (np.abs(distance - step) < 2)).sum() > 30 else [np.nan] * 3 for step in steps])
        if not np.isnan(profile).any():
            lines[i] = profile - np.linspace(profile[:3].mean(0), profile[-3:].mean(0), len(steps))
    band = np.abs(distance) < 24
    across, place = (distance[band] + 24) / 2, along[band] / length * 8
    a, b = np.int32(np.clip(across, 0, len(steps) - 2)), np.int32(np.clip(place, 0, 7))
    u, v = (across - a)[:, None], (place - b)[:, None]
    line = (lines[b, a] * (1 - u) + lines[b, a + 1] * u) * (1 - v) + (lines[b + 1, a] * (1 - u) + lines[b + 1, a + 1] * u) * v
    tones[band] -= line * plain[band][:, None]

result = np.exp(tones) * LAMP * BRIGHTNESS
result = np.where(result > .75, .75 + .25 * np.tanh((result - .75) / .25), result)
image = Image.fromarray(np.uint8(np.clip(result, 0, 1) ** (1 / 2.2) * 255 + .5))
# There was hardly any blue in the photo, so its noise grew: the colour is smoothed, the brushwork isn't
light, *color = image.convert('YCbCr').split()
flat = Image.merge('YCbCr', [light] + [each.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.6)) for each in color]).convert('RGB')
# Without the slivers of the frame
flat = flat.crop((9, 9, 1521, 877)).resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)

if __name__ == '__main__':
    flat.save('paintings/fruit-flat.png')
    flat.save('static/paintings/fruit.webp', quality=92)
    flat.thumbnail((320, 320), Image.Resampling.LANCZOS)
    flat.save('static/paintings/small/fruit.webp', quality=84)
