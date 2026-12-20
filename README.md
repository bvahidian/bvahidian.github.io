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
