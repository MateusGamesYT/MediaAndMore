# Media&More! website

The website for the Media&More! Android app. A static site (plain HTML and CSS plus one small script,
no build step):

- `index.html`: the home page, with a phone that shows the app's real screens. Pick a tab and a screen to
  look around.
- `privacy.html`: the privacy policy (the developer's own text, unchanged, only restyled).
- `credits.html`: where every photo, video and recording in the screenshots comes from, and its licence.
- `404.html`, and Cloudflare's `_headers`.
- `assets/notify.js`, `OneSignalSDKWorker.js` and `manifest.webmanifest`: the "Notify me when it's out"
  button (see "Launch notifications" below).

How it looks and why: [DESIGN.md](DESIGN.md). This repository, MateusGamesYT/MediaAndMore, holds only the
site; the app's code lives in its own private repository.

To see it on your computer, run `python3 -m http.server` in this folder and open http://localhost:8000.

## Still to fill in

- **Google Play link**, once the app is published. For now the "Coming soon" badge (header on each page) and the
  "Google Play: coming soon" line in the home page's footer are plain text, not links. Then turn each one into a link to
  `https://play.google.com/store/apps/details?id=com.localmediatools.app`.

## Launch notifications

The home page has a "Notify me when it's out" button. A tap asks the browser's own "Allow notifications?"
question (never on page load). People who allow it get one notification when the app is out. The sending is
done by OneSignal, whose web push is free up to 10,000 subscribers per message.

Notifications are switched on. The OneSignal app is "Media&More!", its Site URL is
`https://mediaandmore.mateusgsmdev.workers.dev`, and its App ID is in `assets/notify.js`
(`ONESIGNAL_APP_ID`). If the site moves to another address, change the Site URL in the OneSignal dashboard
(Settings › Push & In-App › Web) too, or the button stops working. People who subscribed on the old address
would need to subscribe again.

Still to do: add a short section to the privacy policy saying what the button keeps (a suggested wording is
below).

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

`assets/screens/` holds 60 screens from the app's screenshot tests (the app repository's
`docs/screenshots/`), converted to WebP. Six screens are left out because their pictures are drawn by the
test code rather than real photos: the photo editor's crop, erase and looks screens, Auto enhance,
Background remover and Stitch screenshots. Two gallery screens are cut short above drawn rows. The Chat tab
and some tools have no screenshot yet. When the app's screenshots change, convert the new ones and update the
list of screens in `index.html` (each `button.page` names its screenshot in `data-shot`).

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

The home page has a "Try it before everyone else" form (section `#test`). It posts to `/api/join-test`,
which runs `src/worker.js` (the only code on the site; `wrangler.jsonc` sends just `/api/*` to it).
Each sign-up is saved in the Cloudflare KV namespace **mediaandmore-testers** as a key
`tester:<email>` with the first name and time. Spam protection: a hidden field, a minimum fill time,
and at most 5 sign-ups per network per hour.

To see the list: Cloudflare dashboard > Storage & databases > Workers KV > mediaandmore-testers.
Copy the emails after `tester:` into Play Console > Test and release > Testing > Closed testing >
Testers (email list), then send each person the opt-in link Play Console shows there.

Sending an automatic email from the site needs a domain of your own on Cloudflare (Email Service
can't send from workers.dev).
