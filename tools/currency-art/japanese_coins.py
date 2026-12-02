"""Original reliefs for the six Japanese circulation coins. SPDX-License-Identifier: CC0-1.0"""
from math import atan2, cos, hypot, pi, sin

from art import Canvas, lettering_width, shade
from note_type import lettering

# Diameters in millimetres. The 500-yen die uses the 2021 bicolour blank.
BLANKS = {
    1: (20, '#D1D3D3'), 5: (22, '#BEA052'), 10: (23.5, '#BD8267'),
    50: (21, '#B5B8B7'), 100: (22.6, '#BBC0C2'), 500: (26.5, '#BABDBA'),
}


def grey(n):
    return (n,n,n,255)


def line(die, points, tone, width=1):
    for a,b in zip(points,points[1:]):
        die.line(*a,*b,grey(tone),width)


def raised(die, points):
    die.polygon(points,grey(158))
    line(die,points+[points[0]],81)
    line(die,points[:max(2,len(points)//2)],195)


def leaf(die, x, y, dx, dy, width):
    length = hypot(dx,dy)
    px,py = -dy/length*width, dx/length*width
    tip = (x+dx,y+dy)
    raised(die,[(x,y),(round(x+dx*.45+px),round(y+dy*.45+py)),tip,
                (round(x+dx*.52-px),round(y+dy*.52-py))])
    line(die,[(x,y),tip],107)


def tree(die):
    line(die,[(46,67),(49,61),(48,48),(48,38),(52,30)],81,3)
    for path in [[(48,55),(39,48),(32,46)],[(49,49),(57,43),(63,42)],
                 [(48,42),(41,37),(37,33)],[(48,57),(55,55),(61,51)]]:
        line(die,path,83,2)
    for x,y,dx,dy,w in [(32,46,-10,-6,4),(38,48,-6,5,3),(42,38,-3,-10,4),
                          (38,34,-8,-4,3),(51,32,5,-11,4),(59,43,3,-9,4),
                          (63,42,10,-5,4),(59,53,11,-3,4)]:
        leaf(die,x,y,dx,dy,w)
    line(die,[(39,67),(55,67)],89,2)


def rice(die):
    # The gear encircles the aperture, above horizontal bands of water.
    points=[]
    for i in range(64):
        angle=i*2*pi/64
        r=15 if i%4 in (0,1) else 12
        points.append((round(48+r*cos(angle)),round(48+r*sin(angle))))
    raised(die,points)
    for y in (64,68):
        line(die,[(21,y),(73,y)],92)
        line(die,[(21,y+1),(73,y+1)],167)
    line(die,[(19,60),(25,41),(35,29),(47,23),(59,22),(70,26),(76,33)],84,2)
    leaf(die,26,41,-3,-13,2)
    leaf(die,21,56,-8,-12,2)
    for x,y in [(36,29),(43,25),(50,23),(57,23),(64,25),(70,28)]:
        leaf(die,x,y,4,7,2)
        leaf(die,x+3,y+1,5,-5,2)


def phoenix_hall(die):
    # The central double roof and covered galleries between the corner pavilions.
    for left,right in [(16,34),(61,80)]:
        raised(die,[(left,48),(right,48),(right,53),(left,53)])
        for x in range(left+1,right,5):
            line(die,[(x,52),(x,61)],87,2)
    for cx in (18,78):
        raised(die,[(cx-7,49),(cx-3,45),(cx,40),(cx+3,45),(cx+7,49)])
        die.rect(cx-4,50,cx+4,61,grey(139))
        line(die,[(cx,51),(cx,60)],74)
    raised(die,[(31,46),(38,42),(41,37),(55,37),(58,42),(65,46)])
    raised(die,[(33,37),(40,33),(42,28),(54,28),(57,33),(63,37)])
    for x in (40,55):
        line(die,[(x,29),(x-2,26),(x-4,25)],90)
    die.rect(34,47,62,62,grey(149))
    for x in range(36,63,6):
        die.rect(x,48,x+2,61,grey(78))
    for y in (54,61,64):
        line(die,[(15,y),(80,y)],96)
    line(die,[(40,68),(45,64),(54,64),(58,68)],84)


def flower(die, x, y, radius, petals, notched):
    for i in range(petals):
        angle=2*pi*i/petals-pi/2
        offsets = [(0,0),(.5,-.28),(.89,-.27),(1,-.12),(.84,0),
                   (1,.14),(.88,.28),(.5,.27)] if notched else [
                       (.1,0),(.56,-.15),(.93,-.11),(1,0),(.90,.13),(.54,.14)]
        points=[(round(x+radius*(u*cos(angle)-v*sin(angle))),
                 round(y+radius*(u*sin(angle)+v*cos(angle)))) for u,v in offsets]
        raised(die,points)
    die.rect(x-1,y-1,x+2,y+2,grey(81))


def chrysanthemums(die):
    flower(die,25,47,13,13,False)
    flower(die,70,42,12,13,False)
    flower(die,68,59,8,11,False)


def cherry(die):
    line(die,[(31,65),(40,55),(49,46),(61,39),(68,29)],89,2)
    leaf(die,40,56,-12,-1,4)
    leaf(die,59,40,12,-8,4)
    for x,y,r in [(37,45,12),(54,35,12),(59,53,13)]:
        flower(die,x,y,r,5,True)


def paulownia(die):
    for cx,y in [(34,32),(48,24),(62,32)]:
        line(die,[(48,59),(cx,44),(cx,y)],83,2)
        for dy in range(0,13,4):
            leaf(die,cx,y+dy,-4,-3,2)
            leaf(die,cx,y+dy,4,-4,2)
    for side in (-1,1):
        points=[(48,62),(44,55),(39,49),(31,48),(22,43),(24,51),(20,50),
                (25,58),(32,63),(43,63)]
        raised(die,[(48+side*(48-x),y) for x,y in points])
        line(die,[(48,62),(48+side*13,56),(48+side*24,48)],102)
    leaf(die,48,62,0,-19,7)


MOTIFS = {1: tree, 5: rice, 10: phoenix_hall, 50: chrysanthemums,
          100: cherry, 500: paulownia}


def country_name(die):
    # 日本国 in miniature incised strokes.
    line(die,[(34,14),(40,14),(40,21),(34,21),(34,14)],78)
    line(die,[(34,17),(40,17)],78)
    for path in [[(44,16),(52,16)],[(48,13),(48,22)],[(48,16),(44,20)],
                 [(48,16),(52,20)],[(46,20),(50,20)]]:
        line(die,path,78)
    line(die,[(55,14),(63,14),(63,22),(55,22),(55,14)],78)
    for path in [[(57,16),(61,16)],[(59,16),(59,20)],[(57,18),(60,18)],[(57,20),(61,20)]]:
        line(die,path,78)


def japanese_coin(value):
    diameter,base = BLANKS[value]
    radius = diameter*2.20
    aperture = {5:5,50:4}.get(value,0)*2.20
    die = Canvas(96,96,grey(128))
    numeral_y = 72
    width = None
    if value == 500:
        # Fit the three engravings into the silver core with a gap between each.
        legend = Canvas(96,96)
        country_name(legend)
        die.blit(legend,0,7)
        sprig = Canvas(96,96)
        paulownia(sprig)
        die.blit(sprig,0,19,96,60)
        numeral_y = 61
        width = 28
    else:
        if value != 5:
            country_name(die)
        MOTIFS[value](die)
    number = str(value)
    left = 48 - (width or lettering_width(number,2,1))//2
    lettering(die,number,left+1,numeral_y+1,grey(195),2,1,width)
    lettering(die,number,left,numeral_y,grey(52),2,1,width,edge_contrast=1.45)
    sprite=Canvas(128,128)
    for y in range(128):
        for x in range(128):
            dx,dy = x-63.5,y-63.5
            distance=hypot(dx,dy)
            if distance>radius or distance<aperture:
                continue
            angle=atan2(dy,dx)
            u,v=int(48+dx*47/radius),int(48+dy*47/radius)
            metal=base
            tone=die.p[v*96+u][0]-128
            if value==500 and distance>radius*.70:
                metal='#C6AF78'
                if distance<radius*.72:
                    tone-=19
            tone+=round(5*sin((x+y)/15)-5*(dx+dy)/radius)
            depth=radius-distance
            if depth<1:
                tone=-69
            elif depth<3:
                tone=round(16+33*cos(angle+2.3))
                if value>=50 and cos(angle*112+depth)>.5:
                    tone-=17
            elif depth<4:
                tone=-19
            if aperture and distance<aperture+2:
                tone=round(-17-33*cos(angle+2.3))
            sprite.pixel(x,y,shade(metal,tone))
    return sprite
