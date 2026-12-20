"""Builds /kit/: Bahar Ay's personal brand kit page (colours, type, icons,
UI components, social media kit). Called from build.py; reads the same
content.json, site.css, icons/line/ and social/ files, so it never drifts."""
import html, json, os, re


def e(s):
    return html.escape(str(s))


SOCIAL = [  # file, title, size to upload, where it goes
    ("linkedin-banner", "LinkedIn banner", "1584 × 396", "Profile background. Left side stays clear for your photo."),
    ("x-header", "X header", "1500 × 500", "Header image. Lower left stays clear for your photo."),
    ("profile-photo", "Profile photo", "800 × 800", "LinkedIn, X, Instagram, Medium. Crops to a circle."),
    ("avatar-monogram", "Monogram avatar", "800 × 800", "Where a photo is not right: Calendar, Slack, GitHub."),
    ("post-quote", "Quote post", "1080 × 1350", "LinkedIn and Instagram feed, 4:5."),
    ("post-announcement", "Announcement post", "1080 × 1350", "New essay, talk or launch."),
    ("carousel-cover", "Carousel · cover", "1080 × 1350", "Slide 1 of 6. Upload as PDF document on LinkedIn."),
    ("carousel-signal", "Carousel · Signal", "1080 × 1350", "Slide 2 of 6."),
    ("carousel-experiment", "Carousel · Experiment", "1080 × 1350", "Slide 3 of 6."),
    ("carousel-learn", "Carousel · Learn", "1080 × 1350", "Slide 4 of 6."),
    ("carousel-scale", "Carousel · Scale", "1080 × 1350", "Slide 5 of 6."),
    ("carousel-closing", "Carousel · closing", "1080 × 1350", "Slide 6 of 6."),
    ("story-book-call", "Story · book a call", "1080 × 1920", "Instagram and LinkedIn story, 9:16."),
]

ICON_GROUPS = [
    ("Profiles", ["linkedin", "x", "instagram", "medium", "links", "globe", "mail"]),
    ("Roles", ["cofounder", "mentor", "growth", "briefcase", "user"]),
    ("AI-native growth loop", ["signal", "experiment", "learn", "scale", "loop", "spark"]),
    ("Actions", ["calendar", "file", "download", "writing", "quote", "question"]),
    ("Interface", ["arrow-right", "arrow-up-right", "menu", "close", "plus", "check"]),
]

COLOURS = [  # token, name, role, text colour on it
    ("--bg", "Linen", "Page ground", "--ink"),
    ("--card", "Paper", "Cards and raised surfaces", "--ink"),
    ("--line", "Hairline", "Rules, borders, dividers", "--ink"),
    ("--ink", "Ink", "Headings, primary button", "--bg"),
    ("--body", "Umber", "Body text", "--bg"),
    ("--muted", "Stone", "Captions, meta text", "--bg"),
    ("--brass", "Brass", "The one accent on light", "--bg"),
    ("--brass-light", "Champagne", "The one accent on dark", "--deep"),
    ("--on-deep", "Ivory", "Text on dark bands", "--deep"),
    ("--muted-deep", "Taupe", "Quiet text on dark", "--deep"),
]


def luminance(hexv):
    r, g, b = (int(hexv[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = sorted([luminance(a), luminance(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def build(c, css, icons, root, extras=None):
    extras = extras or {}
    p, s, h = c["person"], c["site"], c["hero"]
    tokens = dict(re.findall(r"(--[a-z-]+):(#[0-9a-f]{6})", css))
    css = css.replace("url(fonts/", "url(../fonts/")

    swatches = ""
    for tok, name, role, on in COLOURS:
        hexv, fg = tokens[tok], tokens[on]
        ratio = contrast(hexv, fg)
        swatches += (f'<li><div class="sw" style="background:var({tok});color:var({on})"><span>Aa</span>'
                     f'<small>{ratio:.1f}:1</small></div><b>{e(name)}</b><code>{e(hexv)}</code>'
                     f'<code>{e(tok)}</code><p>{e(role)}</p></li>')

    def svg(n, cls="ico"):
        return f'<svg class="{cls}" data-i="{n}" viewBox="0 0 24 24" aria-hidden="true"><g class="sh">{icons[n]}</g><g class="fg">{icons[n]}{extras.get(n, "")}</g></svg>'

    listed = {n for _, ns in ICON_GROUPS for n in ns}
    missing = sorted(set(icons) - listed)
    groups = ICON_GROUPS + ([("More", missing)] if missing else [])
    icon_html = ""
    for title, names in groups:
        cells = "".join(f'<li><a href="../icons/line/{n}.svg" download title="Download {e(n)}.svg">{svg(n, "big")}<span>{e(n)}</span></a></li>' for n in names)
        icon_html += f'<h3 class="sub">{e(title)}</h3><ul class="icons">{cells}</ul>'

    social_html = ""
    for f, title, size, use in SOCIAL:
        social_html += (f'<figure class="shot shot-{f.split("-")[0]}"><a href="../social/out/{f}.png" target="_blank" rel="noopener">'
                        f'<img src="../social/out/{f}.png" alt="{e(title)}" loading="lazy"></a><figcaption><b>{e(title)}</b>'
                        f'<span>{e(size)}</span><p>{e(use)}</p><a class="dl" href="../social/out/{f}.png" download>{svg("download")}Download PNG</a></figcaption></figure>')

    app_icons = "".join(f'<figure><img src="../icons/{f}" alt="" width="{w}" height="{w}"><figcaption>{e(lbl)}</figcaption></figure>'
                        for f, w, lbl in [("favicon.svg", 64, "favicon.svg"), ("apple-touch-icon.png", 64, "Apple touch 180"),
                                          ("icon-192.png", 64, "App 192"), ("icon-maskable-512.png", 64, "Maskable 512")])

    logos = "".join(f'<li><span class="logo"><img src="../{e(a["logo"])}" alt="{e(a["name"])}" style="height:{int(a.get("logo_height", 32))}px"></span><span class="role">{e(a["role"])}</span></li>'
                    for a in c["affiliations"]["items"])

    roles = '<span aria-hidden="true">·</span>'.join(f"<b>{e(r)}</b>" for r in h["roles"])

    return f"""<!DOCTYPE html>
<html lang="{e(s["lang"])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Brand kit · {e(p["name"])}</title>
<meta name="description" content="{e(p["name"])}'s personal brand kit: colours, type, line icons, UI components and social media templates.">
<meta name="robots" content="noindex,nofollow">
<link rel="canonical" href="{e(s["url"])}kit/">
<link rel="icon" href="../favicon.ico" sizes="48x48">
<link rel="icon" href="../icons/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="{e(s["theme_color"])}">
<style>
{css}
/* Kit page */
.kit-hero{{padding-top:96px;padding-bottom:72px}}
.kit-hero h1{{font-size:80px;line-height:.98;letter-spacing:-0.03em}}
.kit-hero p.lead{{font-size:20px;color:var(--body);max-width:32em;margin:24px 0 0}}
.toc{{display:flex;flex-wrap:wrap;gap:10px;margin:40px 0 0;padding:0;list-style:none}}
.toc a{{display:inline-flex;align-items:center;min-height:40px;padding:0 18px;border:1px solid var(--line);border-radius:999px;text-decoration:none;font-size:14px;color:var(--body)}}
.toc a:hover{{border-color:var(--brass);color:var(--ink)}}
.kit h2{{font-size:40px;line-height:1.05;margin-bottom:12px}}
.kit .intro{{color:var(--body);max-width:36em;margin:0 0 48px}}
h3.sub{{font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);font-weight:500;margin:40px 0 16px}}
.swatches{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(5,1fr);gap:24px 20px}}
.sw{{aspect-ratio:4/3;border:1px solid var(--line);border-radius:2px;display:flex;justify-content:space-between;align-items:flex-end;padding:12px 14px;margin-bottom:12px}}
.sw span{{font-size:28px;font-stretch:87.5%;font-weight:500;line-height:1}}
.sw small{{font-size:11px;letter-spacing:.06em;opacity:.85}}
.swatches b{{display:block;font-weight:500}}
.swatches code{{display:inline-block;font:12px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted);margin-right:8px}}
.swatches p{{margin:4px 0 0;font-size:13px;color:var(--body);line-height:1.4}}
.type-row{{display:grid;grid-template-columns:200px 1fr;gap:32px;align-items:baseline;padding:24px 0;border-top:1px solid var(--line)}}
.type-row code{{font:12px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted)}}
.icons{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(112px,1fr));border-top:1px solid var(--line);border-left:1px solid var(--line)}}
.icons li{{border-right:1px solid var(--line);border-bottom:1px solid var(--line)}}
.icons a{{display:flex;flex-direction:column;align-items:center;gap:12px;padding:24px 8px 16px;text-decoration:none;color:var(--ink)}}
.icons a:hover{{background:var(--card);color:var(--brass)}}
.icons span{{font:11px/1 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted)}}
.big{{width:32px;height:32px;fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}}
.spec{{display:flex;flex-wrap:wrap;gap:8px 24px;font-size:14px;color:var(--body);margin:0 0 8px;padding:0;list-style:none}}
.spec b{{font-weight:500;color:var(--ink)}}
.comp{{border:1px solid var(--line);background:var(--card);padding:40px;margin-bottom:24px;position:relative}}
.comp>.tag{{position:absolute;top:0;left:0;transform:translateY(-50%);margin-left:24px;background:var(--bg);padding:0 10px;font:11px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted)}}
.comp.dark{{background:var(--deep);color:var(--on-deep);border-color:var(--deep)}}
.row{{display:flex;flex-wrap:wrap;gap:16px;align-items:center}}
.comp .roles{{margin:0}}
.chip{{display:inline-flex;align-items:center;gap:8px;min-height:32px;padding:0 14px;border:1px solid var(--line);border-radius:999px;font-size:13px;color:var(--body);background:var(--bg)}}
.chip .ico{{width:14px;height:14px;stroke:var(--brass)}}
.chip.on{{border-color:var(--brass);color:var(--ink)}}
.dot{{width:6px;height:6px;border-radius:50%;background:var(--brass);display:inline-block}}
.mini-portrait{{width:180px}}
.comp .aff{{padding:0;background:none}}
.comp .aff ul{{grid-template-columns:repeat(4,1fr)}}
.apps{{display:flex;gap:28px;flex-wrap:wrap}}
.apps figure{{margin:0;text-align:center}}
.apps img{{display:block;border-radius:14px;margin:0 auto 10px;box-shadow:0 1px 0 var(--line)}}
.apps figcaption{{font:11px/1.4 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted)}}
.gallery{{display:grid;grid-template-columns:repeat(3,1fr);gap:40px 28px}}
.shot{{margin:0}}
.shot img{{display:block;width:100%;height:auto;border:1px solid var(--line);background:var(--card)}}
.shot-linkedin,.shot-x{{grid-column:1/-1}}
.shot figcaption{{padding-top:14px;display:grid;grid-template-columns:1fr auto;gap:2px 16px}}
.shot figcaption b{{font-weight:500}}
.shot figcaption span{{font:12px/1.8 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted)}}
.shot figcaption p{{grid-column:1/-1;margin:0;font-size:14px;color:var(--body)}}
.dl{{grid-column:1/-1;display:inline-flex;align-items:center;gap:6px;font-size:14px;margin-top:6px;color:var(--brass);text-decoration:none;justify-self:start}}
.dl .ico{{width:15px;height:15px}}
.dl:hover{{text-decoration:underline}}
.rules{{display:grid;grid-template-columns:1fr 1fr;gap:24px}}
.rules div{{border-top:1px solid var(--brass);padding-top:16px}}
.rules h3{{font-size:20px;margin-bottom:8px}}
.rules ul{{margin:0;padding-left:18px;color:var(--body)}}
.back{{display:inline-flex;align-items:center;gap:8px;text-decoration:none;font-size:14px;color:var(--body)}}
.back .ico{{width:16px;height:16px;transform:rotate(180deg)}}
@media(max-width:900px){{
 .swatches{{grid-template-columns:repeat(2,1fr)}}
 .gallery{{grid-template-columns:repeat(2,1fr)}}
 .comp .aff ul{{grid-template-columns:repeat(2,1fr);gap:28px 0}}
 .rules{{grid-template-columns:1fr}}
 .type-row{{grid-template-columns:1fr;gap:8px}}
}}
@media(max-width:560px){{
 .kit-hero{{padding-top:56px;padding-bottom:48px}} .kit-hero h1{{font-size:52px}}
 .gallery{{grid-template-columns:1fr}}
 .comp{{padding:28px 20px}}
}}
</style>
</head>
<body class="kit">
<header class="top" id="top">
 <div class="wrap">
  <a class="brand" href="{e(s["url"])}">{e(p["name"])}</a>
  <a class="back" href="{e(s["url"])}">{svg("arrow-right")}Live site</a>
 </div>
</header>
<main>
<div class="wrap kit-hero">
 <p class="label">Brand kit</p>
 <h1 >Quiet, warm,<br>precise.</h1>
 <p class="lead">Everything that makes {e(p["name"])}'s site and social channels look like one person: colours, type, {len(icons)} line icons, the UI components and ready-to-post social images.</p>
 <ul class="toc"><li><a href="#colour">Colour</a></li><li><a href="#type">Type</a></li><li><a href="#icons">Icons</a></li><li><a href="#components">Components</a></li><li><a href="#social">Social media</a></li><li><a href="#rules">Rules</a></li></ul>
</div>

<section id="colour"><div class="wrap">
 <p class="label">Colour</p><h2>Linen, ink and one brass accent</h2>
 <p class="intro">Warm neutrals do the work; brass is used once per view. The number on each swatch is its text contrast, all at least 4.5:1.</p>
 <ul class="swatches">{swatches}</ul>
</div></section>

<section id="type"><div class="wrap">
 <p class="label">Type</p><h2>Baachee Grotesk, one family</h2>
 <p class="intro">Headings use the narrow width (87.5%) at weight 500 with tight spacing; text uses the normal width at 400. Labels are small capitals with wide spacing.</p>
 <div class="type-row"><code>Display · 96 / 500 · 87.5%</code><span style="font-size:clamp(48px,8vw,96px);font-stretch:87.5%;font-weight:500;letter-spacing:-0.03em;line-height:.96">{e(p["name"])}</span></div>
 <div class="type-row"><code>Heading · 40 / 500</code><span style="font-size:40px;font-stretch:87.5%;font-weight:500;letter-spacing:-0.02em;line-height:1.05">AI drafts. A person decides.</span></div>
 <div class="type-row"><code>Title · 24 / 500</code><span style="font-size:24px;font-stretch:87.5%;font-weight:500">Why the AI-native agency matters</span></div>
 <div class="type-row"><code>Lead · 20 / 400</code><span style="font-size:20px;color:var(--body)">{e(h["lead"])}</span></div>
 <div class="type-row"><code>Body · 16 / 400</code><span style="color:var(--body)">Many small tests, shipped fast, instead of one big bet. People judge what worked and why.</span></div>
 <div class="type-row"><code>Label · 12 / 500 · caps</code><span class="label" style="margin:0">AI-native growth</span></div>
</div></section>

<section id="icons"><div class="wrap">
 <p class="label">Icons</p><h2>{len(icons)} line icons</h2>
 <ul class="spec"><li><b>Grid</b> 24 × 24</li><li><b>Stroke</b> 1.5, round ends</li><li><b>Shadow</b> champagne echo, 1px down-right</li><li><b>Colour</b> currentColor</li><li><b>Files</b> icons/line/*.svg</li></ul>
 <p class="intro">Click an icon to download its SVG. The site reads these same files, so a change here changes the site.</p>
 {icon_html}
 <h3 class="sub">Logo · BA with two gold shadow steps</h3>
 <div class="apps" style="gap:20px">
  <a href="../icons/logo/mark.svg" download style="background:var(--card);border:1px solid var(--line);padding:28px 36px"><img src="../icons/logo/mark.svg" alt="BA mark" style="height:72px;width:auto;box-shadow:none;border-radius:0;margin:0"></a>
  <a href="../icons/logo/mark-on-dark.svg" download style="background:var(--deep);padding:28px 36px"><img src="../icons/logo/mark-on-dark.svg" alt="BA mark on dark" style="height:72px;width:auto;box-shadow:none;border-radius:0;margin:0"></a>
  <a href="../icons/logo/lockup.svg" download style="background:var(--card);border:1px solid var(--line);padding:28px 36px;display:grid;place-items:center"><img src="../icons/logo/lockup.svg" alt="Bahar Ay lockup" style="height:48px;width:auto;box-shadow:none;border-radius:0;margin:0"></a>
  <a href="../icons/logo/lockup-on-dark.svg" download style="background:var(--deep);padding:28px 36px;display:grid;place-items:center"><img src="../icons/logo/lockup-on-dark.svg" alt="Bahar Ay lockup on dark" style="height:48px;width:auto;box-shadow:none;border-radius:0;margin:0"></a>
 </div>
 <h3 class="sub">App and browser icons · Bahar, with the pearl earring and Baachee's orange dot</h3>
 <div class="apps">{app_icons}</div>
</div></section>

<section id="components"><div class="wrap">
 <p class="label">Components</p><h2>The pieces the site is built from</h2>
 <p class="intro">Live examples, using the site's own styles.</p>

 <div class="comp"><span class="tag">Buttons</span>
  <div class="row"><a class="btn solid" href="#components">{svg("calendar")}Book a call{svg("arrow-right")}</a><a class="btn ghost" href="#components">{svg("file")}View CV</a><a class="btn ghost" href="#components" aria-disabled="true">{svg("download")}Download PDF</a></div>
 </div>
 <div class="comp dark"><span class="tag">Buttons on dark</span>
  <div class="row"><a class="btn light" href="#components">{svg("calendar")}Book a call</a><a class="btn ghost-light" href="#components">{svg("linkedin")}LinkedIn</a></div>
 </div>
 <div class="comp"><span class="tag">Label, roles, chips</span>
  <p class="label hero-label" style="display:flex;align-items:center;gap:14px"><span style="width:40px;height:1px;background:var(--brass)"></span>{e(h["eyebrow"])}</p>
  <div class="hero" style="padding:0;background:none;overflow:visible"><p class="roles">{roles}</p></div>
  <div class="row" style="margin-top:24px"><span class="chip on">{svg("signal")}Signal</span><span class="chip">{svg("experiment")}Experiment</span><span class="chip">{svg("learn")}Learn</span><span class="chip">{svg("scale")}Scale</span><span class="chip"><i class="dot"></i>Coming soon</span></div>
 </div>
 <div class="comp"><span class="tag">Portrait frame and ornament</span>
  <div class="row" style="gap:56px;align-items:flex-start">
   <figure class="portrait mini-portrait" style="margin:14px 0 0"><div class="frame"><img src="../{e(p["photo"])}" alt="" width="480" height="600"></div><figcaption>{e(h["portrait_caption"])}</figcaption></figure>
   <div style="flex:1;min-width:220px;align-self:center"><div class="orn" style="margin:0" aria-hidden="true"><i></i></div></div>
  </div>
 </div>
 <div class="comp"><span class="tag">Cards</span>
  <div class="roles-grid" style="margin-top:0">{"".join(f'<article class="role">{('<span class="ico-tile">' + svg(it["icon"], "role-ico") + '</span>') if it.get("icon") else ""}<p class="when">{e(it["kicker"])}</p><h3>{e(it["title"])}</h3><p>{e(it["text"])}</p></article>' for it in c["work"]["items"])}</div>
 </div>
 <div class="comp"><span class="tag">Question</span>
  <div class="faq" style="margin:0"><details open><summary>{e(c["faq"]["items"][0]["q"])}</summary><p>{e(c["faq"]["items"][0]["a"])}</p></details><details><summary>{e(c["faq"]["items"][1]["q"])}</summary><p>{e(c["faq"]["items"][1]["a"])}</p></details></div>
 </div>
 <div class="comp dark"><span class="tag">Logo band</span>
  <div class="aff"><p class="label">{e(c["affiliations"]["label"])}</p><ul>{logos}</ul></div>
 </div>
</div></section>

<section id="social"><div class="wrap">
 <p class="label">Social media</p><h2>Ready to post</h2>
 <p class="intro">Banners, profile images, posts, a six-slide carousel and a story, in the site's colours and type. Each file is twice the listed size, so it stays sharp on every screen. Text lives in <code>social/social.json</code>; run <code>python3 social/render.py</code> to remake them.</p>
 <div class="gallery">{social_html}</div>
</div></section>

<section id="rules"><div class="wrap">
 <p class="label">Rules</p><h2>Keep it quiet</h2>
 <div class="rules" style="margin-top:40px">
  <div><h3>Do</h3><ul><li>Linen or ink grounds, never both in one card.</li><li>One brass accent per view: a word, a line or an icon.</li><li>Thin lines, generous space, left-aligned text.</li><li>Real photos of Bahar, warm and unfiltered.</li></ul></div>
  <div><h3>Avoid</h3><ul><li>Gradients, glows, shadows and stock images.</li><li>More than one accent colour, or filled icons.</li><li>Numbers or claims that are not true and checked.</li><li>Changing partner logos: use the official files.</li></ul></div>
 </div>
</div></section>
</main>
<footer style="padding:48px 0"><div class="wrap" style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:16px;font-size:14px"><span>{e(c["footer"]["copyright"])}</span><a href="{e(s["url"])}" style="color:var(--brass-light)">{e(s["url"])}</a></div></footer>
</body>
</html>
"""
