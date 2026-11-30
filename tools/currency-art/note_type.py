"""Original stroked capitals and numerals for currency artwork. SPDX-License-Identifier: CC0-1.0"""
import math
from functools import lru_cache

from art import lettering_width
from notes import blend


# Each stroke starts with a point. Subsequent pairs mark line endpoints;
# four coordinates describe a quadratic control point and endpoint.
GLYPHS = {
    'A': [[(0,10),(3,0),(6,10)], [(1,6.5),(5,6.5)]],
    'B': [[(0,10),(0,0),(3,0),(8,0,5,4),(4.5,5,1,5),(7,4.5,6,8),(5.5,10,3,10),(0,10)]],
    'C': [[(6,1),(4,-.5,2,0.5),(0,1.5,0,5),(0,11,4,10),(5,10,6,9)]],
    'D': [[(0,10),(0,0),(2,0),(6,0,6,5),(6,10,2,10),(0,10)]],
    'E': [[(6,0),(0,0),(0,10),(6,10)], [(0,5),(5,5)]],
    'F': [[(6,0),(0,0),(0,10)], [(0,5),(5,5)]],
    'G': [[(6,1),(4,-.5,2,.5),(0,1,0,5),(0,10,3,10),(5,10,6,9),(6,5.5),(3.5,5.5)]],
    'H': [[(0,0),(0,10)], [(6,0),(6,10)], [(0,5),(6,5)]],
    'I': [[(0,0),(6,0)], [(3,0),(3,10)], [(0,10),(6,10)]],
    'J': [[(6,0),(6,7),(6,10,3,10),(1,10,0,8)]],
    'K': [[(0,0),(0,10)], [(6,0),(0,6)], [(2.5,3.5),(6,10)]],
    'L': [[(0,0),(0,10),(6,10)]],
    'M': [[(0,10),(0,0),(3,6),(6,0),(6,10)]],
    'N': [[(0,10),(0,0),(6,10),(6,0)]],
    'O': [[(3,0),(6,0,6,5),(6,10,3,10),(0,10,0,5),(0,0,3,0)]],
    'P': [[(0,10),(0,0),(3,0),(6,0,6,3),(6,5.5,3,5.5),(0,5.5)]],
    'Q': [[(3,0),(6,0,6,5),(6,9,3,9),(0,9,0,5),(0,0,3,0)], [(3.5,6.5),(6,10)]],
    'R': [[(0,10),(0,0),(3,0),(6,0,6,3),(6,5.5,3,5.5),(0,5.5)], [(3,5.5),(6,10)]],
    'S': [[(6,1),(4,-.5,2,.3),(-2,2.5,2,4.5),(3,5),(8,7,5,9.5),(3,11,0,9)]],
    'T': [[(0,0),(6,0)], [(3,0),(3,10)]],
    'U': [[(0,0),(0,7),(0,10,3,10),(6,10,6,7),(6,0)]],
    'V': [[(0,0),(3,10),(6,0)]],
    'W': [[(0,0),(1.5,10),(3,4),(4.5,10),(6,0)]],
    'X': [[(0,0),(6,10)], [(6,0),(0,10)]],
    'Y': [[(0,0),(3,5),(6,0)], [(3,5),(3,10)]],
    'Z': [[(0,0),(6,0),(0,10),(6,10)]],
    '0': [[(3,0),(6,0,6,5),(6,10,3,10),(0,10,0,5),(0,0,3,0)]],
    '1': [[(0,2),(3.6,0),(3.6,10)], [(0.5,10),(6,10)]],
    '2': [[(0,2),(1,0,3,0),(6,0,6,2.5),(6,4.5,4,6),(0,10),(6,10)]],
    '5': [[(6,0),(1,0),(.5,4.5),(6,2.5,6,6.8),(6,10,3,10),(1,10,0,9)]],
}


@lru_cache(None)
def glyph_mask(char, width, height):
    # Sample rounded strokes on a 4x grid, then average the ink coverage.
    factor = 4
    weight = max(1.05, height * .11)
    radius = weight * factor / 2
    w, h = width * factor, height * factor
    mask = bytearray(w * h)

    def point(x, y):
        return (radius + x / 6 * (w - 2 * radius),
                radius + y / 10 * (h - 2 * radius))

    for start, *segments in GLYPHS[char]:
        ax, ay = point(*start)
        for segment in segments:
            bx, by = point(*segment[-2:])
            if len(segment) == 4:
                cx, cy = point(*segment[:2])
                steps = math.ceil(math.hypot(cx-ax, cy-ay) + math.hypot(bx-cx, by-cy))
            else:
                cx, cy = (ax+bx)/2, (ay+by)/2
                steps = math.ceil(math.hypot(bx-ax, by-ay))
            for i in range(steps + 1):
                t = i / steps
                x = (1-t)**2 * ax + 2*t*(1-t)*cx + t*t*bx
                y = (1-t)**2 * ay + 2*t*(1-t)*cy + t*t*by
                for row in range(max(0, int(y-radius)), min(h, math.ceil(y+radius))):
                    for col in range(max(0, int(x-radius)), min(w, math.ceil(x+radius))):
                        if (col+.5-x)**2 + (row+.5-y)**2 <= radius**2:
                            mask[row*w+col] = 1
            ax, ay = bx, by
    return [(x, y, count / 16) for y in range(height) for x in range(width)
            if (count := sum(mask[(y*4+dy)*w+x*4+dx] for dy in range(4) for dx in range(4)))]


def lettering(paper, label, x, y, ink, scale, spacing, max_width=None, *, edge_contrast=1.0):
    width = lettering_width(label, scale, spacing)
    ratio = min(1, max_width / width) if max_width else 1
    cursor = 0
    for char in label:
        advance = lettering_width(char, scale)
        left = round(cursor * ratio)
        if char != ' ':
            glyph_width = round((cursor + advance) * ratio) - left
            for dx, dy, coverage in glyph_mask(char, glyph_width, scale * 7):
                coverage = min(1, max(0, .5 + (coverage - .5) * edge_contrast))
                px, py = x + left + dx, y + dy
                paper.pixel(px, py, blend(paper.p[py * paper.w + px], ink, coverage))
        cursor += advance + spacing
