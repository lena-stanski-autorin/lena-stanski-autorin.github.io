# Lena Stanski – Author Website

Static German author website for **Lena Stanski** (*Romance Autorin & Podcasterin*), hosted on GitHub Pages at [lena-stanski-autorin.github.io](https://lena-stanski-autorin.github.io/).

Built with zero runtime frameworks, self-hosted WOFF2 typography, cookieless EU-hosted analytics, and a small Python 3 standard-library static generator.

## Repository Structure

```text
.
├── data/site.json                  # Single source of truth for author, books, podcast & contact copy
├── scripts/
│   ├── build.py                    # Generates HTML pages & sitemap.xml from data/site.json
│   ├── sync_podcast.py             # Syncs new LeYa Spotify episodes (Python stdlib only)
│   └── import_images.py            # Converts source images to WebP in assets/img/
├── assets/
│   ├── css/
│   │   ├── tokens.css              # Palette, typography tokens & @font-face declarations
│   │   ├── site.css                # Shared layout, home page, legal page & modals
│   │   └── book.css                # Book page hero, academy horizon, body & lightbox
│   ├── js/main.js                  # Modals, lightbox, 2-click Spotify embed & release-date flip
│   ├── fonts/                      # Self-hosted WOFF2 (Fraunces, Cormorant Garamond, Plus Jakarta Sans, IBM Plex Mono)
│   └── img/                        # WebP images + SVG favicon
├── .github/workflows/
│   └── sync-podcast.yml            # Daily scheduled podcast sync & release-date rebuild
├── index.html                      # Generated home page
├── buecher/<slug>/index.html       # Generated book pages
├── impressum/index.html            # Generated Impressum & Datenschutzerklärung
├── 404.html                        # Generated 404 page
├── sitemap.xml                     # Generated sitemap
├── robots.txt
└── .nojekyll
```

## Local Development

Preview locally using Python's built-in HTTP server:

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

Then open:
- Home: `http://127.0.0.1:8765/`
- Book page: `http://127.0.0.1:8765/buecher/sunlight-on-the-trigger/`
- Impressum & Datenschutz: `http://127.0.0.1:8765/impressum/`
- Preview post-release state (`2027-01-12` flip): append `?release=released` to the home or book URL.

## Updating Content & Adding Books

1. Edit `data/site.json` (or templates in `scripts/build.py`).
2. Rebuild all HTML files and `sitemap.xml`:
   ```bash
   python3 scripts/build.py
   ```
3. Commit and push to `main` — GitHub Pages redeploys automatically.

**Adding a second book:** Append a new book object to `books[]` in `data/site.json` and run `python3 scripts/build.py`. When `books.length > 1`, the generator automatically creates `buecher/<slug>/index.html`, reveals the **Im Bücherregal** shelf on the home page, switches the navigation label from `Buch` to `Bücher`, and switches the hero CTA to `Zu meinen Büchern`.

## Automated Daily Sync

`.github/workflows/sync-podcast.yml` runs daily at `07:15 UTC` (and can be triggered manually via **Actions → Run workflow**):
- Checks Spotify's public show embed for new *LeYa – Dein Buchpodcast* episodes (zero API keys required; keeps the newest non-explicit episode in slot 4 so logged-out visitors can still play an episode without signing in).
- Rebuilds the static site via `scripts/build.py`, automatically flipping *Sunlight on the Trigger* from pre-order to available on `2027-01-12` (`Europe/Berlin`) in both static HTML/meta tags and client-side JS.

## Analytics (GoatCounter)

- **Dashboard:** [lena-stanski-autorin-github.goatcounter.com](https://lena-stanski-autorin-github.goatcounter.com/)
- **Setup:** Configured via `site.goatcounterUrl` in `data/site.json` and injected into the HTML `<head>` by `scripts/build.py` (loads `https://gc.zgo.at/count.js` asynchronously).
- **Privacy:** GoatCounter is open-source, cookie-free, and EU-hosted (Hetzner Germany/Finland), so it tracks daily visits, top pages, referrers, and countries without setting cookies or requiring a consent banner. Disclosed in `impressum/index.html` (Datenschutzerklärung, section 4).

