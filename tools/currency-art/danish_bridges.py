"""Original Danish bridge engravings. SPDX-License-Identifier: CC0-1.0"""
from art import Canvas


def edge(c, points, ink):
    for p, q in zip(points, points[1:]):
        c.line(*p, *q, ink)


def sallingsund(c, dark, mid, pale):
    # The concrete box girder broadens over each pier. Near spans fill the
    # left foreground, while successively shorter ones recede across the sound.
    piers = [(9, 14, 60, 9), (54, 22, 54, 6), (86, 27, 50, 5),
             (110, 30, 48, 4), (129, 33, 46, 3), (144, 35, 44, 2)]
    for x, y, bottom, width in piers:
        c.polygon([(x-width,y),(x+width,y+1),(x+width-2,bottom-1),
                   (x+1,bottom+1),(x-width+2,bottom)], dark)
        c.polygon([(x-width+1,y+2),(x,y+2),(x,bottom-1),
                   (x-width+3,bottom-1)], mid)
        c.line(x-width+3,y+5,x-width+4,bottom-3,pale)
    deck = [(0,5),(29,12),(62,19),(94,25),(123,30),(159,35)]
    lower = [(159,38),(145,39),(138,38),(130,39),(121,37),(112,37),
             (104,34),(94,33),(86,36),(76,32),(65,29),(54,31),
             (44,26),(30,22),(20,20),(9,25),(0,20)]
    c.polygon(deck + lower, dark)
    edge(c, deck, pale)
    edge(c, [(0,9),(29,16),(62,23),(94,28),(123,33),(159,37)], mid)
    edge(c, [(0,2),(29,9),(62,17),(94,23),(123,29),(159,34)], dark)
    for x in range(3,157,6):
        y = round(2+.255*x-.00036*x*x)
        c.line(x,y,x,y+2,mid)


def little_belt(c, dark, mid, pale):
    # Riveted steel cantilevers rise above the piers. A second truss behind
    # the first gives the shoulder and rail deck their depth.
    knots = [(0,29),(11,26),(22,20),(34,10),(46,17),(58,22),(70,23),
             (82,18),(94,8),(106,16),(118,21),(130,22),(142,18),(154,12),(159,14)]
    def deck(x):
        return 47-round(.075*x)
    for x, width in ((33,7),(93,5),(154,4)):
        y = deck(x)
        c.polygon([(x-width,y),(x+width,y),(x+width+1,59),
                   (x+2,62),(x-width-2,60)], mid)
        c.polygon([(x+2,y),(x+width,y),(x+width+1,59),(x+2,62)], dark)
        c.line(x-width,y+4,x+1,y+5,pale)
    edge(c, [(x+3,y-3) for x,y in knots], mid)
    for (x,y),(xx,yy) in zip(knots,knots[1:]):
        c.line(x,y,x,deck(x),mid)
        c.line(x,y,(x+xx)//2,deck((x+xx)//2),dark)
        c.line((x+xx)//2,deck((x+xx)//2),xx,yy,dark)
        c.line(x,y,x+3,y-3,mid)
    edge(c, knots, dark)
    edge(c, [(x,y+1) for x,y in knots], mid)
    c.polygon([(0,46),(159,34),(159,37),(0,50)], dark)
    c.line(0,46,159,34,pale)


def knippelsbro(c, dark, mid, pale):
    # Copenhagen's low bascule spans and streamlined copper-clad control towers.
    c.polygon([(0,39),(159,34),(159,40),(128,43),(89,43),(58,48),(0,50)], dark)
    c.line(0,40,159,35,pale)
    for x in range(3,159,5):
        y = 39-x//32
        c.line(x,y-4,x,y,mid)
    c.line(0,35,159,30,mid)
    for x, y, w in ((107,14,13),(34,4,20)):
        c.polygon([(x+2,y+13),(x+w-1,y+12),(x+w-1,52),
                   (x+w//2,55),(x+1,53)], dark)
        c.polygon([(x+3,y+13),(x+w//2,y+12),(x+w//2,52),
                   (x+3,51)], mid)
        for yy in range(y+18,48,4):
            c.line(x+3,yy,x+w-3,yy-1,mid)
        c.polygon([(x-3,y+5),(x,y+2),(x+w-3,y),(x+w+2,y+3),
                   (x+w+2,y+12),(x+w-1,y+15),(x,y+16),(x-3,y+13)], mid)
        c.polygon([(x-2,y+6),(x+w+1,y+4),(x+w+1,y+9),(x-2,y+11)], dark)
        for wx in range(x,x+w,4):
            c.line(wx,y+5,wx,y+10,pale)
        c.line(x-2,y+12,x+w,y+10,pale)
        c.line(x-3,y+4,x+w-2,y+1,dark)
    c.line(77,38,77,42,pale)
    c.polygon([(0,49),(17,48),(14,55),(6,58),(0,58)], mid)


def alexandrines(c, dark, mid, pale):
    # The through arch rises high over the centre span. Slender hangers drop
    # from the arch ribs to the road; the approach spans sit on short piers.
    left, right, deck = 25,135,43
    def arch(x):
        t = (x-left)/(right-left)
        return round(deck - 34*4*t*(1-t))
    for x in (8,left,right,152):
        c.polygon([(x-2,deck),(x+3,deck),(x+4,57),(x+1,60),(x-3,58)], mid)
        c.line(x+2,deck+2,x+2,57,dark)
    for x in range(left,right):
        y, yy = arch(x),arch(x+1)
        c.line(x+2,y-3,x+3,yy-3,mid)
        c.line(x,y,x+1,yy,dark,2)
    for x in range(left+5,right,7):
        y = arch(x)
        c.line(x,y+2,x,deck,mid)
        c.line(x,y,x+2,y-3,pale)
    for x in range(2,158,6):
        c.line(x,deck-3,x,deck,mid)
    c.line(0,deck-3,159,deck-3,mid)
    c.rect(0,deck,160,deck+3,dark)
    c.line(0,deck,159,deck,pale)


def bridge(value, dark, mid, pale):
    plate = Canvas(160,64)
    draw = {50:sallingsund, 100:little_belt, 200:knippelsbro, 500:alexandrines}
    draw[value](plate,dark,mid,pale)
    return plate
