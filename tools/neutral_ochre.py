"""Takes the bluish daylight out of the ochre robin. Last step, once, after building all its images:
the scripts that cut it out work with the colours of the photo. Run from the project root."""
import glob
from PIL import Image
from flatten_framed import neutral

# The wall behind the easel, that should be grey
WALL = (196, 215, 235)
files = glob.glob('static/worlds/robin-ochre/*.webp') + ['static/paintings/robin-ochre.webp', 'static/paintings/small/robin-ochre.webp']
for path in files:
    image = Image.open(path)
    result = neutral(image, WALL, .65)
    if image.mode == 'RGBA':
        result.putalpha(image.getchannel('A'))
    result.save(path, quality=90, exact=True)
