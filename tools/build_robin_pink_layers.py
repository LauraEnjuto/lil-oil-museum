"""Splits the pink robin into depth layers and paints what was hidden behind each one.
Run from the project root, after flatten_paintings.py.
Add --layers to skip the background, the slow part."""
import sys
import numpy as np
from PIL import Image
from painting_tools import SIZE, shape_mask, blur, grow, save_layer, save_height, save_loose_piece, save_background
from robin_pink_shapes import BIRD, BRANCH, FLOWERS, BLOSSOM, LEGS

OUTPUT = 'static/worlds/robin-pink'
painting = np.asarray(Image.open('paintings/robin-pink-flat.png').convert('RGB'), float)

bird, branch, flowers, blossom = map(shape_mask, (BIRD, BRANCH, FLOWERS, BLOSSOM))

# Knock out the pale green gaps between the pink petals
greenness = blur(painting, 2.5)
gaps = greenness[..., 1] - greenness[..., 0] > 14
gaps[:1000] = False
flowers &= grow(~gaps, -1)
flowers &= ~grow(blossom, -30)

save_layer(painting, f'{OUTPUT}/bird.webp', bird, grow(branch | flowers | blossom, 2), trim=4)
save_layer(painting, f'{OUTPUT}/branch.webp', branch, grow(flowers | blossom, 2))
legs = shape_mask(LEGS)
free_leg = shape_mask([[(655,935),(725,935),(745,1060),(735,1100),(715,1095)]])
save_layer(painting, f'{OUTPUT}/branch-bare.webp', branch & ~free_leg, grow(flowers | blossom | legs, 2))
save_layer(painting, f'{OUTPUT}/flowers.webp', flowers, grow(blossom, 2))
save_layer(painting, f'{OUTPUT}/blossom.webp', blossom, np.zeros_like(blossom))

# The signature gets its own layer, floating just in front of the background
ys, xs = np.mgrid[0:SIZE, 0:SIZE]
redness = greenness[..., 0] - greenness[..., 1]
signature = (xs > 12) & (xs < 110) & (ys > 1392) & (ys < 1512) & (redness > 4)
signature = grow(signature, 2)
save_layer(painting, f'{OUTPUT}/signature.webp', signature, np.zeros_like(signature))

save_height(f'{OUTPUT}/bird-height.png', bird)

save_loose_piece(painting, f'{OUTPUT}/petal.webp', [(1022,828),(1030,790),(1070,776),(1130,784),(1175,812),(1188,850),(1160,884),(1110,893),(1062,886),(1036,862)])

if '--layers' in sys.argv:
    sys.exit()

hole = grow(shape_mask(BIRD + BRANCH + FLOWERS + BLOSSOM), 14) | grow(signature, 8)
save_background(painting, f'{OUTPUT}/background.webp', hole)
