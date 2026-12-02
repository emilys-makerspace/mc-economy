"""Original Europa-series architectural engravings. SPDX-License-Identifier: CC0-1.0"""
import math

from art import Canvas
from euro_architecture import gateway
from note_type import lettering
from notes import blend


# Denomination ink and the warmer accent in the window or masonry.
SERIES = {
    5: ('#87968B', '#C4B789'), 10: ('#BD6157', '#D4A171'),
    20: ('#487DAE', '#AB9270'), 50: ('#D5894B', '#C99C66'),
    100: ('#689858', '#B0B36C'), 200: ('#BA983E', '#B39463'),
}


def star(paper, cx, cy, radius, ink):
    vertices = []
    for i in range(10):
        angle = math.pi*(i/5 - .5)
        r = radius if i % 2 == 0 else radius*.43
        vertices.append((cx+r*math.cos(angle), cy+r*math.sin(angle)))
    paper.polygon(vertices, ink)


def foil(paper, value, main):
    """An iridescent pillar; the upper cameo becomes a window on €20 and up."""
    x = 195
    for y in range(2, paper.h-2):
        for col in range(16):
            gleam = .5+.5*math.cos(y/7 + col/4)
            pigment = blend('#858A99', '#EDE6C1', gleam)
            paper.pixel(x+col,y,pigment)
    for cy in (29, 75):
        for dy in range(-9, 10):
            for dx in range(-7, 8):
                d = (dx/7)**2 + (dy/9)**2
                if d <= 1:
                    alpha = 88 if value >= 20 and cy == 29 and d < .82 else 255
                    paper.pixel(x+8+dx,cy+dy,blend(main,'#E3E9DC',.6)[:3]+(alpha,))
    # Europa's profile in the oval, facing right.
    face = [(x+4,34),(x+6,30),(x+5,28),(x+5,24),(x+7,22),(x+10,23),
            (x+11,26),(x+13,28),(x+11,29),(x+11,31),(x+9,32),(x+9,35)]
    paper.polygon(face,blend(main,'#59647C',.45))
    star(paper,x+8,75,6,'#FCEDCA')
    lettering(paper,str(value),x+1,52,'#546172',1,1,max_width=14,edge_contrast=1.45)


def euro_note(value):
    main, accent = SERIES[value]
    w,h = 228,112
    ink = blend(main,'#152F42',.69)
    cream = '#F9F2DC'
    paper = Canvas(w,h)
    # Pale watermark field at left, warm stone in the centre, saturated cut edge.
    for y in range(h):
        for x in range(w):
            tint = .12 + .32*(x/w)**2 + .11*(1+math.cos((y-x/3)/16))/2
            tone = blend(cream, accent if 75 < x < 173 else main, tint)
            if x < 6 or x >= 216:
                tone = blend(main,ink,.18)
            elif x < 65 or x > 154:
                arc = round(6*math.sin(y/13 + x/40))
                if (x+y+arc)%11 == 0 or (x-y-arc)%13 == 0:
                    tone = blend(tone,main,.26)
            paper.pixel(x,y,tone)
    # A ring of twelve engraved stars wraps around the architecture.
    for i in range(12):
        a = math.tau*i/12
        star(paper,129+49*math.cos(a),55+45*math.sin(a),4.5,blend(main,cream,.52))
    paper.blit(gateway(value,ink,blend(main,accent,.3),blend(cream,accent,.35)),
               85,27,108,82)
    foil(paper,value,main)
    paper.rect(12,7,41,26,'#234B82')
    for i in range(12):
        a = math.tau*i/12
        x,y = round(26+8*math.cos(a)),round(16+7*math.sin(a))
        paper.rect(x,y,x+2,y+1,'#F9D766')
    lettering(paper,str(value),48,7,ink,4,4,edge_contrast=1.5)
    # Small intaglio rosette behind the emerald value.
    for shift in (0,.7):
        prev = None
        for step in range(201):
            a = math.tau*step/200
            r = 18 + 3*math.cos(10*a+shift)
            point = (round(34+1.13*r*math.cos(a)),round(82+r*math.sin(a)))
            if prev:
                paper.line(*prev,*point,blend(main,cream,.65))
            prev = point
    lettering(paper,str(value),12,76,blend('#22796D',main,.22),4,3,edge_contrast=1.5)
    lettering(paper,'EURO',15,35,ink,2,2,edge_contrast=1.4)
    # ΕΥΡΩ and ЕВРО, using the common letterforms and an engraved omega.
    lettering(paper,'EYP',15,53,ink,1,1,edge_contrast=1.4)
    omega = [(33,59),(35,59),(35,58),(33,56),(33,54),(35,53),(37,53),
             (39,54),(39,56),(37,58),(37,59),(39,59)]
    for p,q in zip(omega,omega[1:]):
        paper.line(*p,*q,ink)
    lettering(paper,'EBPO',44,53,ink,1,1,edge_contrast=1.4)
    sprite = Canvas(256,256)
    sprite.blit(paper,(256-w)//2,(256-h)//2)
    return sprite
