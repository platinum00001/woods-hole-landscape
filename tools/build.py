#!/usr/bin/env python3
"""Builds the static pages of Woods Hole Landscape Co. into the repo root.
Usage: python3 tools/build.py [--base https://landscape.healthandwellnessmaps.com]
Edit copy here or in data/plants.json, rebuild, commit, push."""
import json, sys, html, pathlib, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://platinum00001.github.io/woods-hole-landscape"
if "--base" in sys.argv: BASE = sys.argv[sys.argv.index("--base") + 1].rstrip("/")
NAME = "Woods Hole Landscape Co."
PLANTS = json.load(open(ROOT / "data/plants.json"))["plants"]
E = html.escape
TODAY = datetime.date.today().isoformat()
NAV = [("index.html", "Home"), ("services.html", "Services"), ("plant-guide.html", "Plant guide"), ("gallery.html", "Gallery"), ("service-area.html", "Service area"), ("about.html", "About"), ("contact.html", "Contact")]

# ---------- SVG pieces ----------
def logo(size=38):
    return f'''<svg viewBox="0 0 64 64" width="{size}" height="{size}" role="img" aria-label="{NAME} logo"><rect width="64" height="64" rx="15" fill="#0f766e"/><circle cx="32" cy="32" r="25" fill="none" stroke="#ecfdf5" stroke-opacity=".35" stroke-width="1.5" stroke-dasharray="2 3"/><path d="M32 47V19" stroke="#ecfdf5" stroke-width="2.6" stroke-linecap="round"/><g fill="#ecfdf5"><ellipse cx="25" cy="25" rx="3.2" ry="6" transform="rotate(-38 25 25)"/><ellipse cx="39" cy="25" rx="3.2" ry="6" transform="rotate(38 39 25)"/><ellipse cx="25.5" cy="35" rx="3.2" ry="6" transform="rotate(-48 25.5 35)"/><ellipse cx="38.5" cy="35" rx="3.2" ry="6" transform="rotate(48 38.5 35)"/><ellipse cx="32" cy="15.5" rx="2.8" ry="5.2"/></g><path d="M12 52q5-4.5 10 0t10 0 10 0 10 0" fill="none" stroke="#f0c47e" stroke-width="2.6" stroke-linecap="round"/></svg>'''

def compass(cls="compass", dark=False):
    c1, c2 = ("#14234a", "#c8613b") if dark else ("#ffffff", "#f0c47e")
    return f'''<svg class="{cls}" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="44" fill="none" stroke="{c1}" stroke-width="1.6" stroke-dasharray="1.5 3.5"/><circle cx="50" cy="50" r="33" fill="none" stroke="{c1}" stroke-width="1.2"/><path d="M50 8 58 42 92 50 58 58 50 92 42 58 8 50 42 42Z" fill="{c1}" fill-opacity=".92"/><path d="M50 8 58 42 50 50 42 42Z" fill="{c2}"/><path d="M50 50 71 29 58 42Zm0 0L29 29l13 13Zm0 0L29 71l13-13Zm0 0 21 21-13-13Z" fill="{c1}" fill-opacity=".55"/><text x="50" y="6" text-anchor="middle" font-size="9" font-weight="800" fill="{c1}" font-family="Plus Jakarta Sans,sans-serif">N</text></svg>'''

CONTOURS = '''<svg class="contours" viewBox="0 0 1200 500" preserveAspectRatio="xMidYMid slice" aria-hidden="true" fill="none" stroke="#0f766e" stroke-opacity=".16" stroke-width="1.4"><path d="M-20 360C120 330 220 400 360 380S560 300 700 330 960 420 1220 340"/><path d="M-20 390C120 360 220 430 360 410S560 330 700 360 960 450 1220 370"/><path d="M-20 420C120 390 220 460 360 440S560 360 700 390 960 480 1220 400"/><path d="M700 40C760 20 840 70 900 50s130-40 200-20" /><path d="M690 70C750 50 830 100 890 80s130-40 210-20"/><path d="M860 140c40-20 80 10 120-4s60-30 100-20"/></svg>'''

def trail(flip=False, color="#c8613b"):
    return f'''<svg class="trail" viewBox="0 0 1200 56" preserveAspectRatio="none" aria-hidden="true"><path d="M0 {'20' if flip else '36'}C150 {'50' if flip else '6'} 300 {'0' if flip else '50'} 470 {'28' if flip else '28'}S760 {'52' if flip else '4'} 900 {'24' if flip else '34'} 1100 {'10' if flip else '44'} 1200 {'30' if flip else '22'}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-dasharray="1 9" opacity=".7"/></svg>'''

def minimap(big=False):
    """Hand-drawn, illustrative (not to scale) map of the Woods Hole / Falmouth area."""
    cols = "".join(f'<text x="{40+i*100}" y="18" text-anchor="middle" class="gl">{c}</text>' for i, c in enumerate("ABCDEF"))
    rows = "".join(f'<text x="14" y="{70+i*95}" text-anchor="middle" class="gl">{r}</text>' for i, r in enumerate("1234"))
    grid = "".join(f'<line x1="{90+i*100}" y1="26" x2="{90+i*100}" y2="434" />' for i in range(6)) + "".join(f'<line x1="26" y1="{26+i*95}" x2="634" y2="{26+i*95}"/>' for i in range(1, 5))
    trees = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in [(250,70,7),(268,80,5),(300,100,6),(420,60,7),(440,72,5),(520,110,6),(560,150,7),(390,160,5),(470,190,6),(250,170,5),(520,230,6),(300,180,5),(590,90,5)])
    return f'''<svg viewBox="0 0 640 440" role="img" aria-label="Illustrated map of the Woods Hole and Falmouth area on the southwest corner of Cape Cod. Not to scale." style="font-family:'Plus Jakarta Sans',sans-serif">
<style>.gl{{font-size:11px;font-weight:700;fill:#9a8a5f}} .wl{{font-size:17px;font-style:italic;fill:#2f8a96;letter-spacing:.14em;font-weight:600}} .tl{{font-size:16px;font-weight:800;fill:#14234a}} .tl2{{font-size:13px;font-weight:700;fill:#4b5b5a}} .sm{{font-size:12px;font-weight:600;fill:#6b5f3e}}</style>
<rect width="640" height="440" fill="#dcefee"/>
<g fill="none" stroke="#2f8a96" stroke-opacity=".3" stroke-width="1.3" stroke-linecap="round"><path d="M40 330q10-6 20 0t20 0M100 400q10-6 20 0t20 0M470 330q10-6 20 0t20 0M70 120q10-6 20 0t20 0M110 190q10-6 20 0t20 0M300 410q10-6 20 0t20 0M560 400q10-6 20 0t20 0M30 250q10-6 20 0t20 0"/></g>
<path d="M175 0C180 40 160 80 168 120S190 160 178 205 205 240 200 262 212 292 228 298s22 6 34-8 24 0 36-10 14-4 28 0 28 12 44 10 26-4 44 2 28 6 46-2 30-8 48-4 34 6 52 0 38-8 82 -4V0Z" fill="#f6efdc" stroke="#14234a" stroke-width="2.2" stroke-linejoin="round"/>
<g fill="none" stroke="#c9b988" stroke-width="1.2" opacity=".8"><path d="M200 40C260 60 330 30 420 55S560 70 640 50"/><path d="M190 120C260 135 340 100 430 130S570 150 640 130"/><path d="M200 200C270 210 350 180 440 205S570 215 640 200"/></g>
<g fill="#7fae8a" fill-opacity=".55">{trees}</g>
<g stroke="#9a8a5f" stroke-opacity=".28" stroke-width="1">{grid}</g>{cols}{rows}
<path d="M70 335C110 318 170 322 220 340S270 352 300 358" fill="#d7cfae" stroke="#14234a" stroke-width="1.8"/>
<path d="M92 358C140 346 200 352 250 366" fill="#d7cfae" stroke="#14234a" stroke-width="1.4"/>
<path d="M360 392C390 366 450 356 520 366S610 366 640 376V440H360Z" fill="#f6efdc" stroke="#14234a" stroke-width="2"/>
<path d="M243 297 400 372" fill="none" stroke="#14234a" stroke-width="2" stroke-dasharray="7 6" stroke-linecap="round"/>
<path d="M240 292C258 262 292 262 312 238S340 224 352 208 380 176 396 150" fill="none" stroke="#c8613b" stroke-width="3.2" stroke-dasharray="1 7" stroke-linecap="round"/>
<g transform="translate(298,262)"><path d="M0 14V-6l5-6 5 6v20Z" fill="#fff" stroke="#14234a" stroke-width="1.6"/><rect x="-1" y="-14" width="12" height="5" fill="#c8613b" stroke="#14234a" stroke-width="1.2"/></g>
{pin(228,296,'#0f766e',True)}{pin(346,222,'#0f766e',True)}{pin(184,150,'#2f8a96')}{pin(474,278,'#2f8a96')}{pin(206,64,'#2f8a96')}{pin(420,236,'#2f8a96')}
<text x="108" y="104" class="wl">Buzzards</text><text x="124" y="124" class="wl">Bay</text>
<text x="120" y="412" class="wl">Vineyard Sound</text>
<text x="236" y="322" class="tl" text-anchor="end" transform="translate(-6,0)">Woods Hole</text>
<text x="362" y="206" class="tl">Falmouth</text>
<text x="168" y="144" class="tl2" text-anchor="end">West Falmouth</text>
<text x="224" y="58" class="tl2">North Falmouth</text>
<text x="454" y="262" class="tl2" text-anchor="middle">Waquoit</text>
<text x="326" y="254" class="sm">Nobska Light</text>
<text x="86" y="350" class="sm" transform="rotate(-3 86 350)">Elizabeth Islands</text>
<text x="520" y="406" class="tl2" text-anchor="middle">Martha’s Vineyard</text>
<text x="296" y="322" class="sm" transform="rotate(25 296 322)" fill="#14234a">ferry route</text>
<g transform="translate(572,70)">{compass_inline()}</g>
<text x="620" y="22" text-anchor="end" opacity="0" font-size="10.5" font-weight="600" fill="#6b5f3e">Illustrative map · not to scale</text>
</svg>'''

def pin(x, y, color, big=False):
    s = 1.25 if big else 0.9
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M0 0C-8-10-8-20 0-20S8-10 0 0Z" fill="{color}" stroke="#fff" stroke-width="1.5"/><circle cx="0" cy="-13" r="2.6" fill="#fff"/></g>'

def compass_inline():
    return '<circle r="30" fill="#fff" fill-opacity=".55" stroke="#14234a" stroke-width="1.2" stroke-dasharray="1.5 3"/><path d="M0-27 5-5 27 0 5 5 0 27-5 5-27 0-5-5Z" fill="#14234a"/><path d="M0-27 5-5 0 0-5-5Z" fill="#c8613b"/><text y="-33" text-anchor="middle" font-size="10" font-weight="800" fill="#14234a">N</text>'

ICONS = {
 "wind": '<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M4 14h20a5 5 0 1 0-5-5M4 22h28a5 5 0 1 1-5 5M4 30h14"/></svg>',
 "salt": '<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M4 26q4-5 8 0t8 0 8 0 8 0M4 33q4-5 8 0t8 0 8 0 8 0"/><path d="M20 6c-5 7-8 10-8 14a8 8 0 0 0 16 0c0-4-3-7-8-14Z"/></svg>',
 "sand": '<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M3 30q9-12 17-4t17-6M3 36h34"/><circle cx="12" cy="12" r="1.2"/><circle cx="22" cy="9" r="1.2"/><circle cx="30" cy="14" r="1.2"/></svg>',
 "deer": '<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 36V22l-4-6M12 22h14l4-6M26 22v14M20 22v14M30 16l3-8M30 16l-4-6M33 8l3 2"/></svg>',
}

# ---------- layout ----------
def pic(name, alt, w=1152, h=864, lazy=True, sizes="(max-width:700px) 92vw, 560px", eager=False):
    return (f'<picture><source type="image/webp" srcset="img/{name}-sm.webp 640w, img/{name}.webp {w}w" sizes="{sizes}">'
            f'<img src="img/{name}.jpg" alt="{E(alt)}" width="{w}" height="{h}" {"loading=lazy " if lazy and not eager else ""}{"fetchpriority=high " if eager else ""}decoding="async"></picture>')

def header(cur):
    items = "".join(f'<li><a href="{h}"{" aria-current=page" if h == cur else ""}>{t}</a></li>' for h, t in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap bar">
<a class="brand" href="index.html">{logo()}<span>Woods Hole <b>Landscape</b> Co.<small>Coastal landscaping · Cape Cod</small></span></a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav"><i aria-hidden="true"></i> Menu</button>
<nav id="site-nav" aria-label="Main"><ul>{items}<li><a class="btn" href="contact.html#estimate" data-open-chat>Free estimate</a></li></ul></nav>
</div></header>'''

FOOT = f'''<footer class="site-footer"><div class="wrap">
<div class="grid g3">
<div><h4>{NAME}</h4><p>Coastal landscape design, installation and care for Woods Hole, Falmouth and the rest of Cape Cod, built around native and salt-tolerant plantings.</p></div>
<div><h4>Explore</h4><ul>{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV)}<li><a href="privacy.html">Privacy &amp; data deletion</a></li><li><a href="terms.html">Terms</a></li></ul></div>
<div><h4>Contact</h4><ul><li>Phone: <span data-phone></span></li><li>Email: <span data-email></span></li><li>Service area: Woods Hole, Falmouth &amp; Cape Cod, MA</li><li data-social-wrap><span data-social></span></li></ul>
<p style="margin-top:14px"><a class="btn gold" href="contact.html#estimate" data-open-chat>Get a free estimate</a></p></div>
</div>
<div class="fine">© {datetime.date.today().year} {NAME} · Draft site content for the owner to review. Plant information is general guidance; conditions vary site to site. Images are AI-generated illustrations, not photographs of completed projects. The map is an illustration, not to scale. · Part of the <a href="https://healthandwellnessmaps.com">Health &amp; Wellness Maps</a> family of Cape Cod sites.</div>
</div></footer>
<script src="config.js"></script><script src="js/main.js"></script><script src="js/chat.js"></script>'''

def page(fn, title, desc, body, cur=None, og="img/og.jpg", ld=None):
    url = f"{BASE}/{'' if fn == 'index.html' else fn}"
    ldjson = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    h = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><meta name="theme-color" content="#0f766e">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{BASE}/{og}">
<link rel="icon" type="image/svg+xml" href="favicon.svg"><link rel="icon" href="favicon.ico" sizes="32x32"><link rel="apple-touch-icon" href="apple-touch-icon.png"><link rel="manifest" href="site.webmanifest">
<link rel="preload" href="fonts/pjs-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/styles.css">{ldjson}</head><body>
{header(cur or fn)}<main id="main">{body}</main>{FOOT}</body></html>'''
    (ROOT / fn).write_text(h, encoding="utf-8")

CTA = f'''<section><div class="wrap"><div class="cta">{compass("cr")}<p class="kicker" style="color:#f0c47e">Free estimate</p><h2>Let’s plan your Cape Cod garden.</h2><p>Tell us about your property in a minute or two. We will follow up to set a time for a visit.</p>
<div class="cta-row" style="justify-content:center;margin-top:22px"><a class="btn gold" href="contact.html#estimate" data-open-chat>Start the free-estimate chat</a><a class="btn ghost" href="contact.html">Send a message</a></div></div></div></section>'''

AREA = {"@type": "AdministrativeArea", "name": "Cape Cod, Massachusetts"}
def biz(): return {"@context": "https://schema.org", "@type": ["LocalBusiness", "HomeAndConstructionBusiness"], "@id": BASE + "/#business", "name": NAME,
    "description": "Coastal landscape design, installation and maintenance in Woods Hole, Falmouth and Cape Cod, Massachusetts, with native and salt-tolerant plantings.",
    "url": BASE + "/", "image": BASE + "/img/og.jpg", "logo": BASE + "/img/logo-512.png",
    "areaServed": [{"@type": "Place", "name": "Woods Hole, MA"}, {"@type": "City", "name": "Falmouth, MA"}, AREA],
    "knowsAbout": ["Landscape design", "Native plants of Cape Cod", "Coastal gardening", "Salt-tolerant plants", "Hardscapes"],
    "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}} for n in ["Landscape design", "Landscape installation", "Landscape maintenance", "Hardscapes", "Native and coastal plantings"]]}

GAL = {
 "hero": ("meadow", "Harbor-view meadow garden", "Little bluestem, switchgrass, seaside goldenrod and bayberry beside a dry-laid stone wall above a Woods Hole-style harbor.", "meadow wall"),
 "meadow": ("meadow", "Native meadow planting", "Switchgrass, little bluestem, seaside goldenrod and bayberry in sandy coastal soil.", "meadow"),
 "stonewall": ("hardscape", "Stone wall, steps and shell path", "Fieldstone retaining wall, bluestone steps and a crushed-shell path with mountain laurel, inkberry and native grasses.", "hardscape"),
 "shade": ("shade", "Shade garden under oaks", "Pennsylvania sedge, mountain laurel, inkberry and ferns along a stepping-stone path.", "shade"),
 "cottage": ("cottage", "Seaside cottage garden", "Virginia rose, beach plum and bayberry behind a weathered picket fence.", "cottage"),
 "winterberry": ("seasonal", "Winter color", "Winterberry holly with evergreen inkberry and frosted native grass beside shingles.", "seasonal"),
 "dune": ("meadow", "Dune-edge planting", "Beach plum, seaside goldenrod and dune grasses on pale sand near the water.", "meadow"),
 "foundation": ("cottage", "Foundation planting", "Layered inkberry, bayberry, little bluestem and switchgrass at a shingled cottage with a bluestone edge.", "cottage hardscape"),
}
def gal_items(keys):
    out = ""
    for k in keys:
        _, t, c, cat = GAL[k]
        out += f'<figure data-cat="{cat}"><a class="shot" href="img/{k}.jpg"><picture><source type="image/webp" srcset="img/{k}-sm.webp"><img src="img/{k}-sm.webp" alt="{E(t + ": " + c)}" width="640" height="480" loading="lazy" decoding="async"></picture></a><figcaption><b>{E(t)}</b>{E(c)}</figcaption></figure>'
    return out

# ---------- pages ----------
def home():
    doors = [("t1", "Design", "Site walks and planting plans that respect salt, wind, sandy soil and shade.", "Plan"), ("t2", "Installation", "Soil prep, planting, mulch and edging so new plants settle in.", "Build"),
             ("t3", "Maintenance", "Seasonal pruning, cutbacks, mulch and cleanups to keep beds healthy.", "Care"), ("t4", "Hardscapes", "Fieldstone walls, bluestone patios, steps and crushed-shell paths.", "Stone"),
             ("t5", "Native & coastal plantings", "Bayberry, beach plum, switchgrass, little bluestem and other Cape natives.", "Plants")]
    dh = "".join(f'<a class="door {c}" href="services.html#{E(t.split()[0].lower())}"><span class="tag light">{tag}</span><h3>{t}</h3><p>{d}</p><span class="go">Learn more →</span></a>' for c, t, d, tag in doors)
    chips = "".join(f'<a class="pchip" href="plant-guide.html#{p["id"]}"><b>{E(p["name"])}</b><em>{E(p["latin"])}</em><span class="dots" title="Salt tolerance: {E(p["salt"])}">' + "".join(f'<i class="{"on" if n < p["saltn"] else ""}"></i>' for n in range(3)) + '</span></a>' for p in PLANTS)
    cond = "".join(f'<div class="card">{ICONS[k]}<h3>{t}</h3><p>{d}</p></div>' for k, t, d in [("salt", "Salt spray", "Open shoreline sites need salt-tough natives; tender plants go in the lee of the house or trees."), ("wind", "Steady wind", "Wind dries and scorches. We shape plantings to break it and pick plants that bend."), ("sand", "Sandy soil", "Fast-draining and lean. We match plants to it rather than fight it."), ("deer", "Deer & drought", "Aromatic, spiny and tough plants hold up best, and new plantings are watered in.")])
    body = f'''<section class="hero">{CONTOURS}<div class="wrap grid2"><div>
<span class="eyebrow"><i></i> Woods Hole · Falmouth · Cape Cod</span><h1>Coastal gardens, <em class="hl">rooted in the Cape.</em></h1>
<p class="lead">Landscape design, installation and care for salt, wind and sandy soil, with native plantings that look like they belong to the village.</p>
<div class="cta-row"><a class="btn" href="contact.html#estimate" data-open-chat>Get a free estimate</a><a class="btn ghost" href="service-area.html">See where we work</a></div>
<div class="facts"><span class="tag sea">Design</span><span class="tag sea">Installation</span><span class="tag sea">Maintenance</span><span class="tag sea">Hardscapes</span><span class="tag sea">Native plantings</span></div></div>
<div class="mapframe">{pic("hero", "Native meadow garden with a stone wall above a Cape Cod harbor", w=1280, h=720, sizes="(max-width:960px) 92vw, 540px", eager=True)}<span class="coord">41.52° N · 70.67° W · WOODS HOLE</span>{compass()}</div></div></section>
{trail()}
<section class="alt" style="padding-top:34px"><div class="wrap"><div class="sec-head"><p class="kicker">What we do</p><h2>Five ways we can help</h2><p class="lead">Start with a free estimate and a walk of your property. Scope and pricing are confirmed with you before work begins.</p></div>
<div class="grid g3">{dh}<div class="card" style="display:flex;flex-direction:column;justify-content:center;background:var(--mint)"><h3>Not sure where to start?</h3><p>Tell us what you see out the window. We’ll sort out the plan together.</p><p><a class="btn inline" href="contact.html#estimate" data-open-chat>Free estimate</a></p></div></div></div></section>
<section><div class="wrap"><div class="split"><div><p class="kicker">Local &amp; coastal</p><h2>Planted for salt, sand and wind</h2>
<p>Plants on the Cape live a harder life than the ones in garden-center photos. We choose by exposure: salt-tough natives on the open shoreline side, and more tender evergreens and woodland plants in the lee of the house or trees.</p>
<ul class="check"><li>Native and salt-tolerant plant palettes</li><li>Wildlife-friendly: berries, seed heads and late flowers</li><li>Low-water once established, with a first-season watering plan</li></ul>
<p><a class="btn" href="plant-guide.html">Open the plant guide</a></p></div><div class="pic">{pic("cottage", "Seaside cottage garden with Virginia rose, beach plum and a picket fence")}</div></div></div></section>
<section class="alt"><div class="wrap"><div class="sec-head center"><p class="kicker">Our plant palette</p><h2>Cape Cod natives we reach for</h2><p class="lead">The dots show a general guide to salt tolerance (more dots, more tolerant).</p></div><div class="plants">{chips}</div></div></section>
<section><div class="wrap"><div class="split"><div class="mappanel">{minimap()}<div class="maplegend"><span>Illustrative map, not to scale</span></div></div><div><p class="kicker">Town-focused</p><h2>Woods Hole to Falmouth, and beyond</h2>
<p>We work in Woods Hole and the villages of Falmouth, and we are happy to talk about other Cape Cod towns. Woods Hole is a village of Falmouth, with its own harbor, its own light and its own weather.</p>
<ul class="towns"><li>Woods Hole<small>Village &amp; harbor</small></li><li>Falmouth<small>Center &amp; Falmouth Heights</small></li><li>West &amp; North Falmouth<small>Buzzards Bay side</small></li><li>Waquoit &amp; East Falmouth<small>Vineyard Sound side</small></li></ul>
<p><a class="btn" href="service-area.html">View the service area</a></p></div></div></div></section>
<section class="alt"><div class="wrap"><div class="sec-head"><p class="kicker">How it works</p><h2>From first walk to a garden you’ll use</h2></div>
<div class="steps"><div class="step"><h3>Walk the site</h3><p>We look at sun, shade, drainage, wind and salt exposure together.</p></div><div class="step"><h3>Plan</h3><p>Plants by exposure, with a layout, timing and a clear estimate.</p></div><div class="step"><h3>Build</h3><p>Soil prep, planting, hardscapes, mulch and a watering plan.</p></div><div class="step"><h3>Care</h3><p>Seasonal maintenance to keep plants healthy and beds tidy.</p></div></div></div></section>
<section><div class="wrap"><div class="sec-head"><p class="kicker">Gallery</p><h2>Coastal landscapes we love</h2></div><div class="gallery">{gal_items(["meadow","stonewall","shade"])}</div>
<p style="margin-top:20px"><a class="btn ghost" href="gallery.html">See the full gallery</a></p><p class="note">Images are AI-generated illustrations of garden ideas, not photos of completed projects.</p></div></section>
<section class="alt"><div class="wrap"><div class="sec-head"><p class="kicker">Conditions</p><h2>What the Cape throws at a garden</h2></div><div class="cond">{cond}</div></div></section>{CTA}'''
    page("index.html", "Woods Hole Landscaper | Cape Cod Landscaping | Native & Coastal Plantings | Woods Hole Landscape Co.",
         "Woods Hole landscaper for coastal Cape Cod landscaping: design, installation, maintenance, hardscapes and native, salt-tolerant plantings. Free estimates.",
         body, ld=[biz(), {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": BASE + "/"}])

def services():
    S = [("design", "Design", "t1", "Site assessment and planting plans", "We walk the property, note sun, shade, drainage, wind and salt exposure, and draw a planting plan that fits. Plans can be phased over seasons.", ["Site assessment", "Planting plans & plant lists", "Plant selection by exposure", "Deer-resistance and low-water planning"]),
         ("installation", "Installation", "t2", "Careful planting that lasts", "Soil prep, planting, mulching and edging done with the right plant in the right spot. We favor healthy, right-sized plants that establish well in sandy soil.", ["Bed prep & soil amendments", "Shrubs, grasses & perennials", "Mulch & edging", "First-season watering plan"]),
         ("maintenance", "Maintenance", "t3", "Seasonal care", "Seasonal visits keep beds tidy and plants healthy: pruning timed to each plant, grass cutbacks, mulch, weeding and cleanups.", ["Seasonal cleanups", "Pruning & cutbacks", "Mulching", "Plant-health checks"]),
         ("hardscapes", "Hardscapes", "t4", "Stone, shell and steps", "Walls, patios, steps and paths in materials that suit the Cape: fieldstone, bluestone and crushed shell.", ["Dry-laid and mortared walls", "Patios & walkways", "Crushed-shell paths", "Edging & steps"]),
         ("native", "Native & coastal plantings", "t5", "Plants that belong here", "Plantings built around Cape Cod natives that handle sand, wind and salt and that feed birds and pollinators.", ["Bayberry, beach plum, inkberry", "Switchgrass & little bluestem", "Seaside goldenrod & Virginia rose", "Dune-edge, meadow and lawn-reduction beds"])]
    blocks = ""
    for n, (sid, t, c, sub, d, l) in enumerate(S):
        img = ["foundation", "meadow", "winterberry", "stonewall", "dune"][n]
        blocks += f'''<section id="{sid}" style="padding:40px 0"><div class="wrap"><div class="split" style="{'direction:rtl' if n % 2 else ''}"><div style="direction:ltr"><span class="tag">{["Plan","Build","Care","Stone","Plants"][n]}</span><h2>{t}</h2><p class="lead" style="font-size:1.02rem">{sub}</p><p>{d}</p><ul class="check">{"".join(f"<li>{x}</li>" for x in l)}</ul><p><a class="btn inline" href="contact.html#estimate" data-open-chat>Free estimate for {t.lower()}</a></p></div><div class="pic" style="direction:ltr">{pic(img, t + " example: " + GAL[img][2] if img in GAL else t)}</div></div></div></section>'''
    faqs = [("Is the estimate really free?", "Yes. The estimate and the site visit are free. We confirm scope and price with you before any work begins."),
            ("Which towns do you serve?", "Woods Hole and the villages of Falmouth, and nearby Cape Cod towns. If you are unsure, send your town and we will let you know."),
            ("When is the best time to plant?", "In New England, spring and early fall are generally the easiest seasons for establishing new plants. We will advise on timing for your project and plants."),
            ("Do you only use native plants?", "We lean on native and salt-tolerant plants because they suit the conditions, and we are happy to include other well-behaved garden plants where they make sense."),
            ("How long will new plantings need watering?", "Plan on regular watering through the first growing season while roots establish. We provide a watering plan with each installation.")]
    faq = "".join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faqs)
    body = f'''<section style="padding-bottom:10px"><div class="wrap"><span class="eyebrow"><i></i> Services</span><h1 style="font-size:clamp(2rem,4.6vw,3.2rem)">Landscaping for the Cape Cod coast</h1><p class="lead">Design, installation, maintenance, hardscapes, and native and coastal plantings. Everything starts with a free estimate and a look at your property.</p>
<div class="filters" style="margin-top:20px">{"".join(f'<a class="fbtn" style="text-decoration:none" href="#{s[0]}">{s[1]}</a>' for s in S)}</div></div></section>{blocks}
<section class="alt"><div class="wrap"><div class="sec-head"><p class="kicker">Questions</p><h2>Good to know</h2></div><div class="faq" style="max-width:820px">{faq}</div></div></section>{CTA}'''
    ld = [biz(), {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]
    page("services.html", "Cape Cod Landscaping Services: Design, Installation, Maintenance, Hardscapes | Woods Hole Landscape Co.",
         "Cape Cod landscaping services from a Woods Hole landscaper: design, installation, maintenance, hardscapes and native, coastal plantings. Free estimates.", body, ld=ld)

def plantguide():
    cards = ""
    for p in PLANTS:
        cards += f'''<article class="plant" id="{p["id"]}" data-cat="{p["exposure"]}"><div class="mono" aria-hidden="true">{p["mono"]}</div><div><h3>{E(p["name"])}</h3><div class="latin">{E(p["latin"])}</div>
<span class="tag">Native to Cape Cod / New England</span><span class="tag sea">Salt tolerance: {E(p["salt"])}</span>
<dl class="facts"><dt>Form</dt><dd>{E(p["form"])}</dd><dt>Light</dt><dd>{E(p["light"])}</dd><dt>Soil</dt><dd>{E(p["soil"])}</dd></dl><p>{E(p["notes"])}</p></div></article>'''
    filt = '<div class="filters" role="group" aria-label="Filter plants by site" data-filter-group=".plant">' + "".join(f'<button class="fbtn" type="button" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>' for k, t in [("all", "All plants"), ("open", "Open shoreline"), ("windy", "Windy, not in the spray"), ("shade", "Shady & sheltered")]) + '</div>'
    body = f'''<section><div class="wrap"><span class="eyebrow"><i></i> Plant guide</span><h1 style="font-size:clamp(2rem,4.6vw,3.2rem);max-width:20ch">Native &amp; salt-tolerant plants for Cape Cod</h1>
<p class="lead">A working list of the plants we reach for in Woods Hole and Falmouth. Salt tolerance is a general guide (high, moderate, low), not a guarantee.</p>
<div class="split" style="margin:26px 0 34px"><div class="pic">{pic("dune", "Beach plum, seaside goldenrod and dune grasses on sand near the water")}</div>
<div><h2>Plant by exposure</h2><ul class="check"><li><b>Open, salt-sprayed side:</b> bayberry, beach plum, switchgrass, seaside goldenrod, little bluestem.</li><li><b>Windy but not in the spray:</b> inkberry, winterberry, Virginia rose, little bluestem.</li><li><b>Sheltered and shady:</b> mountain laurel, Pennsylvania sedge, inkberry.</li></ul><p>Most of these like sandy, well-drained soil. Inkberry, winterberry and mountain laurel also like it a little acidic.</p></div></div>
{filt}<div>{cards}</div>
<p class="note">A word on the roadside “beach rose”: <em>Rosa rugosa</em> is very salt-tolerant but not native; it spreads by suckers and can crowd native dune plants. We usually suggest the native Virginia rose instead.</p></div></section>{CTA}'''
    page("plant-guide.html", "Native Plants Cape Cod: Salt-Tolerant Plant Guide | Woods Hole Landscape Co.",
         "Native plants Cape Cod guide: bayberry, beach plum, switchgrass, little bluestem, inkberry, mountain laurel, winterberry, Pennsylvania sedge, seaside goldenrod and Virginia rose.", body,
         ld=[biz(), {"@context": "https://schema.org", "@type": "Article", "headline": "Native and salt-tolerant plants for Cape Cod", "author": {"@type": "Organization", "name": NAME}, "mainEntityOfPage": BASE + "/plant-guide.html", "dateModified": TODAY}])

def gallery():
    cats = [("all", "All"), ("meadow", "Meadows & dunes"), ("hardscape", "Stone & shell"), ("shade", "Shade"), ("cottage", "Cottage gardens"), ("seasonal", "Winter color")]
    filt = '<div class="filters" role="group" aria-label="Filter gallery" data-filter-group=".gallery figure">' + "".join(f'<button class="fbtn" type="button" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>' for k, t in cats) + '</div>'
    body = f'''<section><div class="wrap"><span class="eyebrow"><i></i> Gallery</span><h1 style="font-size:clamp(2rem,4.6vw,3.2rem)">Coastal landscapes &amp; native plantings</h1>
<p class="note">These are AI-generated illustrations of garden ideas. They are not photographs of completed projects, and no client work is shown. Tap an image to enlarge.</p>{filt}
<div class="gallery">{gal_items(["hero","meadow","stonewall","shade","cottage","winterberry","dune","foundation"])}</div></div></section>{CTA}'''
    page("gallery.html", "Gallery: Cape Cod Landscapes & Native Plantings | Woods Hole Landscape Co.",
         "Gallery of Cape Cod coastal landscape ideas: native meadows, stone walls and shell paths, shade gardens, cottage gardens and winter color.", body, ld=[biz()])

def servicearea():
    body = f'''<section><div class="wrap"><span class="eyebrow"><i></i> Service area</span><h1 style="font-size:clamp(2rem,4.6vw,3.2rem)">Woods Hole, Falmouth &amp; the Cape</h1>
<p class="lead">We work in Woods Hole and across Falmouth’s villages, and we are glad to talk about other Cape Cod towns. Woods Hole is a village of Falmouth at the southwest corner of the Cape, between Buzzards Bay and Vineyard Sound.</p>
<div class="mappanel" style="margin-top:26px">{minimap(True)}<div class="maplegend"><span><i class="pin"></i> Villages we work in</span><span><i></i> Shining Sea-style bike path (illustrative)</span><span><i class="fer"></i> Ferry route (illustrative)</span><span><b>Illustrative map, not to scale</b></span></div></div>
<div class="grid g3" style="margin-top:28px"><div class="card"><h3>Woods Hole</h3><p>Salt, wind and rock: harbor-side gardens and cottage plantings that handle exposure and sandy, stony soil.</p></div>
<div class="card"><h3>Falmouth villages</h3><p>From Falmouth center and Falmouth Heights to West, North and East Falmouth, Waquoit and Teaticket: a mix of waterfront, wooded and village lots.</p></div>
<div class="card"><h3>Elsewhere on Cape Cod</h3><p>Not sure we reach your town? Send the address or town in the estimate chat and we will let you know.</p></div></div></div></section>{CTA}'''
    page("service-area.html", "Service Area: Woods Hole & Falmouth Landscaper | Woods Hole Landscape Co.",
         "Woods Hole landscaper serving Woods Hole, Falmouth villages and Cape Cod, with an illustrated map of the service area.", body, ld=[biz()])

def about():
    body = f'''<section><div class="wrap split"><div><span class="eyebrow"><i></i> About</span><h1 style="font-size:clamp(2rem,4.6vw,3.2rem)">Landscaping for the Woods Hole shoreline</h1>
<p>{NAME} is a coastal landscaping business serving Woods Hole, Falmouth and the surrounding Cape Cod towns. We focus on gardens that cope with what the Cape throws at them: salt spray, steady wind, sandy and often acidic soil, summer drought, winter sun on evergreens and plenty of deer.</p>
<p>That means choosing plants by exposure, mulching and watering new plantings through their first seasons, and leaning on Cape Cod natives that have already solved these problems. We like gardens that look like they grew there: soft grasses, berries for birds, a stone wall, a shell path.</p>
<p class="note"><b>Owner note:</b> this page is a starting draft. Add the owner’s name and story, licensing and insurance details, and real project photos when available. None are invented here.</p></div>
<div class="pic">{pic("stonewall", "Fieldstone wall, bluestone steps and shell path at a shingled Cape cottage")}</div></div></section>
<section class="alt"><div class="wrap"><div class="sec-head"><p class="kicker">Community-minded</p><h2>Local by design</h2></div><div class="grid g3">
<div class="card"><h3>Native first</h3><p>Plants that belong to Cape Cod feed local birds and pollinators and need less coaxing.</p></div>
<div class="card"><h3>Built for the weather</h3><p>We plan around salt, wind, sand and drought rather than hoping for a mild year.</p></div>
<div class="card"><h3>Straightforward</h3><p>Free estimate, plain-language scope and price confirmed before work starts.</p></div></div></div></section>{CTA}'''
    page("about.html", "About | Woods Hole Landscaper Serving Cape Cod | Woods Hole Landscape Co.",
         "About Woods Hole Landscape Co.: coastal landscaping for salt spray, wind and sandy soil in Woods Hole, Falmouth and Cape Cod, with native plantings.", body, ld=[biz()])

def contact():
    body = f'''<section><div class="wrap"><span class="eyebrow"><i></i> Contact</span><h1 style="font-size:clamp(2rem,4.6vw,3.2rem)">Free estimate &amp; contact</h1>
<p class="lead">The quickest way to a free estimate is the guided chat: it asks about your property and what you need, then sends it to us. Prefer a note? Use the form.</p>
<div class="grid g2" style="margin-top:26px;align-items:start" id="estimate"><div class="card"><h2 style="font-size:1.5rem">Free-estimate chat</h2><p>About a minute: name, contact info, property details, sun and exposure, services and a preferred date. You review everything before sending.</p>
<p><a class="btn" href="#estimate" data-open-chat>Start the free-estimate chat</a></p>
<p style="margin-top:12px"><a class="btn ghost disabled" data-square aria-disabled="true">Book on Square Appointments</a></p><p style="font-size:.88rem;color:var(--muted)">Square Appointments booking is not connected yet. The button turns on when the booking link is added to config.js.</p>
<hr style="border:0;border-top:1px solid var(--line);margin:18px 0"><div class="contact-box"><div><b>Phone:</b> <span data-phone></span></div><div><b>Email:</b> <span data-email></span></div><div><b>Service area:</b> Woods Hole, Falmouth &amp; Cape Cod, MA</div></div></div>
<div class="card"><h2 style="font-size:1.5rem">Send a message</h2>
<form class="f" data-contact novalidate><div class="row"><label>Name<input name="name" required maxlength="120" autocomplete="name"><span class="ferr"></span></label><label>Email<input name="email" type="email" required maxlength="200" autocomplete="email" inputmode="email"><span class="ferr"></span></label></div>
<label>Phone (optional)<input name="phone" type="tel" maxlength="30" autocomplete="tel" inputmode="tel"><span class="ferr"></span></label>
<label>How can we help?<textarea name="message" rows="5" required maxlength="4000"></textarea><span class="ferr"></span></label>
<div class="hp" aria-hidden="true"><label>Leave this empty<input name="website" tabindex="-1" autocomplete="off"></label></div>
<button class="btn" type="submit">Send message</button><div class="status" role="status" aria-live="polite"></div>
<p style="font-size:.84rem;color:var(--muted);margin:0">By sending this you agree we may contact you about your request. See our <a href="privacy.html">privacy page</a>.</p></form></div></div></div></section>'''
    page("contact.html", "Contact & Free Estimate | Woods Hole Landscaper | Woods Hole Landscape Co.",
         "Request a free estimate from a Woods Hole landscaper: use the guided chat or the contact form. Cape Cod landscaping and native plantings.", body, ld=[biz()])

def small(fn, title, h1, inner):
    page(fn, title + " | " + NAME, title, f'<section><div class="wrap" style="max-width:780px"><h1 style="font-size:clamp(2rem,4.6vw,3rem);margin-bottom:.6em">{h1}</h1>{inner}</div></section>', ld=[])
def privacy():
    small("privacy.html", "Privacy & data deletion", "Privacy &amp; data deletion", '''<p>This is a plain-language summary and a draft for the owner to review.</p>
<h2>What we collect</h2><p>Only what you type into the contact form or the free-estimate chat: name, email, phone, property address or town, property details, services wanted, a preferred date and any notes. We store it so we can reply and quote. There are no accounts, no advertising trackers and no analytics cookies on this site.</p>
<h2>Where it goes</h2><p>Submissions are saved in a private database and forwarded to the business inbox by email. Spam protection uses a hashed, daily-rotating connection fingerprint rather than your IP address. We do not sell your information.</p>
<h2 id="data-deletion">Data deletion</h2><p>To see or delete the information you submitted, email <span data-email></span> from the address you used and ask us to delete it, and we will remove it from the database and our inbox.</p>''')
def terms():
    small("terms.html", "Terms", "Terms", '<p>This is a draft for the owner to review. Information on this site, including plant guidance, is general and provided in good faith; conditions vary by property. A free estimate is not a contract, and scope and price are confirmed with you before work begins. Images are AI-generated illustrations, not photographs of completed work, and the map is an illustration that is not to scale.</p>')
def notfound():
    small("404.html", "Page not found", "Page not found", '<p>That page is not here. Try the <a href="index.html">home page</a>, the <a href="plant-guide.html">plant guide</a> or <a href="contact.html">contact us</a>.</p>')

for f in (home, services, plantguide, gallery, servicearea, about, contact, privacy, terms, notfound): f()

pages = ["", "services.html", "plant-guide.html", "gallery.html", "service-area.html", "about.html", "contact.html", "privacy.html", "terms.html"]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASE}/{p}</loc><lastmod>{TODAY}</lastmod></url>\n" for p in pages) + "</urlset>\n")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
(ROOT / "site.webmanifest").write_text(json.dumps({"name": NAME, "short_name": "WH Landscape", "start_url": "./", "display": "standalone", "background_color": "#f7fbfa", "theme_color": "#0f766e", "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}]}))
(ROOT / "favicon.svg").write_text(logo(64).replace(' role="img" aria-label="' + NAME + ' logo"', '').replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ', 1))
(ROOT / "img" / "logo.svg").write_text((ROOT / "favicon.svg").read_text())
(ROOT / ".nojekyll").write_text("")
print("built", len(pages) + 1, "pages; base", BASE)
