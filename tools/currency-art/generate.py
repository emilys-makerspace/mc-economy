#!/usr/bin/env python3
"""Generate cash sprites, their item models and review sheets. SPDX-License-Identifier: CC0-1.0"""
from pathlib import Path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / 'banking-assets'))
from art import ASSETS, Canvas, PAPER
from canadian_coins import canadian_coin
from canadian_notes import canadian_note
from coins import DENOMINATIONS, coin
from notes import PALETTES, note


def save_item(key, sprite):
    sprite.save(ASSETS / 'textures/item' / (key + '.png'))
    model = {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'economy:item/' + key}}
    if any(0 < pixel[3] < 255 for pixel in sprite.p):
        model.update(parent='neoforge:item/default', loader='neoforge:item_layers',
                     render_types={'minecraft:translucent': [0]})
    if key == 'cad_bill_10_horizontal':
        model['overrides'] = [{'predicate': {'economy:four_portraits': 1},
                               'model': 'economy:item/cad_bill_10_horizontal_four_portraits'}]
    (ASSETS / 'models/item' / (key + '.json')).write_text(json.dumps(model, indent=2) + '\n')


def catalog_rows(currency):
    for code in sorted(PALETTES):
        if currency and code != currency:
            continue
        for horizontal in ([False, True] if code == 'cad' else [False]):
            suffix = '_horizontal' if horizontal else ''
            items = [
                (f'{code}_bill_{value}{suffix}', canadian_note(value, horizontal) if code == 'cad' else note(code, value))
                for value in sorted(PALETTES[code])]
            if horizontal:
                items.insert(2, ('cad_bill_10_horizontal_four_portraits', canadian_note(10, True, True)))
            yield code.upper() + (' H' if horizontal else ''), 'notes', items
        yield code.upper(), 'coins', [
            (f'{code}_coin_{value}', canadian_coin(value) if code == 'cad' else coin(code, value))
            for value in sorted(DENOMINATIONS[code])]


def preview(rows, path):
    # Composite the actual sprite alpha over alternating light and dark tiles.
    width = 56 + max(sum(sprite.w + 4 for _, sprite in items) for _, items in rows)
    height = sum(max(sprite.h for _, sprite in items) + 6 for _, items in rows)
    sheet = Canvas(width, height, '#26323B')
    top = 0
    for label, items in rows:
        sheet.lettering(label, 5, top + 29, PAPER)
        left = 54
        for _, sprite in items:
            for y in range(sprite.h):
                for x in range(sprite.w):
                    pixel = sprite.p[y * sprite.w + x]
                    alpha = pixel[3]
                    if alpha != 255:
                        bg = (155, 158, 151, 255) if (x // 16 + y // 16) % 2 else (94, 98, 98, 255)
                        if alpha == 0:
                            pixel = bg
                        else:
                            rgb = tuple((v * alpha + base * (255 - alpha) + 127) // 255
                                        for v, base in zip(pixel[:3], bg[:3]))
                            pixel = rgb + (255,)
                    sheet.pixel(left + x, top + 3 + y, pixel)
            left += sprite.w + 4
        top += max(sprite.h for _, sprite in items) + 6
    sheet.save(path)


def generate(currency=None):
    rows = {'notes': [], 'coins': []}
    for label, kind, items in catalog_rows(currency):
        for key, sprite in items:
            save_item(key, sprite)
        rows[kind].append((label, items))
    if currency in (None, 'cad'):
        cad_rows = [(label, items) for entries in rows.values() for label, items in entries
                    if label.startswith('CAD')]
        preview(cad_rows, HERE / 'canadian.png')
    if currency is None:
        for kind, entries in rows.items():
            preview(entries, HERE / (kind + '.png'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--currency', choices=sorted(PALETTES))
    generate(parser.parse_args().currency)
