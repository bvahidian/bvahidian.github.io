#!/usr/bin/env python3
"""Render Bahar Ay's social media kit to PNG with Google Chrome (headless).

Usage:  python3 social/render.py
Edits go in social/social.json. Output: social/out/*.png at 2x size, plus the
site's share card assets/og-image.png (1200x630). Standard library + Chrome.
"""
import html, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "social", "out")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SCALE = 2

ICONS = {}
for f in os.listdir(os.path.join(ROOT, "icons", "line")):
    if f.endswith(".svg"):
        s = open(os.path.join(ROOT, "icons", "line", f), encoding="utf-8").read()
        ICONS[f[:-4]] = re.search(r"<svg[^>]*>(.*)</svg>", s, re.S).group(1)


def e(s):
    return html.escape(str(s))


def ico(name, cls="i"):
    return f'<svg class="{cls}" viewBox="0 0 24 24">{ICONS[name]}</svg>'


def url(path):
    return "file://" + os.path.join(ROOT, path)


BASE = """
@font-face{font-family:"Baachee Grotesk";src:url(FONT) format("woff2");font-weight:400 700;font-stretch:87.5% 100%}
:root{--bg:#f7f4ee;--ink:#1c1b19;--body:#4a453f;--muted:#6e675d;--line:#e4ddd0;--brass:#86672f;--deep:#1c1b19;--on-deep:#efe9dd;--muted-deep:#b3aa9b;--brass-light:#c9a96a}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:WPX;height:HPX;overflow:hidden}
body{font-family:"Baachee Grotesk",system-ui,sans-serif;-webkit-font-smoothing:antialiased;color:var(--ink);background:var(--bg)}
.dark{background:var(--deep);color:var(--on-deep)}
.i{fill:none;stroke:currentColor;stroke-width:1.25;stroke-linecap:round;stroke-linejoin:round}
.label{font-size:var(--ls,22px);letter-spacing:.18em;text-transform:uppercase;color:var(--brass);display:flex;align-items:center;gap:18px}
.label::before{content:"";width:56px;height:1.5px;background:currentColor}
.dark .label{color:var(--brass-light)}
h1,h2{font-weight:500;font-stretch:87.5%;letter-spacing:-0.025em;line-height:1}
.roles{display:flex;align-items:center;gap:18px;color:var(--muted-deep)}
.roles i{width:8px;height:8px;background:var(--brass-light);transform:rotate(45deg)}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.05) 1px,transparent 1px);background-size:64px 64px}
.orn{display:flex;align-items:center;gap:16px}
.orn::before,.orn::after{content:"";height:1px;flex:1;background:currentColor;opacity:.35}
.orn b{width:10px;height:10px;border:1.5px solid var(--brass-light);transform:rotate(45deg)}
.foot{display:flex;justify-content:space-between;align-items:center;font-size:24px}
"""


def page(w, h, css, body, dark=False):
    base = BASE.replace("FONT", url("fonts/BaacheeGrotesk.woff2")).replace("WPX", f"{w}px").replace("HPX", f"{h}px")
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{base}{css}</style></head><body class="{"dark" if dark else ""}">{body}</body></html>'


def designs(c):
    roles = '<i></i>'.join(f"<span>{e(r)}</span>" for r in c["roles"])
    photo = url("avatar.jpg")
    q = c["quote"]
    out = []

    # LinkedIn banner: the left ~560px of the lower half sits under the profile photo
    out.append(("linkedin-banner", 1584, 396, True, """
.wrap{position:absolute;inset:0;padding:64px 88px 0 600px;display:flex;flex-direction:column;justify-content:center;gap:22px}
.grid{-webkit-mask-image:linear-gradient(90deg,transparent 30%,#000 70%)}
h1{font-size:58px;color:var(--on-deep)} .roles{font-size:24px}
.url{position:absolute;right:88px;top:52px;font-size:20px;color:var(--muted-deep);letter-spacing:.04em}
.mark{position:absolute;left:88px;top:64px;width:14px;height:14px;border:1.5px solid var(--brass-light);transform:rotate(45deg)}
""", f'<div class="grid"></div><b class="mark"></b><div class="wrap"><p class="label">{e(c["eyebrow"])}</p><h1>{e(c["banner_line"])}</h1><p class="roles">{roles}</p></div><p class="url">{e(c["url"])}</p>'))

    # X header: the lower-left is covered by the profile photo
    out.append(("x-header", 1500, 500, True, """
.wrap{position:absolute;inset:0;padding:0 96px 40px 560px;display:flex;flex-direction:column;justify-content:center;gap:24px}
.grid{-webkit-mask-image:linear-gradient(90deg,transparent 25%,#000 70%)}
h1{font-size:64px;color:var(--on-deep)} .roles{font-size:24px}
.url{position:absolute;right:96px;top:48px;font-size:20px;color:var(--muted-deep)}
""", f'<div class="grid"></div><div class="wrap"><p class="label">{e(c["eyebrow"])}</p><h1>{e(c["banner_line"])}</h1><p class="roles">{roles}</p></div><p class="url">{e(c["url"])}</p>'))

    # Profile photo, circle-safe, with a fine gold ring
    out.append(("profile-photo", 800, 800, False, f"""
body{{background:#f7f4ee}}
.ph{{position:absolute;inset:0;background:url({photo}) 50% 18%/cover;filter:saturate(.9)}}
.ring{{position:absolute;inset:22px;border-radius:50%;border:2px solid rgba(201,169,106,.9)}}
""", '<div class="ph"></div><div class="ring"></div>'))

    # Monogram avatar
    out.append(("avatar-monogram", 800, 800, True, """
.c{position:absolute;inset:0;display:grid;place-items:center}
h1{font-size:300px;font-weight:600;color:var(--on-deep);position:relative}
h1 b{position:absolute;right:-46px;top:34px;width:40px;height:40px;border-radius:50%;background:var(--brass-light)}
.ring{position:absolute;inset:40px;border-radius:50%;border:1.5px solid rgba(201,169,106,.45)}
""", f'<div class="ring"></div><div class="c"><img src="{url("icons/logo/mark-on-dark.svg")}" style="width:520px"></div>'))

    # Quote post (LinkedIn / Instagram 4:5)
    out.append(("post-quote", 1080, 1350, False, """
.wrap{position:absolute;inset:96px;display:flex;flex-direction:column}
.q{width:84px;height:84px;color:var(--brass);margin:auto 0 48px}
h2{font-size:112px;line-height:1.02}
h2 em{font-style:normal;color:var(--brass);display:block}
p.end{font-size:40px;color:var(--body);margin:40px 0 auto}
.foot{border-top:1px solid var(--line);padding-top:32px;color:var(--muted)}
.foot b{color:var(--ink);font-weight:500}
""", f'<div class="wrap">{ico("quote","i q")}<h2>{e(q["plain"])}<em>{e(q["accent"])}</em></h2><p class="end">{e(q["end"])}</p><div class="foot"><b>{e(c["name"])}</b><span>{e(c["handle"])}</span></div></div>'))

    # Announcement post
    a = c["announcement"]
    out.append(("post-announcement", 1080, 1350, True, """
.grid{-webkit-mask-image:radial-gradient(ellipse at 80% 20%,#000,transparent 70%)}
.wrap{position:absolute;inset:96px;display:flex;flex-direction:column}
.w{width:72px;height:72px;color:var(--brass-light);margin-bottom:48px}
h2{font-size:104px;margin:auto 0 56px;color:var(--on-deep)}
.cta{display:flex;align-items:center;gap:16px;font-size:34px;color:var(--brass-light);margin-bottom:auto}
.cta svg{width:40px;height:40px}
.foot{border-top:1px solid #33302c;padding-top:32px;color:var(--muted-deep)}
""", f'<div class="grid"></div><div class="wrap">{ico("writing","i w")}<p class="label">{e(a["label"])}</p><h2>{e(a["title"])}</h2><p class="cta">{e(a["cta"])}{ico("arrow-right")}</p><div class="foot"><span>{e(c["name"])}</span><span>{e(c["handle"])}</span></div></div>'))

    # Carousel: cover, one slide per step, closing slide
    cr = c["carousel"]
    n = len(cr["steps"]) + 2
    dots = lambda k: "".join(f'<i class="{"on" if j == k else ""}"></i>' for j in range(n))
    car_css = """
.wrap{position:absolute;inset:96px;display:flex;flex-direction:column}
.dots{display:flex;gap:10px}.dots i{width:10px;height:10px;border-radius:50%;border:1.5px solid currentColor;opacity:.5}.dots i.on{background:currentColor;opacity:1}
.foot{border-top:1px solid var(--line);padding-top:32px;color:var(--muted)}
.dark .foot{border-color:#33302c;color:var(--muted-deep)}
"""
    icons_row = "".join(f'<li>{ico(s["icon"])}<span>{e(s["title"])}</span></li>' for s in cr["steps"])
    out.append(("carousel-cover", 1080, 1350, True, car_css + """
.grid{-webkit-mask-image:radial-gradient(ellipse at 80% 15%,#000,transparent 70%)}
h2{font-size:150px;color:var(--on-deep);margin:auto 0 28px}
.sub{font-size:40px;color:var(--muted-deep);margin-bottom:72px}
ul{list-style:none;display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid #33302c;margin-bottom:auto}
li{padding:32px 0 0;display:flex;flex-direction:column;gap:16px;font-size:28px;color:var(--on-deep)}
li svg{width:52px;height:52px;color:var(--brass-light)}
""", f'<div class="grid"></div><div class="wrap"><p class="label">{e(c["eyebrow"])}</p><h2>{e(cr["title"])}</h2><p class="sub">{e(cr["subtitle"])}</p><ul>{icons_row}</ul><div class="foot"><span>{e(c["name"])}</span><span class="dots">{dots(0)}</span></div></div>'))
    for k, s in enumerate(cr["steps"], start=1):
        out.append((f"carousel-{s['title'].lower()}", 1080, 1350, False, car_css + """
.big{width:132px;height:132px;color:var(--brass);margin:auto 0 56px}
h2{font-size:150px;margin-bottom:40px}
p.t{font-size:48px;line-height:1.3;color:var(--body);max-width:17em;margin-bottom:auto}
""", f'<div class="wrap"><p class="label">{e(cr["title"])}</p>{ico(s["icon"],"i big")}<h2>{e(s["title"])}</h2><p class="t">{e(s["text"])}</p><div class="foot"><span>{e(c["name"])}</span><span class="dots">{dots(k)}</span></div></div>'))
    out.append(("carousel-closing", 1080, 1350, True, car_css + """
.l{width:96px;height:96px;color:var(--brass-light);margin:auto 0 56px}
h2{font-size:120px;color:var(--on-deep);margin-bottom:56px} h2 em{font-style:normal;color:var(--brass-light);display:block}
.cta{font-size:34px;color:var(--brass-light);margin-bottom:auto;display:flex;gap:14px;align-items:center}.cta svg{width:38px;height:38px}
""", f'<div class="wrap"><p class="label">{e(cr["title"])}</p>{ico("loop","i l")}<h2>{e(q["plain"])}<em>{e(q["accent"])}</em></h2><p class="cta">{e(c["url"])}{ico("arrow-up-right")}</p><div class="foot"><span>{e(c["name"])}</span><span class="dots">{dots(n-1)}</span></div></div>'))

    # Story (9:16)
    st = c["story"]
    out.append(("story-book-call", 1080, 1920, True, f"""
.grid{{-webkit-mask-image:radial-gradient(ellipse at 50% 30%,#000,transparent 70%)}}
.wrap{{position:absolute;inset:140px 96px;display:flex;flex-direction:column;align-items:center;text-align:center}}
.ph{{width:420px;aspect-ratio:4/5;background:url({photo}) 50% 30%/cover;margin:80px 0 72px;position:relative;outline:1.5px solid rgba(201,169,106,.6);outline-offset:18px}}
.cal{{width:76px;height:76px;color:var(--brass-light);margin-bottom:36px}}
h2{{font-size:110px;color:var(--on-deep);margin-bottom:28px}}
p.t{{font-size:44px;color:var(--muted-deep);margin-bottom:auto}}
.cta{{border:1.5px solid var(--brass-light);color:var(--on-deep);border-radius:999px;padding:30px 64px;font-size:38px}}
.label{{justify-content:center}}
""", f'<div class="grid"></div><div class="wrap"><p class="label">{e(st["label"])}</p><div class="ph"></div>{ico("calendar","i cal")}<h2>{e(st["title"])}</h2><p class="t">{e(st["text"])}</p><p class="cta">{e(st["cta"])}</p></div>'))

    # Site share card (Open Graph), written to assets/og-image.png
    out.append(("og-image", 1200, 630, False, f"""
body{{background:radial-gradient(ellipse 60% 80% at 80% 40%,#fcfaf6,#f7f4ee 70%)}}
.wrap{{position:absolute;left:88px;top:0;bottom:0;width:680px;display:flex;flex-direction:column;justify-content:center;gap:26px}}
h1{{font-size:104px}} .roles{{font-size:24px;color:var(--body);flex-direction:column;align-items:flex-start;gap:6px}} .roles i{{display:none}} .roles i{{background:var(--brass)}}
.url{{position:absolute;left:88px;bottom:44px;font-size:20px;color:var(--muted);letter-spacing:.04em}}
.ph{{position:absolute;right:96px;top:96px;width:300px;aspect-ratio:4/5;background:url({photo}) 50% 30%/cover}}
.fr{{position:absolute;right:82px;top:82px;width:300px;aspect-ratio:4/5;border:1.5px solid var(--brass);opacity:.55;transform:translate(28px,-28px)}}
.label{{--ls:18px}}
""", f'<div class="wrap"><p class="label">{e(c["eyebrow"])}</p><h1>{e(c["name"])}</h1><p class="roles">{roles}</p></div><div class="fr"></div><div class="ph"></div><p class="url">{e(c["url"])}</p>'))
    # Pulse share card, written to assets/og-pulse.png
    out.append(("og-pulse", 1200, 630, True, f"""
.yr{{position:absolute;right:-30px;top:-40px;font-size:400px;line-height:.82;font-weight:700;letter-spacing:-.06em;color:transparent;-webkit-text-stroke:1.5px rgba(201,169,106,.38)}}
.yr span{{display:block}} .yr span+span{{color:rgba(201,169,106,.1)}}
.wrap{{position:absolute;left:88px;top:0;bottom:0;width:720px;display:flex;flex-direction:column;justify-content:center;gap:22px}}
.big{{font-size:150px;line-height:.9;font-weight:700;letter-spacing:-.06em;background:linear-gradient(170deg,#e7d3a4 10%,#c9a96a 45%,#8a6a31 100%);-webkit-background-clip:text;color:transparent}}
h1{{font-size:58px;color:var(--on-deep);line-height:1.05}}
p.t{{font-size:24px;color:var(--muted-deep)}}
.label{{--ls:18px;color:var(--brass-light)}}
.url{{position:absolute;left:88px;bottom:44px;font-size:20px;color:var(--muted-deep);letter-spacing:.04em;display:flex;gap:12px;align-items:center}}
.url b{{width:10px;height:10px;border-radius:50%;background:#fc6132}}
""", f'<div class="yr" aria-hidden="true"><span>20</span><span>27</span></div><div class="wrap"><p class="label">Pulse · Outlook</p><p class="big">2027</p><h1>Five calls for 2027</h1><p class="t">Q4 2026 month by month, and what next year will ask of brands.</p></div><p class="url"><b></b>{e(c["name"])} · {e(c["url"])}/pulse</p>'))
    return out


def main():
    if not os.path.exists(CHROME):
        sys.exit("Google Chrome not found at " + CHROME)
    c = json.load(open(os.path.join(ROOT, "social", "social.json"), encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="bahar-social-")
    profile = os.path.join(tmp, "chrome-profile")
    done = []
    for name, w, h, dark, css, body in designs(c):
        f = os.path.join(tmp, name + ".html")
        open(f, "w", encoding="utf-8").write(page(w, h, css, body, dark))
        target = os.path.join(ROOT, "assets", name + ".png") if name.startswith("og-") else os.path.join(OUT, name + ".png")
        scale = 1 if name.startswith("og-") else SCALE
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                        f"--user-data-dir={profile}", "--allow-file-access-from-files",
                        f"--force-device-scale-factor={scale}", f"--window-size={w},{h}",
                        "--virtual-time-budget=3000", f"--screenshot={target}", "file://" + f],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        done.append(f"{name} {w * scale}x{h * scale}")
    done += render_card(tmp, profile)
    shutil.rmtree(tmp, ignore_errors=True)
    print("Rendered:\n- " + "\n- ".join(done))


def render_card(tmp, profile):
    """Business card: PNG front/back (1004 x 650 = 85 x 55 mm at 300 dpi, saved at 2x) and a
    two-page print PDF at 91 x 61 mm (3 mm bleed on every side)."""
    sys.path.insert(0, os.path.join(ROOT, "src"))
    import card
    site = json.load(open(os.path.join(ROOT, "content.json"), encoding="utf-8"))
    out = os.path.join(ROOT, "assets", "card")
    os.makedirs(out, exist_ok=True)
    font = f'@font-face{{font-family:"Baachee Grotesk";src:url({url("fonts/BaacheeGrotesk.woff2")}) format("woff2");font-weight:400 700;font-stretch:87.5% 100%}}'
    done = []
    for side, bg in [("front", "#1c1b19"), ("back", "#f7f4ee")]:
        inner = card.front(site) if side == "front" else card.back(site, ICONS)
        f = os.path.join(tmp, f"card-{side}.html")
        open(f, "w", encoding="utf-8").write(
            f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{font}{card.CSS}html,body{{margin:0;width:1004px;height:650px;overflow:hidden;background:{bg}}}'
            f'.bc-side{{border-radius:0}}</style></head><body><div class="bc" style="width:1004px">{inner}</div></body></html>')
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", f"--user-data-dir={profile}",
                        "--allow-file-access-from-files", "--force-device-scale-factor=2", "--window-size=1004,650",
                        "--virtual-time-budget=3000", f"--screenshot={os.path.join(out, f'card-{side}.png')}", "file://" + f],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        done.append(f"card-{side} 2008x1300")
    pages = "".join(
        f'<section style="background:{bg}"><div class="bc">{inner}</div></section>'
        for bg, inner in [("#1c1b19", card.front(site)), ("#f7f4ee", card.back(site, ICONS))])
    f = os.path.join(tmp, "card-print.html")
    open(f, "w", encoding="utf-8").write(
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{font}{card.CSS}'
        '@page{size:91mm 61mm;margin:0}html,body{margin:0}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}'
        'section{width:91mm;height:61mm;display:grid;place-items:center;break-after:page;overflow:hidden}'
        '.bc{width:85mm}.bc-side{border-radius:0}</style></head><body>' + pages + '</body></html>')
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={profile}",
                    "--allow-file-access-from-files", "--no-pdf-header-footer", "--virtual-time-budget=3000",
                    f"--print-to-pdf={os.path.join(out, 'bahar-ay-business-card.pdf')}", "file://" + f],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    done.append("business card PDF 91x61 mm, 2 pages")
    return done


if __name__ == "__main__":
    main()
