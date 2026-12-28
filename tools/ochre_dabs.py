"""The real dabs of paint of the ochre robin, cut out one by one to paint with them again."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from painting_tools import SIZE, blur, grow, shape_mask
from world_shapes import WORLDS

# Loose outlines: inside them, the colour decides the exact edge
BACKGROUND_DABS = {
    'red': [
        [(60,5),(470,5),(450,110),(330,115),(150,80),(70,60)],
        [(15,165),(110,165),(200,230),(235,320),(60,345),(15,320)],
        [(85,965),(170,960),(275,1040),(275,1140),(190,1185),(110,1175)],
        [(1300,40),(1380,5),(1530,5),(1530,250),(1440,265),(1320,180)],
        [(1345,345),(1530,345),(1530,620),(1430,560),(1345,480)],
    ],
    'white': [
        [(0,60),(170,60),(170,170),(80,192),(0,165)],
        [(55,310),(170,310),(170,470),(90,475),(55,400)],
        [(1330,262),(1512,262),(1512,400),(1330,400)],
        [(1430,728),(1536,728),(1536,842),(1430,842)],
        [(1130,1010),(1340,915),(1500,960),(1536,1080),(1400,1210),(1190,1250),(1060,1230)],
        [(1362,1150),(1536,1150),(1536,1345),(1362,1320)],
    ],
    'bare': [
        [(700,0),(960,0),(1010,60),(950,95),(860,100),(700,100)],
        [(1000,0),(1290,0),(1290,120),(1200,150),(1090,100),(1030,70)],
        [(1350,600),(1430,570),(1536,630),(1536,720),(1420,740),(1400,900),(1360,900)],
        [(0,1000),(85,970),(90,1170),(110,1400),(0,1420)],
        [(260,1100),(320,1120),(420,1190),(500,1200),(515,1290),(330,1290),(210,1200)],
        [(1190,110),(1310,60),(1330,250),(1230,330),(1210,210)],
        [(0,330),(50,340),(150,480),(250,380),(130,560),(0,630)],
    ],
    'orange': [
        [(190,160),(420,40),(600,20),(690,110),(480,190),(330,320),(230,330)],
        [(0,395),(130,400),(160,500),(60,580),(0,560)],
        [(1240,250),(1345,255),(1350,340),(1245,335)],
        [(1362,1300),(1536,1330),(1536,1490),(1400,1470)],
        [(60,740),(180,790),(165,930),(20,960),(5,800)],
    ],
}
GRASS_DABS = {
    'lime': [
        [(118,1200),(200,1195),(300,1290),(330,1400),(250,1500),(205,1500),(130,1420)],
        [(1090,1420),(1190,1240),(1265,1115),(1335,1180),(1310,1300),(1250,1400),(1190,1500),(1110,1450)],
        [(1240,1420),(1290,1330),(1350,1310),(1365,1420),(1330,1520),(1245,1510)],
        [(150,1200),(190,1200),(265,1370),(250,1420),(190,1330)],
    ],
    'olive': [
        [(415,1290),(510,1280),(590,1340),(620,1390),(560,1440),(430,1400)],
        [(455,1370),(540,1350),(625,1400),(600,1470),(500,1500),(450,1440)],
        [(735,1290),(850,1280),(905,1310),(880,1345),(800,1380),(740,1330)],
        [(860,1390),(940,1365),(1040,1400),(1060,1470),(960,1450)],
        [(660,1450),(780,1450),(860,1520),(840,1534),(640,1534)],
        [(290,1500),(330,1505),(470,1500),(560,1510),(560,1534),(290,1534)],
    ],
    'dark': [
        [(270,1380),(310,1290),(380,1330),(420,1370),(430,1500),(260,1500),(215,1470)],
        [(640,1330),(690,1300),(750,1325),(770,1375),(700,1380)],
        [(1050,1460),(1100,1440),(1230,1500),(1240,1534),(1040,1534)],
        [(380,1420),(460,1440),(500,1500),(380,1510)],
    ],
}

painting = np.asarray(Image.open('paintings/robin-ochre-flat.png').convert('RGB'), float)
soft = blur(painting, 2.5)
r, g, b = soft[..., 0], soft[..., 1], soft[..., 2]
light = soft.mean(-1)
grain = (light - blur(light, 9)) * 3.2
layers = WORLDS['robin-ochre']['layers']
legs = grow(shape_mask(layers['legs']), 7)
bird = grow(shape_mask(layers['bird']), 5)
COLORS = {
    'red': (r - g > 42) & (r - b > 24),
    'bare': (light < 185) & (r - g < 42) & (g - b < 64),
    'white': (light > 172) & (r - b < 48),
    'orange': (r - b > 68) & (r - g < 62),
    'lime': (g - b > 60) & (g > r - 2),
    'olive': (g - b > 14) & (g > r - 2) | (light < 60),
    'dark': (g > r - 3) & (light < 150),
}


def cut(outline, color):
    """A dab with its own ragged edge, as an RGBA image."""
    xs, ys = zip(*outline)
    left, top = max(min(xs) - 40, 0), max(min(ys) - 40, 0)
    window = np.s_[top:max(ys) + 40, left:max(xs) + 40]
    image = Image.new('L', (SIZE, SIZE))
    ImageDraw.Draw(image).polygon(outline, fill=255)
    shape = np.array(image, float)
    # The edge of the canvas must not leave a straight cut
    shape[:6] = shape[-6:] = shape[:, :6] = shape[:, -6:] = 0
    shape = shape[window]
    # The bristles of the paint decide where a cut inside the paint ends
    inside = (blur(shape, 7) + grain[window] > 128) & grow(shape > 0, 5)
    mask = blur(np.uint8(inside & (COLORS[color] & ~legs & ~bird)[window]) * 255, 3) > 128
    # Without the loose specks around it
    mask &= grow(grow(mask, -9), 16)
    alpha = blur(np.uint8(mask) * 255, 1.1)
    piece = Image.fromarray(np.uint8(np.dstack([painting[window], alpha])), 'RGBA')
    return piece.crop(Image.fromarray(np.uint8(mask) * 255).getbbox())


def cut_all(outlines):
    return {color: [cut(outline, color) for outline in shapes] for color, shapes in outlines.items()}
