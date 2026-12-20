#!/usr/bin/env python3
"""Build bvahidian.github.io from content.json.

Usage:  python3 build.py        -> writes the finished site to _site/
Open _site/index.html to preview. GitHub Actions runs the same script on every
merge to main and publishes _site/ to GitHub Pages. Standard library only.
"""
import html, json, os, shutil, sys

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

ICONS = {
    "linkedin": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10.5V17M8 7.5v.01M12 17v-6.5M12 13.5a2.5 2.5 0 0 1 5 0V17"/>',
    "instagram": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6" fill="currentColor"/>',
    "x": '<path d="M4 4l16 16M20 4L4 20"/>',
    "medium": '<circle cx="7.5" cy="12" r="5"/><ellipse cx="16.5" cy="12" rx="2.5" ry="5"/><path d="M21.5 7.5v9"/>',
    "links": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "file": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
}

CURVE = "M0,262 C42,256 167,243 250,228 C333,213 417,192 500,170 C583,148 667,120 750,96 C833,72 958,36 1000,24"
NODES = [("25%", "76%"), ("50%", "56.7%"), ("75%", "32%"), ("100%", "8%")]


def e(s):
    return html.escape(str(s), quote=True)


def icon(name):
    return f'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


def ext(url):
    return ' target="_blank" rel="noopener"' if url.startswith("http") else ""


def jsonld(c):
    site = c["site"]["url"]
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
         "inLanguage": c["site"]["lang"], "publisher": {"@id": site + "#person"}},
        {"@type": "ProfilePage", "@id": site + "#profile", "url": site, "name": c["site"]["title"],
         "dateModified": c["site"]["updated"], "mainEntity": {"@id": site + "#person"},
         "isPartOf": {"@id": site + "#website"}},
    ]
    for a in c["affiliations"]["items"]:
        if a["schema"] == "founder":
            graph.append({"@type": "Organization", "name": a["name"], "url": a["url"],
                          "founder": {"@id": site + "#person"}})
    if c["faq"]["items"]:
        graph.append({"@type": "FAQPage", "@id": site + "#faq", "mainEntity": [
            {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}}
            for q in c["faq"]["items"]]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)


def page(c, css):
    s, p, h = c["site"], c["person"], c["hero"]
    book = c["booking_url"]
    book_href = book or "#contact"
    book_attr = ext(book) if book else ""
    linkedin = next(x["url"] for x in c["social"] if x["icon"] == "linkedin")

    nav = "".join(f'<li><a href="{e(n["href"])}">{e(n["label"])}</a></li>' for n in c["nav"])
    nav += f'<li class="cta"><a class="book" href="{e(book_href)}"{book_attr}>{e(h["book_label"])}</a></li>'

    roles = '<span>/</span>'.join(f"<b>{e(r)}</b>" for r in h["roles"])
    nodes = "".join(
        f'<i class="node{" now" if i == len(NODES) - 1 else ""}" style="left:{x};top:{y};animation-delay:{0.9 + i * 0.4:.1f}s"></i>'
        for i, (x, y) in enumerate(NODES))
    steps = "".join(f"<li>{e(t)}</li>" for t in h["growth_steps"])

    a = c["approach"]
    loop = "".join(f'<article><h3>{e(st["title"])}</h3><p>{e(st["text"])}</p></article>' for st in a["steps"])

    aff = c["affiliations"]
    aff_items = ""
    for it in aff["items"]:
        name = f'<span>{e(it["name"])}</span>' if it.get("show_name") else ""
        alt = "" if it.get("show_name") else e(it["name"])
        aff_items += (f'<li><a href="{e(it["url"])}"{ext(it["url"])}><span class="logo">'
                      f'<img src="{e(it["logo"])}" alt="{alt}" style="height:{int(it["logo_height"])}px" loading="lazy">{name}</span>'
                      f'<span class="role">{e(it["role"])}</span></a></li>')

    w = c["work"]
    work = ""
    for it in w["items"]:
        link = f' <a href="{e(it["link"])}"{ext(it["link"])}>{e(it["link_label"])}</a>' if it["link"] else ""
        work += f'<article class="role"><p class="when">{e(it["kicker"])}</p><h3>{e(it["title"])}</h3><p>{e(it["text"])}{link}</p></article>'

    wr = c["writing"]
    posts = ""
    for po in wr["posts"]:
        title = f'<a href="{e(po["url"])}"{ext(po["url"])}>{e(po["title"])}</a>' if po["url"] else e(po["title"])
        status = f'<span class="soon-tag">{e(po["status"])}</span>' if po["status"] else ""
        posts += (f'<article class="post"><p class="meta">{e(po["kind"])} · {e(po["year"])}</p>'
                  f'<div><h3>{title}</h3><p>{e(po["summary"])}</p>{status}</div></article>')

    cv = c["cv"]
    entries = ""
    if cv["entries"]:
        entries = '<ol class="cv-list">' + "".join(
            f'<li><p class="when">{e(x.get("when", ""))}</p><div><h3>{e(x.get("role", ""))}</h3>'
            f'<p class="org">{e(x.get("org", ""))}</p><p>{e(x.get("text", ""))}</p></div></li>'
            for x in cv["entries"]) + "</ol>"
    pdf = (f'<a class="btn solid" href="{e(c["cv_pdf"])}" download>{icon("file")}{e(cv["pdf_label"])}</a>'
           if c["cv_pdf"] else f'<a class="btn solid" aria-disabled="true" role="link">{e(cv["pdf_soon_label"])}</a>')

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
    rel_me = "".join(f'<link rel="me" href="{e(x["url"])}">' for x in c["social"] if "github.io" not in x["url"])

    return f"""<!DOCTYPE html>
<html lang="{e(s["lang"])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(s["title"])}</title>
<meta name="description" content="{e(s["description"])}">
<meta name="author" content="{e(p["name"])}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{e(s["url"])}">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="{e(p["name"])}">
<meta property="og:title" content="{e(s["title"])}">
<meta property="og:description" content="{e(s["description"])}">
<meta property="og:url" content="{e(s["url"])}">
<meta property="og:image" content="{e(s["url"] + s["og_image"])}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(s["og_image_alt"])}">
<meta property="profile:first_name" content="{e(p["name"].split()[0])}">
<meta property="profile:last_name" content="{e(p["name"].split()[-1])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@bvahidian">
<meta name="twitter:creator" content="@bvahidian">
<meta name="twitter:title" content="{e(s["title"])}">
<meta name="twitter:description" content="{e(s["description"])}">
<meta name="twitter:image" content="{e(s["url"] + s["og_image"])}">
<meta name="twitter:image:alt" content="{e(s["og_image_alt"])}">
<meta name="theme-color" content="{e(s["theme_color"])}">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" href="icons/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="alternate" type="text/plain" href="llms.txt" title="llms.txt">
{rel_me}
<link rel="preload" href="fonts/BaacheeGrotesk.woff2" as="font" type="font/woff2" crossorigin>
<style>
{css}</style>
<script type="application/ld+json">
{jsonld(c)}
</script>
</head>
<body>
<header class="top" id="top">
 <div class="wrap">
  <a class="brand" href="#">{e(p["name"])}</a>
  <button class="menu-btn" aria-expanded="false" aria-controls="nav" aria-label="Open menu"><span></span></button>
  <ul class="nav" id="nav">{nav}</ul>
 </div>
</header>

<main>
 <div class="hero">
  <div class="wrap">
   <div>
    <p class="label">{e(h["eyebrow"])}</p>
    <h1>{e(p["name"])}</h1>
    <p class="roles">{roles}</p>
    <p class="lead">{e(h["lead"])}</p>
    <div class="actions">
     <a class="btn solid book" href="{e(book_href)}"{book_attr}>{e(h["book_label"])} <span aria-hidden="true">→</span></a>
     <a class="btn ghost" href="#cv">{e(h["cv_label"])}</a>
    </div>
   </div>
   <figure class="portrait"><img src="{e(p["photo"])}" alt="{e(p["photo_alt"])}" width="480" height="600"></figure>
  </div>
  <div class="wrap gwrap">
   <figure class="growth" aria-label="The AI-native growth loop: {e(", ".join(h["growth_steps"]).lower())}">
    <div class="plot">
     <svg viewBox="0 0 1000 300" preserveAspectRatio="none" aria-hidden="true">
      <defs><linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#86672f" stop-opacity=".14"/><stop offset="1" stop-color="#86672f" stop-opacity="0"/></linearGradient></defs>
      <path class="area" d="{CURVE} L1000,300 L0,300 Z"/>
      <path class="curve" pathLength="1" d="{CURVE}"/>
     </svg>
     {nodes}
    </div>
    <ol class="steps">{steps}</ol>
   </figure>
  </div>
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

 <section id="writing" aria-labelledby="writing-h">
  <div class="wrap">
   <div class="sec-head">
    <div><p class="label">{e(wr["label"])}</p><h2 id="writing-h">{e(wr["heading"])}</h2></div>
    <p class="intro">{e(wr["intro"])}</p>
   </div>
   {posts}
  </div>
 </section>

 <section id="cv" aria-labelledby="cv-h">
  <div class="wrap">
   <div class="sec-head">
    <div><p class="label">{e(cv["label"])}</p><h2 id="cv-h">{e(cv["heading"])}</h2></div>
    <p class="intro">{e(cv["intro"])}</p>
   </div>
   {entries}
   <div class="cv-box">
    <p>{e(cv["box_text"])}</p>
    <div class="actions">
     <a class="btn ghost" href="{e(linkedin)}" target="_blank" rel="noopener">{e(cv["linkedin_label"])}</a>
     {pdf}
    </div>
   </div>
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
  <p class="label">{e(ct["label"])}</p>
  <h2>{e(ct["heading"])}</h2>
  <p class="f-note">{e(ct["note"]) if book else ""}</p>
  <div class="actions f-actions">
   {contact_btn}
   <a class="btn ghost-light" href="#cv">{icon("file")}{e(h["cv_label"])}</a>
  </div>
  <ul class="f-links">{social}</ul>
  <div class="fine"><span>{e(c["footer"]["copyright"])}</span><a href="#top">{e(c["footer"]["back_to_top"])}</a></div>
 </div>
</footer>

<script>
(function(){{
 var top=document.getElementById('top'),btn=top.querySelector('.menu-btn'),nav=document.getElementById('nav');
 function set(o){{top.classList.toggle('open',o);btn.setAttribute('aria-expanded',o);btn.setAttribute('aria-label',o?'Close menu':'Open menu')}}
 btn.addEventListener('click',function(){{top.classList.add('anim');set(!top.classList.contains('open'))}});
 matchMedia('(max-width:760px)').addEventListener('change',function(){{top.classList.remove('anim')}});
 nav.addEventListener('click',function(ev){{if(ev.target.closest('a'))set(false)}});
 document.addEventListener('keydown',function(ev){{if(ev.key==='Escape'&&top.classList.contains('open')){{set(false);btn.focus()}}}});
 matchMedia('(min-width:761px)').addEventListener('change',function(){{set(false)}});
 function sc(){{top.classList.toggle('scrolled',scrollY>8)}}addEventListener('scroll',sc,{{passive:true}});sc();
}})();
</script>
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
    lines += ["", "## Profiles", ""]
    for x in c["social"]:
        lines.append(f"- [{x['name']}]({x['url']})")
    if c["booking_url"]:
        lines += ["", f"Book a call: {c['booking_url']}"]
    lines += ["", f"Website: {s['url']}", f"Last updated: {s['updated']}", ""]
    return "\n".join(l for l in lines if l is not None)


def robots(c):
    out = ["# Search engines and AI assistants are welcome to read and cite this site.", ""]
    for b in AI_AND_SEARCH_BOTS:
        out += [f"User-agent: {b}", "Allow: /", ""]
    out += ["User-agent: *", "Allow: /", "", f"Sitemap: {c['site']['url']}sitemap.xml", ""]
    return "\n".join(out)


def sitemap(c):
    u, d = c["site"]["url"], c["site"]["updated"]
    urls = [(u, "1.0"), (u + "business-card/", "0.6"), (u + "llms.txt", "0.3")]
    body = "".join(f"<url><loc>{html.escape(x)}</loc><lastmod>{d}</lastmod><priority>{pr}</priority></url>" for x, pr in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n'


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
    for k in ["site", "person", "hero", "approach", "affiliations", "work", "writing", "cv", "faq", "contact", "social", "footer"]:
        if k not in c:
            errors.append(f"content.json is missing the '{k}' section")
    for a in c.get("affiliations", {}).get("items", []):
        if not os.path.exists(os.path.join(ROOT, a["logo"])):
            errors.append(f"logo file not found: {a['logo']}")
        if a.get("schema") not in ("founder", "affiliation", "alumniOf"):
            errors.append(f"{a['name']}: schema must be founder, affiliation or alumniOf")
    if c.get("cv_pdf") and not os.path.exists(os.path.join(ROOT, c["cv_pdf"])):
        errors.append(f"cv_pdf file not found: {c['cv_pdf']}")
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
        "index.html": page(c, css), "llms.txt": llms(c), "llm.txt": llms(c),
        "robots.txt": robots(c), "sitemap.xml": sitemap(c), "site.webmanifest": manifest(c),
        ".nojekyll": "",
    }
    for name, text in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(text)
    print(f"Built {len(files)} files and {len(STATIC)} folders/assets into _site/")


if __name__ == "__main__":
    main()
