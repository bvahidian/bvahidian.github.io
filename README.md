# bvahidian.github.io

Bahar Ay's personal site: https://bvahidian.github.io/

## Edit the content

All the site's text lives in **`content.json`**: hero, approach, logos, work, writing, CV, questions, contact and social links.

1. Edit `content.json`, either on GitHub (pencil icon, then "Create a new branch and start a pull request") or in this folder.
2. Merge the pull request. GitHub Actions runs `build.py` and publishes the site in about a minute.

Useful fields:
- `booking_url`: paste the Google Calendar booking link (`calendar.app.google/...`). Every "Book a call" button then opens it.
- `cv_pdf`: put the PDF in `assets/` and set this to `assets/your-file.pdf`. The Download PDF button switches on.
- `cv.entries`: add one item per role, as `{"when": "2024–now", "role": "Co-founder", "org": "Baachee.ai", "text": "…"}`.
- `writing.posts`: set `url` once an essay is published, and clear `status`.
- `site.updated`: change this date whenever the content changes.

If something is wrong, for example a missing logo file or an unknown icon, the build stops and says what to fix. The live site stays as it was.

## Preview on this computer

```
python3 build.py
open _site/index.html
```

## What's in the folder

| Path | What it is |
|---|---|
| `content.json` | All the site's text and settings |
| `build.py` | Turns content.json into the site (plus llms.txt, robots.txt, sitemap.xml and the schema) |
| `src/site.css` | The design |
| `assets/logos/` | Official logos: Baachee (brand kit), SaaS Bridge, Özyeğin University, Founder Institute |
| `assets/og-image.png` | The preview card shown when the link is shared |
| `icons/`, `favicon.ico` | The BA monogram icon set |
| `fonts/` | Baachee Grotesk |
| `AUDIT.md` | Search and AI visibility audit and to-do list |

## Checks after a change

- Google Rich Results Test: https://search.google.com/test/rich-results?url=https://bvahidian.github.io/
- Share preview on LinkedIn: https://www.linkedin.com/post-inspector/
- Schema validator: https://validator.schema.org/

## Brand kit (`brand/index.html`)

`brand/index.html` is kept in the repo only (not published). Open it locally; it shows the colours, type, icons, UI components and social media images. It is built from the same files as the site, so it never drifts.

- **Icons:** `icons/line/*.svg` (24 × 24, 1.5 stroke, `currentColor`). Add or edit an SVG there; the site and the kit pick it up on the next build. In `content.json`, `approach.steps[].icon` and `work.items[].icon` name the icon to show.
- **Social media images:** text is in `social/social.json`. Run `python3 social/render.py` (needs Google Chrome on this Mac) to remake every PNG in `social/out/` and the share card `assets/og-image.png`. Commit the new images with your change.

## Languages (EN, TR, NL)

English is in `content.json`. Turkish and Dutch are in `i18n/tr.json` and `i18n/nl.json`: they hold only the translated words, and anything missing falls back to English. The build writes `/`, `/tr/` and `/nl/` with a language switch, `hreflang` links, per-language share tags (Open Graph, X) and a sitemap that lists all three.

## Business card

The `card` block in `content.json` holds the card text (title, email, links, QR target). The site shows it as a flip card with a "Save contact" vCard. `python3 social/render.py` also remakes `assets/card/` (PNG front and back at 600 dpi, and a two-page print PDF at 91 × 61 mm: 85 × 55 mm plus 3 mm bleed). The QR code is drawn by `src/qr.py`.

## Logo and favicon

`icons/logo/` holds the BA mark with two gold shadow steps (light and dark) and the lockup with the name. `icons/favicon.svg` is the cartoon of Bahar with the pearl earring and Baachee's orange dot; the PNG app icons and `favicon.ico` are exported from it.

## Pulse (`/pulse/`)

A sourced trend page on AI-native agencies and growth, in EN, TR and NL, with a teaser on the home page. Text and numbers live in `content.json` under `pulse` (translations in `i18n/`). Every signal needs a `source` and a public `url`; update `updated` when you refresh it.

## Analytics

Google Tag Manager (`analytics.gtm_id`, GTM-NSFVJL7L) loads with Consent Mode v2: analytics storage stays denied until a visitor clicks OK in the cookie notice. GA4 (G-SJH45ERNG3) is set up inside the GTM container, so it is not loaded separately: one Google tag per page, as Google asks. `analytics.ga4_id` still works if GTM is ever removed.
