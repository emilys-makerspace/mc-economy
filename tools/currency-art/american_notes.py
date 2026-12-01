"""Original U.S. Federal Reserve note sprites. SPDX-License-Identifier: CC0-1.0"""
from math import cos, hypot, pi, sin

from art import Canvas, lettering_width
from american_fields import modern_paper, modern_overprint
from american_frames import lower_inscription, modern_frame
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
        y = 16+round(5*((x-paper.w//2)/74)**2)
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
    rosette(paper,54,57,13,13,black,18)
    for y in range(-10,11):
        for x in range(-10,11):
            r = hypot(x,y)
            if r < 10:
                paper.pixel(54+x,57+y, black if r>8.5 or r<6.7 else paper_ink)
    center_text(paper,district,54,54,CREAM,1,8)
    seal(paper,202,56,GREEN)
    identifier = f'MC {value:03d} 021 A'
    center_text(paper,identifier,54,35,GREEN,1,51)
    center_text(paper,identifier,202,74,GREEN,1,53)
    for x,y in ((49,81),(186,87)):
        curve(paper,[(x,y),(x+5,y-1),(x+8,y-6),(x+6,y),(x+11,y-3),
                     (x+10,y),(x+15,y-2),(x+19,y-1),(x+24,y-2)],black)
        paper.line(x,y+2,x+25,y+2,blend(black,tint,.6))


def plate_frame(paper, border):
    left, right = 5,paper.w-6
    for y in (5,105):
        paper.line(left,y,right,y,border)
        for phase in (0,pi):
            curve(paper,[(x,y+round(1.5*sin(x/2.4+phase))) for x in range(left,right+1)],border)
    for x,d in ((left,1),(right,-1)):
        paper.line(x,5,x,105,border)
        for y in range(7,102,4):
            curve(paper,[(x,y),(x+3*d,y+1),(x+d,y+3)],border)


def dollar_scrollwork(paper, value, words):
    # Carved corner leaves and paired ruled bands from a single mirrored die.
    edge = '#45483A'
    light = '#CFCCAF'
    for y in (5,100):
        paper.rect(8,y,248,y+7,edge)
        for i in range(10,246,4):
            paper.line(i,y+1,i+3,y+5,'#81816A')
    for side in (0,1):
        for bottom in (0,1):
            def point(x,y):
                return (255-x if side else x,111-y if bottom else y)
            if value == 1:
                for x,y in ((7,18),(12,26),(21,24),(28,20),(30,14)):
                    paper.polygon([point(x,y),point(x+1,y+7),point(x+4,y+12),
                                   point(x+5,y+5),point(x+3,y+1)],edge)
                    curve(paper,[point(x+1,y+1),point(x+3,y+6),point(x+4,y+9)],light)
            else:
                # Interlocked scrolls around the Jefferson note's corner counters.
                for x,y,rx,ry in ((14,33,8,4),(30,19,5,8),(9,44,3,8)):
                    cx,cy = point(x,y)
                    rosette(paper,cx,cy,rx,ry,edge,5)
                    curve(paper,[point(x-rx,y),point(x,y-ry),point(x+rx,y)],light)
            cx,cy = point(18,19)
            for y in range(-14,15):
                for x in range(-11,12):
                    if (x/11)**2+(y/14)**2 < 1:
                        paper.pixel(cx+x,cy+y,edge)
            rosette(paper,cx,cy,12,15,edge,10)
            rosette(paper,cx,cy,10,13,light,12)
            center_text(paper,str(value),cx,cy-10,CREAM,3,13)
    for label,y,limit in (('FEDERAL RESERVE NOTE',4,108),(words,97,96)):
        width = min(limit,lettering_width(label,1,1))+10
        x = (paper.w-width)//2
        paper.rect(x-2,y,x+width+2,y+11,edge)
        paper.rect(x,y+1,x+width,y+10,CREAM)
        center_text(paper,label,paper.w//2,y+2,INK,1,limit)


def seal(paper, x, y, ink):
    rosette(paper,x,y,10,10,ink,16)
    points = [(x-5,y-5),(x+5,y-5),(x+5,y+2),(x,y+6),(x-5,y+2),(x-5,y-5)]
    curve(paper,points,ink)
    paper.line(x-3,y+1,x+3,y-2,ink)


def portrait_oval(paper, value, tint):
    cx,cy = paper.w//2,57
    rx,ry = (26,32) if value == 1 else (31,29)
    portrait = Canvas(2*rx+1,2*ry+1)
    portrait.blit(american_portrait(value,INK,CREAM),rx-28,0,57,ry*2+3)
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


# Bust placement on each engraved plate, measured in native texture pixels.
BUSTS = {5:(65,7,91,97), 10:(55,5,96,100), 20:(56,4,98,100),
         50:(57,6,104,98), 100:(39,6,105,99)}


def modern_face(value, name):
    paper = modern_paper(value)
    modern_overprint(paper,value)
    modern_frame(paper,value)
    x,y,w,h = BUSTS[value]
    paper.blit(american_portrait(value,INK,CREAM),x,y,w,h)
    lower_inscription(paper,value)
    # The small pale nameplate belongs to the bust and overlaps the lower band.
    cx = {5:111,10:103,20:98,50:114,100:109}[value]
    width = min(34,lettering_width(name,1,1))
    left = cx-width//2-2
    paper.polygon([(left,101),(left+3,100),(left+width+3,100),
                   (left+width+5,104),(left+width+4,106),(left,106)],'#DCD4BD')
    lettering(paper,name,left+2,100,INK,1,1,width)
    return paper


def classic_face(value):
    tint,accent,name,words = PLATES[value]
    paper = Canvas(256,112,CREAM)
    # Overlapping ink washes vary continuously across the cotton-linen field.
    for y in range(3,109):
        for x in range(3,paper.w-3):
            t = x/(paper.w-1)
            wash = blend(tint,accent,t*t*(3-2*t))
            strength = .46+.22*cos(x/42+y/58)+.10*sin(y/25-x/65)
            if (y+round(4*sin(x/19))+x//8)%7 == 0:
                strength += .04
            paper.pixel(x,y,blend(CREAM,wash,strength))

    plate_frame(paper,blend(INK,tint,.30))
    dollar_scrollwork(paper,value,words)
    side_engraving(paper,value,tint)
    masthead(paper)
    portrait_oval(paper,value,tint)
    center_text(paper,name,128,89 if value==1 else 86,INK,1,80)
    return paper


def american_note(value):
    paper = classic_face(value) if value <= 2 else modern_face(value,PLATES[value][2])
    sprite = Canvas(256,256)
    sprite.blit(paper,0,72)
    return sprite
