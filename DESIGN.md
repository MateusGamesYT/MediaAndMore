# Media&More! website: design

Made with the frontend-design skill (anthropics/skills): plan first, check the plan against the brief,
then build. The brief: a site for the app as a whole, in the app's own design, showing every screen with
real photos only, without a lot of scrolling.

## Plan

**Colour.** Indigo `#4F46E5` (the app's accent and logo), Mist `#F2F2F6` (page), Paper `#FFFFFF` (panes),
Ink `#111114` (text), Night `#0B0B0D` (dark mode page). The tool sections' deep colours (purple, teal,
orange, violet, blue, green, cyan) appear only where the app uses them: the banner and the category
squircles. Exact values are `Palette.LIGHT`, `Palette.DARK` and `Palette.sections` in the app's `ui/Theme.kt`.

**Type.** Inter only, the font the app bundles, weights 400, 500 and 600, sentence case. No capitals-only
labels, nothing heavier than 600.

**Layout.** One screen does the work. The app's banner (a drifting gradient with tool symbols falling
across it, from `HomeBanner.kt`) runs across the top. On it, the words sit on the left and a phone on the
right shows the app. Under the words is the app's own tab bar (Tools, Gallery, Files, Phone) with chips
for each screen; picking one swaps the phone's screen and its caption. The page below is short: the
privacy promise in four lines, then the full tool list, folded away. Under the words, a "Notify me when
it's out" button asks for browser notifications only when tapped.

On a phone the order becomes words, the phone, then the tab bar floating at the bottom of the screen like
the app's, so the screens can be tried without scrolling back up.

**Principles.**
1. The app is the hero. The real screens, not illustrations of them.
2. Structure means something: the tab bar is the app's tab bar, the chip colours are the app's section
   colours, the icons are the app's own drawables (`assets/icons.svg`).
3. One moment of motion: the banner. Screens crossfade when picked; nothing fades in on scroll, and cards
   don't jump on hover. Motion stops when the reader asks for reduced motion.
4. Plain words: tool names and descriptions from `ToolId.kt`, no claim the privacy policy doesn't back up.
5. Real photos only. Every photo, video and recording in a screenshot is a real one under a free licence,
   credited in `credits.html`. Screens whose pictures are drawn by the test code are left out.

## Review against the brief

- The first version was a usual landing page: a hero, a row of cards, a carousel of screenshots and a
  long list of categories. It needed a lot of scrolling and looked like many other sites. This version puts
  everything on one screen around the phone, and folds the long list away.
- The top bar clipped on narrow phones. It now drops the Privacy link under 420 px wide and keeps the
  name and the button whole (measured: about 258 px of content in 280 px at a 320 px screen).
- The skill warns against a near-black page with one bright accent, and against defaulting to Inter.
  Both stay here on purpose: they are the app's own dark theme and font, and the brief is to match the app.

## Keeping it in step with the app

When the app changes (a new tool, a new count, new screenshots), update `index.html` by hand: the tool list,
the "53 tools" in the banner, and the screens (see README.md).
