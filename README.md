# Media&More! website

The website for the Media&More! Android app. A static site (plain HTML, CSS and a few small scripts). The home pages are made from text files by
one Python script (see "Languages" below):

- `index.html`: the home page in English, with the trailer, every tool by category (with a search), and the app's
  real screens. `pt/`, `es/`, `fr/`, `de/`, `it/`, `ru/`, `ja/`, `ko/` and `zh/`
  hold the same page in the app's other languages.
- `assets/video/`: the app's trailer, as MP4 and WebM.
- `privacy.html`: the app's privacy policy (Google Play and the app link to `/privacy`).
- `website-privacy.html`: the website's own privacy policy (visit counts, the "Notify me" button). The app
  never links to it.
- `credits.html`: where every photo, video and recording in the screenshots comes from, and its licence.
- `terms.html` and `app-ads.txt`.
- `404.html` (one per language), Cloudflare's `_headers` and `wrangler.jsonc`.
- `assets/notify.js`, `OneSignalSDKWorker.js` and `manifest.webmanifest`: the "Notify me when it's out"
  button (see "Launch notifications" below).

How it looks and why: [DESIGN.md](DESIGN.md). This repository, MateusGamesYT/MediaAndMore, holds only the
site; the app's code lives in its own private repository.

To see it on your computer, run `python3 -m http.server` in this folder and open http://localhost:8000.

## Languages

The site has the app's ten languages: English at `/`, and Portuguese (Brazil), Spanish, French, German,
Italian, Russian, Japanese, Korean and Chinese (Simplified) at `/pt/`, `/es/` and so on. The globe menu in
the header switches between them. On a first visit, the English page sends people to their own language if
the site has it; once someone picks a language in the menu, the site remembers it.

The words live in `i18n/`:

- `site.json`: what is the same in every language (the screens, links, the form address).
- `en.json` and `src/<code>.json`: each language's text. The tool list in `en.json` follows the app's own
  (`app/src/main/kotlin/com/localmediatools/tools/ToolId.kt`): the same categories, names and short descriptions. Tool names and descriptions are written as
  `{Tool name}` and filled from the app's own translations.
- `make_lang.py`: `python3 i18n/make_lang.py pt <app>/app/src/main/assets/i18n/pt.txt` merges `src/pt.json`
  with the app's Portuguese catalogue into `i18n/pt.json`.
- `docs/<code>/privacy.html`, `docs/<code>/website-privacy.html` and `docs/<code>/terms.html`: the translated policies and terms (the article only,
  from its heading), and `docs/meta.json`: each language's page description and the note at the top.
- `icons.py`: copies the app's own symbols into `assets/icons.svg`.
- `build.py`: `python3 i18n/build.py` writes every language's `index.html`, `404.html`, `privacy.html` and
  `terms.html` (for example `/pt/privacy.html`). It also rewrites the header, footer and look of the hand-written English
  pages (`privacy.html`, `website-privacy.html`, `terms.html`, `credits.html`), never their text.

The tool names and descriptions are the app's own translations. Everything else in the other languages was
machine-translated by Claude, and the pages say so in the footer. The privacy policy and terms were
machine-translated too, then checked against the English and corrected. Each translated page says so at the
top and links the English, which stays at the same addresses (the app links to `/privacy` and `/terms`) and is
the version that counts if the two differ. When you change the English policy or terms, change the
translations in `i18n/docs/` too (or ask Claude to), then run `build.py`. The photo credits are in English only.

A few texts in the words files are left from the earlier design and not shown now: `hero.kicker`, `hero.tagline`,
`hero.taglineAccent`, `features.heading`, each feature's `chip`, and `explore`'s `heading`, `tabsLabel` and `groupsLabel`.

### A new tool or screen

1. **The words:** add the tool to its category in `en.json` (`tools.cats`), change the counts in the texts, and do the
   same in `src/<code>.json` where a text names a count. `make_lang.py` fills in the other languages.
2. **Its symbol:** `python3 i18n/icons.py <app>/app/src/main/res/drawable ic_tool_new`, then add
   `"English name": "tool_new"` to `toolIcons` in `site.json` and raise `ICONS` in `build.py`. Without it the build
   says so and uses the category's symbol.
3. **Its screen, if there is one:** the picture in `assets/screens/`, a line in `screens` in `site.json` and its words in
   `explore.screens`. `toolScreens` in `site.json` links the tool's name to it.
4. `python3 i18n/build.py`.

`sections` in `site.json` lists the categories in the order of `tools.cats`: the key (its colour is `.c-<key>` in
`style.css`), the symbol, and the group of screens it shows.

## Open-source licences (/licenses)

The app's Licenses row opens `/licenses` (`/pt/licenses`, `/ja/licenses` and so on in the other languages).
The page is made by `python3 i18n/build.py` from three places, so updating it never means editing HTML:

- `i18n/licenses.json`: the list, the same as `docs/THIRD_PARTY.md` in the app repo and grouped as there,
  except that the app list's "both editions" and "Play edition only" libraries are one group here
  (`libraries`): the APK is private, so the Play release is the only public one. Then AI models that come as
  Smart Features (`models`), optional model downloads (`downloads`), data and fonts. Each entry has the
  `name`, `version` (left out where the app list has none), `what` (what it does in the app) and `licence`
  word for word as the app list has them, the project's own `links`, and the `texts` to show in full.
- `license-texts/*.txt`: the full licence texts, served as plain files too. Most are copied from the app
  (`app/src/main/assets/licenses/`); the rest come from each project's own repository or page (Commons
  NOTICE files, XZ for Java, junrar, SLF4J, kotlinx.coroutines, the Android SDK License). `Apache-2.0.txt`
  is the standard Apache text, for entries with no file of their own. A text of 100,000 characters or more
  (LiteRT-LM's notice) is linked as a file instead of shown. Google's terms for the ads SDK and the consent
  form are linked to Google's own pages instead of copied.
- `i18n/licenses-i18n.json`: the page's own words in the 10 languages (`ui`, with a heading for each group
  id), and translations of entries' `what`, and of names, versions and licences that have words to
  translate (`tr`). A missing translation shows in English. The licence texts stay in English.

To add or change a component: edit its entry in `licenses.json`, drop its licence file into `license-texts/`,
add its translations to `tr`, run the build and push. Keep it the same as the app's `docs/THIRD_PARTY.md`.

## Still to fill in

- **Google Play link**, once the app is published. For now the "Coming soon" badge (header on each page) and the
  "Google Play: coming soon" line in the home page's footer are plain text, not links. Then turn each one into a link to
  `https://play.google.com/store/apps/details?id=com.mateusgsm.mediaandmore1`.

## Launch notifications

The home page has a "Notify me when it's out" button. A tap asks the browser's own "Allow notifications?"
question (never on page load). People who allow it get one notification when the app is out. The sending is
done by OneSignal, whose web push is free up to 10,000 subscribers per message.

Notifications are switched on. The OneSignal app is "Media&More!", its Site URL is
`https://mediaandmore.mateusgsmdev.workers.dev`, and its App ID is in `assets/notify.js`
(`ONESIGNAL_APP_ID`). If the site moves to another address, change the Site URL in the OneSignal dashboard
(Settings › Push & In-App › Web) too, or the button stops working. People who subscribed on the old address
would need to subscribe again.

What the button keeps is in the website's privacy policy (`website-privacy.html`, section 4).

Browsers keep files under `assets/` for up to a week (see `_headers`). So whenever you change a `.js` or
`.css` file, raise the `?v=` number where the pages load it (for example `assets/notify.js?v=2` to `?v=3`),
or visitors may keep the old copy.

When the app is out: in OneSignal, **Messages › New Push**, send to **Subscribed Users**, with the Google
Play address as the launch URL. Then the button can be swapped for the Google Play link.

Good to know:
- iPhone and iPad (iOS 16.4 or newer) only allow website notifications once the site is added to the Home
  Screen; the button tells people how. Android, Windows and Mac browsers work straight away.
- Notifications don't work in private or incognito windows.

Suggested privacy policy section (your wording to change as you like):

> **Website notifications.** If you tap "Notify me when it's out" on this website and allow notifications,
> your browser creates a notification address for your device. It is stored by OneSignal, the service that
> sends the notification, with basic details such as your browser, language and time zone. It is used only
> to tell you when Media&More! is out on Google Play. You can turn it off at any time on the website or in
> your browser's settings. The Media&More! app itself is not affected and still collects no data.

## The screenshots

`assets/screens/` holds 66 screens from the app's screenshot tests (the app repository's
`docs/screenshots/`), converted to WebP. Six screens are left out because their pictures are drawn by the
test code rather than real photos: the photo editor's crop, erase and looks screens, Auto enhance,
Background remover and Stitch screenshots. Some tools have no screenshot yet. When a picture changes under the same name, raise `SHOTS` in
`i18n/build.py`, because browsers keep the old one for a week. When the app's screenshots change, convert the new ones and update the
list of screens in `i18n/site.json`, then run `python3 i18n/build.py`.

## Publish it free

### Cloudflare Pages (recommended)

1. Sign in or create a free account at https://dash.cloudflare.com.
2. Go to **Workers & Pages › Create › Pages › Connect to Git**, connect GitHub and allow access to
   **MateusGamesYT/MediaAndMore** only.
3. Pick the repository and set:
   - Production branch: `main`
   - Framework preset: **None**
   - Build command: leave empty
   - Build output directory: leave empty (the site is at the top of the repository)
4. **Save and Deploy.** The site is live at `https://<project-name>.pages.dev` a minute later, and the privacy
   policy at `https://<project-name>.pages.dev/privacy`. That is the address to give Google Play Console
   (App content › Privacy policy) and AdMob.

Every pull request also gets its own preview address from Cloudflare, so changes can be checked before they
go live.

### GitHub Pages

Also free, since this repository is public: **Settings › Pages**, **Deploy from a branch**, branch `main`,
folder `/ (root)`. The site is then at `https://mateusgamesyt.github.io/MediaAndMore/`. Two things work
less well there, because the site sits in a sub-folder of that address rather than at its top: the 404 page
loses its styling, and the "Notify me" button needs extra OneSignal settings. GitHub Pages also ignores
`_headers`. Cloudflare Pages has none of these problems.

## Closed test sign-ups

The home page section `#test` ("Try it before everyone else") and the hero have a "Sign up to test" button
that opens the Google Group "Media&More! closed testing" (https://groups.google.com/g/mediamore-closed-testing),
owned by MateusGSM's Google account; the group is the closed test's tester list on Google Play. A line under
the button tells testers to opt in on Google Play (https://play.google.com/apps/testing/com.mateusgsm.mediaandmore1)
once the test starts. Both addresses are set at the top of `i18n/build.py` (`FORM`, `PLAY_TEST`). `TEST_OPEN` in that file is `True` since Google approved the closed test on Dec 12, 2026. After a visitor taps either Sign up to test button, step 2 (the Google Play opt-in button, `join.step2` and `join.optIn`) shows under the join section and under the top buttons (`join.heroNext`); `assets/site.js` remembers the tap in that browser (localStorage `joinedTestGroup`), and "I didn't join the group" (`join.notJoined`) forgets it and goes back to step 1. Before the tap, "Already joined? Opt in on Google Play" (`join.already`) covers people who joined on another device. Setting it to `False` disables both sign-up buttons, which read "Testing opens soon" (`join.soonButton`), and shows `join.soonText` instead of the opt-in link. The earlier
Google Form is no longer linked.
