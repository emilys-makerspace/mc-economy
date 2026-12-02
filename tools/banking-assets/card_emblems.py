"""Original miniature issuer devices for the printed lockup on each card."""
from functools import lru_cache
from math import cos, sin, tau
from art import Canvas

# Each device is drawn on a 24-unit grid. Supersampling retains the curves and
# narrow negative spaces when the device is printed beside the issuer's name.
def device(key, scale):
    mask = Canvas(24 * scale, 24 * scale)
    white, clear = '#ffffff', (0, 0, 0, 0)

    def shape(*points, ink=white):
        mask.polygon([(round(x * scale), round(y * scale)) for x, y in points], ink)

    def ellipse(x, y, rx, ry, ink=white):
        shape(*[(x + rx*cos(t*tau/64), y + ry*sin(t*tau/64)) for t in range(64)], ink=ink)

    def ribbon(y, amplitude, slope=0):
        upper = [(x, y + amplitude*sin(x*tau/23) - slope*x) for x in range(2, 23)]
        shape(*upper, *((x, h+2.2) for x, h in reversed(upper)))

    def leaf(x, y, dx, dy, breadth):
        a, b = [], []
        for step in range(19):
            t = step / 18
            offset = breadth * sin(t*tau/2)
            a.append((x + t*dx - dy*offset, y + t*dy + dx*offset))
            b.append((x + t*dx + dy*offset, y + t*dy - dx*offset))
        shape(*a, *reversed(b))

    if key == 'orchard_direct':
        ellipse(11.5, 14.5, 8, 7.4)
        leaf(11.4, 7, 9, -5, .18)
        ellipse(9, 13, 2.3, 3.4, clear)
    elif key == 'tidecrest':
        for y in (5, 10.5, 16):
            ribbon(y, 2.0)
    elif key == 'crosswind':
        shape((2,5), (10,8), (22,2), (13,12), (3,10))
        shape((2,14), (12,16), (21,11), (14,20), (7,21))
    elif key == 'lantern_union':
        shape((4,8), (12,2), (20,8), (17,18), (12,22), (7,18))
        shape((8,9), (16,9), (14,16), (10,17), ink=clear)
    elif key == 'mesa_trail':
        shape((1,16), (7,12), (9,5), (15,5), (18,12), (22,15), (9,14))
        ribbon(18, .7)
    elif key == 'atlas_reserve':
        ellipse(12,12,9.5,9.5)
        ellipse(12,12,7.8,7.8,clear)
        shape((16.8,4.5),(14,14),(7.2,19.5),(10,10))
    elif key == 'asterbridge':
        shape((1,12), (12,3), (23,12), (22,15), (12,9), (2,15))
        shape((4,16), (12,11), (20,16), (20,21), (17,21), (17,17), (12,14), (7,17), (7,21), (4,21))
    elif key == 'greenhaven':
        leaf(6,19,5,-16,.22)
        leaf(7,19,14,-11,.19)
    elif key == 'meridian_grove':
        for x, y in ((2,7),(10,2),(17,6)):
            leaf(x,y,4,10,.23)
        shape((4,17), (11,18), (20,13), (14,19), (14,22), (10,22), (10,20))
    elif key == 'slate_harbor':
        shape((4,13),(11,3),(11,13))
        shape((13,5),(21,14),(13,14))
        shape((2,16),(22,16),(16,21),(7,21))
    elif key == 'obsidian_capital':
        shape((2,9),(8,3),(16,3),(22,9),(12,22))
        shape((5,9),(10,5),(8,9),(12,18),ink=clear)
        shape((13,5),(17,10),(11,10),ink=clear)
    elif key == 'fjordlight':
        for x in (1,6,11):
            shape((x,18),(x+2,9),(x+10,2),(x+5,11),(x+4,17),(x+8,21))
    elif key == 'harbor_meridian':
        ellipse(12,12,9.6,9.6)
        ellipse(12,12,7.8,7.8,clear)
        shape((11,1),(13,1),(13,17),(11,17))
        shape((5,14),(12,9),(20,13),(12,12))
    elif key == 'jade_terrace':
        for y, span in ((4,4),(10,7),(16,10)):
            shape((12-span,y+1),(12+span,y-1),(10+span,y+3),(10-span,y+5))
    elif key == 'southern_arc':
        for y in (12,16):
            ribbon(y, 2.8, .23)
        ellipse(16,4,2,2)
    elif key == 'fernreach':
        shape((5,22),(7,16),(18,3),(10,16),(7,22))
        for i in range(4):
            x, y = 7+i*2.5, 17-i*3
            leaf(x,y,-2,-7,.19)
            leaf(x,y,7,-3,.17)
    elif key == 'cedar_parcel':
        for y, w in ((2,5),(6,7),(10,9.5)):
            shape((12,y),(12+w,y+8),(12,y+6.5),(12-w,y+8))
        shape((11,15),(13,15),(14,22),(10,22))
    elif key == 'lakeward_cantonal':
        shape((1,14),(10,4),(14,9),(17,6),(23,14),(16,10),(14,13),(10,8))
        ribbon(18,1.4)
    elif key == 'newhaven':
        shape((12,2),(14,8),(21,9),(15,12),(15,18),(11,14),(5,17),(8,11),(3,8),(10,8))
        ribbon(20, .9)
    elif key == 'alpine_vault':
        shape((1,19),(12,2),(23,19),(13,13),(12,7),(8,14),(13,13),(7,19))
    elif key == 'kintsugi_trust':
        shape((2,8),(22,8),(21,13),(17,18),(14,19),(15,21),(9,21),(10,19),(6,17),(3,13))
        shape((13,8),(11,12),(14,14),(12,18),(12,15),(9,12),(11,8),ink=clear)
    elif key == 'mariner_crest':
        shape((3,16),(12,2),(10,15))
        shape((14,5),(21,15),(13,15))
        ribbon(18,1)
    elif key == 'wayline':
        shape((4,18),(16,4),(19,6),(7,20))
        for x,y in ((5,18),(12,12),(19,5)):
            shape((x-3.5,y-3.5),(x+3.5,y-3.5),(x+3.5,y+3.5),(x-3.5,y+3.5))
            shape((x-1.7,y-1.7),(x+1.7,y-1.7),(x+1.7,y+1.7),(x-1.7,y+1.7),ink=clear)
    elif key == 'orbit':
        ellipse(12,12,10.5,8)
        ellipse(12,12,7.8,5.4,clear)
        shape((12,12),(24,5),(24,19),ink=clear)
        ellipse(19.8,6,2.4,2.4)
    elif key == 'keystone':
        for x,y in ((2,3),(8,10),(3,17)):
            shape((x,y),(x+14,y),(x+12.8,y+4),(x-1,y+4))
    else:
        raise KeyError(key)

    return mask


@lru_cache(maxsize=None)
def coverage(key):
    scale = 6
    mask = device(key, scale)
    return bytes(round(sum(mask.p[(y*scale+j)*mask.w + x*scale+i][3]
                           for j in range(scale) for i in range(scale)) / scale**2)
                 for y in range(24) for x in range(24))
