"""Original colour fields and small engravings for the modern U.S. note fronts."""
from math import cos, hypot, pi, sin

from art import Canvas
from notes import blend
from note_type import lettering


# Stock, left wash, centre wash, right wash. The unprinted margins share the
# paper colour, while the tints blend through the portrait and watermark areas.
WASHES = {
    5: ('#EFECE2','#E6E8D7','#D4C2CE','#DFDFC5'),
    10: ('#E9DCB7','#E8D294','#DBB38F','#E6D79C'),
    20: ('#DFDED1','#C8D3BE','#DABEA9','#CCD0AA'),
    50: ('#E9DCD0','#C2CCD2','#DABCB3','#E5C8B9'),
    100: ('#E0E0D9','#C2CCD1','#BDCAD0','#DDD4A9'),
}


def stroke(c,points,ink):
    for a,b in zip(points,points[1:]):
        c.line(*a,*b,ink)


def star(c,x,y,r,ink,outline=False):
    pts=[]
    for i in range(10):
        a = i*pi/5-pi/2
        radius = r*(.45 if i%2 else 1)
        pts.append((round(x+radius*cos(a)),round(y+radius*sin(a))))
    if outline:
        stroke(c,pts+[pts[0]],ink)
    else:
        c.polygon(pts,ink)


def modern_paper(value):
    stock,left,mid,right = WASHES[value]
    c = Canvas(256,112,stock)
    for y in range(3,109):
        for x in range(4,252):
            t = max(0,min(2,x/125+.12*sin(y/30+x/33)))
            tint = blend(left,mid,t) if t<=1 else blend(mid,right,t-1)
            strength = .47+.28*sin(x/37-y/31)**2
            if (round(x+3*sin(y/12))+2*y)%13==0:
                strength+=.045
            c.pixel(x,y,blend(stock,tint,strength))
    if value == 5:
        # Pale Great Seal eagle across the right field, with a ring of stars.
        pale = '#C7BDCA'
        c.polygon([(145,67),(139,56),(137,45),(133,40),(135,37),(142,44),
                   (138,32),(135,26),(140,28),(150,40),(146,28),(147,22),
                   (153,31),(158,45),(161,47),(164,43),(168,43),(171,46),
                   (167,47),(166,54),(175,47),(182,35),(180,47),(188,39),
                   (183,54),(176,63),(168,64),(171,75),(166,71),(161,77),
                   (157,71),(150,77),(153,66)],pale)
        for a in range(0,360,20):
            angle = a*pi/180
            star(c,143+round(75*cos(angle)),56+round(37*sin(angle)),2,'#C9BEC9',True)
    elif value == 10:
        # A large ghosted torch at left, with its small copper partner at right.
        for x,y,k,ink in ((47,32,3,'#D7B291'),(150,68,1,'#AA7758')):
            for pts in ([(0,3),(-4,0),(-5,-4),(-2,-2),(-1,-8),(2,-5),(3,-8),
                         (5,-3),(3,1),(1,3)], [(-3,4),(3,4),(1,15),(-1,15)]):
                c.polygon([(x+dx*k,y+dy*k) for dx,dy in pts],ink)
        # Free-flowing strokes echo the script across the peach paper.
        for i in range(7):
            x=154+i*13
            stroke(c,[(x-4,65),(x+2,45),(x+5,40),(x+4,47),(x,59),
                      (x+7,53),(x+7,60),(x+12,56)],'#CAA58A')
    elif value == 20:
        # Broad pale eagle at left and a smaller shield-bearing eagle at right.
        for x,y,k,ink in ((39,46,2,'#C4BA9F'),(154,72,.7,'#9A9981')):
            pts=[(-13,-9),(-7,-7),(-12,-13),(-3,-8),(0,-4),(2,-7),(6,-6),
                 (4,-3),(13,-9),(17,-9),(13,-3),(7,0),(3,2),(5,7),(0,4),(-5,7),(-2,1),(-9,-3)]
            c.polygon([(round(x+dx*k),round(y+dy*k)) for dx,dy in pts],ink)
    elif value == 50:
        # Broad wavy stripes and the star field follow the flag behind Grant.
        for i in range(5):
            coords=[(x,round(23+i*10+4*sin(x/22))) for x in range(130,222,2)]
            c.polygon(coords+[(x,y+5) for x,y in coords[::-1]],'#D4AAA3')
        for x,y in ((18,36),(29,39),(55,37),(22,51),(46,49),(56,57),(27,65),(43,68)):
            star(c,x,y,3,'#A6B7C4')
        star(c,161,76,8,'#9EA6AB')
    else:
        # Franklin's quill is a long ochre diagonal crossing the inkwell.
        c.polygon([(142,74),(153,59),(165,44),(188,27),(216,17),(207,22),
                   (200,28),(188,31),(192,31),(174,42),(162,53)],'#C3A57C')
        c.line(140,80,206,23,'#B08F67')
        c.polygon([(151,71),(171,71),(170,75),(175,82),(176,96),
                   (149,96),(149,83),(154,76)],'#AB7D58')
        c.polygon([(156,86),(159,84),(160,80),(164,80),(165,85),(168,88),(155,89)],'#C3A36E')
        for y in range(1,106):
            x=134+round(sin(y/26))
            c.rect(x,y,x+7,y+1,'#677DA8')
            if y%11 < 4:
                c.line(x+1,y,x+4,y,'#9BACC1')
    return c


def modern_overprint(c,value):
    green = '#486E55'
    dark = '#494A41'
    x,y = (44,52) if value!=100 else (43,49)
    for j in range(-13,14):
        for i in range(-13,14):
            r=hypot(i,j)
            if 10.3<r<11.3 or 12<r<13:
                c.pixel(x+i,y+j,dark)
            elif 9.2<r<10 and (i+j)%2==0:
                c.pixel(x+i,y+j,dark)
    c.polygon([(x-8,y-5),(x-4,y-4),(x-6,y-7),(x,y-3),(x+2,y-6),(x+5,y-5),
               (x+3,y-3),(x+8,y-6),(x+6,y),(x+2,y+3),(x+4,y+7),(x,y+5),
               (x-3,y+7),(x-2,y+2),(x-6,y)],dark)
    for dx in (-2,0,2):
        c.line(x+dx,y-1,x+dx,y+3,'#C5C3B1')
    tx,ty={5:(190,54),10:(193,52),20:(193,53),50:(191,53),100:(202,53)}[value]
    lettering(c,{5:'FIVE',10:'TEN',20:'TWENTY',50:'FIFTY',100:'100'}[value],
              tx-24,ty-7,'#B3B69F',2,1,50)
    for j in range(-12,13):
        for i in range(-12,13):
            r=hypot(i,j)
            if 10<r<11.7 or (8.5<r<9.5 and (i+j)%2==0):
                c.pixel(tx+i,ty+j,green)
    stroke(c,[(tx-5,ty-5),(tx+5,ty-5),(tx+4,ty+3),(tx,ty+6),(tx-4,ty+3),(tx-5,ty-5)],green)
    c.line(tx-3,ty+2,tx+3,ty-1,green)
    # Fictional mod identifiers keep the printing readable at native resolution.
    label = f'MC{value:03d}021A'
    sx = 9 if value!=5 else 16
    sy = 24 if value!=100 else 25
    lettering(c,label,sx,sy,green,1,1,56)
    c.lettering({5:'L12',10:'K11',20:'G7',50:'E5',100:'B2'}[value],sx,sy+10,dark,1,1)
    lettering(c,label,177 if value==100 else 158,76 if value==100 else 70,green,1,1,64)
    for x,y in ((17,87),(175,87)):
        stroke(c,[(x,y),(x+3,y-3),(x+5,y-5),(x+4,y),(x+8,y-3),
                  (x+7,y),(x+12,y-3),(x+11,y),(x+17,y-2),(x+22,y-1)],dark)
        c.line(x,y+2,x+22,y+2,'#ACA896')
    for j in range(2):
        for i in range(6):
            x,y=15+i*4,74+j*2
            c.line(x,y,x+2-(i+j)%2,y,'#969687')
