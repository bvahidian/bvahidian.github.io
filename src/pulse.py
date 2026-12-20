"""Pulse: a sourced trend page on AI-native agencies and growth, one per language (/pulse/, /tr/pulse/, /nl/pulse/)."""
import json


def teaser(c, e, icon):
    pu = c["pulse"]
    t = pu["teaser"]
    stats = "".join(
        f'<li><b>{e(s["value"])}</b><span><em>{e(s["name"])}</em> {e(s["text"])}</span></li>' for s in pu["providers"][:3])
    return f"""
 <section id="pulse" class="pulse-teaser" aria-labelledby="pulse-h">
  <div class="wrap">
   <div class="pt-card">
    <div class="pt-copy">
     <p class="pt-label"><span class="pt-dot" aria-hidden="true"></span>{e(t["label"])} · {e(pu["updated"])}</p>
     <h2 id="pulse-h">{e(t["heading"])}</h2>
     <p>{e(t["text"])}</p>
     <a class="btn solid" href="pulse/">{icon("signal")}{e(t["link"])}{icon("arrow-right")}</a>
    </div>
    <ul class="pt-stats">{stats}</ul>
   </div>
  </div>
 </section>"""


def page(c, css, lang, h):
    e, icon, ext = h["e"], h["icon"], h["ext"]
    s, p, ui, pu = c["site"], c["person"], c["ui"], c["pulse"]
    home = "../"                                   # this language's home page
    root = "../" * (lang["path"].count("/") + 1)    # site root
    here = s["url"] + lang["path"] + "pulse/"
    css = css.replace("url(fonts/", f"url({root}fonts/")
    langs = c["languages"]
    alternates = "".join(f'<link rel="alternate" hreflang="{l["code"]}" href="{e(s["url"] + l["path"] + "pulse/")}">' for l in langs)
    alternates += f'<link rel="alternate" hreflang="x-default" href="{e(s["url"] + "pulse/")}">'
    switch = "".join(
        f'<li><a href="{root}{l["path"]}pulse/" hreflang="{l["code"]}" lang="{l["code"]}" title="{e(l["name"])}"'
        + (' aria-current="true"' if l["code"] == lang["code"] else "") + f'>{e(l["label"])}</a></li>' for l in langs)
    book = c["booking_url"]
    nav = ""
    for n in c["nav"]:
        href = n["href"]
        if href == "pulse/":
            nav += f'<li><a href="./" aria-current="page">{e(n["label"])}</a></li>'
        else:
            nav += f'<li><a href="{home}{e(href)}">{e(n["label"])}</a></li>'
    nav += f'<li class="cta"><a class="book" href="{e(book)}"{ext(book)}>{e(c["hero"]["book_label"])}</a></li>'
    ids = ["providers", "disrupted", "deepdive", "future", "response", "concepts"]
    jump = "".join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in zip(ids, pu["jump"]))
    src = lambda name, url: f'<a class="sig-src" href="{e(url)}" target="_blank" rel="noopener">{e(pu["source"])}: {e(name)}{icon("arrow-up-right")}</a>'

    prov = "".join(
        f'<li class="pv"><p class="pv-top"><span class="pv-name">{e(x["name"])}</span><span class="pv-tag">{e(x["tag"])}</span></p>'
        f'<b class="sig-val">{e(x["value"])}</b><p class="pv-text">{e(x["text"])}</p>'
        f'<p class="pv-dis"><span>{e(pu["disrupts"])}</span>{e(x["disrupts"])}</p>{src(x["source"], x["url"])}</li>'
        for x in pu["providers"])
    sig = "".join(
        f'<li class="sig sig-{e(x["topic"])}"><span class="sig-topic">{e(pu["topics"][x["topic"]])}</span>'
        f'<b class="sig-val">{e(x["value"])}</b><p>{e(x["text"])}</p>{src(x["source"], x["url"])}</li>'
        for x in pu["signals"])
    dis = "".join(
        f'<li><span class="ico-tile">{icon(x["icon"], "step-ico")}</span><h3>{e(x["area"])}</h3>'
        f'<div class="ds-row"><p class="ds-b"><span>{e(pu["before"])}</span>{e(x["before"])}</p>{icon("arrow-right")}'
        f'<p class="ds-n"><span>{e(pu["now"])}</span>{e(x["now"])}</p></div></li>'
        for x in pu["disrupted"])
    dd = ""
    for g in pu["deepdive"]:
        rows = "".join(
            f'<li><b class="dd-val">{e(x["value"])}</b><div><p class="dd-text">{e(x["text"])}</p>'
            f'<p class="dd-means"><span>{e(pu["means"])}</span>{e(x["means"])}</p>{src(x["source"], x["url"])}</div></li>'
            for x in g["items"])
        dd += f'<div class="dd-col"><h3>{e(g["group"])}</h3><ul>{rows}</ul></div>'
    fut = ""
    for i, o in enumerate(pu["outlook"]):
        ev = "".join(f'<li><a href="{e(v["url"])}" target="_blank" rel="noopener">{icon("check")}<span>{e(v["text"])}</span></a></li>' for v in o["evidence"])
        fut += (f'<li class="ft"><span class="ft-node" aria-hidden="true"></span><p class="ft-when">{e(o["when"])}</p>'
                f'<div class="ft-view"><span class="ft-tag">{e(pu["legend_view"])}</span><h3>{e(o["title"])}</h3><p>{e(o["text"])}</p></div>'
                f'<div class="ft-ev"><p class="ft-k">{e(pu["evidence"])}</p><ul>{ev}</ul></div>'
                f'<p class="ft-watch"><span>{e(pu["watch"])}</span>{e(o["watch"])}</p></li>')
    resp = "".join(
        f'<li><span class="ico-tile">{icon(x["icon"], "step-ico")}</span><h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></li>'
        for x in pu["response"])
    concepts = "".join(f'<div><dt>{e(x["term"])}</dt><dd>{e(x["text"])}</dd></div>' for x in pu["concepts"])
    social = "".join(f'<li><a href="{e(x["url"])}" target="_blank" rel="me noopener">{icon(x["icon"])}<span>{e(x["name"])}</span></a></li>' for x in c["social"])

    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "@id": here + "#article", "headline": pu["heading"], "description": pu["description"],
         "inLanguage": lang["code"], "url": here, "image": s["url"] + s["og_image"], "dateModified": s["updated"],
         "author": {"@id": s["url"] + "#person"}, "publisher": {"@id": s["url"] + "#person"},
         "isPartOf": {"@type": "WebSite", "url": s["url"], "name": p["name"]},
         "about": ["AI-native agency", "Growth marketing", "Generative engine optimization", "Marketing technology"],
         "citation": [{"@type": "CreativeWork", "name": x["source"], "url": x["url"]} for x in pu["signals"]]},
        {"@type": "Person", "@id": s["url"] + "#person", "name": p["name"], "url": s["url"], "jobTitle": p["job_title"]},
        {"@type": "DefinedTermSet", "name": pu["cn_heading"], "inLanguage": lang["code"],
         "hasDefinedTerm": [{"@type": "DefinedTerm", "name": x["term"], "description": x["text"]} for x in pu["concepts"]]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": p["name"], "item": s["url"] + lang["path"]},
            {"@type": "ListItem", "position": 2, "name": pu["label"], "item": here}]}]}

    return f"""<!DOCTYPE html>
<html lang="{e(lang["code"])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<script>document.documentElement.classList.add('js')</script>
{h["analytics"]}
<title>{e(pu["title"])}</title>
<meta name="description" content="{e(pu["description"])}">
<meta name="author" content="{e(p["name"])}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{e(here)}">
{alternates}
<meta property="og:type" content="article">
<meta property="og:site_name" content="{e(p["name"])}">
<meta property="og:title" content="{e(pu["title"])}">
<meta property="og:description" content="{e(pu["description"])}">
<meta property="og:url" content="{e(here)}">
<meta property="og:locale" content="{lang["locale"]}">
<meta property="og:image" content="{e(s["url"] + s["og_image"])}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(s["og_image_alt"])}">
<meta property="article:modified_time" content="{e(s["updated"])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@bvahidian">
<meta name="twitter:title" content="{e(pu["title"])}">
<meta name="twitter:description" content="{e(pu["description"])}">
<meta name="twitter:image" content="{e(s["url"] + s["og_image"])}">
<meta name="theme-color" content="{e(s["theme_color"])}">
<link rel="icon" href="{root}favicon.ico" sizes="48x48">
<link rel="icon" href="{root}icons/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}icons/apple-touch-icon.png">
<link rel="manifest" href="{root}site.webmanifest">
<link rel="preload" href="{root}fonts/BaacheeGrotesk.woff2" as="font" type="font/woff2" crossorigin>
<style>
{css}</style>
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
</head>
<body class="pulse-page">
<header class="top" id="top">
 <div class="wrap">
  <a class="brand" href="{home}">{e(p["name"])}</a>
  <div class="top-right">
   <ul class="nav" id="nav">{nav}</ul>
   <ul class="lang" aria-label="{e(ui["language"])}">{switch}</ul>
   <button class="menu-btn" aria-expanded="false" aria-controls="nav" aria-label="{e(ui["menu_open"])}"><span></span></button>
  </div>
 </div>
</header>

<main>
 <section class="pu-hero" aria-labelledby="pu-h">
  <div class="wrap">
   <nav class="crumbs" aria-label="Breadcrumb"><a href="{home}">{e(pu["back"])}</a><span aria-hidden="true">/</span><span aria-current="page">{e(pu["label"])}</span></nav>
   <p class="pt-label"><span class="pt-dot" aria-hidden="true"></span>{e(pu["label"])} · {e(pu["updated"])}</p>
   <h1 id="pu-h">{e(pu["heading"])}</h1>
   <p class="pu-lead">{e(pu["lead"])}</p>
   <ul class="pu-jump">{jump}</ul>
  </div>
 </section>

 <section id="providers" class="pu-sec obs" aria-labelledby="providers-h">
  <div class="wrap">
   <div class="sec-head"><div><p class="label">{e(pu["pv_label"])}</p><h2 id="providers-h">{e(pu["pv_heading"])}</h2></div><p class="sec-intro">{e(pu["pv_intro"])}</p></div>
   <ul class="pv-grid">{prov}</ul>
   <div class="mk"><p class="mk-label">{e(pu["sig_label"])} · {e(pu["sig_heading"])}</p><ul class="sig-grid three">{sig}</ul></div>
  </div>
 </section>

 <section id="disrupted" class="pu-sec obs" aria-labelledby="disrupted-h">
  <div class="wrap">
   <div class="sec-head"><div><p class="label">{e(pu["ds_label"])}</p><h2 id="disrupted-h">{e(pu["ds_heading"])}</h2></div><p class="sec-intro">{e(pu["ds_intro"])}</p></div>
   <ul class="ds-grid">{dis}</ul>
  </div>
 </section>

 <section id="deepdive" class="pu-sec" aria-labelledby="deepdive-h">
  <div class="wrap">
   <div class="sec-head"><div><p class="label">{e(pu["dd_label"])}</p><h2 id="deepdive-h">{e(pu["dd_heading"])}</h2></div><p class="sec-intro">{e(pu["dd_intro"])}</p></div>
   <div class="dd-grid">{dd}</div>
  </div>
 </section>

 <section id="future" class="pu-sec pu-dark" aria-labelledby="future-h">
  <div class="wrap">
   <div class="sec-head"><div><p class="label">{e(pu["ol_label"])}</p><h2 id="future-h">{e(pu["ol_heading"])}</h2></div><div><p class="sec-intro">{e(pu["ol_intro"])}</p>
   <p class="ft-legend"><span class="lg-fact">{icon("check")}{e(pu["legend_fact"])}</span><span class="lg-view"><i aria-hidden="true"></i>{e(pu["legend_view"])}</span></p></div></div>
   <ol class="ft-track">{fut}</ol>
  </div>
 </section>

 <section id="response" class="pu-sec obs" aria-labelledby="response-h">
  <div class="wrap">
   <div class="sec-head"><div><p class="label">{e(pu["rs_label"])}</p><h2 id="response-h">{e(pu["rs_heading"])}</h2></div><p class="sec-intro">{e(pu["rs_intro"])}</p></div>
   <ul class="rs-grid">{resp}</ul>
  </div>
 </section>

 <section id="concepts" class="pu-sec" aria-labelledby="concepts-h">
  <div class="wrap">
   <div class="sec-head"><div><p class="label">{e(pu["cn_label"])}</p><h2 id="concepts-h">{e(pu["cn_heading"])}</h2></div></div>
   <dl class="concepts">{concepts}</dl>
  </div>
 </section>
</main>

<footer id="contact">
 <div class="wrap">
  <div class="f-sign"><span class="f-avatar">{h["avatar"]}</span><p class="label">{e(pu["label"])}</p></div>
  <h2>{e(pu["cta_heading"])}</h2>
  <p class="f-note">{e(pu["cta_text"])}</p>
  <div class="actions f-actions"><a class="btn light" href="{e(book)}"{ext(book)}>{icon("calendar")}{e(pu["cta_book"])}</a></div>
  <ul class="f-links">{social}</ul>
  <div class="fine"><span>{e(c["footer"]["copyright"])}</span><span class="fine-links"><a href="{home}">{e(pu["back"])}</a><a href="#top">{e(c["footer"]["back_to_top"])}</a></span></div>
 </div>
</footer>
<script>
(function(){{
 var top=document.getElementById('top'),btn=top.querySelector('.menu-btn'),nav=document.getElementById('nav');
 function set(o){{top.classList.toggle('open',o);btn.setAttribute('aria-expanded',o);btn.setAttribute('aria-label',o?{json.dumps(ui["menu_close"])}:{json.dumps(ui["menu_open"])})}}
 btn.addEventListener('click',function(){{top.classList.add('anim');set(!top.classList.contains('open'))}});
 nav.addEventListener('click',function(ev){{if(ev.target.closest('a'))set(false)}});
 document.addEventListener('keydown',function(ev){{if(ev.key==='Escape'&&top.classList.contains('open')){{set(false);btn.focus()}}}});
 matchMedia('(min-width:1081px)').addEventListener('change',function(){{set(false)}});
 if('IntersectionObserver' in window){{var io=new IntersectionObserver(function(es){{es.forEach(function(x){{if(x.isIntersecting){{x.target.classList.add('in');io.unobserve(x.target)}}}})}},{{threshold:.2}});
  document.querySelectorAll('.obs').forEach(function(el){{el.querySelectorAll('svg[data-i]').forEach(function(d,i){{d.style.setProperty('--d',(i*.12)+'s')}});io.observe(el)}})}}
 function sc(){{top.classList.toggle('scrolled',scrollY>8)}}addEventListener('scroll',sc,{{passive:true}});sc();
}})();
</script>
</body>
</html>
"""
