"""Original engraved landscapes and foil motifs. SPDX-License-Identifier: CC0-1.0"""
from math import cos, sin, pi

from art import color

PALETTES = {
    "fjordlight": ("#9bc4d6", "#21384a", "#443929", "#35333a"),
    "harbor_meridian": ("#d9cbc5", "#622334", "#242740", "#242d3b"),
    "jade_terrace": ("#17665d", "#6a2835", "#283e5a", "#413b36"),
    "southern_arc": ("#e4ad30", "#344453", "#282732", "#38313b"),
    "fernreach": ("#408e68", "#193d38", "#38464a", "#393546"),
    "cedar_parcel": ("#287360", "#253a50", "#806331", "#394d55"),
    "lakeward_cantonal": ("#267fa9", "#244363", "#b7ccda", "#29384b"),
    "newhaven": ("#efc644", "#163e4c", "#444b66", "#34454a"),
    "alpine_vault": ("#927a70", "#42283b", "#42464e", "#292a35"),
    "kintsugi_trust": ("#9aa99e", "#3f4757", "#d7bd93", "#302e3e"),
    "mariner_crest": ("#aab7bd", "#222f3a", "#34383b", "#323345"),
}

FOILS = {
    "fjordlight": "#f0cc8e", "harbor_meridian": "#ffc3af",
    "jade_terrace": "#e4c589", "southern_arc": "#ffd16a",
    "fernreach": "#c7e5a0", "cedar_parcel": "#e2ce9f",
    "lakeward_cantonal": "#c4e4ee", "newhaven": "#f9d45d",
    "alpine_vault": "#e6c5a1", "kintsugi_trust": "#f5ce79",
    "mariner_crest": "#d5e2e6",
}


def mix(a, b, amount):
    return tuple(round(x + (y - x) * amount) for x, y in zip(color(a), color(b)))


def path(p, pts, tone, width=1):
    for a, b in zip(pts, pts[1:]):
        p.line(*a, *b, tone, width)


def oval(p, cx, cy, rx, ry, tone):
    pts = [(cx + round(rx * cos(i * pi / 32)), cy + round(ry * sin(i * pi / 32)))
           for i in range(65)]
    path(p, pts, tone)


def fjord(p, v, c):
    # Folded shoreline with a reflection beneath the lighthouse.
    deep, body, light, foil = c
    shore = [(91,157),(117,150),(132,152),(158,139),(177,139),(198,126),(217,133),(240,124),(255,123)]
    p.polygon(shore + [(255,164),(91,164)], body)
    path(p, shore, light)
    x = 219 if v == 0 else 187
    p.polygon([(x-7,148),(x-3,109),(x+2,109),(x+8,148)], foil)
    p.polygon([(x+1,110),(x+3,110),(x+8,148),(x+2,148)], body)
    p.rect(x-5,105,x+6,111,light)
    p.polygon([(x-7,105),(x,99),(x+7,105)], deep)
    if v:
        for y in (98,101,104):
            p.line(x+6,107,254,y,light)
    for j in range(8):
        start = 120 + (j*19)%51
        p.line(start,165+4*j,247-j*3,165+4*j, body if j%3 else light)


def harbor(p, v, c):
    # A junk under battened sails, viewed from the quay.
    deep, body, light, foil = c
    x = [195,174,204,187][v]
    for i in range(13):
        left = 108+i*12
        top = 145 - (i*13 % 33)
        p.rect(left,top,left+8,150,body)
        p.line(left+2,top+3,left+2,145,light)
    for side, height, reach in [(-1,39,29),(1,52,37)]:
        tip = x + side*5
        top = 155-height
        p.line(tip,top-6,tip,165,foil)
        sail = [(tip,top),(tip+side*reach,top+15),(tip+side*(reach-4),152),(tip,155)]
        p.polygon(sail,light)
        for j in range(1,5):
            y = top+(153-top)*j//5
            p.line(tip,y,tip+side*(reach-5),y+5-j,deep)
    p.polygon([(x-42,157),(x-24,162),(x+25,162),(x+43,154),(x+29,168),(x-27,168)],deep)
    p.line(x-26,165,x+28,165,foil)
    for j in range(5):
        p.line(134+j*9,173+j*4,250-j*5,173+j*4,body)


def terrace(p, v, c):
    # Parallel terrace edges sweep around a hillside.
    deep, body, light, foil = c
    for i in range(8):
        y = 151+i*6
        pts = [(98+i*6,y),(126+i*3,y-2),(150+i*2,y-17),(176+i*2,y-19),
               (201+i*2,y-36),(227+i,y-37),(252,y-51)]
        p.polygon(pts + [(252,y-46),(227+i,y-32),(201+i*2,y-31),
                         (176+i*2,y-14),(150+i*2,y-12),(126+i*3,y+3)], body)
        path(p,pts,foil if i in (1,5) and v else light)
    x = (201,177,220,192)[v]
    for i in range(3):
        oval(p,x,103,10-i*3,10-i*3,light if i else foil)


def southern(p, v, c):
    # Separately spaced arcs evoke long-exposure celestial trails.
    deep, body, light, foil = c
    cx,cy = ((149,180) if not v else (196,188))
    for i in range(12):
        radius=20+5*i
        pts=[]
        for a in range(198+i%3*6,337,2):
            t=a*pi/180
            pts.append((round(cx+radius*cos(t)),round(cy+radius*sin(t))))
        path(p,pts,foil if i in (3,9) else body if i%3 else light)
    stars=[(215,91),(227,106),(201,109),(212,132),(219,116)]
    for x,y in stars:
        p.line(x-2,y,x+2,y,foil)
        p.line(x,y-3,x,y+3,foil)


def fern(p, v, c):
    deep, body, light, foil = c
    x0 = 132 if not v else 151
    for i in range(15):
        t=i/15
        x=round(x0+92*t-13*t*t)
        y=round(193-84*t-14*t*t)
        length=round(32*(1-t)+6)
        for side in (-1,1):
            dx=length*side
            dy=-length if side<0 else -length//4
            tip=(x+dx,y+dy)
            p.polygon([(x,y),(x+dx//2,y+dy//2-5),tip,(x+dx//2,y+dy//2+3)],light if side<0 else body)
            p.line(x,y,*tip,foil if v else deep)
    path(p,[(round(x0+92*t/25-13*(t/25)**2),round(193-84*t/25-14*(t/25)**2)) for t in range(26)],foil,2)


def cedar(p, v, c):
    # Engraved cedar grove printed inside a postage-stamp border.
    deep, body, light, foil = c
    x=(164,142,173,154)[v]
    p.rect(x,91,x+64,167,body)
    for k in range(0,65,6):
        p.rect(x+k,89,x+k+3,92,light)
        p.rect(x+k,166,x+k+3,169,light)
    for k in range(0,74,6):
        p.rect(x-2,92+k,x+1,95+k,light)
        p.rect(x+63,92+k,x+66,95+k,light)
    for dx,h in [(13,35),(49,43),(33,57)]:
        y=158-h
        p.rect(x+dx-1,y+8,x+dx+2,159,deep)
        for j in range(1,6):
            half=j*2
            base=y+h*j//6
            p.polygon([(x+dx,base-12),(x+dx+half,base),(x+dx,base-2),(x+dx-half,base)],light)
    for i in range(4):
        pts=[(u,round(169+i*5+3*sin((u-x)/9))) for u in range(x-22,248)]
        path(p,pts,foil if v and i==1 else body)


def lake(p, v, c):
    deep, body, light, foil = c
    x=(186,210,168,200)[v]
    outline=[(94,150),(118,139),(133,142),(150,128),(170,134),(195,116),(217,122),(231,114),(255,127)]
    p.polygon(outline+[(255,154),(94,154)],body)
    path(p,outline,light)
    p.polygon([(x-2,108),(x-2,155),(x-29,155)],foil)
    p.polygon([(x+1,118),(x+17,151),(x+1,153)],light)
    p.line(x,105,x,158,deep)
    p.polygon([(x-32,157),(x+21,157),(x+13,164),(x-22,164)],deep)
    for i in range(6):
        start=135+(i*29)%43
        p.line(start,168+i*4,251-(i*17)%37,168+i*4,light if i%3==0 else body)


def rail(p, v, c):
    # Parallel postal routes bend through three transit stops.
    deep, body, light, foil = c
    for i in range(6):
        y=114+7*i
        bend=(152,181,165,175)[v]
        pts=[(94,y),(bend-i*3,y),(bend+27-i*3,y+27),(218-i*2,y+27),(252,y+2)]
        path(p,pts,light if i%2 else body,3)
    for x,y in [(119,128),(191,155),(234,143)]:
        for r in range(5,1,-1):
            oval(p,x,y,r,r,deep if r<4 else foil)


def alpine(p, v, c):
    deep, body, light, foil = c
    peak=(189,209,198,175)[v]
    ridge=[(94,165),(124,145),(140,149),(peak-19,118),(peak-9,112),(peak,89),
           (peak+14,111),(peak+18,126),(227,138),(242,131),(255,144)]
    p.polygon(ridge+[(255,170),(94,170)],body)
    path(p,ridge,foil)
    p.polygon([(peak,90),(peak-5,115),(peak+4,109),(peak+11,120),(peak+14,112)],light)
    for i in range(8):
        path(p,[(peak+2+i,113+i*2),(peak-3+i*2,129+i*2),(peak+4+i*2,143+i*2),
                (peak-10+i*3,165)],deep)
    for i in range(4):
        path(p,[(126,168+i*4),(161,158+i*4),(185,164+i*4),(217,153+i*4),(252,160+i*4)],light if i==0 else body)


def kintsugi(p, v, c):
    # Asymmetric lacquer facets joined with a double-struck gold seam.
    deep, body, light, foil = c
    j=(183,162,203,178)[v]
    seams=[[(111,93),(142,106),(160,105),(j,128),(j+10,152),(j+3,173),(j+18,199)],
           [(j,128),(210,118),(226,119),(253,98)],
           [(j+10,152),(215,162),(225,179),(253,184)],
           [(142,106),(147,91),(141,81)]]
    p.polygon(seams[1]+[(254,182),(225,178),(215,161),(j+10,151)],body)
    for points in seams:
        path(p,points,deep,3)
        path(p,points,foil)
    for k in range(9):
        p.line(214+k*3,132,212+k*3,136,light)


def mariner(p, v, c):
    deep, body, light, foil = c
    x=(188,210,202,185)[v]
    y=142
    for r in (45,42,33):
        oval(p,x,y,r,r,body if r==33 else light)
    for i in range(48):
        a=i*pi/24
        inside=36 if i%4==0 else 40
        p.line(round(x+inside*cos(a)),round(y+inside*sin(a)),round(x+42*cos(a)),round(y+42*sin(a)),foil)
    for i in range(8):
        a=i*pi/4-pi/2
        length=35 if i%2==0 else 19
        tip=(round(x+length*cos(a)),round(y+length*sin(a)))
        left=(round(x+6*cos(a-.8)),round(y+6*sin(a-.8)))
        right=(round(x+6*cos(a+.8)),round(y+6*sin(a+.8)))
        p.polygon([(x,y),left,tip],foil)
        p.polygon([(x,y),tip,right],body)
    oval(p,x,y,3,3,light)


PLATES = {
    "fjordlight": fjord, "harbor_meridian": harbor, "jade_terrace": terrace,
    "southern_arc": southern, "fernreach": fern, "cedar_parcel": cedar,
    "lakeward_cantonal": lake, "newhaven": rail, "alpine_vault": alpine,
    "kintsugi_trust": kintsugi, "mariner_crest": mariner,
}


def disc(p, x, y, r, tone):
    for dy in range(-r, r + 1):
        half = int((r*r - dy*dy)**.5)
        p.rect(x-half, y+dy, x+half+1, y+dy+1, tone)


def medallion(p, key, tones):
    deep, body, light, foil = tones
    x, y = 190, 140
    disc(p, x+2, y+3, 46, deep)
    disc(p, x, y, 46, light)
    disc(p, x, y, 42, deep)
    disc(p, x, y, 39, body)
    oval(p, x, y, 37, 37, light)
    # Devices are cut as broad shapes so that the emblem survives mipmapping.
    if key == "fjordlight":
        p.polygon([(168,130),(190,114),(212,130)], foil)
        p.rect(175,131,205,153,deep)
        p.rect(181,133,199,150,foil)
        p.rect(169,154,211,160,foil)
    elif key == "harbor_meridian":
        disc(p,190,121,7,foil)
        disc(p,190,121,3,deep)
        p.rect(187,126,194,159,foil)
        p.rect(178,131,203,135,foil)
        path(p,[(168,141),(173,151),(190,161),(207,151),(212,141)],foil,4)
    elif key == "jade_terrace":
        # A carved bi disc with a square aperture.
        disc(p,x,y,22,foil)
        oval(p,x,y,18,18,body)
        p.rect(182,132,199,149,deep)
    elif key == "southern_arc":
        for i in range(8):
            a=i*pi/4
            p.line(round(x+17*cos(a)),round(y+17*sin(a)),round(x+24*cos(a)),round(y+24*sin(a)),foil,3)
        disc(p,x,y,13,foil)
    elif key == "fernreach":
        # A tightly coiled shoot balances a single broad leaf.
        pts=[]
        for i in range(110):
            a=i*pi/38
            r=2+i*.15
            pts.append((round(185+r*cos(a)),round(133+r*sin(a))))
        path(p,pts,foil,4)
        path(p,[(170,138),(175,149),(188,161),(192,164)],foil,4)
        p.polygon([(182,153),(191,137),(208,132),(202,148),(188,155)],foil)
    elif key == "cedar_parcel":
        path(p,[(171,160),(182,148),(193,135),(204,118)],foil,3)
        for dx,dy in [(0,0),(7,-9),(13,-17)]:
            bx,by=179+dx,150+dy
            p.polygon([(bx,by),(bx-8,by-7),(bx-9,by-18),(bx-2,by-13)],foil)
            p.polygon([(bx,by),(bx+7,by-8),(bx+18,by-8),(bx+10,by-1)],foil)
    elif key == "lakeward_cantonal":
        disc(p,x,y,22,foil)
        disc(p,x,y,12,deep)
        for ax,ay in [(0,-1),(1,0),(0,1),(-1,0)]:
            p.line(x+ax*14,y+ay*14,x+ax*20,y+ay*20,body,4)
    elif key == "newhaven":
        p.rect(166,125,215,156,foil)
        path(p,[(166,127),(190,145),(213,127)],deep,3)
        path(p,[(167,153),(180,142)],body,2)
        path(p,[(202,142),(212,153)],body,2)
    elif key == "alpine_vault":
        disc(p,179,133,13,foil)
        disc(p,179,133,6,deep)
        path(p,[(188,141),(206,159),(211,154)],foil,5)
        p.line(198,148,204,142,foil,4)
    elif key == "kintsugi_trust":
        p.polygon([(164,131),(216,131),(210,149),(199,157),(180,157),(170,149)],foil)
        p.rect(181,158,200,162,foil)
        path(p,[(187,131),(193,139),(188,144),(193,154)],deep,2)
    elif key == "mariner_crest":
        disc(p,x,y,23,foil)
        disc(p,x,y,17,deep)
        for dy in (-4,3,10):
            path(p,[(176,y+dy),(182,y+dy-2),(190,y+dy+1),(198,y+dy-2),(204,y+dy)],light,2)


def alternate_plate(p, key, c):
    deep, body, light, foil = c
    if key == "harbor_meridian":
        disc(p,216,105,16,light)
        for i,h in enumerate((14,25,19,37,22,45,30,20,53,36,26,14)):
            x=103+i*13
            y=157-h
            p.rect(x,y,x+11,158,deep)
            for wy in range(y+4,154,6):
                p.rect(x+3,wy,x+5,wy+2,foil)
                p.rect(x+7,wy,x+9,wy+2,light)
            for j in range(1,h//5):
                p.rect(x+(j%3),159+j*3,x+9-(j%4),160+j*3,body)
        p.line(97,159,254,159,light)
    elif key == "jade_terrace":
        for r in range(42,36,-1):
            oval(p,193,139,r,r,foil if r in (42,37) else body)
        for x,y,lean in [(183,166,-11),(203,175,8),(193,173,-1)]:
            p.line(x,y,x+lean,y-58,light,2)
            for j in range(1,4):
                bx=x+j*lean//4
                by=y-j*14
                side=1 if j%2 else -1
                p.polygon([(bx,by),(bx+6*side,by-9),(bx+17*side,by-13),(bx+10*side,by-3)],foil)
        p.line(144,183,242,183,light)
    elif key == "cedar_parcel":
        for j in range(4):
            p.line(102+j*6,157+j*6,159+j*4,145+j*5,light)
        # A folded airmail dart, with the valley fold cut in shadow.
        p.polygon([(143,135),(244,100),(190,169),(178,148)],foil)
        p.polygon([(178,148),(244,100),(184,154),(182,165)],deep)
        p.polygon([(184,154),(190,169),(244,100)],light)
        for j in range(8):
            x=144+j*13
            p.polygon([(x,187),(x+6,187),(x+11,181),(x+5,181)],body)
    elif key == "lakeward_cantonal":
        for k in range(12):
            pts=[]
            for j in range(121):
                a=j*pi/60
                r=1+.20*sin(3*a)+.13*cos(5*a)
                lateral=(10+3.7*k)*r*cos(a)
                vertical=(4+1.6*k)*r*sin(a)
                pts.append((round(188+lateral+.8*vertical),round(141-.56*lateral+vertical)))
            path(p,pts,deep if k==5 else light if k%3==0 else body)
        for x,y in [(169,153),(202,134),(222,117)]:
            disc(p,x,y,3,foil)
    elif key == "newhaven":
        for i in range(3):
            x,y=128+i*7,113+i*7
            p.rect(x,y,x+77,y+45,deep)
            p.rect(x+2,y+2,x+75,y+43,light)
            path(p,[(x+2,y+3),(x+38,y+27),(x+74,y+3)],deep,2)
        for r in (22,18):
            oval(p,216,128,r,r,foil)
        for j in range(5):
            path(p,[(x,round(143+j*5+2*sin((x-198)/6))) for x in range(195,254)],foil)
    elif key == "kintsugi_trust":
        outline=[(175,99),(207,99),(204,108),(201,112),(204,120),(218,133),
                 (225,147),(224,158),(215,169),(201,177),(178,176),(166,168),
                 (159,157),(158,145),(165,131),(178,120),(182,111)]
        p.polygon(outline,deep)
        p.polygon([(181,120),(172,138),(170,150),(176,165),(184,171),
                   (172,167),(164,156),(163,145),(168,134)],body)
        gold="#e8b961"
        for pts in [[(190,100),(187,117),(194,130),(188,145),(196,157),(192,173)],
                    [(194,130),(207,134),(216,130)],[(188,145),(176,150),(165,147)]]:
            path(p,pts,gold,2)
        p.rect(174,98,208,102,foil)
        p.rect(178,176,203,180,deep)
    elif key == "alpine_vault":
        x,y=192,140
        for i in range(6):
            a=i*pi/3-pi/2
            def point(radius, transverse=0):
                return (round(x+radius*cos(a)-transverse*sin(a)),
                        round(y+radius*sin(a)+transverse*cos(a)))
            path(p,[point(0),point(45)],foil,2)
            for step in (15,26,35):
                for side in (-1,1):
                    path(p,[point(step),point(step+8,side*8)],light,2)
        for r in (10,45):
            pts=[(round(x+r*cos(i*pi/3-pi/2)),round(y+r*sin(i*pi/3-pi/2))) for i in range(7)]
            path(p,pts,body)


ALTERNATES = {"harbor_meridian", "jade_terrace", "cedar_parcel", "lakeward_cantonal",
              "newhaven", "kintsugi_trust"}


def draw(p, key, network):
    variant = ("debit", "wayline", "orbit", "keystone").index(network.lower())
    base = PALETTES[key][variant]
    # Dark printing on light stock keeps the fine engraved lines legible.
    r, g, b, _ = color(base)
    dark_stock = (299*r + 587*g + 114*b) < 132000
    ink = FOILS[key] if dark_stock else "#243d48"
    tones = (mix(base, "#101820", .60), mix(base, ink, .30),
             mix(base, ink, .63), mix(base, ink, .95))
    if variant == 0:
        medallion(p, key, tones)
    elif (variant == 2 and key in ALTERNATES) or (variant == 3 and key == "alpine_vault"):
        alternate_plate(p, key, tones)
    else:
        PLATES[key](p, variant, tones)
