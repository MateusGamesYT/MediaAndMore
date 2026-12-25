#!/usr/bin/env python3
"""Builds the home page, the 404 page and the translated policies in every language the app supports.

    python3 i18n/build.py

Reads i18n/site.json (what is the same in every language) and i18n/<code>.json (the words), and
writes index.html and 404.html for English, and <code>/index.html, <code>/404.html, <code>/privacy.html,
<code>/website-privacy.html and <code>/terms.html for the others (from i18n/docs/). The English privacy.html,
website-privacy.html and terms.html are hand-written.
Edit the JSON files, not the generated pages. See README.md, "Languages".
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, 'i18n')
# Testers join this Google Group (the closed test's tester list), then opt in on Play once the test is live.
FORM = 'https://groups.google.com/g/mediamore-closed-testing'
PLAY_TEST = 'https://play.google.com/apps/testing/com.mateusgsm.mediaandmore1'
# False while Google reviews the closed test: both sign-up buttons are then disabled and read join.soonButton,
# and the line under the bottom one is join.soonText, instead of opening the group and linking to the Play
# opt-in page (join.after, join.afterLink).
# Set to True once Google approves the test, then run this script again.
TEST_OPEN = True
CSS = '/assets/style.css?v=17'
ICONS = '/assets/icons.svg?v=2'  # raise it when a symbol changes (i18n/icons.py)
# What every page loads: the two fonts (Sofia Sans, Open Font License; Cyrillic only when a page needs it), and the
# colour of the browser's bar.
LOOK = f'''<meta name="theme-color" content="#251C70">
<link rel="icon" href="/assets/img/favicon-48.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="preload" href="/assets/fonts/SofiaSansExtraCondensed-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/SofiaSans-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{CSS}">'''
SITE_JS = '<script src="/assets/site.js?v=5" defer></script>'
# Raise it when pictures in assets/screens/ change under the same name (browsers keep them for a week).
SHOTS = '4'
SITE_URL = 'https://mediaandmore.mateusgsmdev.workers.dev'
# Cloudflare Web Analytics: counts visits, pages and countries without cookies. Also in privacy.html,
# terms.html and credits.html.
BEACON = ('<script defer src="https://static.cloudflareinsights.com/beacon.min.js" '
          'data-cf-beacon=\'{"token": "b642768c2a3b4302b341dcaefe886ded"}\'></script>')

site = json.load(open(os.path.join(HERE, 'site.json'), encoding='utf-8'))
LANGS = site['languages']  # [code, html lang, name, folder]
EN = json.load(open(os.path.join(HERE, 'en.json'), encoding='utf-8'))
# privacy: the app's policy (Google Play and the app link to /privacy); website-privacy: the website's own.
DOCS = ('privacy', 'website-privacy', 'terms')
# The translated policies: i18n/docs/<code>/<doc>.html (the article, from its h1) and i18n/docs/meta.json.
DOC_META = json.load(open(os.path.join(HERE, 'docs', 'meta.json'), encoding='utf-8'))
# The open-source licences page (/licenses): the list in i18n/licenses.json, its words in i18n/licenses-i18n.json,
# the licence texts in /license-texts/ (served as they are, too). See README.md.
LICENSES = json.load(open(os.path.join(HERE, 'licenses.json'), encoding='utf-8'))
LIC_I18N = json.load(open(os.path.join(HERE, 'licenses-i18n.json'), encoding='utf-8'))
LIC_TEXTS = os.path.join(ROOT, 'license-texts')
LIC_INLINE_MAX = 100_000  # longer licence texts are linked as a file, not put in the page


def e(text):
    return html.escape(text, quote=True)


def load(code):
    return json.load(open(os.path.join(HERE, code + '.json'), encoding='utf-8'))


def home_url(folder):
    return '/' + (folder + '/' if folder else '')


def doc_url(folder, doc):
    return home_url(folder) + doc + '.html'


def lang_menu(cur_code, page):
    """A plain menu of links, so it works without scripts. page is '' for home, or 'privacy' or 'terms'
    for the same policy in each language."""
    items = []
    for code, hl, name, folder in LANGS:
        cur = ' aria-current="true"' if code == cur_code else ''
        href = doc_url(folder, page) if page in DOCS + ('licenses',) else home_url(folder)
        items.append(f'<li><a href="{href}" hreflang="{hl}" lang="{hl}" data-lang="{code}"{cur}>{e(name)}</a></li>')
    return '\n'.join(items)


def alternates():
    out = [f'<link rel="alternate" hreflang="{hl}" href="{SITE_URL}{home_url(folder)}">' for code, hl, name, folder in LANGS]
    out.append(f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/">')
    return '\n'.join(out)


def icon(name):
    return f'<svg class="i" aria-hidden="true"><use href="{ICONS}#{name}"/></svg>'


def header(t, code, home=True, doc='', menu=True):
    """The bar at the top of every page. menu=False: a page that is in English only (the photo credits)."""
    u, tabs = t['ui'], t['explore']['tabs']
    cur = [l for l in LANGS if l[0] == code][0]
    here = home_url(cur[3])
    at = '' if home else here
    privacy_cur = ' aria-current="page"' if doc == 'privacy' else ''
    langs = f'''
      <details class="lang">
        <summary>{icon('globe')}<span class="sr">{e(u['language'])}: </span><span>{code.upper()}</span></summary>
        <ul>
{lang_menu(code, doc)}
        </ul>
      </details>''' if menu else ''
    return f'''<header class="site-head">
  <div class="wrap">
    <a class="brand" href="{here}"><img src="/assets/img/icon-192.png" alt="" width="36" height="36"><span>Media&amp;More!</span></a>
    <nav aria-label="{e(u['navMain'])}">
      <a class="wide" href="{at}#tools">{e(tabs[0])}</a>
      <a class="wide" href="{at}#screens">{e(u['navScreens'])}</a>
      <a class="mid" href="{doc_url(cur[3], 'privacy')}"{privacy_cur}>{e(u['navPrivacy'])}</a>{langs}
      <!-- Google Play: the app isn't published yet. When it is, turn each "soon" badge into a link to
           https://play.google.com/store/apps/details?id=com.mateusgsm.mediaandmore1 (see README.md). -->
      <span class="soon">{e(u['soon'])}</span>
    </nav>
  </div>
</header>'''


# The pictures that go with the texts in "features" (i18n/<code>.json), in the same order: where it goes (a category
# of tools or a part of the app), the file, its width and height, dark or light behind it, and what names it: one of
# the screens or a tool.
FEATURES = [
    ('gallery', 'feature-gallery-search', 618, 1089, '', 'gallery-search-describe'),
    ('chat', 'feature-chat', 530, 934, '', 'chat'),
    ('planner', None, 0, 0, '', ''),  # the calendar, the first of the Planner's own screens
    ('edit', 'feature-video-editor', 530, 934, 'dark', 'video-editor'),
    ('privacy', 'feature-blur-face', 530, 934, 'dark', 'Blur & pixelate'),
]
# The other parts of the app, after the tools: the part, its symbol, and the screen whose words introduce it
# when no text in "features" does.
PARTS = [('gallery', 'gallery', None), ('chat', 'chat', None), ('planner', 'calendar', None),
         ('files', 'folder', 'reader'), ('phone', 'phone', 'phone'), ('home', 'settings', 'home')]


def tool_id(english):
    """The address of a tool on the page (#tool-photo-editor): the same in every language."""
    return 'tool-' + re.sub(r'[^a-z0-9]+', '-', english.lower()).strip('-')


def feature_of(t, place):
    for f, item in zip(FEATURES, t['features']['items']):
        if f[0] == place:
            return f, item
    return None, None


def shot_link(shot, title, desc, w=618, h=1372, bg='', credit='', href=''):
    """One screen: a link to the picture, which assets/explorer.js opens in the viewer."""
    at = [f'href="/assets/screens/{shot}.webp?v={SHOTS}"', f'data-shot="{shot}"', f'data-title="{e(title)}"', f'data-desc="{e(desc)}"']
    if credit:
        at.append(f'data-credit="{e(credit)}"')
    if href:
        at.append(f'data-credit-href="/credits.html#{href}"')
    if bg:
        at.append(f'data-bg="{bg}"')
    star = '<span aria-hidden="true">*</span>' if href == 'people' else ''  # see the note in the footer
    size = '' if h >= 1372 else f' style="--r:{w}/{h}"'
    return (f'<li class="shot"{size}><a {" ".join(at)}><span class="pic"><img src="/assets/screens/{shot}.webp?v={SHOTS}" alt="" '
            f'loading="lazy" decoding="async"></span><b>{e(title)}{star}</b> <span class="what">{e(desc)}</span></a></li>')


def strip(t, code, group, label):
    """A row of real screens to swipe through: everything in site.json's list with this group."""
    x = t['explore']
    screens = [s for s in site['screens'] if s['group'] == group]
    own = site['homeShot'].get(code)  # a few languages have a home screen of their own: it goes first
    screens.sort(key=lambda s: s['shot'] != own)
    items = []
    f, item = feature_of(t, group)
    if f and f[1]:
        name = x['screens'][f[5]][0] if f[5] in x['screens'] else [n for english, n, *_ in all_tools(t) if english == f[5]][0]
        items.append(shot_link(f[1], name, item['alt'], f[2], f[3], f[4]))
    for s in screens:
        title, desc = x['screens'][s['shot']]
        size = {'w': 530, 'h': 934} if s.get('bg') == 'black' else {}
        items.append(shot_link(s['shot'], title, desc, bg=s.get('bg', ''), credit=t['credits'][s['credit']] if s.get('credit') else '',
                               href=s.get('href', ''), **size))
    return f'<ul class="strip" aria-label="{e(label)}">\n' + '\n'.join(items) + '\n</ul>'


def tool_item(english, name, desc, color):
    symbol = site['toolIcons'].get(english)
    if not symbol:
        print('no symbol for', english, 'in site.json (toolIcons): using the category\'s')
        symbol = [s[1] for s in site['sections'] if s[0] == color][0]
    shot = site['toolScreens'].get(english)
    label = f'<a href="/assets/screens/{shot}.webp?v={SHOTS}" data-open="{shot}">{e(name)}</a>' if shot else e(name)
    return (f'<li class="tool c-{color}" id="{tool_id(english)}"><span class="tile">{icon(symbol)}</span>'
            f'<div><b>{label}</b><p>{e(desc)}</p></div></li>')


def all_tools(t):
    """Every tool as (English name, name, description, category), the tool stack last."""
    out = []
    for (key, symbol, group), en, c in zip(site['sections'], EN['tools']['cats'], t['tools']['cats']):
        for (english, _), (name, desc) in zip(en['items'], c['items']):
            out.append((english, name, desc, key))
        if not c['items']:
            out.append((en['name'], c['name'], c['sub'], key))
    return out


def wall(t):
    """Every tool's own symbol from the app, in its category's colour. A shortcut for the eye and the finger: the
    same tools are listed as text right below, so screen readers and the Tab key skip it."""
    tiles = '\n'.join(f'<a class="tile c-{key}" href="#{tool_id(english)}" title="{e(name)}" tabindex="-1" style="--i:{i}">'
                      f'{icon(site["toolIcons"].get(english, "grid"))}</a>' for i, (english, name, desc, key) in enumerate(all_tools(t)))
    return f'<div class="wall wrap" aria-hidden="true">\n{tiles}\n</div>'


def tools(t, code):
    """The tool chest: a drawer for each category, with its tools and their real screens."""
    tl = t['tools']
    drawers = []
    listed = all_tools(t)
    for (key, symbol, group), c in zip(site['sections'], tl['cats']):
        mine = [x for x in listed if x[3] == key]
        front = ''.join(icon(site['toolIcons'].get(english, symbol)) for english, *_ in mine) if c['items'] else icon(symbol)
        count = f'<span class="n">{len(mine)}</span>' if c['items'] else ''
        f, item = feature_of(t, key)
        # A text from "features" introduces the category's screens; the tool stack's own text comes first.
        lead = f'<div class="intro"><h4>{e(item["title"])}</h4><p>{e(item["text"])}</p></div>\n' if item else ''
        about = f'<div class="intro first"><p>{e(c["text"])}</p></div>\n' if c.get('text') else ''
        items = '\n'.join(tool_item(*x) for x in mine)
        drawers.append(f'''<details class="drawer c-{key}" id="tools-{key}">
<summary><div class="wrap">
  <h3><span class="tile mark" aria-hidden="true">{icon(symbol)}</span>{e(c['name'])}{' ' + count if count else ''}</h3>
  <p>{e(c['sub'])}</p>
  <span class="front" aria-hidden="true">{front}</span>
  <svg class="i pull" aria-hidden="true"><use href="{ICONS}#chevron"/></svg>
</div></summary>
<div class="inside">
{about}<ul class="tools wrap">
{items}
</ul>
{lead}{strip(t, code, group, c['name']) if group else ''}
</div>
</details>''')
    return f'''<section class="chest" id="tools" aria-labelledby="tools-h">
  <div class="chest-head wrap">
    <h2 id="tools-h" lang="en">Media</h2>
    <p>{e(tl['summary'])}</p>
    <form class="find" role="search" id="find" hidden>
      <label class="sr" for="find-q">{e(tl['search'])}</label>
      {icon('search')}
      <input id="find-q" type="search" placeholder="{e(tl['search'])}" autocomplete="off" spellcheck="false" enterkeyhint="search" aria-controls="found">
      <button type="reset" id="find-x" aria-label="{e(tl['clear'])}" hidden>{icon('close')}</button>
    </form>
  </div>
  <div id="found" hidden>
    <p class="wrap found-n" role="status" data-none="{e(tl['none'])}"></p>
    <ul class="tools wrap"></ul>
  </div>
  <div id="drawers">
{chr(10).join(drawers)}
  </div>
</section>'''


def more(t, code):
    """The rest of the app, "&More!": what each part does, beside its real screens."""
    x = t['explore']
    parts = []
    for key, symbol, words in PARTS:
        name = x['groups'][0] if key == 'home' else x['tabs'][site['tabs'].index(key)]
        f, item = feature_of(t, key)
        text = (f'<p class="big">{e(item["title"])}</p>\n    <p>{e(item["text"])}</p>' if item
                else f'<p class="big">{e(x["screens"][words][1])}</p>')
        parts.append(f'''<section class="part" id="part-{key}" aria-labelledby="part-{key}-h">
  <div class="part-text">
    <h3 id="part-{key}-h"><span class="tile">{icon(symbol)}</span><span>{e(name)}</span></h3>
    {text}
  </div>
  {strip(t, code, key, name)}
</section>''')
    return f'''<section class="more" id="screens" aria-labelledby="screens-h">
  <div class="more-head wrap" id="features">
    <h2 id="screens-h" lang="en">&amp;More<span class="bang">!</span></h2>
    <p>{e(x['hint'])}</p>
  </div>
  <div class="tabs" role="tablist" aria-label="{e(x['tabsLabel'])}" hidden></div>
{chr(10).join(parts)}
</section>'''


def viewer(t):
    """One screen at full size, opened from a strip or a tool. Filled by assets/explorer.js."""
    x = t['explore']
    return f'''<dialog id="viewer" aria-labelledby="cap-title">
  <div class="v-screen" id="v-screen" tabindex="0" role="group" aria-label="{e(x['screenLabel'])}"><img id="v-img" alt=""></div>
  <div class="v-side">
    <div aria-live="polite">
      <h2 id="cap-title"></h2>
      <p id="cap-desc"></p>
      <p id="cap-credit" class="credit" hidden></p>
    </div>
    <div class="v-step">
      <button type="button" class="round" id="prev" aria-label="{e(x['prev'])}">{icon('chevron')}</button>
      <button type="button" class="round" id="next" aria-label="{e(x['next'])}">{icon('chevron')}</button>
    </div>
  </div>
  <button type="button" class="round v-close" id="v-close" aria-label="{e(x['close'])}">{icon('close')}</button>
</dialog>'''


def footer(t, code, doc=None):
    """The same footer everywhere; the home page (doc=None) also has the Play line and the note about people."""
    fo = t['footer']
    folder = [l for l in LANGS if l[0] == code][0][3]
    en_only = '' if code == 'en' else f' <span class="en-only">{e(fo["englishOnly"])}</span>'
    # The policies are translated (the English text is the one that counts); the photo credits are in English only.
    links = [('', home_url(folder), 'Home' if code == 'en' else DOC_META[code]['home']),
             ('privacy', doc_url(folder, 'privacy'), fo['privacy']),
             ('licenses', doc_url(folder, 'licenses'), LIC_I18N['ui'][code]['footer']),
             ('terms', doc_url(folder, 'terms'), fo['terms']),
             ('website-privacy', doc_url(folder, 'website-privacy'), fo['sitePrivacy']),
             ('credits', '/credits.html', fo['credits'])]
    row = '\n'.join(f'      <li><a href="{href}">{e(words)}</a>{en_only if key == "credits" else ""}</li>'
                    for key, href, words in links if key != (doc or ''))
    notes = ''
    if doc is None:
        people = e(fo['people']).replace('{link}', f'<a href="/credits.html">{e(fo["peopleLink"])}</a>{en_only}')
        machine = '' if code == 'en' else f'\n    <p class="fine machine">{e(t["ui"]["machine"])} <a href="/" hreflang="en" data-lang="en">English</a></p>'
        notes = f'\n    <p class="fine" id="people-note"><span aria-hidden="true">*</span> {people}</p>{machine}'
    play = f' <span>{e(fo["play"])}</span>' if doc is None else ''
    return f'''<footer>
  <div class="wrap">
    <p class="made"><b>{e(fo['madeBy'])}</b>{play}</p>
    <ul class="links">
{row}
      <li><a href="mailto:mateusgsm100@gmail.com?subject=Media%26More">{e(fo['contact'])}</a></li>
    </ul>{notes}
  </div>
</footer>'''


def js_strings(t):
    n = t['notify']
    x = t['explore']
    data = {k: n[k] for k in ('button', 'on', 'done', 'off', 'turnedOff', 'failed', 'notYet', 'ios', 'unsupported', 'blocked', 'stuck', 'noProblem')}
    data.update({'alt': x['alt'], 'seeCredits': x['seeCredits'], 'aboutPeople': x['aboutPeople']})
    return json.dumps(data, ensure_ascii=False).replace('</', '<\\/')


# Sends a first-time visitor whose browser asks for one of the other languages to that language,
# once. Choosing a language in the menu is remembered and wins.
REDIRECT = '''<script>
(function () {
  try {
    if (localStorage.getItem('lang')) return;
    var have = %s;
    var want = (navigator.languages || [navigator.language || '']).map(function (l) { return String(l).toLowerCase().split('-')[0]; });
    for (var i = 0; i < want.length; i++) {
      if (want[i] === 'en') return;
      if (have.indexOf(want[i]) >= 0) { location.replace('/' + want[i] + '/' + location.hash); return; }
    }
  } catch (e) {}
})();
</script>'''


def page(code):
    t = load(code)
    hl = [l for l in LANGS if l[0] == code][0][1]
    m, h, n, v, j = t['meta'], t['hero'], t['notify'], t['video'], t['join']
    def with_link(text, link):  # a sentence from the words file with {link} in it
        a, b = text.split('{link}')
        return e(a) + link + e(b)
    play = lambda cls, words: f'<a{cls} href="{PLAY_TEST}" target="_blank" rel="noopener">{e(words)}</a>'
    if TEST_OPEN:
        hero_test = f'<a class="btn" id="hero-test" href="{FORM}" target="_blank" rel="noopener">{e(h["test"])}</a>'
        join_button = f'<a class="btn" id="join-link" href="{FORM}" target="_blank" rel="noopener">{e(j["button"])}</a>'
        # Step 2, the Google Play opt-in, shows once the visitor has tapped a "Sign up to test" button (assets/site.js
        # remembers it in this browser; "I didn't join the group" forgets it). "Already joined?" is there for anyone
        # who joined on another device.
        not_joined = f'<button class="text-btn" type="button" data-not-joined>{e(j["notJoined"])}</button>'
        hero_next = f'<p class="hero-next" id="hero-next" hidden>{with_link(j["heroNext"], play("", j["afterLink"]))} {not_joined}</p>'
        join_after = (f'<p class="join-after">{e(j["step1"])}</p>\n'
                      f'    <div class="join-step2" id="join-step2" hidden>\n'
                      f'      <p>{e(j["step2"])}</p>\n'
                      f'      <p class="join-cta">{play(' class="btn" id="optin-link"', j["optIn"])}</p>\n'
                      f'      <p class="join-undo">{not_joined}</p>\n'
                      f'    </div>\n'
                      f'    <p class="join-already" id="join-already">{with_link(j["already"], play("", j["optIn"]))}</p>')
    else:
        hero_test = f'<button class="btn soon" id="hero-test" type="button" disabled>{e(j["soonButton"])}</button>'
        join_button = f'<button class="btn soon" id="join-link" type="button" disabled>{e(j["soonButton"])}</button>'
        hero_next = ''
        join_after = f'<p class="join-after">{e(j["soonText"])}</p>'
    folder = [l for l in LANGS if l[0] == code][0][3]
    redirect = REDIRECT % json.dumps([l[0] for l in LANGS if l[0] != 'en']) if code == 'en' else ''
    facts = '\n'.join(f'<li>{e(item)}</li>' for item in t['facts']['items'])
    # The first sentence of the introduction is the heading: it says what the app is.
    headline, rest = re.match(r'(.*?[.。])\s*(.*)', h['lede'], re.S).groups()
    headline = re.sub(r'(\d+) ', '\\1\u00a0', headline)  # the number of tools stays on the line of what it counts
    privacy = doc_url(folder, 'privacy')
    return f'''<!doctype html>
<html lang="{hl}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(m['title'])}</title>
<meta name="description" content="{e(m['description'])}">
<meta property="og:title" content="{e(m['ogTitle'])}">
<meta property="og:description" content="{e(m['ogDescription'])}">
<meta property="og:image" content="{SITE_URL}/assets/img/promo-poster.webp?v=3">
<link rel="canonical" href="{SITE_URL}{home_url(folder)}">
{alternates()}
{LOOK}
{redirect}
</head>
<body class="home">
<script>document.documentElement.classList.add('js')</script>
<a class="skip" href="#main">{e(t['ui']['skip'])}</a>

{header(t, code)}

<main id="main">
<div class="top">
<section class="hero wrap" aria-labelledby="hero-h">
  <div class="hero-text">
    <h1 id="hero-h">{e(headline)}</h1>
    <p class="lede">{e(rest)}</p>

    <!-- Launch notification: a "Notify me" button for browser notifications, sent with OneSignal's free
         web push (setup in README.md). assets/notify.js does the work; nothing is asked until the tap. -->
    <div class="notify" id="notify">
      <div class="actions">
        {hero_test}
        <button class="btn ghost" id="notify-btn" type="button">{icon('bell')}<span>{e(n['button'])}</span></button>
      </div>
      {hero_next}
      <p class="note"><b>{e(h['small'])}</b> <span class="ask">{e(n['label'])}</span></p>
      <p class="note" id="notify-msg" role="status">{e(n['note'])} <a href="{doc_url(folder, 'website-privacy')}">{e(t["footer"]["sitePrivacy"])}</a></p>
    </div>
  </div>

  <figure class="trailer" id="video">
    <div class="t-pic"><video controls playsinline preload="none" poster="/assets/img/promo-cover.webp" width="1920" height="1080" aria-label="{e(v['label'])}">
      <source src="/assets/video/promo.mp4?v=2" type="video/mp4">
      <source src="/assets/video/promo.webm?v=2" type="video/webm">
      {e(v['fallback'])}
    </video><button type="button" class="t-play" aria-label="{e(v['label'])}" hidden><svg class="i" aria-hidden="true" viewBox="0 0 24 24"><path d="M7 4.5v15l13-7.5z" fill="currentColor"/></svg></button></div>
    <figcaption>{e(v['caption'])}</figcaption>
  </figure>
</section>

{wall(t)}
</div>

{tools(t, code)}

{more(t, code)}

<section class="facts" aria-labelledby="privacy-h">
  <div class="wrap">
    <h2 id="privacy-h">{e(t['facts']['heading'])}</h2>
    <div>
      <ul>
{facts}
      </ul>
      <p><a href="{privacy}">{e(t['facts']['link'])}</a></p>
    </div>
  </div>
</section>

<section class="join" id="test" aria-labelledby="test-h">
  <div class="wrap">
    <div>
      <h2 id="test-h">{e(j['heading'])}</h2>
      <p>{e(j['text'])}</p>
    </div>
    <div class="join-do">
      <p class="join-cta">{join_button}</p>
      {join_after}
    </div>
  </div>
</section>

</main>

{footer(t, code)}

{viewer(t)}

<script type="application/json" id="strings">{js_strings(t)}</script>
<script src="/assets/explorer.js?v=6" defer></script>
<script src="/assets/notify.js?v=7" defer></script>
{SITE_JS}
{BEACON}
</body>
</html>
'''


def not_found(code):
    t = load(code)
    hl = [l for l in LANGS if l[0] == code][0][1]
    folder = [l for l in LANGS if l[0] == code][0][3]
    nf = t['notFound']
    return f'''<!doctype html>
<html lang="{hl}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(nf['title'])} · Media&amp;More!</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/assets/img/favicon-48.png" type="image/png">
<link rel="stylesheet" href="{CSS}">
</head>
<body class="lost">
<main>
  <img src="/assets/img/icon-192.png" alt="" width="72" height="72">
  <h1>{e(nf['heading'])}</h1>
  <p>{e(nf['text'])}</p>
  <p><a class="btn" href="{home_url(folder)}">{e(nf['home'])}</a></p>
</main>
{BEACON}
</body>
</html>
'''


FR_SPACE = re.compile(r' ([:;!?»])|(«) ')


def fr_spaces(fragment):
    """French puts a no-break space before : ; ! ? and inside « », so they never start a new line."""
    parts = re.split(r'(<[^>]+>)', fragment)
    return ''.join(p if p.startswith('<') else FR_SPACE.sub(lambda m: ' ' + m[1] if m[1] else m[2] + ' ', p)
                   for p in parts)


def doc_page(code, doc):
    """A translated privacy policy or terms of use. The English pages (privacy.html, terms.html) are
    hand-written, keep their addresses for the app, and stay the versions that count."""
    t = load(code)
    hl, folder = [(l[1], l[3]) for l in LANGS if l[0] == code][0]
    meta = DOC_META[code]
    u = t['ui']
    body = open(os.path.join(HERE, 'docs', code, doc + '.html'), encoding='utf-8').read().strip()
    if code == 'fr':
        body = fr_spaces(body)
    title = html.unescape(re.search(r'<h1>(.*?)</h1>', body, re.S)[1])
    # The notice goes right under the "Last updated" line.
    english = '/' + doc + '.html'
    notice = (f'<p class="notice">{e(meta["notice"])} <a href="{english}" hreflang="en" lang="en"'
              f'>{e(meta["readEnglish"])}</a></p>')
    body = re.sub(r'(<p class="meta">.*?</p>)', lambda m: m[1] + '\n' + notice, body, count=1, flags=re.S)
    alts = '\n'.join(f'<link rel="alternate" hreflang="{h}" href="{SITE_URL}{doc_url(f, doc)}">' for c, h, n, f in LANGS)
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{SITE_URL}{english}">'
    return f'''<!doctype html>
<html lang="{hl}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(meta[doc + 'Desc'])}">
<link rel="canonical" href="{SITE_URL}{doc_url(folder, doc)}">
{alts}
{LOOK}
</head>
<body>
<a class="skip" href="#main">{e(u['skip'])}</a>

{header(t, code, home=False, doc=doc)}

<!-- Generated by i18n/build.py from i18n/docs/{code}/{doc}.html: a reviewed machine translation of /{doc}.html. -->
<main id="main" class="doc">
<article>
{body}
</article>
</main>

{footer(t, code, doc)}
{SITE_JS}
{BEACON}
</body>
</html>
'''


def size_text(n, code):
    mb = f'{n / 1_000_000:.1f}'
    if code in ('pt', 'es', 'fr', 'de', 'it', 'ru'):
        mb = mb.replace('.', ',')
    return mb + ' MB'


def licenses_page(code):
    """/licenses (and /<lang>/licenses): the app's open-source components, grouped by kind, each with
    what it does in the app, its licence and its full licence text. The texts stay in English."""
    t = load(code)
    hl, folder = [(l[1], l[3]) for l in LANGS if l[0] == code][0]
    u = t['ui']
    w = LIC_I18N['ui'][code]
    fr = (lambda x: fr_spaces(x)) if code == 'fr' else (lambda x: x)
    tr = lambda text: LIC_I18N['tr'].get(text, {}).get(code, text) if code != 'en' else text
    shown = {}  # each licence text is printed once per page; later entries link to it

    def text_block(name):
        path = os.path.join(LIC_TEXTS, name + '.txt')
        raw = open(path, encoding='utf-8').read()
        body = '\n'.join(line.rstrip() for line in raw.strip('\n').split('\n'))
        label = e(name) + (f' <span class="std">({e(w["standard"])})</span>' if name == 'Apache-2.0' else '')
        if len(body) >= LIC_INLINE_MAX:
            link = f'<a href="/license-texts/{e(name)}.txt" lang="en">{e(w["open"]).replace("{size}", size_text(os.path.getsize(path), code))}</a>'
            return f'<p class="lic-file"><span class="file">{label}</span> {fr(e(w["bigFile"])).replace("{link}", link)}</p>'
        if name in shown:
            return (f'<p class="lic-file"><a href="#text-{shown[name]}">{e(w["read"])}</a> '
                    f'<span class="file">{label}</span></p>')
        shown[name] = re.sub(r'[^A-Za-z0-9-]', '', name)
        return (f'<details class="lic-text" id="text-{shown[name]}"><summary>{e(w["read"])} <span class="file">{label}</span></summary>\n'
                f'<pre lang="en">{e(body)}</pre></details>')

    groups = []
    for g in LICENSES['groups']:
        items = []
        for x in g['entries']:
            ver = f' <span class="ver">{e(tr(x["version"]))}</span>' if x.get('version') else ''
            links = ''.join(f'<li><a href="{e(url)}" rel="noopener">{e(re.sub(r"^https?://(www\.)?", "", url).rstrip("/"))}</a></li>'
                            for url in x.get('links', []))
            links = f'\n  <ul class="lic-links">{links}</ul>' if links else ''
            texts = '\n  '.join(text_block(n) for n in x.get('texts', []))
            items.append(f"""<li class="lic">
  <h3>{e(tr(x['name']))}{ver}</h3>
  <p class="lic-name">{e(tr(x['licence']))}</p>
  <p class="lic-what">{fr(e(tr(x['what'])))}</p>{links}
  {texts}
</li>""")
        groups.append(f'<section class="lic-group" id="{g["id"]}">\n<h2>{e(w[g["id"]])} <span class="count">{len(items)}</span></h2>\n'
                      f'<ul class="lic-list">\n' + '\n'.join(items) + '\n</ul>\n</section>')
    jump = ' '.join(f'<a href="#{g["id"]}">{e(w[g["id"]])}</a>' for g in LICENSES['groups'])
    alts = '\n'.join(f'<link rel="alternate" hreflang="{h}" href="{SITE_URL}{doc_url(f, "licenses")}">' for c, h, n, f in LANGS)
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{SITE_URL}/licenses.html">'
    machine = '' if code == 'en' else f'\n<p class="notice">{e(u["machine"])} <a href="/licenses.html" hreflang="en" lang="en">English</a></p>'
    return f'''<!doctype html>
<html lang="{hl}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(w['title'])} · Media&amp;More!</title>
<meta name="description" content="{e(w['desc'])}">
<link rel="canonical" href="{SITE_URL}{doc_url(folder, 'licenses')}">
{alts}
{LOOK}
</head>
<body>
<a class="skip" href="#main">{e(u['skip'])}</a>

{header(t, code, home=False, doc='licenses')}

<!-- Generated by i18n/build.py from i18n/licenses.json, i18n/licenses-i18n.json and /license-texts/. -->
<main id="main" class="doc licenses">
<article>
<h1>{e(w['title'])}</h1>
<p class="lead">{fr(e(w['intro']))}</p>
<p class="meta">{fr(e(w['note']))}</p>{machine}
<p class="lic-jump">{jump}</p>
{chr(10).join(groups)}
</article>
</main>

{footer(t, code, 'licenses')}
{SITE_JS}
{BEACON}
</body>
</html>
'''


def english_page(doc):
    """The hand-written English pages (the policies, the terms, the photo credits) keep every word: only what is
    around the text (fonts and colours, the header, the footer) is written again here, so all pages match."""
    path = os.path.join(ROOT, doc + '.html')
    t = load('en')
    text = open(path, encoding='utf-8').read()
    article = text[text.index('<main'):text.index('</main>')]
    text = re.sub(r'(<meta name="theme-color"|<link rel="icon").*?<link rel="stylesheet"[^>]*>', lambda m: LOOK, text, count=1, flags=re.S)
    text = re.sub(r'<header class="site-head.*?</header>', lambda m: header(t, 'en', home=False, doc=doc, menu=doc != 'credits'), text, count=1, flags=re.S)
    text = re.sub(r'<footer>.*?</footer>(\s*<script src="[^"]*site\.js[^>]*></script>)?', lambda m: footer(t, 'en', doc) + '\n' + SITE_JS, text, count=1, flags=re.S)
    assert article in text, doc
    open(path, 'w', encoding='utf-8').write(text)


def main():
    for doc in DOCS + ('credits',):
        english_page(doc)
    for code, hl, name, folder in LANGS:
        if not os.path.exists(os.path.join(HERE, code + '.json')):
            print('skipped', code, '(no strings yet)')
            continue
        out = os.path.join(ROOT, folder) if folder else ROOT
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, 'index.html'), 'w', encoding='utf-8') as f:
            f.write(page(code))
        with open(os.path.join(out, '404.html'), 'w', encoding='utf-8') as f:
            f.write(not_found(code))
        with open(os.path.join(out, 'licenses.html'), 'w', encoding='utf-8') as f:
            f.write(licenses_page(code))
        if code != 'en':
            for doc in DOCS:
                with open(os.path.join(out, doc + '.html'), 'w', encoding='utf-8') as f:
                    f.write(doc_page(code, doc))
        print('built', code)


if __name__ == '__main__':
    main()
