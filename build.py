#!/usr/bin/env python3
"""Build bvahidian.github.io from content.json.

Usage:  python3 build.py        -> writes the finished site to _site/
Open _site/index.html to preview. GitHub Actions runs the same script on every
merge to main and publishes _site/ to GitHub Pages. Standard library only.
"""
import html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "_site")
STATIC = ["avatar.jpg", "favicon.ico", "fonts", "icons", "assets"]

AI_AND_SEARCH_BOTS = [
    "Googlebot", "Google-Extended", "Bingbot", "Applebot", "Applebot-Extended",
    "DuckDuckBot", "DuckAssistBot", "GPTBot", "OAI-SearchBot", "ChatGPT-User",
    "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User",
    "CCBot", "Amazonbot", "meta-externalagent", "YouBot", "MistralAI-User",
    "LinkedInBot", "Twitterbot", "facebookexternalhit", "Slackbot",
]

ICON_DIR = os.path.join(ROOT, "icons", "line")


def load_icons():
    out = {}
    for f in sorted(os.listdir(ICON_DIR)):
        if f.endswith(".svg"):
            svg = open(os.path.join(ICON_DIR, f), encoding="utf-8").read()
            out[f[:-4]] = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1).strip()
    return out


# Extra hidden parts that let an icon act out its meaning (bubbles, light rays); shown only in motion.
ICON_EXTRAS = {
    "experiment": '<circle class="x bub" cx="10.6" cy="16.6" r=".8" style="animation-delay:.15s"/><circle class="x bub" cx="12.2" cy="15.6" r=".55" style="animation-delay:.35s"/>',
    "learn": '<path class="x ray" d="M12 .8v1.2M4.6 3.8l.9.9M19.4 3.8l-.9.9M2.2 10.2h1.2M20.6 10.2h1.2"/>',
}
ICONS = load_icons()



def e(s):
    return html.escape(str(s), quote=True)


def merge(base, over):
    """Language file over the English base: dicts merge, lists of dicts merge item by item."""
    if isinstance(base, dict) and isinstance(over, dict):
        out = dict(base)
        for k, v in over.items():
            out[k] = merge(base[k], v) if k in base else v
        return out
    if isinstance(base, list) and isinstance(over, list) and all(isinstance(x, dict) for x in base):
        return [merge(base[i], over[i]) if i < len(over) else base[i] for i in range(len(base))]
    return over


def avatar_svg():
    svg = open(os.path.join(ROOT, "icons", "logo", "avatar-square.svg"), encoding="utf-8").read()
    return svg.replace("<svg ", '<svg aria-hidden="true" ', 1)


def analytics_head(c):
    """Google Tag Manager with Consent Mode v2: nothing is stored until the visitor accepts."""
    an = c.get("analytics", {})
    gid, ga = an.get("gtm_id"), an.get("ga4_id")
    if not (gid or ga):
        return ""
    return ("<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
            "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',wait_for_update:500});"
            "try{if(localStorage.getItem('ba-consent')==='granted')gtag('consent','update',{analytics_storage:'granted'})}catch(e){}"
            "gtag('js',new Date());"
            + (f"gtag('config','{html.escape(ga)}');" if ga else "")
            + ("dataLayer.push({'gtm.start':new Date().getTime(),event:'gtm.js'});" if gid else "") + "</script>\n"
            + (f'<script async src="https://www.googletagmanager.com/gtag/js?id={html.escape(ga)}"></script>\n' if ga else "")
            + (f'<script async src="https://www.googletagmanager.com/gtm.js?id={html.escape(gid)}"></script>' if gid else ""))


def consent_banner(c):
    if not (c.get("analytics", {}).get("gtm_id") or c.get("analytics", {}).get("ga4_id")):
        return ""
    ui = c["ui"]
    return (f'<div class="consent" id="consent" role="region" aria-label="Cookies" hidden><p>{e(ui["consent_text"])}</p>'
            f'<div><button class="btn ghost" data-c="denied">{e(ui["consent_no"])}</button>'
            f'<button class="btn solid" data-c="granted">{e(ui["consent_yes"])}</button></div></div>\n'
            "<script>(function(){var b=document.getElementById('consent'),v;try{v=localStorage.getItem('ba-consent')}catch(e){}"
            "if(!v)b.hidden=false;b.addEventListener('click',function(ev){var t=ev.target.closest('[data-c]');if(!t)return;var c=t.getAttribute('data-c');"
            "try{localStorage.setItem('ba-consent',c)}catch(e){}if(c==='granted')gtag('consent','update',{analytics_storage:'granted'});b.hidden=true})})();</script>")


def agency_cover(c, po):
    """Essay cover: a still, minimal Baachee mark: one ring, four loop points, the spark and the Baachee dot."""
    cv = c["writing"]["cover"]
    pts = [(200, 58), (342, 200), (200, 342), (58, 200)]
    nodes = "".join(f'<rect x="{x-4}" y="{y-4}" width="8" height="8" transform="rotate(45 {x} {y})"/>' for x, y in pts)
    pillars = '<i aria-hidden="true"></i>'.join(f"<span>{e(p)}</span>" for p in cv["pillars"])
    return (f'<div class="cover-ph cv" aria-hidden="true">'
            f'<p class="cv-brand"><b class="cv-dot"></b>{e(cv["brand"])}</p><p class="cv-line">{e(cv["line"])}</p>'
            f'<svg class="cv-orbit" viewBox="0 0 400 400"><circle class="cv-r1" cx="200" cy="200" r="142"/>'
            f'<g class="cv-nodes">{nodes}</g><g transform="translate(152 152) scale(4)" class="cv-spark">{ICONS["spark"]}</g></svg>'
            f'<p class="cv-pillars">{pillars}</p>'
            f'<span class="cp-kicker">{e(po["kind"])} · {e(po["year"])}</span></div>')


def logo_mark():
    svg = open(os.path.join(ROOT, "icons", "logo", "mark-tight.svg"), encoding="utf-8").read()
    return svg.replace("<svg ", '<svg class="mark" aria-hidden="true" ', 1)


def icon(name, cls="ico"):
    body = re.sub(r"<(path|circle|rect|ellipse|line|polyline)\b", r'<\1 pathLength="1"', ICONS[name])
    extra = ICON_EXTRAS.get(name, "")
    return (f'<svg class="{cls}" data-i="{name}" viewBox="0 0 24 24" aria-hidden="true">'
            f'<g class="sh">{body}</g><g class="fg">{body}{extra}</g></svg>')


def ext(url):
    return ' target="_blank" rel="noopener"' if url.startswith("http") else ""


def jsonld(c, lang):
    site = c["site"]["url"]
    here = site + lang["path"]
    p = c["person"]
    same_as = [s["url"] for s in c["social"] if "github.io" not in s["url"]]
    person = {
        "@type": "Person", "@id": site + "#person", "name": p["name"],
        "alternateName": p["also_known_as"], "url": site, "image": site + p["photo"],
        "jobTitle": p["job_title"], "description": c["site"]["description"],
        "knowsAbout": p["knows_about"], "sameAs": same_as,
    }
    orgs = {"founder": [], "affiliation": [], "alumniOf": []}
    for a in c["affiliations"]["items"]:
        org = {"@type": "Organization", "name": a["name"], "url": a["url"]}
        if a.get("locality"):
            org["address"] = {"@type": "PostalAddress", "addressLocality": a["locality"],
                              "addressRegion": a.get("region", ""), "addressCountry": a.get("country", "")}
        if a["schema"] == "alumniOf":
            org["@type"] = ["Organization", "EducationalOrganization"]
        orgs[a["schema"]].append(org)
    if orgs["founder"]:
        person["worksFor"] = orgs["founder"]
    if orgs["affiliation"]:
        person["affiliation"] = orgs["affiliation"]
    if orgs["alumniOf"]:
        person["alumniOf"] = orgs["alumniOf"]
    graph = [
        person,
        {"@type": "WebSite", "@id": site + "#website", "url": site, "name": p["name"],
         "inLanguage": [l["code"] for l in c["languages"]], "publisher": {"@id": site + "#person"}},
        {"@type": "ProfilePage", "@id": here + "#profile", "url": here, "name": c["site"]["title"],
         "inLanguage": lang["code"], "description": c["site"]["description"],
         "dateModified": c["site"]["updated"], "mainEntity": {"@id": site + "#person"},
         "isPartOf": {"@id": site + "#website"}},
    ]
    for a in c["affiliations"]["items"]:
        if a["schema"] == "founder":
            org = {"@type": "Organization", "name": a["name"], "url": a["url"], "founder": {"@id": site + "#person"}}
            if a.get("locality"):
                org["address"] = {"@type": "PostalAddress", "addressLocality": a["locality"],
                                  "addressRegion": a.get("region", ""), "addressCountry": a.get("country", "")}
            graph.append(org)
    if c["faq"]["items"]:
        graph.append({"@type": "FAQPage", "@id": here + "#faq", "inLanguage": lang["code"], "mainEntity": [
            {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}}
            for q in c["faq"]["items"]]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)


def page(c, css, lang):
    import pulse as pulsemod
    s, p, h, ui = c["site"], c["person"], c["hero"], c["ui"]
    pre = "../" * lang["path"].count("/")
    here = s["url"] + lang["path"]
    css = css.replace("url(fonts/", f"url({pre}fonts/")
    alternates = "".join(f'<link rel="alternate" hreflang="{l["code"]}" href="{e(s["url"] + l["path"])}">' for l in c["languages"])
    alternates += f'<link rel="alternate" hreflang="x-default" href="{e(s["url"])}">'
    og_alt = "".join(f'<meta property="og:locale:alternate" content="{l["locale"]}">' for l in c["languages"] if l["code"] != lang["code"])
    switch = "".join(
        f'<li><a href="{pre}{l["path"]}" hreflang="{l["code"]}" lang="{l["code"]}" title="{e(l["name"])}"'
        + (' aria-current="true"' if l["code"] == lang["code"] else "") + f'>{e(l["label"])}</a></li>'
        for l in c["languages"])
    book = c["booking_url"]
    book_href = book or "#contact"
    book_attr = ext(book) if book else ""
    linkedin = next(x["url"] for x in c["social"] if x["icon"] == "linkedin")

    nav = "".join(f'<li><a href="{e(n["href"])}">{e(n["label"])}</a></li>' for n in c["nav"])
    nav += f'<li class="cta"><a class="book" href="{e(book_href)}"{book_attr}>{e(h["book_label"])}</a></li>'

    roles = '<span>/</span>'.join(f"<b>{e(r)}</b>" for r in h["roles"])

    a = c["approach"]
    loop = "".join(f'<article>{f'<span class="ico-tile">{icon(st["icon"], "step-ico draw")}</span>' if st.get("icon") else ""}<h3>{e(st["title"])}</h3><p>{e(st["text"])}</p></article>' for st in a["steps"])

    aff = c["affiliations"]
    aff_items = ""
    for it in aff["items"]:
        name = f'<span>{e(it["name"])}</span>' if it.get("show_name") else ""
        alt = "" if it.get("show_name") else e(it["name"])
        aff_items += (f'<li><a href="{e(it["url"])}"{ext(it["url"])}><span class="logo sk">'
                      f'<img src="{pre}{e(it["logo"])}" alt="{alt}" style="height:{int(it["logo_height"])}px" loading="lazy">{name}</span>'
                      f'<span class="role">{e(it["role"])}</span></a></li>')

    w = c["work"]
    work = ""
    for it in w["items"]:
        link = f' <a href="{e(it["link"])}"{ext(it["link"])}>{e(it["link_label"])}</a>' if it["link"] else ""
        ico = f'<span class="ico-tile">{icon(it["icon"], "role-ico draw")}</span>' if it.get("icon") else ""
        work += f'<article class="role">{ico}<p class="when">{e(it["kicker"])}</p><h3>{e(it["title"])}</h3><p>{e(it["text"])}{link}</p></article>'

    wr = c["writing"]
    posts = ""
    for i, po in enumerate(wr["posts"]):
        title = f'<a href="{e(po["url"])}"{ext(po["url"])}>{e(po["title"])}</a>' if po["url"] else e(po["title"])
        status = f'<span class="soon-tag">{e(po["status"])}</span>' if po["status"] else ""
        if po.get("image"):
            cover = f'<span class="sk" style="position:absolute;inset:0"><img src="{pre}{e(po["image"])}" alt="{e(po.get("image_alt", ""))}" loading="lazy"></span>'
        else:  # designed placeholder until a cover image is set in content.json
            cover = agency_cover(c, po)
        tags = "".join(f"<li>{e(t)}</li>" for t in po.get("tags", []))
        posts += (f'<article class="post-card{" featured" if i == 0 else ""}"><figure class="cover">{cover}</figure>'
                  f'<div class="post-body"><p class="meta">{icon("writing")}{e(po["kind"])} · {e(po["year"])}'
                  + (f' · {e(po["read"])}' if po.get("read") else "") + f'</p><h3>{title}</h3><p>{e(po["summary"])}</p>'
                  f'<ul class="tags">{tags}</ul>{status}</div></article>')
    mo = wr.get("more")
    if mo:
        posts += (f'<a class="post-more" href="{e(mo["url"])}" target="_blank" rel="noopener">{icon("medium", "pm-ico")}'
                  f'<span><b>{e(mo["title"])}</b><small>{e(mo["text"])}</small></span><em>{e(mo["label"])}{icon("arrow-up-right")}</em></a>')

    import card as cardmod
    k = c["card"]
    card_block = f'''<div class="card-stage sk">
    <button class="card-flip" type="button" aria-pressed="false" aria-label="{e(k["flip_label"])}">
     <span class="bc card-face card-front">{cardmod.front(c)}</span>
     <span class="bc card-face card-back">{cardmod.back(c, ICONS)}</span>
    </button>
    <p class="card-hint">{icon("loop")}{e(k["flip_label"])}</p>
   </div>
   <div class="card-actions">
    <a class="btn solid big" href="{pre}assets/card/bahar-ay.vcf" download>{icon("user")}{e(k["save_label"])}</a>
    <a class="btn ghost" href="{pre}assets/card/bahar-ay-business-card.pdf" download>{icon("download")}{e(k["pdf_label"])}</a>
    <a class="btn ghost" href="{pre}assets/card/card-front.png" download>{icon("download")}{e(k["png_label"])} · {e(k["front_label"])}</a>
    <a class="btn ghost" href="{pre}assets/card/card-back.png" download>{icon("download")}{e(k["png_label"])} · {e(k["back_label"])}</a>
   </div>'''

    fq = c["faq"]
    faq = "".join(f'<details><summary>{e(q["q"])}</summary><p>{e(q["a"])}</p></details>' for q in fq["items"])

    ct = c["contact"]
    if book:
        contact_btn = f'<a class="btn light book" href="{e(book)}"{ext(book)}>{icon("calendar")}{e(h["book_label"])}</a>'
    else:
        contact_btn = f'<a class="btn light" href="{e(linkedin)}" target="_blank" rel="noopener">{icon("linkedin")}{e(ct["linkedin_fallback_label"])}</a>'
    social = "".join(
        f'<li><a href="{e(x["url"])}" target="_blank" rel="me noopener">{icon(x["icon"])}{e(x["name"])}</a></li>'
        for x in c["social"])
    chips = "".join(f'<li class="chip">{icon(x["icon"])}{e(x["label"])}</li>' for x in h.get("chips", []))
    facts = "".join(f'<div><dt>{e(x["value"])}</dt><dd>{e(x["label"])}</dd></div>' for x in h.get("facts", []))
    hero_social = "".join(
        f'<li><a href="{e(x["url"])}" target="_blank" rel="me noopener">{icon(x["icon"])}<span>{e(x["name"])}</span></a></li>'
        for x in c["social"])
    rel_me = "".join(f'<link rel="me" href="{e(x["url"])}">' for x in c["social"] if "github.io" not in x["url"])

    return f"""<!DOCTYPE html>
<html lang="{e(lang["code"])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<script>document.documentElement.classList.add('js')</script>
{analytics_head(c)}
<title>{e(s["title"])}</title>
<meta name="description" content="{e(s["description"])}">
<meta name="author" content="{e(p["name"])}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{e(here)}">
{alternates}
<meta property="og:type" content="profile">
<meta property="og:site_name" content="{e(p["name"])}">
<meta property="og:title" content="{e(s["title"])}">
<meta property="og:description" content="{e(s["description"])}">
<meta property="og:url" content="{e(here)}">
<meta property="og:locale" content="{lang["locale"]}">
{og_alt}
<meta property="og:image" content="{e(s["url"] + s["og_image"])}">
<meta property="og:image:secure_url" content="{e(s["url"] + s["og_image"])}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(s["og_image_alt"])}">
<meta property="profile:first_name" content="{e(p["name"].split()[0])}">
<meta property="profile:last_name" content="{e(p["name"].split()[-1])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:url" content="{e(here)}">
<meta name="twitter:site" content="@bvahidian">
<meta name="twitter:creator" content="@bvahidian">
<meta name="twitter:title" content="{e(s["title"])}">
<meta name="twitter:description" content="{e(s["description"])}">
<meta name="twitter:image" content="{e(s["url"] + s["og_image"])}">
<meta name="twitter:image:alt" content="{e(s["og_image_alt"])}">
<meta name="theme-color" content="{e(s["theme_color"])}">
<link rel="icon" href="{pre}favicon.ico" sizes="48x48">
<link rel="icon" href="{pre}icons/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{pre}icons/apple-touch-icon.png">
<link rel="manifest" href="{pre}site.webmanifest">
<link rel="alternate" type="text/plain" href="{pre}llms.txt" title="llms.txt">
{rel_me}
<link rel="preload" href="{pre}fonts/BaacheeGrotesk.woff2" as="font" type="font/woff2" crossorigin>
<style>
{css}{cardmod.CSS}</style>
<script type="application/ld+json">
{jsonld(c, lang)}
</script>
</head>
<body>
<header class="top" id="top">
 <div class="wrap">
  <a class="brand" href="#top">{e(p["name"])}</a>
  <div class="top-right">
   <ul class="nav" id="nav">{nav}</ul>
   <ul class="lang" aria-label="{e(ui["language"])}">{switch}</ul>
   <button class="menu-btn" aria-expanded="false" aria-controls="nav" aria-label="{e(ui["menu_open"])}"><span></span></button>
  </div>
 </div>
</header>

<main>
 <div class="hero">
  <div class="wrap">
   <div class="hero-main">
    <p class="status">{icon("calendar")}<span>{e(h["status"])}</span><a href="{e(book_href)}"{book_attr}>{e(h["book_note"])}{icon("arrow-up-right")}</a></p>
    <p class="label">{e(h["eyebrow"])}</p>
    <h1 class="rise">{e(p["name"])}</h1>
    <p class="roles">{roles}</p>
    <figure class="hq">
     <svg class="hq-mark" viewBox="0 0 48 40" aria-hidden="true"><path d="M4 38V22C4 11 9 4 19 2l1.6 4C14 8 11.5 12.6 11.5 19H20v19zm24 0V22c0-11 5-18 15-20l1.6 4C38 8 35.5 12.6 35.5 19H44v19z"/></svg>
     <blockquote><p><span>{e(h["quote"][0])}</span> <em>{e(h["quote"][1])}</em></p></blockquote>
     <figcaption><p class="hq-lead">{e(h["lead"])}</p><p class="hq-sign"><b class="cv-dot" aria-hidden="true"></b>{e(p["name"])}<span>{e(h["roles"][0]).replace("Baachee.ai", '<i lang="en">Baachee.ai</i>')}</span></p></figcaption>
    </figure>
    <ul class="chips" aria-label="{e(h["eyebrow"])}">{chips}</ul>
    <div class="actions">
     <a class="btn solid book big" href="{e(book_href)}"{book_attr}>{icon("calendar")}<span>{e(h["book_label"])}<small>{e(h["book_note"])}</small></span>{icon("arrow-right")}</a>
     <a class="btn ghost big" href="#card">{icon("user")}{e(h["card_label"])}</a>
    </div>
   </div>
   <figure class="portrait"><div class="frame sk"><img src="{pre}{e(p["photo"])}" alt="{e(p["photo_alt"])}" width="480" height="600"></div><figcaption>{e(h["portrait_caption"])}</figcaption></figure>
   <div class="hero-sub">
    <a class="hero-tool" href="{e(h["tool"]["href"])}"><span class="ico-tile">{icon("signal", "step-ico")}</span><span class="ht-copy"><b>{e(h["tool"]["label"])}<span class="pt-dot" aria-hidden="true"></span></b><span>{e(h["tool"]["text"])}</span></span>{icon("arrow-right")}</a>
    <div class="profiles"><p class="profiles-label">{e(ui["find_me"])}</p><ul class="hero-social" aria-label="{e(ui["profiles"])}">{hero_social}</ul></div>
   </div>
  </div>
  <div class="wrap facts-wrap"><dl class="facts" aria-label="{e(h["facts_label"])}">{facts}</dl></div>
 </div>

 <section class="aff" aria-label="{e(aff["label"])}">
  <div class="wrap">
   <p class="label">{e(aff["label"])}</p>
   <ul>{aff_items}</ul>
  </div>
 </section>

 <section id="approach" aria-labelledby="approach-h">
  <div class="wrap">
   <div class="sec-head">
    <div><p class="label">{e(a["label"])}</p><h2 id="approach-h">{e(a["heading"])}</h2></div>
    <p class="intro">{e(a["intro"])}</p>
   </div>
   <div class="loop">{loop}</div>
   <p class="motto">{e(a["motto_plain"])} <em>{e(a["motto_accent"])}</em> {e(a["motto_end"])}</p>
  </div>
 </section>

 <section id="work" aria-labelledby="work-h">
  <div class="wrap">
   <div class="sec-head">
    <div><p class="label">{e(w["label"])}</p><h2 id="work-h">{e(w["heading"])}</h2></div>
    <p class="intro">{e(w["intro"])}</p>
   </div>
   <div class="roles-grid">{work}</div>
  </div>
 </section>

 {pulsemod.banner(c, e, icon)}
 {pulsemod.teaser(c, e, icon)}
 <section id="writing" aria-labelledby="writing-h">
  <div class="wrap">
   <div class="sec-head">
    <div><p class="label">{e(wr["label"])}</p><h2 id="writing-h">{e(wr["heading"])}</h2></div>
    <p class="intro">{e(wr["intro"])}</p>
   </div>
   <div class="blog">{posts}</div>
  </div>
 </section>

 <section id="card" aria-labelledby="card-h">
  <div class="wrap">
   <div class="sec-head">
    <div><p class="label">{e(k["label"])}</p><h2 id="card-h">{e(k["heading"])}</h2></div>
    <p class="intro">{e(k["intro"])}</p>
   </div>
   {card_block}
  </div>
 </section>

 <section id="faq" aria-labelledby="faq-h">
  <div class="wrap">
   <div class="sec-head">
    <div><p class="label">{e(fq["label"])}</p><h2 id="faq-h">{e(fq["heading"])}</h2></div>
    <div class="faq">{faq}</div>
   </div>
  </div>
 </section>
</main>

<footer id="contact">
 <div class="wrap">
  <div class="f-sign"><span class="f-avatar">{avatar_svg()}</span><p class="label">{e(ct["label"])}</p></div>
  <h2>{e(ct["heading"])}</h2>
  <p class="f-note">{e(ct["note"]) if book else ""}</p>
  <div class="actions f-actions">
   {contact_btn}
   <a class="btn ghost-light" href="#card">{icon("user")}{e(h["card_label"])}</a>
  </div>
  <ul class="f-links">{social}</ul>
  <div class="fine"><span>{e(c["footer"]["copyright"])}</span><span class="fine-links"><a href="#top">{e(c["footer"]["back_to_top"])}</a></span></div>
 </div>
</footer>

<script>
(function(){{
 var top=document.getElementById('top'),btn=top.querySelector('.menu-btn'),nav=document.getElementById('nav');
 function set(o){{top.classList.toggle('open',o);btn.setAttribute('aria-expanded',o);btn.setAttribute('aria-label',o?{json.dumps(ui["menu_close"])}:{json.dumps(ui["menu_open"])})}}
 btn.addEventListener('click',function(){{top.classList.add('anim');set(!top.classList.contains('open'))}});
 matchMedia('(max-width:1080px)').addEventListener('change',function(){{top.classList.remove('anim')}});
 nav.addEventListener('click',function(ev){{if(ev.target.closest('a'))set(false)}});
 document.addEventListener('keydown',function(ev){{if(ev.key==='Escape'&&top.classList.contains('open')){{set(false);btn.focus()}}}});
 matchMedia('(min-width:1081px)').addEventListener('change',function(){{set(false)}});
 var fl=document.querySelector('.card-flip');if(fl)fl.addEventListener('click',function(){{var on=fl.getAttribute('aria-pressed')!=='true';fl.setAttribute('aria-pressed',on)}});
 document.querySelectorAll('.sk').forEach(function(el){{
  var img=el.querySelector('img'),done=function(){{el.classList.add('loaded')}};
  if(!img){{(document.fonts?document.fonts.ready:Promise.resolve()).then(done);return}}
  if(img.complete&&img.naturalWidth)done();else{{img.addEventListener('load',done);img.addEventListener('error',done)}}
 }});
 if('IntersectionObserver' in window){{var io=new IntersectionObserver(function(es){{es.forEach(function(x){{if(x.isIntersecting){{x.target.classList.add('in');io.unobserve(x.target)}}}})}},{{threshold:.25}});
  document.querySelectorAll('.loop,.roles-grid').forEach(function(el){{el.querySelectorAll('.draw').forEach(function(d,i){{d.style.setProperty('--d',(i*.15)+'s')}});io.observe(el)}})}}
 else document.querySelectorAll('.loop,.roles-grid').forEach(function(el){{el.classList.add('in')}});
 function sc(){{top.classList.toggle('scrolled',scrollY>8)}}addEventListener('scroll',sc,{{passive:true}});sc();
}})();
</script>
{consent_banner(c)}
</body>
</html>
"""


def llms(c):
    s, p = c["site"], c["person"]
    lines = [f"# {p['name']}", "", f"> {s['description']}", ""]
    lines += [f"Also known as: {', '.join(p['also_known_as'])}." if p["also_known_as"] else "", ""]
    lines += ["## Roles", ""]
    for a in c["affiliations"]["items"]:
        lines.append(f"- {a['role']}, [{a['name']}]({a['url']})")
    lines += ["", f"## {c['approach']['heading']}", "", c["approach"]["intro"], ""]
    for st in c["approach"]["steps"]:
        lines.append(f"- **{st['title']}**: {st['text']}")
    lines += ["", f"{c['approach']['motto_plain']} {c['approach']['motto_accent']} {c['approach']['motto_end']}", ""]
    lines += ["## Questions", ""]
    for q in c["faq"]["items"]:
        lines += [f"### {q['q']}", "", q["a"], ""]
    lines += ["## Writing", ""]
    for po in c["writing"]["posts"]:
        state = f" ({po['status']})" if po["status"] else ""
        lines.append(f"- {po['title']}, {po['year']}{state}" + (f": {po['url']}" if po["url"] else ""))
    pu = c["pulse"]
    lines += ["", f"## {pu['label']}: {pu['heading']}", "", f"{s['url']}pulse/", ""]
    for x in pu["signals"]:
        lines.append(f"- {x['value']} {x['text']} Source: {x['source']}, {x['url']}")
    lines += ["", "## Profiles", ""]
    for x in c["social"]:
        lines.append(f"- [{x['name']}]({x['url']})")
    if c["booking_url"]:
        lines += ["", f"Book a call: {c['booking_url']}"]
    lines += ["", f"Website: {s['url']}"]
    lines += [f"Also in {l['name']}: {s['url'] + l['path']}" for l in c["languages"] if l["path"]]
    lines += [f"Last updated: {s['updated']}", ""]
    return "\n".join(l for l in lines if l is not None)


def robots(c):
    out = ["# Search engines and AI assistants are welcome to read and cite this site.", ""]
    for b in AI_AND_SEARCH_BOTS:
        out += [f"User-agent: {b}", "Allow: /", ""]
    out += ["User-agent: *", "Allow: /", "", f"Sitemap: {c['site']['url']}sitemap.xml", ""]
    return "\n".join(out)


def sitemap(c):
    u, d = c["site"]["url"], c["site"]["updated"]
    alt = "".join(f'<xhtml:link rel="alternate" hreflang="{l["code"]}" href="{html.escape(u + l["path"])}"/>' for l in c["languages"])
    alt += f'<xhtml:link rel="alternate" hreflang="x-default" href="{html.escape(u)}"/>'
    body = "".join(f"<url><loc>{html.escape(u + l['path'])}</loc><lastmod>{d}</lastmod><priority>{'1.0' if not l['path'] else '0.9'}</priority>{alt}</url>" for l in c["languages"])
    palt = "".join(f'<xhtml:link rel="alternate" hreflang="{l["code"]}" href="{html.escape(u + l["path"] + "pulse/")}"/>' for l in c["languages"])
    palt += f'<xhtml:link rel="alternate" hreflang="x-default" href="{html.escape(u + "pulse/")}"/>'
    body += "".join(f"<url><loc>{html.escape(u + l['path'] + 'pulse/')}</loc><lastmod>{d}</lastmod><priority>0.8</priority>{palt}</url>" for l in c["languages"])
    for x, pr in [(u + "business-card/", "0.6"), (u + "llms.txt", "0.3")]:
        body += f"<url><loc>{html.escape(x)}</loc><lastmod>{d}</lastmod><priority>{pr}</priority></url>"
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            f'xmlns:xhtml="http://www.w3.org/1999/xhtml">{body}</urlset>\n')


def manifest(c):
    return json.dumps({
        "name": c["person"]["name"], "short_name": "Bahar Ay", "start_url": "/", "display": "browser",
        "background_color": c["site"]["theme_color"], "theme_color": c["site"]["theme_color"],
        "icons": [
            {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ]}, indent=1)


def check(c):
    errors = []
    for k in ["site", "person", "hero", "approach", "affiliations", "work", "writing", "card", "faq", "contact", "social", "footer"]:
        if k not in c:
            errors.append(f"content.json is missing the '{k}' section")
    for a in c.get("affiliations", {}).get("items", []):
        if not os.path.exists(os.path.join(ROOT, a["logo"])):
            errors.append(f"logo file not found: {a['logo']}")
        if a.get("schema") not in ("founder", "affiliation", "alumniOf"):
            errors.append(f"{a['name']}: schema must be founder, affiliation or alumniOf")
    for po in c.get("writing", {}).get("posts", []):
        if po.get("image") and not os.path.exists(os.path.join(ROOT, po["image"])):
            errors.append(f"post image not found: {po['image']}")
    used = [x.get("icon") for x in c.get("hero", {}).get("chips", [])] + [s.get("icon") for s in c.get("approach", {}).get("steps", [])] + [w.get("icon") for w in c.get("work", {}).get("items", [])]
    for name in [u for u in used if u]:
        if name not in ICONS:
            errors.append(f"unknown icon '{name}' (see icons/line/)")
    for x in c.get("social", []):
        if x["icon"] not in ICONS:
            errors.append(f"unknown icon '{x['icon']}' (use one of: {', '.join(ICONS)})")
    return errors


def main():
    with open(os.path.join(ROOT, "content.json"), encoding="utf-8") as f:
        c = json.load(f)
    errs = check(c)
    if errs:
        print("Build stopped:\n- " + "\n- ".join(errs))
        sys.exit(1)
    css = open(os.path.join(ROOT, "src", "site.css"), encoding="utf-8").read()
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    for item in STATIC:
        src = os.path.join(ROOT, item)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(OUT, item))
        elif os.path.exists(src):
            shutil.copy2(src, OUT)
    files = {
        "llms.txt": llms(c), "llm.txt": llms(c),
        "robots.txt": robots(c), "sitemap.xml": sitemap(c), "site.webmanifest": manifest(c),
        ".nojekyll": "",
    }
    sys.path.insert(0, os.path.join(ROOT, "src"))
    for lang in c["languages"]:
        lc = c
        if lang["path"]:
            over = json.load(open(os.path.join(ROOT, "i18n", lang["code"] + ".json"), encoding="utf-8"))
            lc = merge(c, {k: v for k, v in over.items() if not k.startswith("_")})
            os.makedirs(os.path.join(OUT, lang["path"]), exist_ok=True)
        files[lang["path"] + "index.html"] = page(lc, css, lang)
        import pulse as pulsemod
        os.makedirs(os.path.join(OUT, lang["path"], "pulse"), exist_ok=True)
        files[lang["path"] + "pulse/index.html"] = pulsemod.page(lc, css, lang, {
            "e": e, "icon": icon, "ext": ext, "avatar": avatar_svg(), "analytics": analytics_head(lc)}).replace(
            "</body>", consent_banner(lc) + "\n</body>")
    import card as cardmod
    os.makedirs(os.path.join(OUT, "assets", "card"), exist_ok=True)
    files["assets/card/bahar-ay.vcf"] = cardmod.vcard(c)
    # Brand kit: a private review file in the repo (brand/index.html), never published on the site.
    import kit
    os.makedirs(os.path.join(ROOT, "brand"), exist_ok=True)
    with open(os.path.join(ROOT, "brand", "index.html"), "w", encoding="utf-8") as f:
        f.write(kit.build(c, css, ICONS, ROOT, ICON_EXTRAS))
    for name, text in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(text)
    print(f"Built {len(files)} files and {len(STATIC)} folders/assets into _site/")


if __name__ == "__main__":
    main()
