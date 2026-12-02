"""Crownstone engraved card faces. Original pixel artwork, CC0-1.0."""
from pathlib import Path
import math
from art import Canvas, color, mark

# Original pen skeletons on a ten-unit baseline grid. Separate paths form the
# bowls and crossbars; lower-case letters keep their ascenders and descenders.
GLYPHS = {
    'C':'80 60 30 12 04 07 19 3a 6a 89', 'B':'0a 00 50 71 72 64 45 05 / 45 76 87 89 6a 0a',
    'r':'06 0a / 08 25 45', 'o':'35 55 76 79 5a 2a 09 07 25 35',
    'w':'05 2a 45 6a 85', 'n':'05 0a / 07 25 55 66 6a',
    's':'65 35 16 17 58 69 5a 2a 09','t':'22 29 3a 5a / 05 55',
    'e':'07 67 56 45 25 07 09 2a 5a 69','a':'15 45 66 6a / 67 37 18 19 2a 4a 69',
    'k':'00 0a / 65 08 6a','W':'00 2a 50 8a a0','y':'05 38 45 / 75 3b 2c 0c',
    'l':'10 19 2a','i':'15 1a / 12 13','O':'30 60 82 88 6a 3a 18 12 30',
    'b':'00 0a / 07 25 55 76 79 5a 2a 09',' ':'',
}


def lettering(p, text, x, y, scale, ink):
    # Taller bowls and open tracking keep the mixed-case wordmark legible at native scale.
    for ch in text:
        width = 3
        for stroke in GLYPHS[ch].split(' / '):
            points = [(int(a, 16), int(b, 16)) for a, b in stroke.split()]
            if not points:
                continue
            width = max(width, max(a for a, _ in points))
            pen = []
            for a, b in points:
                height = b * 0.68 if b <= 5 else 3.4 + (b - 5) * 1.32
                pen.append((round(x + a * scale * 0.9), round(y + height * scale)))
            for (x1, y1), (x2, y2) in zip(pen, pen[1:]):
                p.line(x1, y1, x2, y2, ink)
                if abs(y2 - y1) > abs(x2 - x1):
                    p.line(x1 + 1, y1, x2 + 1, y2, ink)
        x += (width * 0.9 + 3.1) * scale


def crown_device(scale):
    # Work in eighths of a texel so the crown's curved shoulders and small
    # details get partial edge coverage when printed on the card face.
    mask = Canvas(25 * scale, 26 * scale)
    white = '#ffffff'
    outline = [(1, 5)]

    def curve(control, end):
        x, y = outline[-1]
        for step in range(1, 17):
            t = step / 16
            u = 1 - t
            outline.append((u*u*x + 2*u*t*control[0] + t*t*end[0],
                            u*u*y + 2*u*t*control[1] + t*t*end[1]))

    curve((9, 16), (12, 2))
    curve((15, 16), (23, 5))
    curve((21, 11), (20, 16))
    curve((12, 13), (4, 16))
    curve((3, 11), (1, 5))
    mask.polygon([(round(x*scale), round(y*scale)) for x, y in outline], white)
    mask.polygon([(x*scale, y*scale) for x, y in
                  [(4,18), (12,16), (20,18), (12,23)]], white)

    return mask


def brand(p, ink):
    scale = 8
    mask = crown_device(scale)
    pigment = color(ink)
    for y in range(mask.h // scale):
        for x in range(mask.w // scale):
            count = sum(mask.p[(y*scale+j)*mask.w+x*scale+i][3] != 0
                        for j in range(scale) for i in range(scale))
            if count:
                at = (54+y)*p.w + 12+x
                coverage = count / (scale*scale)
                base = p.p[at]
                p.p[at] = tuple(round(a+(b-a)*coverage) for a,b in zip(base, pigment))


    # Fixed-size typeset plate keeps the wordmark identical on every build host.
    plate = Path(__file__).parent / 'sources/wordmarks/crownstone.pgm'
    _, dimensions, _, coverage = plate.read_bytes().split(b'\n', 3)
    width, height = map(int, dimensions.split())
    for y in range(height):
        for x in range(width):
            alpha = coverage[y * width + x] / 255
            if alpha:
                at = (56 + y) * p.w + 42 + x
                p.p[at] = tuple(round(bg + (fg - bg) * alpha)
                                for bg, fg in zip(p.p[at], pigment))


def crown(p):
    for i in range(21):
        for j in range(720):
            a=j*math.pi/360
            r=43+i*.9+4*math.cos(a*12+i*.18)
            p.pixel(round(187+r*math.cos(a)),round(132+r*math.sin(a)), '#33779a' if i%4 else '#5292ac')
    pts=[(147,116),(168,130),(171,108),(183,124),(190,99),(200,124),(212,107),(212,131),(229,117),(217,145),(160,145)]
    p.polygon(pts,'#efc761')
    p.polygon([(148,117),(168,130),(160,142)],'#b78037')
    p.polygon([(190,100),(200,124),(190,134)],'#ffe8a1')
    p.polygon([(190,135),(199,142),(190,148),(181,142)],'#a57b37')
    p.rect(160,148,218,153,'#ffdf88')
    p.polygon([(161,155),(217,155),(190,171)],'#bf944e')
    p.polygon([(161,155),(190,155),(190,170)],'#edc975')


def mountains(p):
    ranges=[([(0,140),(41,123),(71,130),(118,100),(129,109),(151,87),(161,99),(180,72),(198,97),(208,89),(255,119)],'#b49878'),
            ([(0,154),(72,151),(98,141),(116,143),(155,118),(173,129),(206,89),(225,114),(255,101)],'#886f65'),
            ([(0,175),(72,160),(109,164),(151,143),(173,149),(206,132),(224,135),(255,116)],'#4b5460')]
    for ridge,ink in ranges:
        p.polygon(ridge+[(255,211),(0,211)],ink)
        for (x,y),(xx,yy) in zip(ridge,ridge[1:]):
            if yy<y:
                p.polygon([(x,y),(xx,yy),(xx-5,yy+12),(xx-9,yy+9)],'#edd9ac')
    for j in range(8):
        for x in range(116 + j * 4, 256):
            y=round(193+j*3-.0011*x*x+4*math.sin(x/30+j*.25))
            p.pixel(x,y,'#84817a')
    p.polygon([(194,84),(221,68),(215,80),(209,76)],'#ffffdb')


def orbital(p):
    for y in range(50,206):
        for x in range(66,256):
            dx,dy=x-207,y-136
            r=math.hypot(dx,dy)
            if r<57:
                light=(dx*.42-dy*.9+54)/110
                cols=['#0a2334','#103a4a','#155561','#207677','#329489','#68ad95']
                p.pixel(x,y,cols[max(0,min(5,int(light*6)))])
            if r<56 and (int(dy+8*math.sin(dx/32+dy/41))%13==0):
                p.pixel(x,y,'#26595f')
    for i in range(7):
        for j in range(720):
            a=j*math.pi/360
            u=(91+i)*math.cos(a);v=(18+i)*math.sin(a)
            x=207+u*.91+v*.42;y=136-u*.42+v*.91
            if math.sin(a)>0 or math.hypot(x-207,y-136)>57:
                p.pixel(round(x),round(y),['#388d96','#86d3c8','#b2e4cb'][i%3])
    for x,y in [(122,102),(153,86),(224,65),(238,79),(112,156),(145,175)]:
        p.line(x-2,y,x+2,y,'#8dbdc1');p.line(x,y-2,x,y+2,'#8dbdc1')


def face(network):
    p=Canvas(256,256)
    palettes={None:['#10365e','#123e72','#184984','#1d5492','#265f9e'],
              'wayline':['#c4ae8d','#d5bd98','#dec8a5','#e8d6b4','#f0e2c4'],
              'orbit':['#0b1727','#101e30','#132638','#182d40','#21364a']}
    shades=palettes[network]
    for y in range(47,209):
        for x in range(256):
            tone=(255-x)*.45+(209-y)*.85
            p.pixel(x,y,shades[min(4,int((tone+((x%2)^(y%2))*4)/52))])
    if network=='wayline': mountains(p)
    elif network=='orbit': orbital(p)
    else: crown(p)
    ink='#3b3940' if network=='wayline' else '#f3e8ce'
    brand(p, ink)
    p.rect(17,114,45,134,'#8e744a');p.rect(18,115,44,133,'#dbc794')
    for x in [24,37]: p.line(x,115,x,132,'#8e744a')
    for y in [120,127]: p.line(18,y,44,y,'#8e744a')
    p.rect(24,120,38,128,'#b79967');p.rect(25,121,37,127,'#ecd7a2')
    if network:
        p.blit(mark(network,'#f5e9cd'),15,178,20,20)
        lettering(p,network.title(),40,180,1.45,'#f5e9cd')
    else:
        p.line(16,184,82,184,'#9fae9a')
        p.lettering('CAD',16,189,'#e3d3a7')
    for y in range(256):
        for x in range(256):
            dx=max(8-x,0,x-247);dy=max(55-y,0,y-200)
            if dy*dy+dx*dx>64: p.p[y*256+x]=(0,0,0,0)
    return p
