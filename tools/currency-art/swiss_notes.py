"""Original Series 9-inspired Swiss note engravings. SPDX-License-Identifier: CC0-1.0"""
import math

from art import Canvas, lettering_width
from notes import blend
from note_type import lettering
from swiss_hands import hand


# Face length in millimetres, main and secondary inks, upper-right inscription.
SERIES = {
    10: (123, '#DEAE37', '#AD745E', 'ZEHN FRANKEN'),
    20: (130, '#D56064', '#96688C', 'VINGT FRANCS'),
    50: (137, '#5CA16C', '#CBA85D', 'CINQUANTA FRANCHI'),
    100: (144, '#5895BD', '#8C8EB8', 'CENT FRANCS'),
    200: (151, '#A77B58', '#D1A27B', 'ZWEIHUNDERT FRANKEN'),
    1000: (158, '#9679AD', '#8498B2', 'MILLE FRANCS'),
}

# Simplified coasts in longitude/latitude. Rotate the same globe on each note.
COASTS = (
    [(-168,65),(-138,70),(-110,74),(-90,66),(-63,61),(-53,49),(-79,31),(-83,23),(-98,20),(-82,9),(-99,16),(-118,31),(-127,49)],
    [(-81,12),(-67,11),(-48,0),(-35,-7),(-48,-27),(-67,-54),(-75,-42),(-70,-18),(-81,-5)],
    [(-54,59),(-44,61),(-19,80),(-46,83),(-65,76)],
    [(-17,15),(-14,30),(0,37),(29,31),(43,13),(51,11),(42,-12),(31,-34),(19,-34),(10,-10),(7,4),(-8,5)],
    [(-10,36),(-9,44),(4,49),(7,57),(24,71),(40,65),(70,73),(116,72),(170,64),(179,52),(142,48),(132,34),(118,23),(108,11),(100,4),(92,21),(77,8),(68,24),(58,25),(50,15),(37,29),(31,40),(24,35),(12,44)],
    [(112,-22),(119,-17),(131,-12),(138,-16),(143,-11),(154,-28),(147,-39),(132,-32),(116,-35)],
)


def globe(paper, cx, cy, radius, index, base, accent):
    atlas = Canvas(360, 180)
    for coast in COASTS:
        atlas.polygon([(lon+180, 90-lat) for lon, lat in coast], '#FFFFFF')
    for y in range(-radius, radius+1):
        for x in range(-radius, radius+1):
            nx, ny = x/radius, -y/radius
            depth = 1 - nx*nx - ny*ny
            if depth < 0:
                continue
            nz = math.sqrt(depth)
            lat = math.degrees(math.asin(.94*ny + .34*nz))
            lon = math.degrees(math.atan2(nx, .94*nz - .34*ny)) + 10 + 45*index
            land = atlas.p[int(90-lat)*360 + int((lon+180) % 360)][3]
            pigment = blend(base, '#213B48', .56) if land else blend(accent, '#E3DBB8', .35)
            pigment = blend(pigment, '#232F3C', .42*(1-nz))
            if (lon + 2*index*math.sin(math.radians(lat*3))) % 24 < 2.7 or lat % 20 < 2:
                pigment = blend(pigment, '#FFF3BE', .52)
            paper.pixel(cx+x, cy+y, pigment)


def collision_display():
    """An original end-on event display with curved tracks and calorimeter towers."""
    plate = Canvas(92, 96)
    cx, cy = 43, 48

    def point(angle, radius):
        return (round(cx + radius * math.cos(angle)),
                round(cy + radius * (.90 * math.sin(angle) - .24 * math.cos(angle))))

    # Fine detector layers remain visible through gaps in the energy deposits.
    for radius in (27, 29, 34, 36):
        points = [point(i * math.tau / 80, radius) for i in range(81)]
        for start, end in zip(points, points[1:]):
            plate.line(*start, *end, '#A69768')
    for i in range(37):
        angle = math.tau * i / 37
        reach = 20 + (i * 19) % 24
        bend = .12 + .42 * math.sin(i * 3.71)
        path = [point(angle + bend * step / 10, reach * step / 10) for step in range(11)]
        ink = ('#6C814D', '#C5D199', '#F6EBC6')[i % 3]
        for start, end in zip(path, path[1:]):
            plate.line(*start, *end, ink)

    # Each hit is an open sector of the cylinder, with a shaded side and a lit cap.
    for i in range(31):
        if i % 7 in (1, 4):
            continue
        a = i * math.tau / 31
        b = a + .13
        inner = 18 + (i * 7) % 13
        outer = inner + 4 + (i * 13) % 12
        depth = 3 + i % 4
        left, right = point(a, outer), point(b, outer)
        near = (left[0] - 2, left[1] + depth)
        far = (right[0] - 2, right[1] + depth)
        teal = i % 5 in (0, 2)
        plate.polygon([point(a, inner), left, right, point(b, inner)],
                      '#3E9894' if teal else '#93A754')
        plate.polygon([left, right, far, near], '#287578' if teal else '#657E41')
        plate.line(*point(a, inner), *left, '#8BC4AE' if teal else '#CDCF87')
    for length, angle in ((10,.2),(8,1.6),(12,3.8),(9,5.2)):
        plate.line(cx,cy,*point(angle,length),'#F5EEC5')
    plate.rect(cx-1,cy-1,cx+2,cy+2,'#FFF5CE')
    return plate


def swiss_note(value):
    length, base, accent, words = SERIES[value]
    index = tuple(SERIES).index(value)
    width, height = 108, round(length * 108/70)
    paper = Canvas(width, height)
    foot = height - 48
    ink = blend(base, '#15202B', .82)
    pale = blend(base, '#FFF7DA', .8)
    # Interlocking panels, with a different engraved field for each theme.
    for y in range(height):
        for x in range(width):
            if y >= foot:
                tone = blend(pale, '#F2E9E2', .52)
            elif x < 41:
                tone = blend(base, accent, .17 + .5*y/foot)
            else:
                tone = blend(accent, pale, .4 + .35*math.sin(y/foot*math.pi))
            dx, dy = x-69, y-42
            if value == 10:
                phase = math.hypot(dx, dy)
            elif value == 20:
                phase = abs((x % 34)-17) + abs((y % 48)-24)
            elif value == 50:
                phase = y + 8*math.sin(x/18 + y/35)
            elif value == 100:
                phase = math.hypot(dx*.8, dy) + 4*math.sin(y/9)
            elif value == 200:
                phase = x*.4 + y + 8*math.sin(x/21)
            else:
                phase = min((x + y) % 24, (x - y) % 24)
            if y < foot and int(phase) % 8 == 0:
                tone = blend(tone, pale, .4)
            paper.pixel(x, y, tone)
    # Swiss cross, fine edge marks and an opaque reflective foil band.
    paper.rect(13, 12, 18, 27, ink)
    paper.rect(8, 17, 23, 22, ink)
    lettering(paper, words, 43, 8, ink, 1, 1, max_width=61, edge_contrast=1.45)
    for row in range(3):
        for tick in range(index+1):
            y = 33 + row*31 + tick*2
            paper.line(0,y,3,y,ink)
            paper.line(width-4,y,width-1,y,ink)
    for y in range(foot-20, foot):
        for x in range(6, width-3):
            shine = .5 + .5*math.cos(x/13 + (y-foot)/18)
            tone = blend(blend(base, '#648A8F', .6), blend(accent, '#EDDAAD', .65), shine)
            paper.pixel(x,y,tone)
    # A fine ridge engraving breaks up the reflective foil.
    for offset in (0, 3, 6):
        ridge = [(6,foot-9+offset),(15,foot-12+offset),(22,foot-10+offset),
                 (32,foot-17+offset),(37,foot-13+offset),(44,foot-15+offset),
                 (52,foot-10+offset),(58,foot-12+offset),(68,foot-7+offset)]
        for start, end in zip(ridge, ridge[1:]):
            paper.line(*start, *end, blend(base, pale, .64))
    globe(paper, 77, foot-35, 25, index, base, accent)
    if value == 200:
        paper.blit(collision_display(), 7, 29)
    else:
        paper.blit(hand(value, ink, blend(base, '#A68B77', .35), pale), 0, round(foot * .22))
    amount = str(value)
    lettering(paper, amount, 104-lettering_width(amount,1,1), foot-10,
              ink, 1, 1, edge_contrast=1.45)
    lettering(paper, amount, 5, foot+2, ink, 3, 3, edge_contrast=1.45)
    for i in range(12):
        x, y = 79+(i%4)*5+(i//4)%2*2, foot+7+i//4*5
        paper.rect(x,y,x+2,y+2,base)
    lettering(paper, 'SCHWEIZERISCHE NATIONALBANK', 5, height-20, ink, 1, 1,
              max_width=98, edge_contrast=1.45)
    lettering(paper, 'BANCA NAZIUNALA SVIZRA', 5, height-10, ink, 1, 1,
              max_width=98, edge_contrast=1.45)
    sprite = Canvas(256, 256)
    sprite.blit(paper, (256-width)//2, (256-height)//2)
    return sprite
