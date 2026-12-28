"""Straightens the photos of the framed paintings and gives them neutral light (run from the project root).
`white` is the colour that something white has in each photo: the wall, the frame or the canvas.
The pears and apples had two lights at once: they have their own flatten_fruit.py.
The autumn stream was finished by hand in an image editor, so it isn't here: running this would undo it."""
import numpy as np
from PIL import Image

LONG_SIDE = 1536
# Photo, colour of its white, corners: top-left, top-right, bottom-right, bottom-left
PAINTINGS = {
    'the-kiss': (9, (224, 192, 147), [(93, 33), (885, 30), (873, 1224), (108, 1221)]),
    'white-roses': (11, (205, 166, 131), [(12, 100), (919, 97), (919, 1195), (38, 1210)]),
    'pink-roses': (5, (187, 171, 144), [(48, 53), (891, 53), (891, 1184), (63, 1196)]),
    'ballerinas': (6, (221, 180, 136), [(112, 88), (876, 92), (847, 1215), (122, 1205)]),
    'siesta': (2, (240, 194, 146), [(112, 83), (1105, 92), (1108, 906), (100, 906)]),
}


def neutral(image, white, strength=.92):
    """Takes the colour of the lamp out, in linear light, keeping the brightness."""
    lamp = (np.array(white) / 255.) ** 2.2
    gains = (lamp @ [.2126, .7152, .0722] / lamp) ** strength
    linear = (np.asarray(image.convert('RGB'), float) / 255) ** 2.2 * gains
    # Bright colours bend softly instead of being cut
    linear = np.where(linear > .8, .8 + .2 * np.tanh((linear - .8) / .2), linear)
    return Image.fromarray(np.uint8(np.clip(linear, 0, 1) ** (1 / 2.2) * 255 + .5))


def straighten(photo, corners, size):
    width, height = size
    rows, values = [], []
    for (x, y), (u, v) in zip([(0, 0), (width, 0), (width, height), (0, height)], corners):
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        values += [u, v]
    coefficients = np.linalg.solve(np.array(rows, float), np.array(values, float))
    return photo.transform(size, Image.Transform.PERSPECTIVE, coefficients, Image.Resampling.BICUBIC)


if __name__ == '__main__':
    for name, (number, white, corners) in PAINTINGS.items():
        photo = Image.open(f'paintings/originals/photo_{number}_2026-12-21_21-05-57.jpg').convert('RGB')
        a, b, c, d = np.array(corners, float)
        width = np.hypot(*(b - a)) + np.hypot(*(c - d))
        height = np.hypot(*(d - a)) + np.hypot(*(c - b))
        scale = LONG_SIDE / max(width, height)
        flat = neutral(straighten(photo, corners, (round(width * scale), round(height * scale))), white)
        flat.save(f'paintings/{name}-flat.png')
        flat.save(f'static/paintings/{name}.webp', quality=92)
        flat.thumbnail((320, 320), Image.Resampling.LANCZOS)
        flat.save(f'static/paintings/small/{name}.webp', quality=84)
        print(name, round(width / height, 3))
