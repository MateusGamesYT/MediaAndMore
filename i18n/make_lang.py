#!/usr/bin/env python3
"""Makes i18n/<code>.json for one language from two sources:

  - the app's own translations (MedianMore1, app/src/main/assets/i18n/<file>.txt), for the names and
    short descriptions of the tools, so the site uses the same words as the app;
  - i18n/src/<code>.json, the website's own words in that language. "{Tool name}" in it is replaced by the
    app's name for that tool, and a screen given as null takes the app's words.

    python3 i18n/make_lang.py pt /path/to/pt-BR.txt
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def catalog(path):
    words, block = {}, []
    for line in open(path, encoding='utf-8').read().split('\n') + ['']:
        if line.strip() == '':
            en = [l[2:] for l in block if l.startswith('< ')]
            tr = [l[2:] for l in block if l.startswith('> ')]
            if en and tr:
                words.setdefault(en[0], tr[0])
            block = []
        elif not line.startswith('#'):
            block.append(line)
    return words


def main(code, cat_path):
    en = json.load(open(os.path.join(HERE, 'en.json'), encoding='utf-8'))
    src = json.load(open(os.path.join(HERE, 'src', code + '.json'), encoding='utf-8'))
    app = catalog(cat_path)
    stop = src.get('_stop', '.')

    def look(text):
        if text in app:
            return app[text]
        if text.endswith('.') and text[:-1] in app:
            return app[text[:-1]] + stop
        raise KeyError(f'{code}: the app has no translation of {text!r}; add it to i18n/src/{code}.json')

    def fill(text):
        return re.sub(r'\{([A-Z][^{}]*)\}', lambda m: look(m.group(1)), text)

    out = json.loads(json.dumps(src))
    out.pop('_stop', None)
    ex = out['explore']
    ex['tabs'] = [look(t) for t in en['explore']['tabs']]
    ex['groups'] = [ex['groups'][0]] + [look(g) for g in en['explore']['groups'][1:]]
    screens = {}
    for key, (title, desc) in en['explore']['screens'].items():
        mine = src['explore']['screens'].get(key) or [None, None]
        screens[key] = [fill(mine[0]) if mine[0] else look(title), fill(mine[1]) if mine[1] else look(desc)]
    ex['screens'] = screens
    cats = []
    for c in en['tools']['cats']:
        cat = {'name': look(c['name']), 'sub': look(c['sub']), 'items': [[look(n), look(d)] for n, d in c['items']]}
        if c.get('text'):
            cat['text'] = src['tools']['stackText']
        cats.append(cat)
    out['tools'] = {'summary': src['tools']['summary'], **{k: look(en['tools'][k]) for k in ('search', 'clear', 'none')}, 'cats': cats}
    ex['close'] = look(en['explore']['close'])
    for k in ('features', 'hero', 'meta'):
        out[k] = json.loads(fill(json.dumps(out[k], ensure_ascii=False)))
    missing = [k for k in en if k not in out]
    if missing:
        raise SystemExit(f'{code}: missing {missing}')
    with open(os.path.join(HERE, code + '.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('made', code)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
