"""Straightens the photographed canvases into square images (run from the project root)."""
from PIL import Image
import numpy as np

SIZE = 1536
# Canvas corners in each photo: top-left, top-right, bottom-right, bottom-left
CORNERS = {
    'robin-blue': [(98, 238), (902, 246), (875, 1029), (103, 1014)],
    'robin-pink': [(71, 238), (908, 250), (880, 1070), (73, 1064)],
    'robin-ochre': [(82, 248), (899, 250), (892, 1047), (98, 1066)],
}

for name, corners in CORNERS.items():
    # Solve the homography that maps output pixels back to photo pixels
    target = [(0, 0), (SIZE, 0), (SIZE, SIZE), (0, SIZE)]
    rows, values = [], []
    for (x, y), (u, v) in zip(target, corners):
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        values += [u, v]
    coefficients = np.linalg.solve(np.array(rows, float), np.array(values, float))
    photo = Image.open(f'paintings/originals/{name}.webp').convert('RGB')
    flat = photo.transform((SIZE, SIZE), Image.Transform.PERSPECTIVE, coefficients, Image.Resampling.BICUBIC)
    flat.save(f'static/paintings/{name}.webp', quality=93)
    flat.resize((256, 256), Image.Resampling.LANCZOS).save(f'static/paintings/small/{name}.webp', quality=82)
    flat.save(f'paintings/{name}-flat.png')
