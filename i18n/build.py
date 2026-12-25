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
CSS = '/assets/style.css?v=13'
# Raise it when pictures in assets/screens/ change under the same name (browsers keep them for a week).
SHOTS = '2'
SITE_URL = 'https://mediaandmore.mateusgsmdev.workers.dev'
# Cloudflare Web Analytics: counts visits, pages and countries without cookies. Also in privacy.html,
# terms.html and credits.html.
BEACON = ('<script defer src="https://static.cloudflareinsights.com/beacon.min.js" '
          'data-cf-beacon=\'{"token": "b642768c2a3b4302b341dcaefe886ded"}\'></script>')

site = json.load(open(os.path.join(HERE, 'site.json'), encoding='utf-8'))
LANGS = site['languages']  # [code, html lang, name, folder]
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
    return f'<svg class="i" aria-hidden="true"><use href="/assets/icons.svg#{name}"/></svg>'


def header(t, code, home=True, doc=''):
    u = t['ui']
    cur = [l for l in LANGS if l[0] == code][0]
    privacy_cur = ' aria-current="page"' if doc == 'privacy' else ''
    return f'''<header class="site-head{' on-band' if home else ''}">
  <div class="wrap">
    <a class="brand" href="{home_url(cur[3])}"><img src="/assets/img/icon-192.png" alt="" width="32" height="32"><span>Media&amp;More!</span></a>
    <nav aria-label="{e(u['navMain'])}">
      <a class="wide" href="{home_url(cur[3])}#screens">{e(u['navScreens'])}</a>
      <a class="mid" href="{doc_url(cur[3], 'privacy')}"{privacy_cur}>{e(u['navPrivacy'])}</a>
      <details class="lang">
        <summary aria-label="{e(u['language'])}: {e(cur[2])}">{icon('globe')}<span>{code.upper()}</span></summary>
        <ul>
{lang_menu(code, doc)}
        </ul>
      </details>
      <!-- Google Play: the app isn't published yet. When it is, turn each "soon" badge into a link to
           https://play.google.com/store/apps/details?id=com.mateusgsm.mediaandmore1 (see README.md). -->
      <span class="soon">{e(u['soon'])}</span>
    </nav>
  </div>
</header>'''


def explorer(t, code):
    x = t['explore']
    tabs = site['tabs']
    groups = site['groups']
    by_group = {}
    for s in site['screens']:
        by_group.setdefault(s['group'], []).append(s)
    first_shot = site['homeShot'].get(code, 'home')

    def page_button(s, pressed):
        title, desc = x['screens'][s['shot']]
        attrs = [f'data-shot="{s["shot"]}"', f'data-title="{e(title)}"', f'data-desc="{e(desc)}"']
        if s.get('credit'):
            attrs.append(f'data-credit="{e(t["credits"][s["credit"]])}"')
        if s.get('href'):
            attrs.append(f'data-credit-href="/credits.html#{s["href"]}"')
        if s.get('bg'):
            attrs.append(f'data-bg="{s["bg"]}"')
        return (f'<button type="button" class="page" {" ".join(attrs)} aria-pressed="{"true" if pressed else "false"}">'
                f'{e(title)}</button>')

    tool_groups = [g for g in groups]
    group_buttons = '\n'.join(
        f'<button type="button" class="group" data-group="{g}" aria-pressed="{"true" if i == 0 else "false"}">{e(x["groups"][i])}</button>'
        for i, g in enumerate(tool_groups))
    tool_lists = '\n'.join(
        f'<div class="pages" data-pages="{g}" role="group" aria-label="{e(x["groups"][i])}">\n'
        + '\n'.join(page_button(s, i == 0 and j == 0) for j, s in enumerate(by_group[g]))
        + '\n</div>' for i, g in enumerate(tool_groups))
    other_panels = ''
    for i, tab in enumerate(tabs):
        if tab == 'tools':
            continue
        other_panels += (f'<div class="panel" data-panel="{tab}">\n<div class="pages" data-pages="{tab}" role="group" aria-label="{e(x["tabs"][i])}">\n'
                         + '\n'.join(page_button(s, False) for s in by_group[tab]) + '\n</div>\n</div>\n')
    tab_buttons = '\n'.join(
        f'<button type="button" class="tab" data-tab="{tab}" aria-pressed="{"true" if i == 0 else "false"}">{e(x["tabs"][i])}</button>'
        for i, tab in enumerate(tabs))
    # The first screen, shown before scripts run. Localized home screens exist for a few languages.
    home_title, home_desc = x['screens']['home']
    alt = x['alt'].replace('{title}', home_title).replace('{desc}', home_desc)
    return f'''<section class="explore-wrap wrap" id="screens" aria-labelledby="screens-h">
  <div class="explore">
    <h2 id="screens-h">{e(x['heading'])}</h2>
    <p class="hint">{e(x['hint'])}</p>
    <div class="tabbar" role="group" aria-label="{e(x['tabsLabel'])}">
{tab_buttons}
    </div>
    <div class="panels">
      <div class="panel" data-panel="tools">
        <div class="groups" role="group" aria-label="{e(x['groupsLabel'])}">
{group_buttons}
        </div>
{tool_lists}
      </div>
{other_panels}    </div>
    <div class="caption-row">
      <div class="caption" id="caption">
        <h3 id="cap-title">{e(home_title)}</h3>
        <p id="cap-desc">{e(home_desc)}</p>
        <p id="cap-credit" class="credit" hidden></p>
      </div>
      <div class="stepper">
        <button type="button" class="round" id="prev" aria-label="{e(x['prev'])}"><svg aria-hidden="true"><use href="/assets/icons.svg#chevron"/></svg></button>
        <button type="button" class="round next" id="next" aria-label="{e(x['next'])}"><svg aria-hidden="true"><use href="/assets/icons.svg#chevron"/></svg></button>
      </div>
    </div>
  </div>
  <figure class="device" aria-live="polite">
    <div class="screen" tabindex="0" aria-label="{e(x['screenLabel'])}" data-first="{first_shot}" data-v="{SHOTS}">
      <img id="shot" src="/assets/screens/{first_shot}.webp?v={SHOTS}" width="618" height="{site["homeHeight"][first_shot]}" alt="{e(alt)}">
    </div>
  </figure>
</section>'''


FEATURES = [  # chip colour, screenshot, its width and height, dark background
    ('teal', '/assets/screens/feature-gallery-search.webp', 618, 1089, False),
    ('blue', '/assets/screens/feature-chat.webp', 530, 934, False),
    ('amber', f'/assets/screens/planner-calendar.webp?v={SHOTS}', 618, 1372, False),
    ('pink', '/assets/screens/feature-video-editor.webp', 530, 934, True),
    ('violet', '/assets/screens/feature-blur-face.webp', 530, 934, True),
]


def features(t):
    f = t['features']
    rows = []
    for (color, src, w, h, dark), item in zip(FEATURES, f['items']):
        rows.append(f'''  <article class="feature">
    <div class="feature-text">
      <span class="chip chip-{color}">{e(item['chip'])}</span>
      <h3>{e(item['title'])}</h3>
      <p>{e(item['text'])}</p>
    </div>
    <div class="feature-shot{' dark' if dark else ''}{' short' if h / w < 2 else ''}"><img src="{src}" width="{w}" height="{h}" alt="{e(item['alt'])}" loading="lazy" decoding="async"></div>
  </article>''')
    return f'''<section class="features wrap" id="features" aria-labelledby="features-h">
  <h2 id="features-h">{e(f['heading'])}</h2>
{chr(10).join(rows)}
</section>'''


FACT_ICONS = ['phone', 'shield', 'person', 'download']


def tools(t):
    tl = t['tools']
    cats = []
    for c in tl['cats']:
        inner = ''
        if c['items']:
            inner = '<ul>\n' + '\n'.join(f'<li><b>{e(n)}</b> {e(d)}</li>' for n, d in c['items']) + '\n</ul>'
        if c.get('text'):
            inner += f'<p>{e(c["text"])}</p>'
        cats.append(f'<div class="cat">\n<h3>{e(c["name"])}</h3>\n{inner}\n</div>')
    return f'''<section class="all-tools wrap" id="tools">
  <details>
    <summary>{e(tl['summary'])}</summary>
    <div class="cats">
{chr(10).join(cats)}
    </div>
  </details>
</section>'''


def footer(t, code):
    fo = t['footer']
    folder = [l for l in LANGS if l[0] == code][0][3]
    en_only = '' if code == 'en' else f' <span class="en-only">{e(fo["englishOnly"])}</span>'
    # The policies are translated (the English text is the one that counts); the photo credits are in English only.
    privacy, terms = doc_url(folder, 'privacy'), doc_url(folder, 'terms')
    people = e(fo['people']).replace('{link}', f'<a href="/credits.html">{e(fo["peopleLink"])}</a>{en_only}')
    machine = '' if code == 'en' else f'\n    <p class="fine machine">{e(t["ui"]["machine"])} <a href="/" hreflang="en" data-lang="en">English</a></p>'
    return f'''<footer>
  <div class="wrap">
    <p class="row">
      <span>{e(fo['madeBy'])}</span>
      <a href="{privacy}">{e(fo['privacy'])}</a>
      <a href="{doc_url(folder, 'licenses')}">{e(LIC_I18N['ui'][code]['footer'])}</a>
      <a href="{terms}">{e(fo['terms'])}</a>
      <a href="{doc_url(folder, 'website-privacy')}">{e(fo['sitePrivacy'])}</a>
      <a href="/credits.html">{e(fo['credits'])}</a>{en_only}
      <a href="mailto:mateusgsm100@gmail.com?subject=Media%26More">{e(fo['contact'])}</a>
      <span>{e(fo['play'])}</span>
    </p>
    <p class="fine" id="people-note"><span aria-hidden="true">*</span> {people}</p>{machine}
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
    facts = '\n'.join(f'<li>{icon(ic)}<span>{e(item)}</span></li>' for ic, item in zip(FACT_ICONS, t['facts']['items']))
    privacy = doc_url(folder, 'privacy')
    return f'''<!doctype html>
<html lang="{hl}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(m['title'])}</title>
<meta name="description" content="{e(m['description'])}">
<meta name="theme-color" content="#0B0B10">
<meta property="og:title" content="{e(m['ogTitle'])}">
<meta property="og:description" content="{e(m['ogDescription'])}">
<meta property="og:image" content="{SITE_URL}/assets/img/promo-poster.webp?v=3">
<link rel="canonical" href="{SITE_URL}{home_url(folder)}">
{alternates()}
<link rel="icon" href="/assets/img/favicon-48.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="preload" href="/assets/fonts/Inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{CSS}">
{redirect}
</head>
<body class="home">
<a class="skip" href="#main">{e(t['ui']['skip'])}</a>

<div class="band">
{header(t, code)}

<main id="main">
<section class="hero wrap" aria-labelledby="hero-h">
  <div class="hero-text">
    <p class="kicker">{e(h['kicker'])}</p>
    <h1 id="hero-h">Media<span class="amp">&amp;</span>More!</h1>
    <p class="tagline">{e(h['tagline'])}{'' if code in ('ja','zh') else ' '}<span>{e(h['taglineAccent'])}</span></p>
    <p class="lede">{e(h['lede'])}</p>

    <!-- Launch notification: a "Notify me" button for browser notifications, sent with OneSignal's free
         web push (setup in README.md). assets/notify.js does the work; nothing is asked until the tap. -->
    <div class="notify" id="notify">
      <p class="notify-label">{e(n['label'])}</p>
      <div class="actions">
        {hero_test}
        <button class="btn ghost" id="notify-btn" type="button">{icon('bell')}<span>{e(n['button'])}</span></button>
      </div>
      <p class="note" id="notify-msg" role="status">{e(n['note'])} <a href="{doc_url(folder, 'website-privacy')}">{e(t["footer"]["sitePrivacy"])}</a></p>
      {hero_next}
    </div>
    <p class="small">{e(h['small'])}</p>
  </div>

  <figure class="trailer" id="video">
    <video controls playsinline preload="none" poster="/assets/img/promo-poster.webp?v=3" width="1920" height="1080" aria-label="{e(v['label'])}">
      <source src="/assets/video/promo.mp4?v=2" type="video/mp4">
      <source src="/assets/video/promo.webm?v=2" type="video/webm">
      {e(v['fallback'])}
    </video>
    <figcaption>{e(v['caption'])}</figcaption>
  </figure>
</section>
</div>

{features(t)}

{explorer(t, code)}

<section class="join wrap" id="test" aria-labelledby="test-h">
  <div class="join-card">
    <h2 id="test-h">{e(j['heading'])}</h2>
    <p>{e(j['text'])}</p>
    <p class="join-cta">{join_button}</p>
    {join_after}
  </div>
</section>

<section class="facts wrap" aria-labelledby="privacy-h">
  <h2 id="privacy-h">{e(t['facts']['heading'])}</h2>
  <ul>
{facts}
  </ul>
  <p><a href="{privacy}">{e(t['facts']['link'])}</a></p>
</section>

{tools(t)}

</main>

{footer(t, code)}

<script type="application/json" id="strings">{js_strings(t)}</script>
<script src="/assets/explorer.js?v=4" defer></script>
<script src="/assets/notify.js?v=7" defer></script>
<script src="/assets/site.js?v=3" defer></script>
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
<body>
<main class="doc" style="min-height:70vh;display:grid;place-content:center;text-align:center;gap:12px">
  <img src="/assets/img/icon-192.png" alt="" width="56" height="56" style="margin:0 auto;border-radius:14px">
  <h1>{e(nf['heading'])}</h1>
  <p style="margin:0;color:var(--text2)">{e(nf['text'])}</p>
  <p><a href="{home_url(folder)}">{e(nf['home'])}</a></p>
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
    fo, u = t['footer'], t['ui']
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
    other = 'terms' if doc == 'privacy' else 'privacy'
    site_link = '' if doc == 'website-privacy' else f'\n      <a href="{doc_url(folder, "website-privacy")}">{e(fo["sitePrivacy"])}</a>'
    en_only = f' <span class="en-only">{e(fo["englishOnly"])}</span>'
    return f'''<!doctype html>
<html lang="{hl}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(meta[doc + 'Desc'])}">
<meta name="theme-color" content="#4F46E5">
<link rel="canonical" href="{SITE_URL}{doc_url(folder, doc)}">
{alts}
<link rel="icon" href="/assets/img/favicon-48.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="preload" href="/assets/fonts/Inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{CSS}">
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

<footer>
  <div class="wrap">
    <p class="row">
      <span>{e(fo['madeBy'])}</span>
      <a href="{home_url(folder)}">{e(meta['home'])}</a>
      <a href="{doc_url(folder, other)}">{e(fo[other])}</a>{site_link}
      <a href="{doc_url(folder, 'licenses')}">{e(LIC_I18N['ui'][code]['footer'])}</a>
      <a href="/credits.html">{e(fo['credits'])}</a>{en_only}
      <a href="mailto:mateusgsm100@gmail.com?subject=Media%26More">{e(fo['contact'])}</a>
    </p>
  </div>
</footer>
<script src="/assets/site.js?v=3" defer></script>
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
    fo, u = t['footer'], t['ui']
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
    en_only = '' if code == 'en' else f' <span class="en-only">{e(fo["englishOnly"])}</span>'
    home = DOC_META[code]['home'] if code != 'en' else 'Home'
    machine = '' if code == 'en' else f'\n<p class="notice">{e(u["machine"])} <a href="/licenses.html" hreflang="en" lang="en">English</a></p>'
    return f'''<!doctype html>
<html lang="{hl}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(w['title'])} · Media&amp;More!</title>
<meta name="description" content="{e(w['desc'])}">
<meta name="theme-color" content="#4F46E5">
<link rel="canonical" href="{SITE_URL}{doc_url(folder, 'licenses')}">
{alts}
<link rel="icon" href="/assets/img/favicon-48.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="preload" href="/assets/fonts/Inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{CSS}">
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

<footer>
  <div class="wrap">
    <p class="row">
      <span>{e(fo['madeBy'])}</span>
      <a href="{home_url(folder)}">{e(home)}</a>
      <a href="{doc_url(folder, 'privacy')}">{e(fo['privacy'])}</a>
      <a href="{doc_url(folder, 'terms')}">{e(fo['terms'])}</a>
      <a href="/credits.html">{e(fo['credits'])}</a>{en_only}
      <a href="mailto:mateusgsm100@gmail.com?subject=Media%26More">{e(fo['contact'])}</a>
    </p>
  </div>
</footer>
<script src="/assets/site.js?v=3" defer></script>
{BEACON}
</body>
</html>
'''


def main():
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
