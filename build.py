#!/usr/bin/env python3
"""
Generates the project detail pages and the shared project catalogue.

  Source of truth : data/projects.json
  Writes          : projects/<slug>.html   (one page per project)
                    js/projects-data.js    (catalogue used by Home + Work pages)

The header and footer are copied from index.html, so edit them there and re-run:

    python3 build.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
DATA = json.loads((ROOT / "data/projects.json").read_text())
CATS, PROJECTS = DATA["categories"], DATA["projects"]
esc = lambda s: html.escape(str(s), quote=True)


# ---------- shared chrome from index.html ----------
index = (ROOT / "index.html").read_text()
HEADER = re.search(r'  <header class="nav">.*?</header>\n', index, re.S).group(0)
FOOTER = re.search(r'  <footer class="footer">.*?</footer>\n', index, re.S).group(0)


def up(fragment: str) -> str:
    """Prefix relative links with ../ for pages living in projects/."""
    return re.sub(r'(href|src)="(?!https?:|mailto:|tel:|#|\.\./)([^"]+)"', r'\1="../\2"', fragment)


HEADER_UP = up(HEADER).replace('<a href="../projects.html">', '<a href="../projects.html" aria-current="page">')
FOOTER_UP = up(FOOTER)


def card(p, prefix="../"):
    c = CATS[p["cat"]]
    tag = '<span class="tag">Visualisation</span>' if p["viz"] else ""
    return f'''<a class="project reveal" href="{prefix}projects/{p["slug"]}.html">{tag}
          <img src="{prefix}{p["thumb"]}" alt="{esc(p["name"])}" loading="lazy" decoding="async" />
          <div class="meta"><span>{c["type"]} · {esc(p["area"])}</span><h3>{esc(p["name"])}</h3></div></a>'''


def client_of(p):
    return next((f["value"] for f in p["facts"] if f["label"] == "Client"), None)


def related(p):
    """Same client, same district, same sector — like the original site."""
    others = [q for q in PROJECTS if q["slug"] != p["slug"]]
    groups = []
    cl = client_of(p)
    if cl:
        same = [q for q in others if client_of(q) == cl]
        if same:
            short = re.sub(r"\s*\(.*?\)", "", cl)
            groups.append((f"Also for {short}", short, same[:3]))
    same_area = [q for q in others if q["area"] == p["area"]]
    if same_area:
        groups.append((f"Also in {p['area']}", p["area"], same_area[:3]))
    same_cat = [q for q in others if q["cat"] == p["cat"]]
    if same_cat:
        lbl = CATS[p["cat"]]["label"]
        groups.append((f"More {lbl.lower()}", lbl, same_cat[:3]))
    return groups


def page(i, p):
    c = CATS[p["cat"]]
    prev_p = PROJECTS[i - 1]
    next_p = PROJECTS[(i + 1) % len(PROJECTS)]
    name = esc(p["name"])
    desc = esc(p["statement"][:155])

    # Facts table
    facts = "".join(
        f'<div><dt>{esc(f["label"])}</dt><dd>{esc(f["value"])}'
        + (f' <a class="dir" href="{esc(f["map"])}" target="_blank" rel="noopener">Directions ↗</a>' if f.get("map") else "")
        + "</dd></div>"
        for f in p["facts"]
    )
    facts += f'<div><dt>Sector</dt><dd>{c["label"]}</dd></div>'
    if p["viz"]:
        facts += '<div><dt>Imagery</dt><dd>Visualisation</dd></div>'

    prose = "".join(f"<p>{esc(t)}</p>" for t in p["prose"])

    # Gallery: hero first, then the rest — all open in the lightbox as one set
    imgs = [{"src": p["hero"], "alt": p["name"]}] + p["gallery"]
    gallery = "".join(
        f'<a href="../{esc(g["src"])}" data-lightbox="gallery" data-title="{name}" data-sub="{esc(g["alt"])}" class="g-item{" g-wide" if n % 3 == 0 else ""}">'
        f'<img src="../{esc(g["src"])}" alt="{esc(g["alt"])}" loading="lazy" decoding="async" /></a>'
        for n, g in enumerate(imgs)
    )
    note = f'<p class="g-note">{esc(p["note"])}</p>' if p["note"] else ""

    # Related tabs
    groups = related(p)
    tabs = "".join(
        f'<button class="filter{" active" if n == 0 else ""}" data-rel="{n}" data-head="{esc(h)}">{esc(lbl)}</button>'
        for n, (h, lbl, _) in enumerate(groups)
    )
    sets = "".join(
        f'<div class="projects rel-set" data-set="{n}"{"" if n == 0 else " hidden"}>{"".join(card(q) for q in qs)}</div>'
        for n, (_, _, qs) in enumerate(groups)
    )
    rel_head = esc(groups[0][0]) if groups else "More work"

    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{name} — {esc(p["place"])} | Proarc</title>
  <meta name="description" content="{desc}" />
  <meta property="og:image" content="../{esc(p["hero"])}" />
  <link rel="icon" href="../images/ui/favicon.ico" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter+Tight:wght@300;400;500;600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../css/styles.css" />
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>

{HEADER_UP}
  <main id="main">
    <section class="page-hero pd-hero">
      <img src="../{esc(p["hero"])}" alt="{name}" fetchpriority="high" />
      <div class="container">
        <a class="pd-back" href="../projects.html?cat={p["cat"]}">← {c["label"]}</a>
        <h1>{name}</h1>
        <p>{esc(p["place"])}{" · Visualisation" if p["viz"] else ""}</p>
      </div>
    </section>

    <section class="section tight">
      <div class="container pd-grid">
        <div class="pd-text">
          <p class="section-label">{c["type"]}</p>
          <p class="pd-statement reveal">{esc(p["statement"])}</p>
          <div class="pd-prose">{prose}</div>
        </div>
        <aside class="pd-facts reveal" aria-label="Project facts">
          <dl>{facts}</dl>
          <a class="btn btn-dark" href="../contact.html?subject={esc(p["name"])}">Enquire about a similar project <span class="arr">→</span></a>
        </aside>
      </div>
    </section>

    <section class="section tight" style="padding-top:0" aria-label="Images of {name}">
      <div class="container">
        <div class="pd-gallery">{gallery}</div>
        {note}
      </div>
    </section>

    <section class="section dark tight">
      <div class="container">
        <div class="section-head">
          <h2 class="section-title" id="rel-head">{rel_head}</h2>
          <div class="filters rel-tabs">{tabs}</div>
        </div>
        {sets}
      </div>
    </section>

    <nav class="pd-pager container" aria-label="Project navigation">
      <a href="{prev_p["slug"]}.html"><span>← Previous</span><b>{esc(prev_p["name"])}</b></a>
      <a href="../projects.html" class="pd-all">All projects</a>
      <a href="{next_p["slug"]}.html" class="next"><span>Next →</span><b>{esc(next_p["name"])}</b></a>
    </nav>

    <section class="cta-band">
      <img src="../{esc(p["thumb"])}" alt="" loading="lazy" />
      <div class="container">
        <h2 class="cta-title">Planning something similar? <em>Talk to the team that delivered {name}.</em></h2>
        <a href="../contact.html?subject={esc(p["name"])}" class="btn btn-light">Contact <span class="arr">→</span></a>
      </div>
    </section>
  </main>

{FOOTER_UP}
  <script src="../js/main.js"></script>
  <script>
    // Related-project tabs
    document.querySelectorAll(".rel-tabs .filter").forEach(b => b.addEventListener("click", () => {{
      document.querySelectorAll(".rel-tabs .filter").forEach(x => x.classList.toggle("active", x === b));
      document.querySelectorAll(".rel-set").forEach(s => s.hidden = s.dataset.set !== b.dataset.rel);
      document.getElementById("rel-head").textContent = b.dataset.head;
      observeReveal();
    }}));
  </script>
</body>
</html>
'''


def build_catalogue_js():
    rows = []
    for p in PROJECTS:
        rows.append(
            "  " + json.dumps({k: p[k] for k in ("slug", "name", "area", "cat", "viz", "thumb")}, ensure_ascii=False)
        )
    body = ",\n".join(rows)
    return f"""// GENERATED by build.py from data/projects.json — do not edit by hand.
const CATEGORIES = {json.dumps(CATS, indent=2, ensure_ascii=False)};

const PROJECTS = [
{body}
];

const escHTML = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");

function projectCard(p, extraClass = "") {{
  return `
  <a class="project ${{extraClass}}" href="projects/${{p.slug}}.html" data-cat="${{p.cat}}">
    ${{p.viz ? '<span class="tag">Visualisation</span>' : ""}}
    <img src="${{p.thumb}}" alt="${{escHTML(p.name)}}" loading="lazy" decoding="async" />
    <div class="meta"><span>${{CATEGORIES[p.cat].type}} · ${{escHTML(p.area)}}</span><h3>${{escHTML(p.name)}}</h3></div>
  </a>`;
}}
"""


if __name__ == "__main__":
    out = ROOT / "projects"
    out.mkdir(exist_ok=True)
    for i, p in enumerate(PROJECTS):
        (out / f"{p['slug']}.html").write_text(page(i, p))
    (ROOT / "js/projects-data.js").write_text(build_catalogue_js())
    print(f"Built {len(PROJECTS)} project pages + js/projects-data.js")
