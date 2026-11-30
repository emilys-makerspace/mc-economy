"""Original fifth-series renminbi note engravings. SPDX-License-Identifier: CC0-1.0"""
import math

from art import Canvas, lettering_width
from chinese_landscapes import landscape
from note_type import lettering
from notes import blend


# All CNY paper items share one footprint, rotated for vertical editions.
NOTE_WIDTH, NOTE_HEIGHT = 228, 112

# Denomination ink and the secondary ink of the rosette.
SERIES = {
    1: ('#718747', '#A9886D'),
    5: ('#8A548B', '#BA997D'),
    10: ('#397B9A', '#899AA7'),
    20: ('#A47543', '#C39A63'),
    50: ('#408879', '#A39D6C'),
    100: ('#BB4256', '#D29A7E'),
}

# Hand-lettered issuer name, 中国人民银行, on a 13-unit grid.
ISSUER = [
    [[(1,3),(11,3),(11,9),(1,9),(1,3)], [(6,0),(6,13)]],
    [[(1,1),(11,1),(11,12),(1,12),(1,1)], [(3,4),(9,4)], [(6,4),(6,10)],
     [(4,7),(8,7)], [(3,10),(9,10)], [(8,8),(9,9)]],
    [[(6,1),(5,6),(3,10),(0,12)], [(6,4),(8,8),(12,12)]],
    [[(2,12),(2,1),(11,1),(11,5),(2,5)], [(2,8),(11,8)],
     [(6,5),(7,8),(9,11),(11,12),(12,10)], [(2,12),(5,10)]],
    [[(3,1),(1,4)], [(2,3),(5,3)], [(1,6),(5,6)], [(0,8),(5,8)],
     [(3,6),(3,12),(5,10)], [(7,12),(7,1),(11,1),(11,7),(7,7)],
     [(7,4),(11,4)], [(7,12),(9,11)], [(8,7),(10,10),(12,12)], [(10,9),(12,7)]],
    [[(4,0),(1,3)], [(4,4),(0,8)], [(3,6),(3,12)], [(7,2),(12,2)],
     [(6,6),(13,6)], [(10,6),(10,12),(8,12)]],
]


def mao():
    # Use a single engraving palette across all standard denominations.
    ink, main, cream = '#383236', '#8F776B', '#F5E9D4'
    plate = Canvas(64, 73)
    shade = blend(ink, main, .55)
    skin = blend(main, cream, .65)
    lit = blend(skin, cream, .55)
    poly, line = plate.polygon, plate.line
    # Broad forehead, swept-back hair, rounded jaw and upright Zhongshan collar.
    poly([(0,73),(4,64),(15,59),(21,53),(22,46),(44,43),(46,53),
          (59,60),(64,65),(64,73)], shade)
    poly([(19,54),(23,48),(41,47),(45,53),(37,59),(30,62)], skin)
    poly([(15,58),(21,51),(30,59),(32,62),(27,64)], ink)
    poly([(32,62),(40,55),(46,51),(49,57),(38,64)], ink)
    line(32,63,32,72,ink)
    plate.rect(34,66,36,68,lit)
    poly([(14,21),(16,12),(23,7),(36,6),(45,11),(49,20),(48,25),
          (51,23),(53,26),(51,34),(47,37),(44,44),(38,50),(30,53),
          (23,51),(17,46),(13,37),(10,33),(9,26),(11,24),(14,26)], skin)
    poly([(14,24),(11,22),(12,15),(15,10),(21,6),(28,3),(35,3),(41,5),
          (46,9),(50,16),(50,23),(47,30),(46,20),(42,14),(37,12),(31,10),
          (23,11),(19,14),(16,20),(15,30),(13,32)], ink)
    for x,y in ((15,15),(18,11),(21,9),(24,7),(29,6),(35,6),(40,8),(43,11)):
        line(x,y+1,x+3,y-1,shade)
    poly([(16,26),(20,20),(24,18),(34,18),(40,21),(41,25),
          (34,23),(30,24),(25,23),(21,25)], lit)
    cheek = blend(skin,shade,.29)
    poly([(15,33),(17,30),(19,32),(23,34),(23,36),(19,39),(19,43),
          (17,40)], cheek)
    poly([(39,30),(44,27),(46,25),(46,34),(44,40),(39,46),
          (34,49),(30,49),(38,44),(41,38)], cheek)
    poly([(31,30),(33,28),(39,29),(40,30),(35,32),(32,33)], lit)
    poly([(18,32),(23,31),(25,32),(24,34),(20,35)], lit)
    line(48,28,50,26,cheek)
    line(49,28,48,32,shade)
    for x,y in ((17,26),(32,25)):
        line(x,y,x+4,y-1,shade)
        line(x+4,y-1,x+8,y,shade)
        line(x+1,y+3,x+6,y+2,ink)
        plate.pixel(x+4,y+3,ink)
    poly([(27,26),(28,29),(26,35),(29,36),(32,35),(31,33)], lit)
    line(25,36,27,37,shade)
    line(29,37,32,36,shade)
    line(22,42,27,41,shade)
    line(27,41,35,41,shade)
    line(25,44,31,44,lit)
    line(24,42,29,42,cheek)
    line(28,49,33,48,cheek)
    plate.pixel(29,47,ink)
    for y in range(51,73):
        for x in range(64):
            if plate.p[y*64+x] == shade and (x+2*y)%6==0:
                plate.pixel(x,y,blend(shade,ink,.38))
    return plate


def rosette(paper, cx, cy, radius, colour):
    for phase in (0, .9, 1.8):
        prior = None
        for i in range(241):
            t = math.tau*i/240
            r = radius*(.73 + .23*math.cos(10*t+phase))
            point = (round(cx+r*math.cos(t)), round(cy+r*math.sin(t)))
            if prior:
                paper.line(*prior,*point,colour)
            prior = point


def chinese_note(value):
    main, accent = SERIES[value]
    w,h = NOTE_WIDTH, NOTE_HEIGHT
    cream = '#F7EFDB'
    ink = blend(main,'#2B202A',.64)
    paper = Canvas(w,h)
    for y in range(h):
        for x in range(w):
            # Light watermark field at left, curling engraved lines behind the bust.
            depth = .12 + .30*(x/w)**2 + .10*(1+math.cos(y/12+x/22))/2
            tone = blend(cream,main,depth)
            phase = x + round(5*math.sin(y/8+x/29))
            if (phase+y)%12==0 or (phase-y)%16==0:
                tone = blend(tone,accent,.23)
            paper.pixel(x,y,tone)
    rosette(paper, 18, 15, 12, blend(main,accent,.28))
    rosette(paper, w-45, h//2, 43, blend(main,cream,.37))
    for i, glyph in enumerate(ISSUER):
        for stroke in glyph:
            for (x,y),(xx,yy) in zip(stroke,stroke[1:]):
                paper.line(33+16*i+x,6+y,33+16*i+xx,6+yy,ink)
    paper.blit(landscape(value, ink, main, blend(main,cream,.6)), 4,h-58,min(94,w//2-21),54)
    amount = str(value)
    cx = w//2 + 1
    rosette(paper,cx,47,24,blend(accent,cream,.53))
    lettering(paper,amount,cx-lettering_width(amount,3,3)//2,36,ink,3,3,edge_contrast=1.5)
    lettering(paper,'YUAN',cx-lettering_width('YUAN',1,2)//2,61,ink,1,2,edge_contrast=1.5)
    if value != 1:
        for y in range(25,h-6,17):
            paper.rect(w-74,y,w-72,y+7,blend(accent,main,.3))
    paper.blit(mao(), w-73, h-83, 72, 82)
    lettering(paper,amount,w-5-lettering_width(amount,1,2),3,ink,1,2,edge_contrast=1.5)
    sprite = Canvas(256,256)
    sprite.blit(paper,(256-w)//2,(256-h)//2)
    return sprite
