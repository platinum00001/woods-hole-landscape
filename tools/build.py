#!/usr/bin/env python3
"""Builds the static pages of Woods Hole Landscape Co. into the repo root.
Usage: python3 tools/build.py [--base https://landscape.healthandwellnessmaps.com]
Edit copy here or in data/plants.json, rebuild, commit, push."""
import json, sys, html, pathlib, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://platinum00001.github.io/woods-hole-landscape"
if "--base" in sys.argv: BASE = sys.argv[sys.argv.index("--base") + 1].rstrip("/")
NAME = "Woods Hole Landscape Co."
DATA = json.load(open(ROOT / "data/plants.json"))
E = html.escape
TODAY = datetime.date.today().isoformat()

NAV = [("index.html", "Home"), ("services.html", "Services"), ("mahonia.html", "Mahonia"), ("plant-guide.html", "Plant guide"), ("gallery.html", "Gallery"), ("about.html", "About"), ("contact.html", "Contact")]

def pic(name, alt, cls="", w=1152, h=864, lazy=True, sizes="(max-width:700px) 92vw, 560px", sm=True):
    src = f"img/{name}-sm.webp 640w, img/{name}.webp {w}w" if sm else f"img/{name}.webp"
    return (f'<picture><source type="image/webp" srcset="{src}" sizes="{sizes}">'
            f'<img src="img/{name}.jpg" alt="{E(alt)}" width="{w}" height="{h}" {"loading=lazy " if lazy else ""}decoding="async" class="{cls}"></picture>')

def header(cur):
    items = "".join(f'<li><a href="{h}"{" aria-current=page" if h == cur else ""}>{t}</a></li>' for h, t in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap bar">
<a class="brand" href="index.html"><img src="img/logo.png" alt="" width="44" height="54"><span>{NAME}<small>Coastal landscaping · Cape Cod</small></span></a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
<nav id="site-nav" aria-label="Main"><ul>{items}<li><a class="btn gold" href="contact.html#estimate" data-open-chat>Free estimate</a></li></ul></nav>
</div></header>'''

FOOT = f'''<footer class="site-footer"><div class="wrap">
<div class="grid g3">
<div><h4>{NAME}</h4><p>Coastal landscape design, installation and care for Woods Hole, Falmouth and the rest of Cape Cod, with a soft spot for Mahonia and the natives that grow well beside it.</p></div>
<div><h4>Explore</h4><ul>{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV)}<li><a href="privacy.html">Privacy &amp; data deletion</a></li><li><a href="terms.html">Terms</a></li></ul></div>
<div><h4>Contact</h4><ul><li>Phone: <span data-phone></span></li><li>Email: <span data-email></span></li><li>Service area: Woods Hole, Falmouth &amp; Cape Cod, MA</li><li data-social-wrap><span data-social></span></li></ul>
<p style="margin-top:.8rem"><a class="btn gold" href="contact.html#estimate" data-open-chat>Get a free estimate</a></p></div>
</div>
<div class="fine">© {datetime.date.today().year} {NAME} · Site content is a draft for the owner to review. Plant information is general guidance; conditions vary site to site. Images on this site are AI-generated illustrations, not photographs of completed projects. · Part of the <a href="https://healthandwellnessmaps.com">healthandwellnessmaps.com</a> family of Cape Cod sites.</div>
</div></footer>
<script src="config.js"></script><script src="js/main.js"></script><script src="js/chat.js"></script>'''

def page(fn, title, desc, body, cur=None, og="img/og.jpg", ld=None, extra_head=""):
    url = f"{BASE}/{'' if fn == 'index.html' else fn}"
    ldjson = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    h = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><meta name="theme-color" content="#0e3a52">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{BASE}/{og}">
<link rel="icon" href="favicon.ico" sizes="32x32"><link rel="icon" type="image/png" href="favicon-32.png"><link rel="apple-touch-icon" href="apple-touch-icon.png"><link rel="manifest" href="site.webmanifest">
<link rel="stylesheet" href="css/styles.css">{extra_head}{ldjson}</head><body>
{header(cur or fn)}<main id="main">{body}</main>{FOOT}</body></html>'''
    (ROOT / fn).write_text(h, encoding="utf-8")

WAVE = '<svg class="wave" viewBox="0 0 1440 46" preserveAspectRatio="none" aria-hidden="true"><path d="M0 22c120 20 240 20 360 4s240-22 360-12 240 30 360 28 240-22 360-30V46H0z" fill="#fbf8f1"/></svg>'
CTA = '''<section><div class="wrap"><div class="cta"><h2>Ready for a free estimate?</h2><p>Tell us about your property in a minute or two. We will follow up to set a time for a visit.</p>
<p><a class="btn gold" href="contact.html#estimate" data-open-chat>Start the free-estimate chat</a> &nbsp; <a class="btn ghost" style="color:#fff!important;border-color:#fff" href="contact.html">Send a message</a></p></div></div></section>'''

AREA = {"@type": "AdministrativeArea", "name": "Cape Cod, Massachusetts"}
def biz(): return {"@context": "https://schema.org", "@type": ["LocalBusiness", "HomeAndConstructionBusiness"], "@id": BASE + "/#business", "name": NAME,
    "description": "Coastal landscape design, installation and maintenance in Woods Hole, Falmouth and Cape Cod, Massachusetts, featuring Mahonia and native, salt-tolerant plantings.",
    "url": BASE + "/", "image": BASE + "/img/og.jpg", "logo": BASE + "/img/logo.png",
    "areaServed": [{"@type": "Place", "name": "Woods Hole, MA"}, {"@type": "City", "name": "Falmouth, MA"}, AREA],
    "knowsAbout": ["Landscape design", "Native plants of Cape Cod", "Mahonia", "Coastal gardening", "Hardscapes"],
    "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}} for n in ["Landscape design", "Landscape installation", "Landscape maintenance", "Hardscapes", "Native plantings"]]}

# ---------------- HOME ----------------
def home():
    cards = [("🌿", "Design", "Site walks, planting plans and layouts that respect salt, wind, sandy soil and shade."),
             ("🪴", "Installation", "Careful planting, soil prep, mulch and edging so new shrubs, grasses and perennials settle in well."),
             ("🧤", "Maintenance", "Seasonal care: pruning, cutbacks, mulch, cleanups and plant-health checks."),
             ("🪨", "Hardscapes", "Stone walls, patios, steps and crushed-shell paths that fit a Cape Cod setting."),
             ("🌾", "Native plantings", "Bayberry, beach plum, switchgrass, little bluestem and other Cape natives."),
             ("🌼", "Mahonia & companions", "Evergreen, holly-like Mahonia with yellow flowers for shady, sheltered spots.")]
    c = "".join(f'<div class="card"><div class="ic" aria-hidden="true">{i}</div><h3>{t}</h3><p>{d}</p></div>' for i, t, d in cards)
    body = f'''<section class="hero"><picture><source type="image/webp" srcset="img/hero-sm.webp 640w, img/hero.webp 1280w" sizes="100vw"><img class="bg" src="img/hero.jpg" alt="Illustration of a Woods Hole coastal garden with yellow-flowering Mahonia, native grasses and a crushed-shell path above the bay" width="1280" height="720" fetchpriority="high"></picture>
<div class="wrap"><p class="eyebrow" style="color:#f6d98a">Woods Hole · Falmouth · Cape Cod</p><h1>Coastal gardens that belong on the Cape.</h1>
<p>Landscape design, installation and care for salt, wind and sandy soil, with native plantings and a special love for evergreen Mahonia and its yellow winter-to-spring blooms.</p>
<div class="btns"><a class="btn gold" href="contact.html#estimate" data-open-chat>Get a free estimate</a><a class="btn ghost" href="mahonia.html">Explore Mahonia</a></div></div></section>{WAVE}
<section><div class="wrap"><p class="eyebrow">What we do</p><h2>Design, build and care for coastal landscapes</h2><p class="lead" style="max-width:62ch">From a single shady bed to a whole property, we plan around the realities of Woods Hole: salt spray, steady wind, sandy soil and the occasional hungry deer.</p>
<div class="grid g3">{c}</div><p style="margin-top:1.4rem"><a class="btn" href="services.html">See all services</a></p></div></section>
<section class="alt"><div class="wrap split"><div><p class="eyebrow">Plant spotlight</p><h2>Why we like Mahonia</h2>
<p>Oregon grape (<em>Mahonia aquifolium</em>) is an evergreen shrub with glossy, spiny, holly-like leaves, bright yellow flower clusters from late winter into spring, and dusty blue berries in summer. It does well in shade and is drought-tolerant once established.</p>
<p>Honest note: it is native to the Pacific Northwest, not to Cape Cod. It is a hardy, well-behaved garden plant (USDA zones 5–8) that suits <em>sheltered</em> shady spots, but it is not for exposed, salt-sprayed front lines, where its leaves can scorch. We pair it with true Cape natives.</p>
<p><a class="btn" href="mahonia.html">Read the Mahonia guide</a></p></div>
<div>{pic("mahonia-flowers", "Yellow flower racemes and glossy spiny leaves of Mahonia aquifolium, Oregon grape")}</div></div></section>
<section><div class="wrap"><p class="eyebrow">Gallery</p><h2>Plants and landscapes we love</h2>
<div class="gallery">{gal_items(["dune-garden","hardscape","foundation"])}</div><p style="margin-top:1.2rem"><a class="btn ghost" href="gallery.html">See the full gallery</a></p>
<p class="note" style="margin-top:1rem">These images are AI-generated illustrations of plant and landscape ideas, not photos of completed projects.</p></div></section>
<section class="alt"><div class="wrap split"><div>{pic("dune-garden", "Coastal planting of beach plum, bayberry and native grasses on sandy soil near the ocean")}</div>
<div><p class="eyebrow">Coastal know-how</p><h2>Built for salt spray, wind and sand</h2><p>Plants on the Cape live a harder life than the ones in the garden-center photos. We choose by exposure: salt-tough natives like bayberry, beach plum, switchgrass and seaside goldenrod on the open side, and more delicate evergreens like Mahonia and mountain laurel in the lee of the house or trees.</p>
<p><a class="btn" href="plant-guide.html">Open the plant guide</a></p></div></div></section>{CTA}'''
    page("index.html", "Woods Hole Landscaper | Cape Cod Landscaping & Mahonia Plants | Woods Hole Landscape Co.",
         "Woods Hole landscaper for coastal Cape Cod landscaping: design, installation, maintenance, hardscapes and native plantings, featuring Mahonia (Oregon grape). Free estimates.",
         body, ld=[biz(), {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": BASE + "/"}])

def gal_items(keys):
    return "".join(f'<figure><a class="shot" href="img/{k}.jpg"><picture><source type="image/webp" srcset="img/{k}-sm.webp"><img src="img/{k}-sm.webp" alt="{E(GAL[k][1])}" width="640" height="480" loading="lazy" decoding="async"></picture></a><figcaption><b>{E(GAL[k][0])}</b>{E(GAL[k][2])}</figcaption></figure>' for k in keys)
GAL = {
 "mahonia-flowers": ("Mahonia aquifolium: flower racemes", "Yellow flower clusters (racemes) and glossy, spiny leaflets of Oregon grape.", "Bright yellow racemes open from late winter into spring."),
 "mahonia-berries": ("Mahonia aquifolium: blue berries", "Clusters of dusty blue berries with a waxy bloom among spiny Mahonia leaves.", "Summer berries with a waxy bloom. Tart; food for birds."),
 "mahonia-leaves": ("Mahonia leaves: holly-like foliage", "Glossy, spine-tipped Mahonia leaves with bronze-red new and winter color.", "Glossy, spine-tipped leaflets that bronze in cold weather."),
 "mahonia-shade-bed": ("Mahonia in a shady bed", "A drift of yellow-flowering Mahonia in a shaded bed under oak trees with a stone edge.", "A drift of Mahonia under oaks, with a fieldstone edge."),
 "dune-garden": ("Sandy coastal planting idea", "Sandy coastal garden with beach plum, bayberry, switchgrass and little bluestem by the ocean.", "Beach plum, bayberry, switchgrass and little bluestem."),
 "hardscape": ("Stone, shell and natives", "Bluestone patio, fieldstone wall and crushed-shell path with mountain laurel, inkberry and grasses.", "Bluestone, fieldstone and crushed shell with mountain laurel, inkberry and Mahonia."),
 "winterberry": ("Winterberry and evergreen companions", "Red winterberry holly fruit beside an evergreen shrub against a gray shingled wall.", "Red winterberry (Ilex verticillata) beside evergreen companions."),
 "foundation": ("Foundation planting idea", "Foundation planting at a gray-shingled Cape cottage with Mahonia, inkberry and native grasses.", "Layered Mahonia, inkberry and native grasses at a shingled cottage."),
}

# ---------------- SERVICES ----------------
def services():
    S = [("Landscape design", "🌿", "We walk the property, note sun, shade, drainage, wind and salt exposure, and draw a planting plan that fits. Plans can be phased over seasons.", ["Site assessment", "Planting plans", "Plant selection by exposure", "Deer-resistance planning"]),
         ("Installation", "🪴", "Soil prep, planting, mulching and edging done with the right plant in the right spot. We favor smaller, healthy plants that establish well in sandy soil.", ["Bed prep & amendments", "Shrubs, grasses & perennials", "Mulch & edging", "First-season watering plan"]),
         ("Maintenance", "🧤", "Seasonal visits keep beds tidy and plants healthy: pruning (timed to bloom), grass cutbacks, mulch, weeding and cleanups.", ["Seasonal cleanups", "Pruning & cutbacks", "Mulching", "Plant-health checks"]),
         ("Hardscapes", "🪨", "Walls, patios, steps and paths in materials that suit the Cape: fieldstone, bluestone and crushed shell.", ["Dry-laid and mortared walls", "Patios & walkways", "Crushed-shell paths", "Edging & steps"]),
         ("Native plantings", "🌾", "Plantings built around Cape Cod natives that handle sand, wind and salt, and that feed birds and pollinators.", ["Bayberry, beach plum, inkberry", "Switchgrass & little bluestem", "Seaside goldenrod & more", "Dune-edge and lawn-reduction beds"]),
         ("Mahonia & companions", "🌼", "Mahonia for the shady, sheltered parts of the property, paired with natives that share its conditions, like Pennsylvania sedge, inkberry and mountain laurel.", ["Shade and woodland-edge beds", "Winter-to-spring flower color", "Evergreen structure", "Deer-resistant combinations"])]
    cards = "".join(f'<div class="card"><div class="ic" aria-hidden="true">{i}</div><h3>{t}</h3><p>{d}</p><ul>{"".join(f"<li>{x}</li>" for x in l)}</ul></div>' for t, i, d, l in S)
    body = f'''<section><div class="wrap"><p class="eyebrow">Services</p><h1>Landscaping services for the Cape Cod coast</h1><p class="lead" style="max-width:62ch">Everything starts with a free estimate and a look at your property. The list below is what we offer; scope and pricing are confirmed at the visit.</p>
<div class="grid g3" style="margin-top:1.6rem">{cards}</div>
<p class="note" style="margin-top:1.6rem">Service area: Woods Hole, Falmouth and nearby Cape Cod towns. Not sure what you need? Choose “Not sure yet” in the estimate chat and we will help.</p></div></section>{CTA}'''
    page("services.html", "Cape Cod Landscaping Services: Design, Installation, Maintenance | Woods Hole Landscape Co.",
         "Cape Cod landscaping services from a Woods Hole landscaper: design, installation, maintenance, hardscapes and native plantings with Mahonia and companions.", body,
         ld=[biz()])

# ---------------- MAHONIA ----------------
def mahonia():
    items = ""
    for m in DATA["mahonia"]:
        badge = '<img class="badge" src="img/mahonia-flowers-sm.webp" alt="Yellow flower racemes of Mahonia aquifolium" width="120" height="120" loading="lazy">' if m["id"] == "aquifolium" else '<div class="badge-ph" aria-hidden="true">🌼</div>'
        items += f'''<div class="plant">{badge}<div><h3>{E(m["name"])}</h3><div class="latin">{E(m["latin"])}</div>
<span class="tag warn">{E(m["origin"])}</span><span class="tag blue">{E(m["zones"])}</span>
<dl class="facts"><dt>Size</dt><dd>{E(m["size"])}</dd><dt>Light</dt><dd>{E(m["light"])}</dd></dl><p>{E(m["notes"])}</p></div></div>'''
    faqs = [("Is Mahonia native to Cape Cod?", "No. Oregon grape (Mahonia aquifolium) is native to the Pacific Northwest. It has been grown in New England gardens for a long time and is hardy here, and it has been recorded as an occasional garden escape in Massachusetts, but it is not a Cape native. It was not on the Massachusetts Prohibited Plant List when we last checked (the 2026 list); rules can change, so we confirm before planting. We pair it with true natives."),
            ("Does Mahonia flower in winter on Cape Cod?", "Oregon grape typically blooms from late winter into spring (often March to April on the Cape, earlier in a mild winter). The winter-flowering hybrids such as ‘Charity’ and ‘Winter Sun’ open in late fall to winter in milder climates, but the Cape is at the cold edge of their range and buds can be damaged, so we only use them in sheltered spots."),
            ("Will it handle salt spray and wind?", "Not well. Mahonia is best in sheltered locations: the lee side of a house, fence or trees. Winter wind and sun can scorch the leaves, and salt tolerance is limited, so we do not recommend it for waterfront, direct-spray sites. Salt-tough natives like bayberry, beach plum and switchgrass do that job."),
            ("Is Mahonia deer-resistant?", "Mostly. The spiny leaves make it unappealing to deer and rabbits, and it is usually listed as deer-resistant. No plant is deer-proof, and hungry deer will sample almost anything in a hard winter."),
            ("Is it drought-tolerant?", "Once established (after the first year or two of regular watering), Mahonia aquifolium handles dry spells reasonably well, especially in shade with a mulch layer. It prefers moist, well-drained, slightly acidic soil and dislikes hot, dry, exposed sites."),
            ("What should I plant it with?", "In sheltered shade we like Pennsylvania sedge underneath, inkberry and mountain laurel nearby (both like acidic soil), winterberry for red fruit in winter, and a few native grasses out in the sun beyond. See the plant guide for details."),
            ("Is the fruit edible?", "The blue berries are tart and seedy and are mainly useful to birds. Some people make jelly, but we do not give food or medical advice, so treat any eating as your own call and do not eat plants you have not identified yourself.")]
    faq = "".join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faqs)
    body = f'''<section><div class="wrap"><p class="eyebrow">Plant guide</p><h1>Mahonia plants for Cape Cod gardens</h1>
<p class="lead" style="max-width:66ch">Mahonia (Oregon grape) is an evergreen shrub with holly-like leaves, bright yellow flowers from late winter into spring, and blue berries in summer. Here is where it fits on Cape Cod, and where it does not.</p>
<div class="split" style="margin-top:1.5rem"><div>{pic("mahonia-shade-bed", "Drift of yellow-flowering Mahonia in a shaded bed under oaks")}</div>
<div><h2>The short version</h2><ul><li><b>Good for:</b> shady to part-shady, <em>sheltered</em>, well-drained, slightly acidic spots.</li><li><b>Hardiness:</b> USDA zones 5–8 for Oregon grape; Cape Cod is roughly zone 7a–7b.</li><li><b>Drought:</b> tolerant once established; mulch helps.</li><li><b>Deer:</b> usually left alone thanks to spiny leaves.</li><li><b>Watch for:</b> winter wind and sun scorch; weak salt tolerance; not native to Cape Cod.</li></ul></div></div></div></section>
<section class="alt"><div class="wrap"><h2>Mahonia we use</h2><div>{items}</div></div></section>
<section><div class="wrap"><h2>Through the seasons</h2><div class="season">
<div><h3>Late winter–spring</h3><p>Yellow flower racemes open, often when little else is blooming, a welcome sight and early pollinator food.</p></div>
<div><h3>Summer</h3><p>Glossy green foliage; blue berries ripen. Keep young plants watered through dry spells.</p></div>
<div><h3>Fall</h3><p>Leaves can pick up bronze and purple tones; berries persist for birds.</p></div>
<div><h3>Winter</h3><p>Evergreen structure. In windy, sunny spots leaves may brown; prune damaged growth in spring.</p></div></div>
<div class="grid g3" style="margin-top:1.4rem"><div>{pic("mahonia-berries", "Blue berries of Mahonia aquifolium", sizes="(max-width:700px) 92vw, 360px")}</div><div>{pic("mahonia-leaves", "Glossy bronze-tinged holly-like Mahonia leaves with dew", sizes="(max-width:700px) 92vw, 360px")}</div><div>{pic("foundation", "Foundation planting idea with Mahonia, inkberry and native grasses", sizes="(max-width:700px) 92vw, 360px")}</div></div></div></section>
<section class="alt"><div class="wrap"><h2>Mahonia on Cape Cod: questions</h2><div class="faq">{faq}</div>
<p class="note" style="margin-top:1rem">Sources for hardiness, site and drought guidance include extension and arboretum references (University of Illinois Extension, UF/IFAS, NC State Extension, Oregon State University, Morton Arboretum). General guidance only; conditions vary by property.</p></div></section>{CTA}'''
    ld = [biz(), {"@context": "https://schema.org", "@type": "Article", "headline": "Mahonia plants for Cape Cod gardens", "author": {"@type": "Organization", "name": NAME}, "publisher": {"@type": "Organization", "name": NAME}, "mainEntityOfPage": BASE + "/mahonia.html", "image": BASE + "/img/mahonia-flowers.jpg", "dateModified": TODAY},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]
    page("mahonia.html", "Mahonia Plants for Cape Cod: Oregon Grape Guide | Woods Hole Landscape Co.",
         "Mahonia plants Cape Cod guide: where Oregon grape thrives, zones 5–8, shade and drought tolerance, deer resistance, salt and wind limits, and native companions.", body, og="img/og.jpg", ld=ld)

# ---------------- PLANT GUIDE ----------------
def plantguide():
    rows = ""
    for p in DATA["plants"]:
        tag = '<span class="tag">Native to Cape Cod / New England</span>' if p["native"] else '<span class="tag warn">Not native: use with care</span>'
        rows += f'''<div class="plant"><div class="badge-ph" aria-hidden="true">{"🌿" if p["native"] else "⚠️"}</div><div><h3>{E(p["name"])}</h3><div class="latin">{E(p["latin"])}</div>{tag}<span class="tag blue">Salt tolerance: {E(p["salt"])}</span>
<dl class="facts"><dt>Form</dt><dd>{E(p["form"])}</dd><dt>Light</dt><dd>{E(p["light"])}</dd><dt>Soil</dt><dd>{E(p["soil"])}</dd></dl><p>{E(p["notes"])}</p></div></div>'''
    body = f'''<section><div class="wrap"><p class="eyebrow">Plant guide</p><h1>Cape Cod native &amp; salt-tolerant plants that pair with Mahonia</h1>
<p class="lead" style="max-width:66ch">A working list of plants we reach for in Woods Hole and Falmouth, sorted loosely from tough, exposed-site plants to shelter-loving ones. Salt tolerance is shown as a general guide (high, moderate, low), not a guarantee.</p>
<div class="split" style="margin:1.5rem 0"><div>{pic("dune-garden", "Beach plum, bayberry, switchgrass and little bluestem in sandy soil near the ocean")}</div>
<div><h2>Plant by exposure</h2><ul><li><b>Open, salt-sprayed side:</b> bayberry, beach plum, switchgrass, seaside goldenrod, little bluestem.</li><li><b>Windy but not in the spray:</b> inkberry, winterberry, little bluestem, Virginia rose.</li><li><b>Sheltered and shady:</b> Mahonia, mountain laurel, Pennsylvania sedge, inkberry.</li></ul><p>Most of these like sandy, well-drained soil. Mahonia, mountain laurel and inkberry also like it a little acidic.</p></div></div>
<div>{rows}</div>
<p class="note">A word on “beach rose”: the common roadside beach rose, <em>Rosa rugosa</em>, is a very salt-tolerant but non-native, spreading plant. We list it as a caution and usually suggest the native Virginia rose (<em>Rosa virginiana</em>) instead.</p></div></section>{CTA}'''
    page("plant-guide.html", "Cape Cod Native & Salt-Tolerant Plant Guide | Woods Hole Landscape Co.",
         "Cape Cod landscaping plant guide: bayberry, beach plum, inkberry, switchgrass, little bluestem, winterberry, mountain laurel and Mahonia companions, with salt tolerance notes.", body,
         ld=[biz(), {"@context": "https://schema.org", "@type": "Article", "headline": "Cape Cod native and salt-tolerant plant guide", "author": {"@type": "Organization", "name": NAME}, "mainEntityOfPage": BASE + "/plant-guide.html", "dateModified": TODAY}])

# ---------------- GALLERY ----------------
def gallery():
    body = f'''<section><div class="wrap"><p class="eyebrow">Gallery</p><h1>Mahonia, natives and coastal landscapes</h1>
<p class="note">These are AI-generated illustrations of plants and garden ideas. They are not photographs of completed projects, and no client work is shown. Tap an image to enlarge.</p>
<div class="gallery" style="margin-top:1.4rem">{gal_items(list(GAL))}</div></div></section>{CTA}'''
    page("gallery.html", "Gallery: Mahonia Plants & Cape Cod Landscapes | Woods Hole Landscape Co.",
         "Gallery of Mahonia close-ups (yellow flowers, blue berries, holly-like leaves) and Cape Cod coastal landscape ideas with native plants.", body, ld=[biz()])

# ---------------- ABOUT ----------------
def about():
    body = f'''<section><div class="wrap split"><div><p class="eyebrow">About</p><h1>Landscaping for the Woods Hole shoreline</h1>
<p>{NAME} is a coastal landscaping business serving Woods Hole, Falmouth and the surrounding Cape Cod towns. We focus on gardens that cope with what the Cape throws at them: salt spray, steady wind, sandy and often acidic soil, summer drought, winter sun on evergreens and plenty of deer.</p>
<p>That means choosing plants by exposure, mulching and watering new plantings through their first seasons, and leaning on Cape Cod natives that have solved these problems already. In sheltered, shady corners we like to add Mahonia for its winter-to-spring flowers and year-round holly-like foliage, and we are upfront that it is a garden-worthy visitor from the Pacific Northwest, not a Cape native.</p>
<p class="note"><b>Owner note:</b> this page is a starting draft. Add the owner’s name, story, licensing and insurance details, and real project photos when available. None are invented here.</p></div>
<div>{pic("hero", "Woods Hole garden path with Mahonia and native grasses above the bay", w=1280, h=720, sm=True)}</div></div></section>
<section class="alt"><div class="wrap"><h2>How we work</h2><div class="grid g4">
<div class="card"><h3>1. Walk the site</h3><p>We look at sun, shade, drainage, wind and salt exposure together.</p></div>
<div class="card"><h3>2. Plan</h3><p>Plants by exposure, with a layout, timing and a clear estimate.</p></div>
<div class="card"><h3>3. Build</h3><p>Soil prep, planting, hardscapes, mulch and a watering plan.</p></div>
<div class="card"><h3>4. Care</h3><p>Seasonal maintenance to keep plants healthy and beds tidy.</p></div></div></div></section>
<section><div class="wrap"><h2>Cape Cod conditions we plan around</h2><div class="grid g3">
<div class="card"><h3>Salt &amp; wind</h3><p>Open sites near the water need tough natives. Delicate evergreens go in the lee of buildings or trees.</p></div>
<div class="card"><h3>Sandy soil</h3><p>Fast-draining and low in nutrients. We choose plants that like it lean and add organic matter where plants need it.</p></div>
<div class="card"><h3>Deer &amp; drought</h3><p>Spiny, aromatic and tough plants hold up best, and everything new needs watering until established.</p></div></div></div></section>{CTA}'''
    page("about.html", "About | Woods Hole Landscaper Serving Cape Cod | Woods Hole Landscape Co.",
         "About Woods Hole Landscape Co.: coastal landscaping for salt spray, wind and sandy soil in Woods Hole, Falmouth and Cape Cod, with native plants and Mahonia.", body, ld=[biz()])

# ---------------- CONTACT ----------------
def contact():
    body = f'''<section><div class="wrap"><p class="eyebrow">Contact</p><h1>Free estimate &amp; contact</h1>
<p class="lead" style="max-width:62ch">The quickest way to get a free estimate is the guided chat: it asks about your property and what you need, then sends it to us. Prefer a note? Use the form.</p>
<div class="grid g2" style="margin-top:1.6rem" id="estimate"><div class="card"><h2>Free-estimate chat</h2><p>About a minute: name, contact info, property details, sun and exposure, services and a preferred date.</p>
<p><a class="btn gold" href="#estimate" data-open-chat>Start the free-estimate chat</a></p>
<p style="margin-top:1rem"><a class="btn ghost disabled" data-square aria-disabled="true">Book on Square Appointments</a></p><p style="font-size:.9rem;color:var(--mute)">Square Appointments booking is not connected yet. The button turns on when the booking link is added to config.js.</p>
<hr style="border:0;border-top:1px solid var(--line);margin:1.2rem 0"><div class="contact-box"><div><b>Phone:</b> <span data-phone></span></div><div><b>Email:</b> <span data-email></span></div><div><b>Service area:</b> Woods Hole, Falmouth &amp; Cape Cod, MA</div></div></div>
<div class="card"><h2>Send a message</h2>
<form class="f" data-contact novalidate><div class="row"><label>Name<input name="name" required maxlength="120" autocomplete="name"></label><label>Email<input name="email" type="email" required maxlength="200" autocomplete="email"></label></div>
<label>Phone (optional)<input name="phone" type="tel" maxlength="30" autocomplete="tel"></label>
<label>How can we help?<textarea name="message" rows="5" required maxlength="4000"></textarea></label>
<div class="hp" aria-hidden="true"><label>Leave this empty<input name="website" tabindex="-1" autocomplete="off"></label></div>
<button class="btn" type="submit">Send message</button><div class="status" role="status" aria-live="polite"></div>
<p style="font-size:.85rem;color:var(--mute);margin:0">By sending this you agree we may contact you about your request. See our <a href="privacy.html">privacy page</a>.</p></form></div></div></div></section>'''
    page("contact.html", "Contact & Free Estimate | Woods Hole Landscaper | Woods Hole Landscape Co.",
         "Request a free estimate from a Woods Hole landscaper: use the guided chat or the contact form. Cape Cod landscaping, Mahonia and native plantings.", body, ld=[biz()])

def small(fn, title, h1, inner):
    page(fn, title + " | " + NAME, title, f'<section><div class="wrap" style="max-width:780px"><h1>{h1}</h1>{inner}</div></section>', ld=[])

def privacy():
    small("privacy.html", "Privacy & data deletion", "Privacy &amp; data deletion", f'''<p>This is a plain-language summary and a draft for the owner to review with advice.</p>
<h2>What we collect</h2><p>Only what you type into the contact form or the free-estimate chat: name, email, phone, property address or town, property details, services wanted, a preferred date and any notes. We store it so we can reply and quote. There are no accounts, no advertising trackers and no analytics cookies on this site.</p>
<h2>Where it goes</h2><p>Submissions are saved in a private database and emailed to the business. Spam protection uses a hashed, daily-rotating connection fingerprint rather than your IP address. We do not sell your information.</p>
<h2 id="data-deletion">Data deletion</h2><p>To see or delete the information you submitted, email <span data-email></span> from the address you used and ask us to delete it, and we will remove it from the database and our inbox.</p>''')
def terms():
    small("terms.html", "Terms", "Terms", '''<p>This is a draft for the owner to review. Information on this site, including plant guidance, is general and provided in good faith; conditions vary by property. A free estimate is not a contract, and scope and price are confirmed in writing before work begins. Images are AI-generated illustrations, not photographs of completed work.</p>''')
def notfound():
    small("404.html", "Page not found", "Page not found", '<p>That page is not here. Try the <a href="index.html">home page</a>, the <a href="mahonia.html">Mahonia guide</a> or <a href="contact.html">contact us</a>.</p>')

for f in (home, services, mahonia, plantguide, gallery, about, contact, privacy, terms, notfound): f()

# sitemap, robots, manifest
pages = ["", "services.html", "mahonia.html", "plant-guide.html", "gallery.html", "about.html", "contact.html", "privacy.html", "terms.html"]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASE}/{p}</loc><lastmod>{TODAY}</lastmod></url>\n" for p in pages) + "</urlset>\n")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
(ROOT / "site.webmanifest").write_text(json.dumps({"name": NAME, "short_name": "WH Landscape", "start_url": "./", "display": "standalone", "background_color": "#fbf8f1", "theme_color": "#0e3a52", "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}]}))
(ROOT / ".nojekyll").write_text("")
print("built", len(pages) + 1, "pages; base", BASE)
