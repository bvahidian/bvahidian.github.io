"""Bahar Ay's business card: one HTML source for the site's flip card and the
print files (social/render.py renders PNG and PDF from the same markup).
Sizes use container units (cqw), so the card scales from a phone to 85 x 55 mm."""
import html, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qr import qr_svg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def e(s):
    return html.escape(str(s), quote=True)


def _file(path, cls):
    svg = open(os.path.join(ROOT, path), encoding="utf-8").read()
    svg = re.sub(r'\s(width|height)="[^"]*"', "", svg.split(">", 1)[0], count=2) + ">" + svg.split(">", 1)[1]
    return svg.replace("<svg ", f'<svg class="{cls}" aria-hidden="true" ', 1)


def _ico(icons, name):
    return f'<svg class="bc-i" viewBox="0 0 24 24" aria-hidden="true">{icons[name]}</svg>'


CSS = """
.bc{container-type:inline-size;width:100%;aspect-ratio:85/55;font-family:"Baachee Grotesk",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.bc *,.bc *::before{box-sizing:border-box}
.bc-side{box-sizing:border-box;position:relative;width:100%;height:100%;overflow:hidden;border-radius:1.6cqw}
.bc-front{background:#1c1b19;color:#efe9dd}
.bc-front::before{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.045) 1px,transparent 1px);background-size:6cqw 6cqw;-webkit-mask-image:linear-gradient(120deg,transparent 35%,#000 90%);mask-image:linear-gradient(120deg,transparent 35%,#000 90%)}
.bc-frame{position:absolute;top:5.5cqw;left:5.5cqw;right:3.5cqw;bottom:3.5cqw;border:.16cqw solid #c9a96a;opacity:.55}
.bc-mark{position:absolute;top:8cqw;left:8cqw;height:9cqw;width:auto}
.bc-dot{position:absolute;top:8cqw;right:7cqw;width:2.6cqw;height:2.6cqw;background:#fc6132}
.bc-id{position:absolute;left:8cqw;bottom:8cqw;right:8cqw}
.bc-name{font-size:8.6cqw;font-weight:500;font-stretch:87.5%;letter-spacing:-.03em;line-height:1;margin:0}
.bc-title{display:flex;align-items:center;gap:1.8cqw;margin:2.4cqw 0 0;font-size:2.35cqw;letter-spacing:.18em;text-transform:uppercase;color:#c9a96a}
.bc-title::before{content:"";width:5cqw;height:.16cqw;background:currentColor}
.bc-co{margin:1.6cqw 0 0;font-size:2.6cqw;color:#b3aa9b}
.bc-back{background:#f7f4ee;color:#1c1b19;display:grid;grid-template-columns:1fr 27cqw;gap:5cqw;padding:7.5cqw 7.5cqw 6.5cqw}
.bc-blogo{height:4.4cqw;width:auto;display:block}
.bc-tag{margin:1.6cqw 0 0;font-size:2.3cqw;color:#6e675d}
.bc-list{list-style:none;margin:5cqw 0 0;padding:0;display:grid;gap:1.5cqw;font-size:2.65cqw;color:#4a453f}
.bc-list li{display:flex;align-items:center;gap:1.8cqw}
.bc-i .dm{fill:#86672f}
.bc-i{width:2.9cqw;height:2.9cqw;fill:none;stroke:#86672f;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;flex:none}
.bc-qr{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:1.6cqw;min-width:0}
.bc-qr svg{width:100%;height:auto;display:block}
.bc-qr p{margin:0;font-size:1.9cqw;letter-spacing:.14em;text-transform:uppercase;color:#86672f;text-align:center}
"""


def front(c):
    k = c["card"]
    return (f'<div class="bc-side bc-front"><span class="bc-frame"></span>{_file("icons/logo/mark-on-dark.svg", "bc-mark")}'
            f'<span class="bc-dot" aria-hidden="true"></span><div class="bc-id"><p class="bc-name">{e(k["name"])}</p>'
            f'<p class="bc-title">{e(k["title"])}</p><p class="bc-co">{e(k["company"])} · {e(k["tagline"])}</p></div></div>')


def back(c, icons):
    k = c["card"]
    rows = [("mail", k["email"]), ("globe", k["website"]), ("links", k["site"]), ("linkedin", k["linkedin"]), ("user", k["location"])]
    lis = "".join(f"<li>{_ico(icons, i)}<span>{e(t)}</span></li>" for i, t in rows if t)
    return (f'<div class="bc-side bc-back"><div><div style="height:4.4cqw">{_file("assets/logos/baachee-on-light.svg", "bc-blogo")}</div>'
            f'<p class="bc-tag">{e(k["tagline"])}</p><ul class="bc-list">{lis}</ul></div>'
            f'<div class="bc-qr">{qr_svg(k["qr"], fill="#1c1b19")}<p>{e(k["qr_label"])}</p></div></div>')


def vcard(c):
    k = c["card"]
    first, last = k["name"].split(" ", 1)
    esc = lambda s: s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;")
    lines = ["BEGIN:VCARD", "VERSION:3.0", f"N:{esc(last)};{esc(first)};;;", f"FN:{esc(k['name'])}",
             f"ORG:{esc(k['company'])}", f"TITLE:{esc(k['title'])}"]
    if k.get("email"):
        lines.append(f"EMAIL;TYPE=INTERNET,WORK:{k['email']}")
    for u in [k.get("website_url"), k.get("site_url"), k.get("linkedin_url")]:
        if u:
            lines.append(f"URL:{u}")
    if k.get("city"):
        lines.append(f"ADR;TYPE=WORK:;;;{esc(k['city'])};{esc(k.get('region', ''))};;{esc(k.get('country', ''))}")
    lines += [f"NOTE:{esc(k['tagline'])}", "END:VCARD", ""]
    return "\r\n".join(lines)
