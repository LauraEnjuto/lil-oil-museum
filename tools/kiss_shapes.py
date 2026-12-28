"""Shapes of the kiss: the couple with their cloak, the meadow and the vines that hang from it."""
import numpy as np
from PIL import Image
from painting_tools import SIZE, blur, grow, shape_mask

flat = np.asarray(Image.open('paintings/the-kiss-flat.png').convert('RGB'), float)
# The canvas is upright: it goes in the middle of a square, to share the tools of the others
WIDE = flat.shape[1]
SIDE = (SIZE - WIDE) // 2
painting = np.zeros((SIZE, SIZE, 3))
painting[:, SIDE:SIDE + WIDE] = flat
canvas = np.zeros((SIZE, SIZE), bool)
canvas[8:-6, SIDE + 6:SIDE + WIDE - 6] = True
soft = blur(painting, 1.2)
red, green, blue = np.moveaxis(soft, -1, 0)
light = soft.mean(-1)


def outline(*points):
    return shape_mask([[(x + SIDE, y) for x, y in points]])


drawn = outline(
    (160,380),(163,340),(175,300),(195,272),(222,256),(260,252),(330,256),(400,256),(460,250),(520,240),(580,233),(650,231),(700,238),(740,253),(775,275),(802,305),(818,340),(826,385),(829,420),(824,460),(812,505),(800,550),(786,595),(776,640),
    (774,690),(782,740),(800,795),(820,850),(834,910),(843,970),(846,1030),(842,1090),(836,1140),(838,1200),(842,1243),(868,1252),(880,1268),(882,1300),(874,1328),(860,1334),(845,1310),(800,1300),(740,1312),(690,1328),(630,1345),(580,1368),(520,1382),(470,1390),(400,1396),(330,1394),(290,1385),
    (263,1360),(259,1345),(252,1318),(240,1290),(236,1265),(228,1200),(217,1155),(216,1130),(213,1080),(208,1000),(207,930),(203,900),(203,850),(200,760),(194,700),(188,665),(186,620),(185,550),(181,490),(170,450),(161,415))
# Near its edge the paint decides: the cloak is a clean yellow, the background brown
bright = (red > 150) & (red - blue > 70)
couple = grow(drawn, -9) | grow(drawn, 6) & bright & (np.arange(SIZE)[:, None] < 1235) | drawn & (np.arange(SIZE)[:, None] >= 1235)
couple = grow(grow(couple, 3), -3)
couple = grow(grow(couple, -3), 3)
# On its left side dark and grey pieces reach the edge, as unlike yellow as the wall: there the drawing decides
side = np.zeros_like(drawn)
side[470:1390, :SIDE + 420] = True
couple |= drawn & side

ground = outline((0,1328),(60,1322),(130,1308),(195,1294),(203,1284),(222,1284),(238,1300),(255,1310),(300,1380),(480,1375),(620,1335),(700,1310),(780,1290),(860,1290),(884,1330),(890,1380),(888,1440),(880,1490),(872,1536),(0,1536))
meadow = ground & ~couple
vines = outline((470,1385),(620,1345),(700,1312),(780,1300),(860,1300),(878,1340),(884,1390),(870,1536),(470,1536)) & ~couple
signature = outline((893,1436),(990,1436),(990,1514),(893,1514))
