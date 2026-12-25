# Media&More! website: design

A site for the app as a whole: what it is, every screen of it, and a way to hear when it's out.

## Third version: built around the trailer

The app's Play Store trailer (`assets/video/promo.mp4`; since December 25, 2026 the 58-second one made for
version 26.12.25) set the look for this version, made with the UI/UX Pro Max design skill (pattern "Product demo + features").

- **A dark top band** with the same dark navy and soft glows as the trailer. It holds the header, the
  heading, the two buttons (Sign up to test, Notify me) and the trailer itself. Everything below it stays
  on the plain white (or dark, in dark mode) page of the second version.
- **The app's indigo stays** as the main colour. Green is only used for "No cloud.".
- **The trailer plays only when tapped** (nothing loads until then), has a still from its end card as the
  picture before it starts, and pauses when it is scrolled out of view. It is a 13 MB 1080p copy of the
  original (29 MB, which is over Cloudflare's 25 MiB limit per file), with a WebM copy for browsers
  that can't play the MP4.
- **Five feature rows**, each a real screenshot beside a short paragraph, alternating sides on a computer and
  stacked on a phone.
- **Bigger touch targets:** every button, tab and menu row is at least 44 px tall. Focus rings show for
  keyboard users, and motion stops when the reader asks for reduced motion.
- **Ten languages**, picked from the globe menu (see README.md). The first visit to the English page goes to
  the reader's own language if the site has it; once someone picks a language, that choice is kept.

## Second version: plainer, on purpose

The first version looked like a lot of other sites made the same way: a gradient banner with symbols
drifting across it, frosted-glass bars, a row of identical rounded cards with coloured icon tiles, a phone
mock-up and smooth, slightly salesy copy. Mateus said it looked obviously AI-made, and he was right.

This version keeps the parts that were useful and drops the decoration:

- **A white page.** No gradients, glows, glass or shadows. Thin grey lines separate things. The app's
  indigo `#4F46E5` is used for links and the one real button (Notify me), nothing else.
- **Inter**, the app's own font, at normal sizes: one big heading, everything else close to body size.
- **The screenshots do the talking.** The real app screens sit in a simple rounded frame (no fake phone
  body), and you can scroll inside one like on the phone.
- **Picking a screen is a plain menu:** six text tabs (Tools, Gallery, Files, Planner, Chat, Phone), small category
  buttons, then a list of screen names. The caption under it says what the screen is and where its photos
  come from.
- **Words like a person would write them.** Short sentences, no hype, no claims the privacy policy doesn't
  back up. The footer says who made it.
- **The tool list** is folded away under "All 56 tools", in plain columns.

## The asterisk

Some gallery screenshots show well-known people, because their photos are in the openly licensed test sets
the app's screenshots use. Those screens get a "*" after the photo credit that points to a note in the
footer: the people have no connection to Media&More!, don't endorse it, and are only there to show what the
app can do. The photo credits page says the same.

## Layout

On a computer, the words, the notify box and the screen picker are on the left, and the screenshot stays in
view on the right. On a phone the order is: words, notify box, picker, screenshot, caption. The header drops
"Screens" under 420 px and the Privacy link under 380 px (it is still in the footer), so the name and the
"Coming soon" badge always fit.

Motion: the screenshot fades when it changes, and that's all. It stops when the reader asks for reduced
motion. Light and dark follow the phone or computer's setting.

## Keeping it in step with the app

When the app changes (a new tool, a new count, new screenshots), change the text in `i18n/` and run
`python3 i18n/build.py` (see README.md). Don't edit the generated `index.html` pages by hand.
