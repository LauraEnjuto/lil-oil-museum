"""Splits a painting of world_shapes.py into depth layers. Run from the project root:
python tools/build_world.py robin-blue [--layers]   (--layers skips the background, the slow part)"""
import os
import sys
import numpy as np
from PIL import Image
from painting_tools import SIZE, shape_mask, blur, grow, save_layer, save_height, save_loose_piece, save_background
from world_shapes import WORLDS

name = sys.argv[1]
world = WORLDS[name]
output = f'static/worlds/{name}'
os.makedirs(output, exist_ok=True)
painting = np.asarray(Image.open(f'paintings/{name}-flat.png').convert('RGB'), float)
soft = blur(painting, 2)
light = soft.mean(-1)

masks = {layer: shape_mask(shapes) for layer, shapes in world['layers'].items()}
for layer in world.get('green_only', []):
    green = (soft[..., 1] > soft[..., 0] + 2) & (soft[..., 1] - soft[..., 2] > 22) | (light < 78)
    # What stands on the grass must not leave a hole in it
    for other in list(masks)[:list(masks).index(layer)]:
        green |= masks[other]
    masks[layer] &= blur(np.uint8(green) * 255, 3) > 110

# From near to far, each layer is hidden by the ones before it
nearer = np.zeros((SIZE, SIZE), bool)
hidden = {}
for layer, mask in masks.items():
    hidden[layer] = grow(nearer, 2) if nearer.any() else nearer
    save_layer(painting, f'{output}/{layer}.webp', mask, hidden[layer], trim=4 if layer == 'bird' else 1)
    nearer = nearer | mask
for extra, (layer, shapes) in world['extras'].items():
    save_layer(painting, f'{output}/{extra}.webp', shape_mask(shapes), hidden[layer])

# The signature floats just in front of the background
(left, top, right, bottom), tone = world['signature']
contrast = light - blur(light, 22)
ys, xs = np.mgrid[0:SIZE, 0:SIZE]
signature = (xs > left) & (xs < right) & (ys > top) & (ys < bottom) & (contrast > 9 if tone == 'light' else contrast < -9)
signature = grow(signature, 2)
save_layer(painting, f'{output}/signature.webp', signature, np.zeros_like(signature))

save_height(f'{output}/bird-height.png', masks['bird'])
save_loose_piece(painting, f'{output}/petal.webp', world['falling'])

if '--layers' not in sys.argv:
    hole = grow(nearer, 14) | grow(signature, 8)
    save_background(painting, f'{output}/background.webp', hole, world['angle'], *world.get('boost', (1.25, .3)))
