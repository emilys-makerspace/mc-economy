"""Original U.S. Federal Reserve note sprites. SPDX-License-Identifier: CC0-1.0"""
from math import cos, hypot, pi, sin

from art import Canvas, lettering_width
from american_portraits import american_portrait
from note_type import lettering
from notes import blend

# Paper inks, portrait captions, and the engraved lower-margin inscription.
PLATES = {
    1: ('#CED4B9','#B9C3A6','WASHINGTON','ONE DOLLAR'),
    2: ('#CFD6BF','#B4C2AC','JEFFERSON','TWO DOLLARS'),
    5: ('#DAD4DE','#CCB9D2','LINCOLN','FIVE DOLLARS'),
    10: ('#E2CFAD','#E9B68C','HAMILTON','TEN DOLLARS'),
    20: ('#C4D0BB','#E7C9A5','JACKSON','TWENTY DOLLARS'),
    50: ('#BFCFDF','#DEB1AD','GRANT','FIFTY DOLLARS'),
    100: ('#BDD4CE','#D7C4AA','FRANKLIN','ONE HUNDRED DOLLARS'),
}
INK = '#343E35'
GREEN = '#437453'
CREAM = '#F3EBDD'


def curve(paper, points, ink):
    for a,b in zip(points,points[1:]):
        paper.line(*a,*b,ink)


def rosette(paper, cx, cy, rx, ry, ink, lobes=12):
    for phase in (0,pi):
        path = []
        for i in range(193):
            t = i*pi/96
            radius = .91+.09*cos(lobes*t+phase)
            path.append((round(cx+rx*radius*cos(t)),round(cy+ry*radius*sin(t))))
        curve(paper,path,ink)


def center_text(paper, label, x, y, ink, scale, limit):
    width = min(limit,lettering_width(label,scale,1))
    lettering(paper,label,x-width//2,y,ink,scale,1,width,edge_contrast=1.45)


# A small engraved Roman alphabet for the curved masthead. Serifs and broad
# downstrokes are cut on the note's native pixel grid.
# Each digit pair is a point on a 5 by 8 cap-height grid.
ROMAN = {
    'A': ('072047','1535'), 'B': ('0007','003041423303','03334445463707'),
    'C': ('4130100106153645',), 'D': ('0007','002041462707'),
    'E': ('40000747','0333'), 'F': ('400007','0333'),
    'H': ('0007','4047','0343'), 'I': ('2027','1030','1737'),
    'L': ('000747',), 'M': ('0700244047',), 'N': ('07004740',),
    'O': ('103041463717060110',), 'R': ('07003041423303','2347'),
    'S': ('41301001021333444546370706',), 'T': ('0040','2027'),
    'U': ('000617374640',),
}

def masthead(paper):
    label = 'THE UNITED STATES OF AMERICA'
    x = (paper.w-sum(3 if ch == ' ' else 6 for ch in label)+1)//2
    for ch in label:
        if ch == ' ':
            x += 3
            continue
        y = 16+round(5*((x-114)/74)**2)
        for encoded in ROMAN[ch]:
            pts = [(x+int(encoded[j]),y+int(encoded[j+1])) for j in range(0,len(encoded),2)]
            curve(paper,pts,INK)
            for a,b in zip(pts,pts[1:]):
                if a[0]==b[0] and abs(a[1]-b[1])>=5:
                    paper.line(a[0]-1,a[1],a[0]+1,a[1],INK)
                    paper.line(b[0]-1,b[1],b[0]+1,b[1],INK)
        x += 6


def side_engraving(paper, value, tint):
    # The black district seal, green Treasury seal and paired green identifiers
    # anchor the open paper panels on either side of the portrait.
    black = '#354035'
    paper_ink = blend(CREAM,tint,.40)
    district = {1:'B',2:'L',5:'F',10:'D',20:'G',50:'H',100:'K'}[value]
    rosette(paper,48,57,13,13,black,18)
    for y in range(-10,11):
        for x in range(-10,11):
            r = hypot(x,y)
            if r < 10:
                paper.pixel(48+x,57+y, black if r>8.5 or r<6.7 else paper_ink)
    center_text(paper,district,48,54,CREAM,1,8)
    seal(paper,180,56,GREEN)
    identifier = f'MC {value:03d} 021 A'
    center_text(paper,identifier,48,35,GREEN,1,51)
    center_text(paper,identifier,180,74,GREEN,1,53)
    for x,y in ((43,81),(164,87)):
        curve(paper,[(x,y),(x+5,y-1),(x+8,y-6),(x+6,y),(x+11,y-3),
                     (x+10,y),(x+15,y-2),(x+19,y-1),(x+24,y-2)],black)
        paper.line(x,y+2,x+25,y+2,blend(black,tint,.6))


def plate_frame(paper, classic, border):
    # Woven edge bands turn through the corners into dark denomination counters.
    for y in (5,105):
        for phase in (0,pi):
            curve(paper,[(x,y+round(1.7*sin(x/2.2+phase))) for x in range(6,222)],border)
        paper.line(6,y+(3 if y==5 else -3),221,y+(3 if y==5 else -3),border)
    for x in (5,222):
        for phase in (0,pi):
            curve(paper,[(x+round(1.5*sin(y/2.2+phase)),y) for y in range(6,106)],border)
    for x in (20,207):
        for y in (18,93):
            rosette(paper,x,y,16,12,border,11)
            if classic:
                rosette(paper,x,y,18,14,border,13)
            for j in range(-8,9):
                for i in range(-13,14):
                    if (i/14)**2+(j/9)**2 < 1:
                        paper.pixel(x+i,y+j,blend(border,INK,.72))


def seal(paper, x, y, ink):
    rosette(paper,x,y,10,10,ink,16)
    points = [(x-5,y-5),(x+5,y-5),(x+5,y+2),(x,y+6),(x-5,y+2),(x-5,y-5)]
    curve(paper,points,ink)
    paper.line(x-3,y+1,x+3,y-2,ink)


def portrait_oval(paper, value, tint):
    cx,cy = 114,56
    rx,ry = 31,29
    portrait = Canvas(2*rx+1,2*ry+1)
    portrait.blit(american_portrait(value,INK,CREAM),2,-1,60,65)
    field = blend(CREAM,tint,.64)
    for y in range(portrait.h):
        for x in range(portrait.w):
            r = hypot((x-rx)/rx,(y-ry)/ry)
            if r > 1:
                continue
            pixel = portrait.p[y*portrait.w+x]
            if r >= .95:
                pixel = blend(INK,field,.18)
            elif r >= .90:
                pixel = CREAM
            elif pixel[3] == 0:
                pixel = blend(field,INK,.52 if (x+round(2*sin(y/6)))%3==0 else .18)
            paper.pixel(cx+x-rx,cy+y-ry,pixel)


def american_note(value):
    tint,accent,name,words = PLATES[value]
    classic = value <= 2
    paper = Canvas(228,112,CREAM)
    # Overlapping ink washes vary continuously across the cotton-linen field.
    for y in range(3,109):
        for x in range(3,225):
            t = x/(paper.w-1)
            wash = blend(tint,accent,t*t*(3-2*t))
            strength = .46+.22*cos(x/42+y/58)+.10*sin(y/25-x/65)
            if (y+round(4*sin(x/19))+x//8)%7 == 0:
                strength += .04
            paper.pixel(x,y,blend(CREAM,wash,strength))

    border = blend(INK,tint,.30 if classic else .57)
    plate_frame(paper,classic,border)
    if value == 50:
        for i in range(5):
            curve(paper,[(x,36+i*5+round(3*sin(x/15))) for x in range(146,181)],
                  blend(accent,CREAM,.35))
    elif value == 100:
        paper.rect(148,28,154,91,'#557FAD')
        for y in range(34,80,9):
            paper.line(149,y,152,y+2,'#93B3C5')
        paper.polygon([(194,53),(205,53),(204,56),(208,61),(209,68),(191,68),
                       (192,60),(195,56)],'#B98B62')
        paper.polygon([(197,61),(199,58),(201,60),(202,64),(204,65),(195,65)],'#D5AF67')

    side_engraving(paper,value,tint)
    center_text(paper,'FEDERAL RESERVE NOTE',114,8,INK,1,106)
    masthead(paper)
    portrait_oval(paper,value,tint)
    center_text(paper,name,114,86,INK,1,80)
    center_text(paper,words,114,95,INK,1,136)
    for x,y in ((20,11),(207,11),(20,86),(207,86)):
        pigment = '#F0CA83' if value >= 10 and x == 207 and y == 86 else CREAM
        center_text(paper,str(value),x,y,pigment,2,23)
    sprite = Canvas(256,256)
    sprite.blit(paper,14,72)
    return sprite
