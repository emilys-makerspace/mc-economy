"""Original floral engravings for the fifth-series renminbi coins. SPDX-License-Identifier: CC0-1.0"""
import math

from art import Canvas, color, shade
from note_type import lettering


def petal(c, x, y, dx, dy, breadth, metal):
    length = math.hypot(dx, dy)
    nx, ny = -dy / length * breadth, dx / length * breadth
    boundary = [(0,0),(.24,-.55),(.57,-1),(.83,-.65),(1,0),
                (.88,.54),(.65,.89),(.32,.65)]
    points = [(x+t*dx+a*nx,y+t*dy+a*ny) for t,a in boundary]
    c.polygon(points, shade(metal,-64))
    c.polygon(points[:5], shade(metal,24))
    c.line(x,y,round(x+dx*.76),round(y+dy*.76),shade(metal,-27))


def orchid(c, metal):
    # Arching leaves and a spray of asymmetrical orchid blooms.
    ink = shade(metal,-74)
    for dx,dy,breadth in ((-27,-29,3),(-21,-38,3),(21,-26,3),(29,-20,2)):
        petal(c,35,58,dx,dy,breadth,metal)
    for start,end in (((35,57),(39,39)),((39,39),(36,24)),((36,24),(28,17)),
                      ((39,39),(49,32)),((49,32),(53,22))):
        c.line(*start,*end,ink,2)
    for x,y,size in ((27,18,1),(53,23,.75),(40,34,.54)):
        for dx,dy,w in ((-13,-4,3),(-5,-13,3),(5,-11,3),(11,-2,4),(2,7,4)):
            petal(c,x,y,dx*size,dy*size,w*size,metal)
        c.rect(x-2,y-1,x+2,y+3,ink)


def lotus(c, metal):
    ink = shade(metal,-70)
    c.line(32,56,39,29,ink,2)
    c.line(35,52,22,38,ink)
    c.polygon([(4,37),(11,33),(24,34),(32,39),(26,43),(15,44),(5,41),(17,39)],ink)
    c.line(9,37,21,37,shade(metal,29))
    for dx,dy,w in ((-6,-26,5),(7,-25,6),(-13,-20,6),(16,-18,5),
                    (-23,-13,6),(24,-11,6),(-11,-12,6),(11,-11,6),(0,-12,5)):
        petal(c,39,31,dx,dy,w,metal)


def chrysanthemum(c, metal):
    ink = shade(metal,-70)
    c.line(27,58,38,23,ink,2)
    for x,y,side in ((29,53,-1),(32,48,1)):
        c.polygon([(x,y),(x+side*6,y-8),(x+side*11,y-7),(x+side*17,y-12),
                   (x+side*19,y-6),(x+side*15,y-2),(x+side*17,y),
                   (x+side*9,y+2)],ink)
        c.line(x,y,x+side*15,y-6,shade(metal,26))
    for n,r,w,turn in ((21,23,3,0),(17,16,3,.12),(12,10,2,.04)):
        for i in range(n):
            a = i*math.tau/n + turn
            petal(c,38,24,r*math.cos(a),r*.83*math.sin(a),w,metal)
    c.rect(36,22,41,27,shade(metal,-52))
    c.line(37,22,39,22,shade(metal,37))


def unit(c, x, y, yuan, ink):
    # The Chinese unit is drawn beside the numeral: 元 (yuan) or 角 (jiao).
    paths = (
        [[(2,1),(13,1)],[(0,5),(15,5)],[(6,5),(5,10),(3,14),(0,16)],
         [(10,5),(10,14),(11,15),(15,15),(16,12)]]
        if yuan else
        [[(6,0),(3,4),(0,6)],[(5,2),(12,2),(9,6)],
         [(3,6),(14,6),(14,16),(11,16)],[(3,6),(3,12),(1,16)],
         [(8,6),(8,14)],[(3,9),(14,9)],[(3,13),(14,13)]]
    )
    for path in paths:
        for (ax,ay),(bx,by) in zip(path,path[1:]):
            c.line(x+ax,y+ay,x+bx,y+by,ink,2)


def chinese_coin(value):
    diameter, draw = {10:(19,orchid),50:(20.5,lotus),100:(22.25,chrysanthemum)}[value]
    radius = round(diameter*2.55)
    metal = color('#B5BDC0' if value == 10 else '#C3C6C4')
    c = Canvas(128,128)
    for y in range(64-radius,65+radius):
        for x in range(64-radius,65+radius):
            dx,dy = x-64,y-64
            distance = math.hypot(dx,dy)
            if distance > radius:
                continue
            depth = radius-distance
            angle = math.atan2(dy,dx)
            shine = math.cos(angle+2.25)
            tone = round(3*math.sin((x+y*.55)/14))
            if depth < 1:
                tone = -62
            elif depth < 3:
                tone = round(18+27*shine)
            elif value == 50:
                # The five-jiao rim encloses an eleven-sided inner border.
                apothem = distance*math.cos((angle+math.pi/11)%(math.tau/11)-math.pi/11)
                if abs(apothem-(radius-5)) < .65:
                    tone = -31
            elif value == 10 and 4 < depth < 6 and math.cos(65*angle) > .25:
                tone = -36
            c.pixel(x,y,shade(metal,tone))
    die = Canvas(76,61)
    draw(die,metal)
    width = round(radius*1.25)
    c.blit(die,64-width//2,64-round(radius*.77),width,round(width*61/76))
    y = 64+round(radius*.32)
    for d,tone in ((1,32),(0,-94)):
        ink = shade(metal,tone)
        lettering(c,'5' if value==50 else '1',45+d,y+d,ink,3,1,edge_contrast=1.45)
        unit(c,65+d,y+2+d,value==100,ink)
    return c
