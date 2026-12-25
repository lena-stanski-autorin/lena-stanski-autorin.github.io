# Agent Instructions (`lena-stanski-autorin.github.io`)

Read this before modifying files in this repository.

## 1. Source of Truth & Build Workflow

- **Do not hand-edit generated HTML files** (`index.html`, `buecher/*/index.html`, `impressum/index.html`, `404.html`, `sitemap.xml`) in isolation. They are overwritten whenever `python3 scripts/build.py` runs — including by the daily GitHub Action (`.github/workflows/sync-podcast.yml`).
- Edit structured content in `data/site.json`, template markup in `scripts/build.py`, styles in `assets/css/`, and behavior in `assets/js/main.js`, then run:
  ```bash
  python3 scripts/build.py
  ```
- **Zero external build/runtime dependencies:** Keep `scripts/build.py` and `scripts/sync_podcast.py` strictly Python 3 standard library only, and keep the frontend plain HTML/CSS/vanilla JS.
- **Relative paths:** Keep asset and internal page links relative (`./`, `../`, `../../`) so the site works on both `https://<owner>.github.io/` and project subpaths.
- **Git repository format:** This repository uses Git's `sha256` object format (`object-format=sha256`) and is **public** (GitHub Pages Free). Never commit private notes, secrets, or personal data not meant to be public.

## 2. Privacy & Minimal-Third-Party-Request Rule (DSGVO)

- **Only one approved lightweight external beacon on initial load (GoatCounter):**
  - All fonts (`Fraunces`, `Cormorant Garamond`, `Plus Jakarta Sans`, `IBM Plex Mono`) must remain self-hosted WOFF2 files in `assets/fonts/`. Never load Google Fonts or external CDNs.
  - Never embed live Instagram feeds, Meta scripts, Google Analytics, ad trackers, or cookies.
  - Cookieless, EU-hosted **GoatCounter** (`https://gc.zgo.at/count.js` → `site.goatcounterUrl` in `data/site.json`, disclosed in Datenschutzerklärung section 4) is the only external script permitted on initial load.
  - Keep *LeYa – Dein Buchpodcast* behind the **2-click Spotify embed** (`Spotify-Player laden` mounts the iframe on user click; `Zurück zur Vorschau` removes it cleanly without persisting consent).
  - On the Spotify iframe, use `allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture"` and **omit `web-share`**.
  - Every external `<a href="https://...">` link must include `target="_blank" rel="noopener"`.

## 3. Content & Accuracy Guardrails

- **Language & tone:** German (`lang="de"`), warm first-person `"du"` tone; keep published English genre and trope labels (`Romantic Suspense`, `Forbidden Love`, `Age Gap`, `Grumpy x Sunshine`, etc.). Avoid formal `"Sie"`, English UI labels, and emojis.
- **Do not include book prices** anywhere on the site (link directly to Poppy Verlag's shop variants instead, so price changes never go stale).
- **Do not reintroduce outdated/incorrect book facts:** Never mention `Phantorion Verlag`, ISBN `978-3-911884-55-6`, an April 2026 release date, or `Farbschnitt` (sprayed edges).
- **No AI-generated imagery:** Poppy Verlag maintains a strict no-AI policy. Use only provided photos, official publisher assets, and clean geometric/vector SVG accents.
- **Legal page:** Never include the retired EU online dispute resolution link (`ec.europa.eu/consumers/odr`). Do not claim a signed GitHub AVV/DPA on a free personal `github.io` account.
- **Icons:** Use crisp inline stroke SVGs (`aria-hidden="true"`). Avoid Unicode arrow characters like `↗` (`U+2197`), which render as emoji on some platforms.

## 4. Design System & Layout Invariants

- **Home section order (author-first):** Header → Über mich → Buch → Instagram (above Podcast) → Podcast → Footer.
- **Header lockup:** Two lines (`Lena Stanski` / `Romance Autorin & Podcasterin` — always `&`, never `und`, no extra kicker). Nav links must remain on a single horizontal line at all widths (`Über` / `Insta` short labels at `<= 619px`).
- **Palette scoping:** Keep Dusty Forest (`#435C4C`) focused on the featured book band, portrait arch halo (`#7E9684`), podcast player screen, and footer (`#3B5243`) so future books in `data/site.json` can supply their own `theme` without redesigning the rest of the site.
- **Book-page specifics (*Sunlight on the Trigger*):**
  - Keep the Ironcliff Academy ridge silhouette (`book_horizon_html()`) **only** on the book page (never on the home page), aspect-ratio-locked (`300 / 86`) and merged inside one `opacity: 0.68` `#263B2D` wrapper to avoid overlap seams.
  - Keep `<= 619px` `.book-hero` on pixel-stopped gradients so the warm glow never drifts behind stacked gold text and reduces contrast below WCAG AA (`4.5:1`).
  - Keep `#inhaltshinweis` (`<details>`) collapsed by default; clicking `ab 18 Jahren · Inhaltshinweis` scrolls smoothly to it without auto-opening it.
  - No trailing bottom CTA banner and no Instagram sidebar card on the book page.
- **Responsive & foldable rules:**
  - Root wrapper uses `overflow-x: clip` (never `overflow: hidden`, which breaks `position: sticky`).
  - Four tiers: Desktop (`>= 900px`), Open foldable (`620–899px`, target `768px`), Standard phone (`370–619px`, target `390px`), Narrow fold cover (`<= 369px`, target `344px`).
  - **Foldable hinge clearance (`768px`):** Every 2-column grid uses `minmax(0, 1fr) minmax(0, 1fr)` with `column-gap: 56px` so no card, text block, or button intrudes within `28px` of `x = 384px` (`[356, 412]`). Keep `.legal-header` capped at `max-width: 324px` at `620–899px`.
  - **Arch corner clearance:** Keep `width: 100%` on `.book-arch` and ensure the book cover's top corners stay at least `12px` inside the arch curve at every viewport width.

## 5. Automated Behaviors

- **Pre-order auto-flip (`2027-01-12`, `Europe/Berlin`):** Both `assets/js/main.js` (client-side at midnight CET) and `scripts/build.py` (static HTML + meta descriptions via daily GitHub Action) switch pre-order copy (`Vorbestellen`, `Ab 12.01.2027`, `Erscheint`) to released copy (`Jetzt kaufen`, `Jetzt erhältlich`, `Erschienen`) and hide `[data-preorder-only]` elements. Override manually via `releaseOverride` (`"preorder"` | `"released"` | `null`) in `data/site.json`, or preview via `?release=released`.
- **Podcast sync (`scripts/sync_podcast.py`):** Preserves hand-curated summaries and keeps the newest non-explicit (`ohne Login`) episode in slot 4 so logged-out visitors always have an episode playable without signing into Spotify.

## 6. Verification Checklist After Changes

1. Run `python3 scripts/build.py`.
2. Verify no unexpected external network requests (only GoatCounter's `gc.zgo.at` / `goatcounter.com` beacon), zero console errors, and zero horizontal overflow across `1200`, `768`, `390`, and `344` px on Home, Book Page, and Impressum.
3. Verify `768px` foldable hinge clearance (`[356, 412]`), single-line nav, and `>= 12px` book-arch corner clearance.
4. Test interactive dialogs (`#preorder-modal`, `#contact-modal`, `#tropes-lightbox`), podcast tabs + 2-click Spotify toggle, and `?release=released`.

## 7. Open TODOs

- **Update cover image:** Replace `assets/img/sunlight-cover.webp` with a higher-resolution version.
