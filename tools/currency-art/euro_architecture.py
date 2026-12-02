"""Original European architectural engravings. SPDX-License-Identifier: CC0-1.0"""
import math

from art import Canvas


def stroke(p, points, ink, width=1):
    for a, b in zip(points, points[1:]):
        p.line(*a, *b, ink, width)


def moulding(p, x, y, w, h, dark, mid, pale):
    p.rect(x,y,x+w,y+h,dark)
    p.rect(x,y,x+w-2,y+h-1,mid)
    p.line(x,y,x+w-2,y,pale)


def arch(p, cx, spring, rx, ry, depth, dark, mid, pale):
    """Cut the voussoirs individually so their joints follow the vault."""
    for i in range(15):
        a, b = math.pi*i/15, math.pi*(i+1)/15
        def point(angle, inset):
            return (cx+round((rx-inset)*math.cos(angle)),
                    spring-round((ry-inset)*math.sin(angle)))
        outer, inner = point(a,0), point(a,depth)
        end, inside = point(b,0), point(b,depth)
        p.polygon([outer,end,inside,inner], mid)
        p.line(*outer,*end,pale)
        p.line(*inner,*inside,dark)
        p.line(*end,*inside,dark)


def pier(p, x, y, w, bottom, dark, mid, pale):
    p.rect(x,y,x+w,bottom,dark)
    p.rect(x+1,y,x+w-2,bottom,mid)
    p.line(x+2,y,x+2,bottom-1,pale)
    for offset in range(5,w-2,3):
        p.line(x+offset,y+1,x+offset,bottom-2,dark)
    moulding(p,x-2,y-3,w+4,4,dark,mid,pale)
    moulding(p,x-2,bottom-2,w+4,4,dark,mid,pale)


def classical(p,dark,mid,pale):
    # A triumphal gateway with an attic, cornice, engaged columns and keystone.
    p.rect(12,18,89,37,mid)
    arch(p,51,45,26,25,7,dark,mid,pale)
    for x in (12,71):
        p.rect(x,32,x+18,72,mid)
        pier(p,x+3,34,10,68,dark,mid,pale)
        moulding(p,x-2,69,22,5,dark,mid,pale)
    moulding(p,7,15,85,6,dark,mid,pale)
    moulding(p,11,6,77,9,dark,mid,pale)
    for x in range(17,84,9):
        p.line(x,9,x,13,mid)
    moulding(p,19,9,61,3,dark,mid,pale)
    p.polygon([(47,19),(55,19),(53,28),(49,28)],pale)


def romanesque(p,dark,mid,pale):
    # Receding courses of a round portal, each with its own supporting shafts.
    for inset in (0,6,12):
        r = 39-inset
        arch(p,50,43,r,r-4,5,dark,mid,pale)
        for x in (50-r,50+r-5):
            pier(p,x,45,5,70,dark,mid,pale)
    for x in (8,75):
        moulding(p,x,70,18,4,dark,mid,pale)
    for x in range(13,89,6):
        y = 43-round(35*math.sqrt(max(0,1-((x-50)/39)**2)))
        p.rect(x,y-2,x+2,y,pale)


def lancet(p,x,y,half,h,ink,width):
    # Tangent-sided lancets meet at an acute apex.
    stroke(p,[(x-half,y),(x-half,y-h//2),(x-half+2,y-2*h//3),
              (x-half//2,y-5*h//6),(x,y-h),(x+half//2,y-5*h//6),
              (x+half-2,y-2*h//3),(x+half,y-h//2),(x+half,y)],ink,width)


def gothic(p,dark,mid,pale):
    for x in (29,68):
        lancet(p,x,69,19,64,dark,4)
        lancet(p,x+1,68,17,59,mid,2)
        lancet(p,x+1,68,16,57,pale,1)
        for dx in (-7,8):
            lancet(p,x+dx,68,7,42,dark,2)
        # Pierced quatrefoil above two lights.
        for dx,dy in ((0,-3),(3,0),(0,3),(-3,0)):
            points=[(x+1+dx+round(3*math.cos(i*math.pi/8)),
                     22+dy+round(3*math.sin(i*math.pi/8))) for i in range(17)]
            stroke(p,points,mid)
        for xx in (x-13,x-7,x+7,x+13):
            p.line(xx,45,xx,67,mid)
        p.line(x-15,49,x+16,49,dark)
    moulding(p,8,69,84,5,dark,mid,pale)


def renaissance(p,dark,mid,pale):
    # Aedicule window with fluted pilasters, triangular pediment and a balustrade.
    p.polygon([(7,24),(49,3),(92,24)],dark)
    p.polygon([(14,21),(49,6),(84,21)],pale)
    p.polygon([(21,20),(49,9),(76,20)],mid)
    moulding(p,8,23,84,6,dark,mid,pale)
    arch(p,49,49,22,20,4,dark,mid,pale)
    for x in (15,74):
        pier(p,x,32,10,67,dark,mid,pale)
    p.line(29,49,29,63,dark,2)
    p.line(69,49,69,63,dark,2)
    p.line(49,33,49,63,mid,2)
    p.line(30,47,69,47,mid)
    moulding(p,11,62,78,4,dark,mid,pale)
    for x in range(16,86,9):
        p.polygon([(x,66),(x+5,66),(x+3,68),(x+4,71),(x,71),(x+2,68)],mid)
    moulding(p,8,71,84,4,dark,mid,pale)


def baroque(p,dark,mid,pale):
    # Broken pediment, opposed volutes, urn finials and a sculpted shell.
    arch(p,50,50,25,20,6,dark,mid,pale)
    for x in (14,72):
        pier(p,x,40,12,69,dark,mid,pale)
        moulding(p,x-5,34,22,7,dark,mid,pale)
        centre=x+5
        p.polygon([(centre-5,13),(centre+5,13),(centre+4,18),(centre+1,21),
                   (centre+4,24),(centre-4,24),(centre-1,21),(centre-4,18)],mid)
        moulding(p,x-4,70,20,4,dark,mid,pale)
    for sign in (-1,1):
        path = [(50+sign*x,y) for x,y in ((42,33),(36,30),(31,25),(27,22),
                                           (22,21),(19,23),(19,27),(22,29),
                                           (25,27),(24,25))]
        stroke(p,path,dark,3)
        stroke(p,[(x,y-1) for x,y in path],pale)
    for dx in range(-11,12,3):
        y = 10 + abs(dx)//2
        p.line(50,31,50+dx,y,mid,2)
        p.line(49,29,49+dx,y,pale)
    moulding(p,43,29,14,4,dark,mid,pale)
    for x in (25,70):
        p.rect(x,50,x+5,68,mid)


def iron_glass(p,dark,mid,pale):
    # Great exhibition hall. Fine arched glazing behind exposed lattice ribs.
    cx, spring, rx, ry = 50,41,43,31
    for x in range(8,94,5):
        top = spring-round(ry*math.sqrt(max(0,1-((x-cx)/rx)**2)))
        p.line(x,top,x,69,mid)
        if x%10==8:
            p.line(x+1,top+2,x+1,69,pale)
    for y in range(18,71,7):
        width = round(rx*math.sqrt(max(0,1-(max(0,spring-y)/ry)**2)))
        p.line(cx-width,y,cx+width,y,mid)
    arch(p,cx,spring,rx,ry,4,dark,mid,pale)
    for x in (7,49,91):
        p.rect(x,41,x+3,72,dark)
    for x in range(9,92,10):
        stroke(p,[(x,49),(x+5,43),(x+10,49)],dark)
    moulding(p,6,40,89,3,dark,mid,pale)
    moulding(p,6,69,89,4,dark,mid,pale)


GATEWAYS = {5: classical, 10: romanesque, 20: gothic, 50: renaissance,
            100: baroque, 200: iron_glass}


def gateway(value, dark, mid, pale):
    plate = Canvas(100,78)
    GATEWAYS[value](plate,dark,mid,pale)
    return plate
