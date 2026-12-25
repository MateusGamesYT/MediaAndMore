# Media&More! website: design

A site for the app as a whole: what it is, every tool and every screen of it, and a way to try it or hear when it's out.

## Fourth version: the toolbox (December 25, 2026)

The third version still looked like any AI-made page: a dark top with glows, purple on black, a small label in a
pill above every heading, pastel tags, pictures left and right in turns, boxed cards with an icon each, and the
56 tools, the thing people come for, folded away at the bottom. Mateus asked for a new one from scratch.

**The idea.** The app is a toolbox, and its logo has one tile that isn't white: the yellow one with "&!" on it.
Its colours make the top of the page: yellow words and a yellow button on a deep purple. The red of the "!" is used
once, on the "!" of "&More!". Below the top the page is calm and grey, so the app's own colours stand out.

**The order of the page.** The app's name is the outline:

1. **The top:** one plain sentence says what the app is (the first sentence of `hero.lede`), then the sign-up, the
   notification button, the trailer, and a wall with the app's own symbol for every tool: 56 make 4 rows of 14, or
   7 rows of 8 on a phone. A tap on a symbol goes to that tool.
2. **Media:** the tools, in seven full-width drawers, one for each category, with a symbol in its colour from the app
   (`Palette.DEEP`). A drawer holds its tools and then its real screens. Above them, a search over all the tools.
3. **&More!:** Gallery, Chat, Planner, Files, Phone, and Home & settings, each beside a row of its real screens.
4. **Privacy**, on light grey, as plain sentences. **The closed test**, on a darker grey.

**Type.** Sofia Sans Extra Condensed for headings and Sofia Sans for the rest (both Open Font License,
`assets/fonts/SofiaSans-OFL.txt`). They have Cyrillic, and the narrow one keeps long German and Russian words
big. Japanese, Korean and Chinese use the device's own font, with smaller headings.

**Screens.** Pictures sit side by side in a row to swipe through (arrows on a computer) with what they show under
them. A tap opens one at full size: scroll inside it, go on with the arrows, close with X, Escape or Back. Every
screen still has its address (`#gallery-people`), and so does every tool (`#tool-print`).

**On a phone** the page is about four screens long. The symbols become two rows to swipe, right under the buttons; the
trailer is a low, wide picture until it plays; the drawers are one line each; and the parts of "&More!" take turns behind
a row of tabs. A screen's description shows when the screen is opened.

**The trailer** has its own play button in the corner, so it never covers the picture (`assets/img/promo-cover.webp`, the
trailer at 6 seconds). It has no caption, at Mateus's request. Links shared elsewhere still show `promo-poster.webp`.

**Colours.** Mateus picked them from six palettes (option 5B, December 25, 2026): the purple top is the same in light and
dark, and the rest follows the device, white and light grey or near-black and dark grey. Below the top the words, the
button and the open tab are black or white, links are purple, and each category's colour is only on its symbols.
Yellow is for words and the button on the purple, never a background. Every colour is a variable at the start of
`assets/style.css`.

**Kept plain.** No gradients, glows, soft shadows, cards or small labels above headings. One thing moves by itself:
the symbols pop onto the wall when the page opens. It doesn't for people who ask for less motion.

**The other pages** (privacy, terms, licences, credits) have the same bar and type, and a list of their parts beside
the text on a wide screen.

**Checked:** text contrast in light and dark, the Tab key, 320 to 1920 px wide, all 10 languages, and no scripts (the
drawers open, and a screen is a link to its picture).

## The asterisk

Some screenshots show well-known people, because their photos are in the openly licensed test sets the app's
screenshots use. Those screens have a "*" after their name that points to a note in the footer: the people have no
connection to Media&More!, don't endorse it, and are only there to show what the app can do. The photo credits page
says the same.

## Keeping it in step with the app

When the app changes (a new tool, a new count, new screenshots), change the text in `i18n/` and run
`python3 i18n/build.py` (see README.md, "A new tool or screen"). Don't edit the generated `index.html` pages by hand.

## Earlier versions

The third (December 2026, a dark top made around the trailer) and the second (plain white) are in the repository's
history. The third version's last commit is `bfb23c4`. The fourth version was all purple and dark, with a full-colour
drawer for each category, until 5B: `d462faa`.
