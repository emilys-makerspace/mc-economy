"""Original Danish bridge-series note engravings. SPDX-License-Identifier: CC0-1.0"""
import math

from art import Canvas, lettering_width
from danish_bridges import bridge
from note_type import lettering
from notes import blend


# Paper length (mm), denomination ink, secondary ink and Danish wording.
SERIES = {
    50: (125, '#776998', '#A79476', 'HALVTREDS'),
    100: (135, '#BD773C', '#887195', 'ET HUNDREDE'),
    200: (145, '#388B72', '#5683A9', 'TO HUNDREDE'),
    500: (155, '#396C9B', '#B56B6F', 'FEM HUNDREDE'),
}


def archaeological_find(value, ink, mid, pale):
    die = Canvas(46, 48)
    if value == 50:
        # Flared rim, incised collar and a fluted, round-bottomed body.
        die.polygon([(4,8),(42,8),(39,20),(36,30),(29,39),(23,42),
                     (17,41),(10,33),(7,22)], ink)
        die.polygon([(7,11),(39,11),(37,20),(9,20)], mid)
        for x in range(9,38,4):
            die.line(x,12,x-2,17,pale)
        for x in range(10,38,5):
            die.line(x,22,21+(x-21)//2,38,mid,2)
        die.line(4,8,41,8,pale)
    elif value == 100:
        # Flint dagger, its fishtail handle uppermost.
        die.polygon([(16,2),(30,2),(27,7),(26,15),(31,22),(32,29),
                     (28,37),(23,47),(17,36),(14,26),(18,18),(20,14),(20,7)], ink)
        die.polygon([(22,6),(26,4),(23,17),(28,24),(24,39),(23,44),(20,28)], mid)
        for y in range(19,36,3):
            width = 5 if y < 31 else 3
            die.line(22-width,y,23,y+2,pale)
            die.line(24,y+2,23+width,y,mid)
    elif value == 200:
        # The Langstrup plate has concentric borders and rows of bronze spirals.
        for y in range(46):
            for x in range(46):
                r = math.hypot(x-23,y-23)
                if r < 21:
                    pigment = pale if int(r) in (5,11,18,20) else mid if int(r)%3 else ink
                    die.pixel(x,y,pigment)
        for i in range(12):
            a = math.tau*i/12
            x,y = round(23+15*math.cos(a)),round(23+15*math.sin(a))
            die.line(x-1,y-1,x+1,y-1,pale)
            die.line(x+1,y,x,y+1,ink)
    else:
        # Keldby bronze bucket with its swung handle and weathered, tapered sides.
        for i in range(25):
            a = math.pi*i/24
            die.pixel(23+round(14*math.cos(a)),13-round(10*math.sin(a)),ink)
        die.polygon([(5,12),(41,12),(39,29),(34,41),(30,44),(15,44),(9,34)], ink)
        die.polygon([(8,15),(36,15),(33,31),(28,40),(17,41),(13,32)], mid)
        for y in range(16,38,3):
            for x in range(15+y%4,30,7):
                die.line(x,y,x+1,y+1,pale)
        die.line(5,13,40,13,pale)
    return die


def danish_note(value):
    length, main, accent, words = SERIES[value]
    w, h = round(length*1.55), 112
    paper = Canvas(w,h)
    band = round(w*.35)
    ink = blend(main, '#1C242A', .67)
    cream = '#F5F1E6'
    # Fine interlacing over the watermark field, calm sky and etched water.
    for y in range(h):
        for x in range(w):
            tint = .15 + .09*math.sin(x/18 + y/33)
            if x < band or y > h-17:
                tint *= .45
            colour = blend(cream, main, tint)
            if 7 < y < h-17 and x < w-9:
                if x < band:
                    curve = y + round(5*math.sin(x/7))
                    if (x+curve)%11 == 0 or (x-curve)%13 == 0:
                        colour = blend(colour, accent, .21)
                elif y > 72 and (y + round(2*math.sin(x/9))) % 5 == 0:
                    colour = blend(colour, main, .23)
            paper.pixel(x,y,colour)
    paper.rect(w-8,0,w-3,h,main)
    # The foil thread shows through the paper in short, separated segments.
    for y in range(9, h-16):
        if y%22 < 12:
            for x in range(5):
                tone = .46 + .28*math.sin(y/3+x)
                paper.pixel(band+x,y,blend(accent,cream,tone))
    art = bridge(value, ink, blend(main,'#66727C',.56), blend(cream,main,.28))
    paper.blit(art,band+6,24,w-band-16,70)
    artifact = archaeological_find(value, blend(main,'#493625',.55),
                                  blend(main,accent,.5),blend(cream,accent,.35))
    paper.blit(artifact,12,54,40,41)
    amount = str(value)
    lettering(paper,amount,6,6,main,4,3,edge_contrast=1.5)
    label_x = 11+lettering_width(amount,4,3)
    lettering(paper,words,label_x,7,ink,1,2,edge_contrast=1.5)
    lettering(paper,'KRONER',label_x,17,ink,1,2,edge_contrast=1.5)
    issuer = 'DANMARKS NATIONALBANK'
    lettering(paper,issuer,w-13-lettering_width(issuer,1,1),h-12,
              ink,1,1,edge_contrast=1.5)
    sprite = Canvas(256,256)
    sprite.blit(paper,(256-w)//2,(256-h)//2)
    return sprite
