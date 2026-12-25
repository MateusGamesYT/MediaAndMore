#!/usr/bin/env python3
"""Adds the app's own symbols to assets/icons.svg (the site's icon file).

    python3 i18n/icons.py <app>/app/src/main/res/drawable ic_tool_raw ic_calendar ...

Each Android vector drawable becomes a <symbol> named like it without "ic_" (tool_raw, calendar), in the
colour of the text around it. A symbol that is already there is replaced. Raise ICONS in i18n/build.py
afterwards: browsers keep the old file for a week.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

SPRITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'icons.svg')
A = '{http://schemas.android.com/apk/res/android}'


def colour(value):
    return 'none' if value is None or value.upper().startswith('#00') and len(value) == 9 else 'currentColor'


def shapes(node):
    out = ''
    for el in node:
        if el.tag == 'group':
            move = f'translate({el.get(A + "translateX", "0")} {el.get(A + "translateY", "0")})'
            size = f'scale({el.get(A + "scaleX", "1")} {el.get(A + "scaleY", "1")})'
            out += f'<g transform="{move} {size}">{shapes(el)}</g>'
        elif el.tag == 'path':
            at = f'd="{el.get(A + "pathData")}" fill="{colour(el.get(A + "fillColor"))}"'
            if el.get(A + 'strokeColor'):
                at += f' stroke="{colour(el.get(A + "strokeColor"))}" stroke-width="{el.get(A + "strokeWidth", "1")}"'
                for theirs, ours in (('strokeLineCap', 'stroke-linecap'), ('strokeLineJoin', 'stroke-linejoin')):
                    if el.get(A + theirs):
                        at += f' {ours}="{el.get(A + theirs)}"'
            out += f'<path {at}/>'
    return out


def main(folder, names):
    sprite = open(SPRITE, encoding='utf-8').read()
    for name in names:
        root = ET.parse(os.path.join(folder, name + '.xml')).getroot()
        sid = re.sub('^ic_', '', name)
        box = f'0 0 {float(root.get(A + "viewportWidth")):g} {float(root.get(A + "viewportHeight")):g}'
        symbol = f'<symbol id="{sid}" viewBox="{box}">{shapes(root)}</symbol>'
        sprite, n = re.subn(rf'<symbol id="{sid}" .*?</symbol>', lambda m: symbol, sprite, flags=re.S)
        if not n:
            sprite = sprite.replace('</svg>', symbol + '\n</svg>')
    open(SPRITE, 'w', encoding='utf-8').write(sprite)
    print(len(names), 'symbols')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
