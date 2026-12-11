# Media&More! website

The website for the Media&More! Android app. A static site (plain HTML and CSS plus one small script,
no build step):

- `index.html`: the home page, with a phone that shows the app's real screens. Pick a tab and a screen to
  look around.
- `privacy.html`: the privacy policy (the developer's own text, unchanged, only restyled).
- `credits.html`: where every photo, video and recording in the screenshots comes from, and its licence.
- `404.html`, and Cloudflare's `_headers`.

How it looks and why: [DESIGN.md](DESIGN.md). The app's code lives in its own private repository; this one
holds only the site.

To see it on your computer, run `python3 -m http.server` in this folder and open http://localhost:8000.

## Still to fill in

- **Developer name** in `privacy.html`: "[Developer name as shown on Google Play]".
- **Google Play link**, once the app is published. For now each "Coming soon" badge (top bar, home page,
  footer, privacy page) is plain text, not a link. Then turn each one into a link to
  `https://play.google.com/store/apps/details?id=com.localmediatools.app`.

## The screenshots

`assets/screens/` holds 60 screens from the app's screenshot tests (the app repository's
`docs/screenshots/`), converted to WebP. Six screens are left out because their pictures are drawn by the
test code rather than real photos: the photo editor's crop, erase and looks screens, Auto enhance,
Background remover and Stitch screenshots. Two gallery screens are cut short above drawn rows. The Chat tab
and some tools have no screenshot yet. When the app's screenshots change, convert the new ones and update the
list of screens in `index.html` (each `button.page` names its screenshot in `data-shot`).

## Publish it free

### Cloudflare Pages (works while this repository is private)

1. Sign in or create a free account at https://dash.cloudflare.com.
2. Go to **Workers & Pages › Create › Pages › Connect to Git**, connect GitHub and allow access to this
   repository only.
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

### GitHub Pages (needs the repository to be public)

GitHub Pages is free only for public repositories. If you make this one public (**Settings › General ›
Danger Zone › Change visibility**), turn on **Settings › Pages › Deploy from a branch**, branch `main`,
folder `/ (root)`. The site is then at `https://<your-user>.github.io/<repository>/`. The `_headers` file
only works on Cloudflare; GitHub Pages ignores it.
