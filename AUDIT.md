# Search and AI visibility audit: bvahidian.github.io

Date: 20 December 2026. Covers Google, Bing, AI answer engines (ChatGPT, Perplexity, Claude, Gemini, Copilot), LinkedIn and X.

**Terms used here**
- **SEO** means showing up in classic search results.
- **AEO** (answer engine optimisation) means being the source an assistant quotes when someone asks a question.
- **GEO** (generative engine optimisation) means being described correctly when an AI writes about you.

All three depend on the same three things:
1. Bots can reach and read the site.
2. The site states plainly who you are.
3. Other trusted pages confirm it.

## Scorecard

| Area | Before | Now | Notes |
|---|---|---|---|
| Crawlable without JavaScript | Partly | Yes | All text is in the HTML when it is built, so even bots that don't run scripts read everything. |
| robots.txt | None | Yes | Search and AI crawlers are named and allowed, including Googlebot, Google-Extended, Bingbot, GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Applebot, LinkedInBot and Twitterbot. |
| sitemap.xml | None | Yes | Lists the home page, the links page and llms.txt. |
| llms.txt | None | Yes | A plain summary for AI assistants, served at /llms.txt and also at /llm.txt. |
| Structured data (schema.org) | None | Yes | Person, WebSite, ProfilePage, Organization (Baachee.ai, with you as founder) and FAQPage. |
| Identity links (sameAs, rel="me") | None | Yes | Links to LinkedIn, Medium, X and Instagram, so engines can tie the profiles to one person. |
| Title and description | Basic | Yes | Name, roles and keywords such as "AI-native agency", "growth", "consumer brands" and "mentor". |
| Share previews (LinkedIn, X, WhatsApp) | Photo only | Yes | A 1200×630 card with your name, roles and the growth line, plus Twitter card tags. |
| Answer-ready text | No | Yes | An "In short" section with four questions and direct answers, the format assistants quote. |
| Canonical URL | None | Yes | Points to https://bvahidian.github.io/ |
| Icons | Photo | Yes | A BA monogram favicon (SVG, ICO, PNG), an Apple touch icon and app icons in site.webmanifest. |
| Speed | Good | Good | Static HTML, one font file and small images, with no trackers or frameworks. |
| Original writing on the site | No | Placeholder | The 2026 essay is marked "Coming soon". Original writing is the main thing AI engines cite. |
| Search Console and Bing verified | No | **You** | See below. |
| Profiles link back to the site | No | **You** | See below. |

## What only you can do (in this order)

1. **Google Search Console**
   1. Go to search.google.com/search-console, then Add property, then URL prefix, and enter `https://bvahidian.github.io/`.
   2. Choose the "HTML tag" method and send me the code. I'll add it to the site.
   3. After verifying, submit `sitemap.xml` and click "Request indexing" for the home page.
2. **Bing Webmaster Tools** (bing.com/webmasters)
   1. Import from Google Search Console.
   2. Submit the sitemap.

   Bing's index feeds ChatGPT search, Microsoft Copilot and DuckDuckGo, and Perplexity also uses it.
3. **Link back from every profile, using the same wording**
   - **LinkedIn**:
     - Under Contact info, set Website to `https://bvahidian.github.io/` with type "Personal".
     - Add the site to **Featured**.
     - Suggested headline: `Co-founder, Baachee.ai · AI-native growth for consumer brands · Mentor, SaaS Bridge`. LinkedIn search ranks mostly on the headline and the About section, so use the phrase "AI-native growth" in both.
   - **X**: put the site in the Website field, use a bio that matches the headline, and pin a post that links to the site.
   - **Instagram**: add the site under Links.
   - **Medium**: add the site to your bio.
   - **Baachee.ai**: add a founder or team mention that links to this site. That is the strongest independent link you control.
4. **Publish the 2026 essay on this site.** Put it here first, then cross-post it to Medium and LinkedIn with a link back. AI answers cite the original page.
5. **One name everywhere.** Public profiles show "Bahar Ay (Bahar Faraji)". The site lists Bahar Faraji as an alternate name so engines can match the profiles. Tell me if you'd rather drop it.
6. **Optional, later:**
   - A custom domain such as baharay.com, which is more trusted and portable than github.io.
   - Answering on podcasts, panels and other people's posts that link to you. Mentions on other sites are how generative engines decide who you are.

## How each platform finds you

| Platform | What it reads | What we did | What's left |
|---|---|---|---|
| Google / Gemini / AI Overviews | Googlebot, schema, links | robots, sitemap, schema, FAQ | Search Console verification and sitemap |
| ChatGPT search / Copilot | Bing index, OAI-SearchBot | crawlers allowed, sitemap | Bing Webmaster Tools |
| Perplexity | PerplexityBot and Bing | crawler allowed, answer-ready text | Bing, and the essay on the site |
| Claude | ClaudeBot and search partners | crawler allowed, llms.txt | — |
| LinkedIn search | your LinkedIn profile only | share card for posts | Headline, About and Website field |
| X search | your X profile and posts | share card for links | Bio, website and a pinned post |

## Limits, stated plainly

- Google shows FAQ rich results mainly for government and health sites now. The FAQ markup still helps AI engines understand the page, but don't expect FAQ dropdowns in Google.
- No setting can force an AI to mention you. These changes remove the blockers and make the facts easy to quote, and mentions on other sites do the rest over months.
- The links page (/business-card/) is covered by this site's robots.txt and sitemap. It doesn't have its own schema yet.

## Keep it healthy

- Edit `content.json` and merge. The site rebuilds itself, and llms.txt, the schema and the sitemap update with it.
- Change `site.updated` whenever the content changes, because freshness counts.
- Run the checks in `README.md` after big changes.
