"""Hand-cut lettering, counters and woven frames on the five modern U.S. fronts."""
from math import cos, pi, sin

from art import Canvas
from notes import blend


# Coordinates for engraved Roman capitals, with hairlines across the grain
# and flared terminals on the vertical cuts. One design serves several widths.
CAPS = {
    'A': ('072047', '1535'), 'C': ('4130100106153645',),
    'D': ('0007','0020314245433707'), 'E': ('40000747','0333'),
    'F': ('400007','0333'), 'H': ('0007','4047','0343'),
    'I': ('2027','1030','1737'), 'L': ('000747',),
    'M': ('0700244047',), 'N': ('07004740',), 'O': ('103041463717060110',),
    'R': ('07003041423303','2347'), 'S': ('41301001021333444546371706',),
    'T': ('0040','2027'), 'U': ('000617374640',),
    'V': ('002740',), 'W': ('0017243740',), 'Y': ('002440','2427'),
}


def caption(paper, text, left, top, width, height, shade, shadow=None):
    # Supersample the small, horizontally stretched print. The light offset
    # under the large heading echoes the bevel of the engraved letters.
    factor = 3
    mask = Canvas(width*factor,height*factor)
    advances = [2.8 if ch==' ' else 3.8 if ch=='I' else 6 for ch in text]
    unit = (mask.w-2)/sum(advances)
    pen = 1
    for ch,advance in zip(text,advances):
        if ch != ' ':
            sx = (advance-1.3)*unit/4
            for encoded in CAPS[ch]:
                points = [(round(pen+int(encoded[n])*sx),
                           round(1+int(encoded[n+1])*(mask.h-4)/7))
                          for n in range(0,len(encoded),2)]
                for (x,y),(u,v) in zip(points,points[1:]):
                    width_stroke = 3 if abs(y-v)>abs(x-u) else 2
                    mask.line(x,y,u,v,(255,255,255),width_stroke)
                    if x==u and abs(y-v)>mask.h*.4:
                        for row in (y,v):
                            mask.line(x-2,row,u+3,row,(255,255,255),2)
        pen += advance*unit
    for dx,dy,ink in ([(1,1,shadow)] if shadow else [])+[(0,0,shade)]:
        for row in range(height):
            for col in range(width):
                hits=sum(mask.p[(row*factor+j)*mask.w+col*factor+i][3]>0
                         for j in range(factor) for i in range(factor))
                if hits:
                    x,y=left+col+dx,top+row+dy
                    paper.pixel(x,y,blend(paper.p[y*paper.w+x],ink,min(1,hits/7)))


# Each numeral is an individually cut filled silhouette. The open bowls and
# large, flared corner figures are especially visible on the $5 and $20.
DIGITS = {
    '0': [(5,0),(10,0),(14,2),(16,6),(16,13),(14,17),(10,19),(5,19),
          (1,16),(0,12),(0,7),(2,2)],
    '1': [(2,4),(8,0),(11,0),(11,16),(15,17),(15,19),(1,19),(1,17),(6,16),(6,4)],
    '2': [(0,4),(3,1),(7,0),(12,0),(16,3),(16,7),(13,10),(5,14),(2,16),
          (11,15),(15,13),(16,13),(15,19),(0,19),(1,15),(9,9),(11,6),
          (10,3),(7,2),(4,3),(5,5),(4,7),(1,7)],
    '5': [(2,0),(16,0),(14,4),(4,4),(3,8),(6,6),(11,6),(15,8),(16,12),
          (15,16),(12,18),(8,19),(4,18),(1,16),(0,14),(1,12),(4,12),(5,14),
          (4,16),(7,17),(10,16),(12,13),(12,11),(10,9),(6,8),(1,11)],
}
COUNTERS = {
    5:   [(11,6,18,12),(228,6,18,12),(15,83,19,21),(229,83,17,21)],
    10:  [(5,5,31,12),(217,5,33,13),(12,86,22,17),(220,79,22,12)],
    20:  [(7,6,35,13),(213,6,36,13),(8,93,43,12),(209,79,30,9)],
    50:  [(8,6,38,13),(210,6,36,14),(8,88,33,15),(216,80,23,12)],
    100: [(7,6,33,10),(209,7,35,10),(7,96,34,10),(201,88,39,14)],
}
# Positions and width of the title on the upper right are different on every die.
TITLES = {5:(149,21,87),10:(150,18,92),20:(147,23,87),
          50:(140,21,89),100:(130,16,77)}


def numeral(paper, value, box, ink, fill):
    x,y,w,h = box
    digits=str(value)
    step=w/len(digits)
    for i,digit in enumerate(digits):
        def map_point(a,b):
            return round(x+i*step+a*(step-.8)/16),round(y+b*(h-1)/19)
        outline=[map_point(a,b) for a,b in DIGITS[digit]]
        paper.polygon(outline,fill)
        for start,end in zip(outline,outline[1:]+outline[:1]):
            paper.line(*start,*end,ink)
        if digit=='0':
            inside=[map_point(a,b) for a,b in [(7,2),(10,2),(12,5),(12,14),
                    (10,17),(7,17),(5,15),(4,12),(4,7),(5,4)]]
            paper.polygon(inside,ink)


def ribbon(paper, x0, y0, x1, y1, ink, light):
    # Dense opposing curves and pale horizontal rules create the plate bands.
    paper.rect(x0,y0,x1+1,y1+1,ink)
    mid=(y1+y0)/2
    depth=(y1-y0-2)/2
    for phase in (0,pi*.44):
        for sign in (-1,1):
            last=None
            for x in range(x0,x1+1):
                y=round(mid+sign*depth*cos((x-x0)*.38+phase))
                if last:
                    paper.line(*last,x,y,light)
                last=(x,y)
    for y in (y0,y1):
        paper.line(x0,y,x1,y,ink)


def cartouche(paper,label,x,y,w,h,ground,ink):
    paper.polygon([(x+2,y),(x+w-2,y),(x+w,y+2),(x+w-1,y+h-2),
                   (x+w-3,y+h),(x+2,y+h),(x,y+h-2),(x,y+2)],ground)
    caption(paper,label,x+2,y+1,w-4,h-1,ink)


def modern_frame(paper, value):
    dark,mid,ivory = {
        5:('#454344','#888184','#EEE8E0'),10:('#42482F','#757B55','#E4DCB0'),
        20:('#393E32','#7C8164','#E2E0BF'),50:('#413C39','#827770','#E9DCD0'),
        100:('#3B423E','#788782','#E0E2D5'),
    }[value]
    left,right=(5,251) if value in (5,100) else (4,249)
    upper,lower=(5,105)
    # The hundred has a narrow border and its denomination in the top band.
    ribbon(paper,left,upper,right,11 if value==100 else 15,dark,mid)
    ribbon(paper,left,100 if value==100 else 94,right,lower,dark,mid)
    for x,sign in ((left,1),(right,-1)):
        paper.line(x,upper,x,lower,dark)
        for y in range(upper+2,lower-2,3):
            paper.line(x,y,x+sign*(2+round(sin(y/3))),y+2,mid)
    if value==100:
        cartouche(paper,'ONE HUNDRED DOLLARS',113,5,94,6,ivory,dark)
        caption(paper,'FEDERAL RESERVE NOTE',11,17,66,5,dark)
        # The Franklin die repeats the value as a numeral at the lower right.
    else:
        caption(paper,'FEDERAL',45,8,40,5,ivory)
        caption(paper,'RESERVE',134,8,42,5,ivory)
        caption(paper,'NOTE',184,8,25,5,ivory)
    tx,ty,tw=TITLES[value]
    if value in (5,10):
        caption(paper,'THE UNITED STATES',tx,ty,tw,7,dark,mid)
        caption(paper,'OF AMERICA',tx+tw//5,ty+8,tw*3//5,7,dark,mid)
    else:
        caption(paper,'THE',tx+tw//2-6,ty-4,13,4,dark)
        caption(paper,'UNITED STATES',tx,ty,tw,7,dark,mid)
        caption(paper,'OF AMERICA',tx+tw//6,ty+8,tw*2//3,7,dark,mid)
    for i,box in enumerate(COUNTERS[value]):
        copper = i==3 and value!=5
        numeral(paper,value,box,'#99764F' if copper else dark,
                '#B38B59' if copper else ivory)

def lower_inscription(paper, value):
    # These tablets overlap the coat at the foot of the engraving.
    if value == 100:
        return
    dark = '#414139'
    ivory = '#E6DFC6'
    if value == 20:
        cartouche(paper,'TWENTY DOLLARS',126,96,118,7,ivory,dark)
    else:
        first = {5:'FIVE',10:'TEN',50:'FIFTY'}[value]
        cartouche(paper,first,42,96,40,7,ivory,dark)
        cartouche(paper,'DOLLARS',136,96,77,7,ivory,dark)
