#!/usr/bin/env python3
"""Build the C Square Capital static site.

  python3 build.py            -> ../site/  (production, clean URLs: /portfolio, French under /fr/)
  python3 build.py preview    -> preview/  (links to portfolio.html, for local/artifact preview)

Edit the CONTENT section below to update the site, and its French text in fr.py, then rebuild.
"""
import hashlib, json, re, shutil, sys
from collections import Counter
from datetime import date
from html import escape
from pathlib import Path

import fr

ROOT = Path(__file__).parent
MODE = sys.argv[1] if len(sys.argv) > 1 else "prod"
OUT = ROOT / "preview" if MODE == "preview" else ROOT.parent / "site"
SITE = "https://csquarecap.com"
# Cloudflare Web Analytics token (measures visits without cookies, so no consent banner). Empty: no measurement
ANALYTICS_TOKEN = "ebf6f442baa740a5bef7aabfca0fbd98"
LINKEDIN = "https://www.linkedin.com/company/csquarecap/"
EMAIL = "contact@csquarecap.com"

# Legal page. The registered office is left out on purpose: do not add an address or a phone number without Adrien's agreement.
LEGAL = {"capital": {"en": "€1,001.80", "fr": "1 001,80 €"}, "director": "Adrien Combes"}
HOST = "GitHub, Inc. (GitHub Pages), 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, United States, github.com"

# =====================================================================
# CONTENT
# =====================================================================
# (name, sector, description, website). Sectors feed the filter: reuse an existing one when possible. Logo: logos-src/<slug>.png then run make_logos.py
PORTFOLIO = [
    ("Amera", "Healthcare & Life Sciences", "Automating claims processing workflows for health insurance payers", "https://amerahealthsolutions.com/"),
    ("Andco", "Finance & Legal", "Agentic case workup for personal injury firms", "https://useandco.com"),
    ("Args", "Software Infrastructure & Security", "Open-source GitHub alternative in Rust for OSS maintainers", "https://args.io"),
    ("Arzana", "Industry & Robotics", "AI agents that handle quotes and orders for manufacturers", "https://arzana.com"),
    ("Autoresearch", "Software Infrastructure & Security", "Automated research for the formal verification of software", "https://autoresearch.inc"),
    ("b-12", "Healthcare & Life Sciences", "AI that plans and runs chemical synthesis for pharma and biotech", "https://b12-labs.com/"),
    ("Booko", "Real Estate, Services & Government", "Dynamic pricing software for service businesses", "https://booko.com"),
    ("Bravi", "Industry & Robotics", "AI assistant for building-product manufacturers: technical answers and quotes", "https://www.bravi.app/"),
    ("Brickwise", "Real Estate, Services & Government", "AI property manager for landlords and estate agents", "https://www.brickwiseai.com"),
    ("Caution", "Software Infrastructure & Security", "Verifiable / confidential compute platform (open-core)", "https://caution.co"),
    ("CharacterQuilt", "Sales & Marketing", "AI agents that build and launch campaigns in marketing teams' own tools", "https://characterquilt.com"),
    ("ClaimKit", "Finance & Legal", "AI-native tax firm for US R&D tax credits", "https://claimkit.co"),
    ("EffiGov", "Real Estate, Services & Government", "Voice AI for local government", "https://www.effigov.com/"),
    ("Elimentary", "Finance & Legal", "AI operations for private & structured credit", "https://www.elimentary.com"),
    ("GatherHQ", "Sales & Marketing", "AI-led buyer interviews, turned into marketing campaigns", "https://www.gatherhq.com"),
    ("InstaAgent", "Sales & Marketing", "AI marketing campaigns tailored to hundreds of audiences", "https://instaagent.com"),
    ("Jinko", "Travel & Hospitality", "Travel search & booking infrastructure for AI agents", "https://gojinko.com"),
    ("Karumi", "Sales & Marketing", "AI agents that give live, personalized product demos", "https://www.karumi.ai/"),
    ("Koyal", "Content & Productivity", "AI filmmaking platform, from script to finished film", "https://koyal.ai"),
    ("LunaBill", "Healthcare & Life Sciences", "AI agents that chase unpaid claims for hospital billing teams", "https://lunabill.com/"),
    ("Mantle", "Industry & Robotics", "The pit crew for deployed machines and robots", "https://www.mantlemachines.com"),
    ("Metorial", "Software Infrastructure & Security", "Open-source gateway connecting AI agents to company tools via MCP", "https://metorial.com"),
    ("NebuSec", "Software Infrastructure & Security", "AI security platform that finds and fixes flaws in code and cloud", "https://nebusec.ai"),
    ("Phases", "Industry & Robotics", "Robots for electronics assembly, deployed as a managed service", "https://www.phases.ai/"),
    ("Pintours AI", "Travel & Hospitality", "Attraction tickets with a personalized guide included", "https://pintours.com"),
    ("Rapidfolio", "Finance & Legal", "AI back office for fintechs and banks: fraud, KYC and underwriting", "https://rapidfolio.com"),
    ("Skillsync", "Software Infrastructure & Security", "Publishing platform for AI agent skills", "https://skillsync.com"),
    ("TryNearby", "Sales & Marketing", "Managed local-creator marketing for independent restaurants", "https://trynearby.com"),
    ("Veriad", "Content & Productivity", "Turns any process into a step-by-step guide, then runs it", "https://www.veriad.com"),
    ("Zaplar", "Travel & Hospitality", "AI-native operating system for hotels", "https://zaplar.com"),
]

TEAM_CHAIR = {
    "name": "Michel Combes", "role": "Chairman & Founder", "img": "michel-combes",
    "url": "https://en.wikipedia.org/wiki/Michel_Combes", "linkedin": "",
    "bio": [
        "Former Fortune 500 CEO with over 35 years of executive leadership in telecommunications and technology. Michel is CEO of Lambda.ai and a board member at Philip Morris, after serving as CEO of SoftBank International and leading global companies including Sprint, Altice, Vodafone, and Alcatel-Lucent.",
        "Michel brings strategic depth, operational excellence, and a lifelong passion for technology and innovation. His experience spans multiple continents, industries, and stages of company growth, from turnarounds to scale-ups to public markets.",
    ],
}
# LinkedIn profiles: an empty string hides the button
LINKEDIN_PROFILES = {
    "Adrien Combes": "https://www.linkedin.com/in/adrien-combes-66167112b/",
    "Thibault Combes": "https://www.linkedin.com/in/thibaultcombes/",
    "Olivier Comets": "https://www.linkedin.com/in/olivier-comets-39b6b721/",
    "Antoine Comets": "https://www.linkedin.com/in/antoinecomets/",
    "Marie-Pierre Comets": "https://www.linkedin.com/in/marie-pierre-comets-96989457/",
}
TEAM_MP = [
    ("Adrien Combes", "Managing Partner", "adrien-combes", "Adrien runs C Square Capital day to day, from selecting startups to following the portfolio. Works at Contentsquare on the value that software brings to large companies, after a background in M&A. Also develops gyms in Spain."),
    ("Thibault Combes", "Managing Partner", "thibault-combes", "Startup scaling experience through data, operations, and venture capital. Growth expert with a founder-first approach to early-stage support."),
    ("Olivier Comets", "Managing Partner", "olivier-comets", "Serial entrepreneur with multiple exits and ~20 patents. Deep product thinking and operational pragmatism for early-stage founders."),
]
TEAM_PA = [
    ("Antoine Comets", "Partner", "antoine-comets", "Experience scaling tech platforms and building data-driven products in global teams. Brings a builder's mindset and data expertise to help founders turn vision into scalable systems."),
    ("Marie-Pierre Comets", "Advisor", "marie-pierre-comets", "Career bridging science, executive roles in regulation, and innovation. Provides strategic oversight and bridges the gap between research, regulation, and entrepreneurship."),
]

# One line under each portrait on the home page
TEAM_SHORT = {
    "Michel Combes": "CEO of Lambda.ai, former CEO of SoftBank International",
    "Adrien Combes": "Entrepreneur, tech and AI expertise",
    "Thibault Combes": "Consulting and startup growth",
    "Olivier Comets": "Serial entrepreneur, ~20 patents",
    "Antoine Comets": "Tech platforms and data products",
    "Marie-Pierre Comets": "Science, regulation and innovation",
}

N = len(PORTFOLIO)
YEAR = date.today().year

# Home page FAQ (also published as structured data for search engines)
FAQ = [
    ("What is C Square Capital?",
     "C Square Capital is a Paris-based family office founded in 2025 by the Combes and Comets families. We invest our own capital in early-stage B2B technology and AI startups, and support founders with our experience as operators."),
    ("What stage and check size do you invest at?",
     "We invest from pre-seed to Series A, in companies with early traction such as first revenue or paying customers. Initial checks range from €10K to €50K per company, with capacity to follow on in later rounds."),
    ("Which sectors and geographies do you cover?",
     "B2B technology and AI: enterprise software, biotech, fintech and infrastructure. We are location agnostic and invest globally."),
    ("How is a family office different from a venture capital fund?",
     "We invest family capital, so there are no fund timelines and no pressure for premature exits. We move at the pace the business requires."),
    ("How do I pitch C Square Capital?",
     f"Email your deck to {EMAIL} with the problem you solve, your solution, traction, team and the round you are raising. We reply within 2-3 business days."),
]

# SEO metadata (page titles and descriptions shown in Google results)
META = {
    "index": dict(
        path="/", crumb="Home",
        title="C Square Capital | Family Office for B2B Tech & AI Startups",
        desc="C Square Capital is a Paris-based family office of operators investing €10K-€50K in B2B technology and AI startups with early traction, from pre-seed to Series A, worldwide.",
    ),
    "portfolio": dict(
        path="/portfolio", crumb="Portfolio",
        title=f"Portfolio: {N} B2B Tech & AI Startups | C Square Capital",
        desc=f"The {N} B2B technology and AI startups backed by C Square Capital, including Brickwise, Karumi, Amera, LunaBill, Autoresearch, Metorial, NebuSec and Zaplar.",
    ),
    "our-team": dict(
        path="/our-team", crumb="Our Team",
        title="Team: Michel Combes & Partners | C Square Capital",
        desc="Meet the operators behind C Square Capital, led by Chairman & Founder Michel Combes, CEO of Lambda.ai and former CEO of SoftBank International.",
    ),
    "contact": dict(
        path="/contact", crumb="Contact",
        title="Contact & Pitch Us | C Square Capital",
        desc="Raising a pre-seed to Series A round in B2B tech or AI, with early traction? Send your deck to contact@csquarecap.com. Based in Paris, investing globally, reply in 2-3 business days.",
    ),
    "legal": dict(
        path="/legal", crumb="Legal Notice & Privacy",
        title="Legal Notice & Privacy | C Square Capital",
        desc="Publisher, hosting and privacy information for the C Square Capital website.",
    ),
    "404": dict(path="/404", title="Page not found | C Square Capital", desc="C Square Capital is a Paris-based family office of operators investing €10K-€50K in B2B technology and AI startups with early traction, from pre-seed to Series A, worldwide."),
}
FR_PATHS = {"index": "/fr/", "portfolio": "/fr/portfolio", "our-team": "/fr/equipe", "contact": "/fr/contact", "legal": "/fr/mentions-legales", "404": "/fr/404"}
FR_WIKIPEDIA = "https://fr.wikipedia.org/wiki/Michel_Combes"
FR = fr.strings(N, EMAIL)
PAGES = ["index", "portfolio", "our-team", "contact", "legal"]  # every page except the 404
LANG = "en"  # language of the page being built


def _(text):
    """The text in the language being built."""
    return FR[text] if LANG == "fr" else text


def path(page, lang=None):
    return FR_PATHS[page] if (lang or LANG) == "fr" else META[page]["path"]

# =====================================================================
# TEMPLATE PIECES
# =====================================================================
# The logo mark: a C with a square (not a rectangle) in its opening. Drawn in a 300 x 304 box.
MARK_PATH = "M300 0H100A100 100 0 0 0 0 100V204A100 100 0 0 0 100 304H300V249H100A45 45 0 0 1 55 204V100A45 45 0 0 1 100 55H300Z"
MARK_SQ = '<rect class="sq" x="204" y="104" width="96" height="96"/>'
MARK_SVG = f'<svg viewBox="0 0 300 304" aria-hidden="true" focusable="false"><path d="{MARK_PATH}"/>{MARK_SQ}</svg>'
LI_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5ZM3 9.75h4V21H3V9.75Zm6.5 0h3.83v1.54h.06c.53-1 1.84-2.06 3.79-2.06 4.05 0 4.8 2.67 4.8 6.13V21h-4v-4.98c0-1.19-.02-2.72-1.66-2.72-1.66 0-1.91 1.3-1.91 2.63V21h-4V9.75Z"/></svg>'


def li_link(name):
    url = LINKEDIN_PROFILES.get(name)
    if not url:
        return ""
    return f'<a class="more" href="{url}" target="_blank" rel="noopener" aria-label="{escape(_("{name} on LinkedIn").format(name=name))}">LinkedIn</a>'


MAIL_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="5" width="18" height="14"/><path d="m3.5 6 8.5 7 8.5-7"/></svg>'


def href(page, lang=None):
    lang = lang or LANG
    if MODE == "preview":
        name = "index" if page == "index" else path(page, lang).rsplit("/", 1)[-1]
        prefix = "" if lang == LANG else ("fr/" if lang == "fr" else "../")
        return f"{prefix}{name}.html"
    return path(page, lang)


NAV = [("portfolio", "Portfolio"), ("our-team", "Our Team"), ("contact", "Contact")]


def slug(name):
    return name.lower().replace(" ", "-")


def asset_version(file):
    """Short fingerprint of a file in src/assets: added to its URL, it makes browsers reload the file when it changes."""
    return hashlib.md5((ROOT / "src" / "assets" / file).read_bytes()).hexdigest()[:8]


def css_version():
    return asset_version("site.css")


def team_people():
    """Every team member as a schema.org Person."""
    c = TEAM_CHAIR
    people = [{"@type": "Person", "name": c["name"], "jobTitle": _(c["role"]), "image": f"{SITE}/assets/team/{c['img']}.webp",
               "description": _(c["bio"][0]), "sameAs": [c["url"]], "worksFor": {"@id": f"{SITE}/#org"}}]
    for n, r, img, bio in TEAM_MP + TEAM_PA:
        person = {"@type": "Person", "name": n, "jobTitle": _(r), "image": f"{SITE}/assets/team/{img}.webp",
                  "description": _(bio), "worksFor": {"@id": f"{SITE}/#org"}}
        if LINKEDIN_PROFILES.get(n):
            person["sameAs"] = [LINKEDIN_PROFILES[n]]
        people.append(person)
    return people


def org_jsonld():
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": f"{SITE}/#org",
        "name": "C Square Capital",
        "alternateName": ["C Square", "CSquare Capital", "C Square Cap"],
        "url": f"{SITE}/",
        "logo": f"{SITE}/assets/logo-512.png",
        "image": f"{SITE}/assets/og/index.png",
        "description": _(META["index"]["desc"]),
        "slogan": _("Smart Capital from Builders"),
        "foundingDate": "2025",
        "email": EMAIL,
        "address": {"@type": "PostalAddress", "addressLocality": "Paris", "addressCountry": "FR"},
        "areaServed": "Worldwide",
        "knowsAbout": ["Family office", "Venture capital", "Pre-seed investing", "Seed investing", "Series A", "B2B software", "Artificial intelligence"],
        "founder": {"@type": "Person", "name": "Michel Combes", "sameAs": TEAM_CHAIR["url"]},
        "contactPoint": {"@type": "ContactPoint", "contactType": "Investment inquiries", "email": EMAIL, "availableLanguage": ["English", "French"]},
        "sameAs": [LINKEDIN],
    }


def analytics():
    if not ANALYTICS_TOKEN or MODE == "preview":
        return ""
    return f"""\n<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "{ANALYTICS_TOKEN}"}}'></script>"""


def french_redirect(page):
    """English pages: send browsers set to French to the French page, unless the visitor chose English."""
    if LANG == "fr" or MODE == "preview":
        return ""
    # GitHub Pages serves this one 404 page for the whole site, French addresses included
    in_french = "location.pathname.startsWith('/fr/')||" if page == "404" else ""
    return ("<script>(function(){var l;try{l=localStorage.lang}catch(e){}"
            f"if({in_french}(l||navigator.language||'').slice(0,2)=='fr')location.replace('{path(page, 'fr')}'+location.hash)}})()</script>\n")


def head(page, extra_ld=None, extra_head=""):
    m = {"title": _(META[page]["title"]), "desc": _(META[page]["desc"]), "crumb": META[page].get("crumb")}
    url = SITE + path(page)
    og = f"{SITE}/assets/og/{'fr-' if LANG == 'fr' else ''}{'index' if page in ('404', 'legal') else page}.png"
    website = {"@type": "WebSite", "@id": f"{SITE}/#website", "name": "C Square Capital", "url": f"{SITE}/", "publisher": {"@id": f"{SITE}/#org"}, "inLanguage": ["en", "fr"]}
    lds = [org_jsonld()]
    if page != "index":
        lds.append({
            "@context": "https://schema.org", "@type": "WebPage", "name": m["title"], "url": url,
            "description": m["desc"], "inLanguage": LANG, "isPartOf": website, "about": {"@id": f"{SITE}/#org"},
        })
        if m.get("crumb"):
            lds.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": _("Home"), "item": SITE + path("index")},
                {"@type": "ListItem", "position": 2, "name": _(m["crumb"]), "item": url},
            ]})
    else:
        lds.append({"@context": "https://schema.org", **website})
    for x in extra_ld or []:
        lds.append(x)
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    alternates = "" if page == "404" else "\n".join(
        f'<link rel="alternate" hreflang="{code}" href="{SITE}{path(page, lang)}">' for code, lang in [("en", "en"), ("fr", "fr"), ("x-default", "en")]) + "\n"
    return f"""<!doctype html>
<html lang="{LANG}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{french_redirect(page)}<title>{escape(m['title'])}</title>
<meta name="description" content="{escape(m['desc'])}">
<link rel="canonical" href="{url}">
{alternates}<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<meta name="theme-color" content="#ffffff">
<meta property="og:type" content="website">
<meta property="og:site_name" content="C Square Capital">
<meta property="og:title" content="{escape(m['title'])}">
<meta property="og:description" content="{escape(m['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{_('C Square Capital, smart capital from builders')}">
<meta property="og:locale" content="{'fr_FR' if LANG == 'fr' else 'en_US'}">
<meta property="og:locale:alternate" content="{'en_US' if LANG == 'fr' else 'fr_FR'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(m['title'])}">
<meta name="twitter:description" content="{escape(m['desc'])}">
<meta name="twitter:image" content="{og}">
<link rel="icon" href="assets/favicon-192.png?v=2" sizes="192x192" type="image/png">
<link rel="icon" href="assets/favicon-96.png?v=2" sizes="96x96" type="image/png">
<link rel="icon" href="assets/favicon-48.png?v=2" sizes="48x48" type="image/png">
<link rel="icon" href="/favicon.ico?v=2" sizes="48x48">
<link rel="icon" href="assets/favicon.svg?v=2" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png?v=2">
<link rel="preload" href="assets/fonts/outfit.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css?v={css_version()}">
{extra_head}{ld}{analytics()}
</head>
<body>
<a class="skip" href="#main">{_("Skip to content")}</a>
"""


def brand():
    return f'<a class="brand" href="{href("index")}" aria-label="{_('C Square Capital, home')}">{MARK_SVG}<span>C Square Capital</span></a>'


CURRENT = ' aria-current="page"'


def lang_switch(page):
    """Link to the same page in the other language."""
    other = "en" if LANG == "fr" else "fr"
    label = "English version" if other == "en" else "Version française"
    return (f'<a class="lang" href="{href(page or "index", other)}" hreflang="{other}" lang="{other}" aria-label="{label}" '
            f'onclick="try{{localStorage.lang=\'{other}\'}}catch(e){{}}">{other.upper()}</a>')


def header(page):
    links = "".join(
        f'<a href="{href(p)}"{CURRENT if p == page else ""}>{_(label)}</a>' for p, label in NAV
    )
    return f"""<header class="site-header">{brand()}<nav class="nav" aria-label="{_('Main')}">{links}{lang_switch(page)}<a class="btn" href="mailto:{EMAIL}">{_("Send your deck")}</a></nav></header>
<main id="main">
"""


def footer():
    return f"""</main>
<footer class="site-footer">
  <p>{MARK_SVG}© {YEAR} C Square Capital</p>
  <ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="{LINKEDIN}" rel="noopener" target="_blank">LinkedIn</a></li><li><a href="{href('legal')}">{_("Legal Notice & Privacy").replace("&", "&amp;")}</a></li></ul>
</footer>
</body>
</html>
"""


def cta():
    return f"""<section class="section cta" aria-labelledby="cta-title">
  <div><h2 id="cta-title">{_("Ready to scale together?")}</h2><p>{_("We reply within 2-3 business days")}</p></div>
  <a class="btn" href="mailto:{EMAIL}">{EMAIL}</a>
</section>
"""


# =====================================================================
# HOME PAGE MOSAIC: the logos form the C of the C Square mark and move along it
# =====================================================================
STEP = 3  # seconds a logo spends on each cell


def c_path(cols, rows):
    """Cells of a C two cells thick: around the outer lane, then back along the inner one, so that the path is a loop."""
    return ([(1, c) for c in range(cols, 0, -1)] + [(r, 1) for r in range(2, rows + 1)] + [(rows, c) for c in range(2, cols + 1)]
            + [(rows - 1, c) for c in range(cols, 1, -1)] + [(r, 2) for r in range(rows - 2, 1, -1)] + [(2, c) for c in range(3, cols + 1)])


def c_size(n):
    """The largest C that n logos can fill: 6 x 7 (30 cells), 7 x 8 (36), 8 x 9 (42)..."""
    cols = 6
    while len(c_path(cols + 1, cols + 2)) <= n:
        cols += 1
    return cols, cols + 1


COLS, ROWS = c_size(N)
MOSAIC = c_path(COLS, ROWS)
# with more logos than cells, the others wait, hidden, at the entrance of the C and come in one after the other
SLOTS = [(cell, True) for cell in MOSAIC] + [(MOSAIC[0], False)] * (N - len(MOSAIC))


def place(cell, visible=True):
    r, c = cell
    return f"transform:translate({(c - 1) * 100}%,{(r - 1) * 100}%)" + (";opacity:1;visibility:visible" if visible else ";opacity:0;visibility:hidden")


def mosaic_css():
    """One animation shared by all the logos: each one starts at its own place on the path."""
    k = len(SLOTS)
    steps = "".join(f"{i / k * 100:.3f}%,{(i + .72) / k * 100:.3f}%{{{place(*s)}}}" for i, s in enumerate(SLOTS))
    return (f"<style>.mosaic{{--cols:{COLS};--rows:{ROWS}}}@keyframes along-c{{{steps}100%{{{place(*SLOTS[0])}}}}}"
            f".mosaic a{{animation:along-c {k * STEP}s linear infinite}}</style>\n")


def mosaic():
    corners = {(1, 1): ' class="top"', (ROWS, 1): ' class="bottom"'}
    tiles = "".join(f'<i{corners.get(cell, "")} style="{place(cell)}"></i>' for cell in MOSAIC)
    logos = "".join(
        f'<a href="{url}" target="_blank" rel="noopener" aria-label="{escape(name)}" data-d="{escape(_(desc))}" style="{place(*slot)};animation-delay:-{i * STEP}s">'
        f'<img src="assets/logos/{slug(name)}.webp" alt="" width="320" height="320"></a>'
        for i, ((name, _s, desc, url), slot) in enumerate(zip(PORTFOLIO, SLOTS)))
    return f"""<div class="mosaic"><div aria-hidden="true">{tiles}</div>{logos}<b class="square" aria-hidden="true"></b><p class="caption" aria-hidden="true"><strong></strong><span></span></p></div>
<script>(function(){{var m=document.querySelector('.mosaic'),c=m.querySelector('.caption');function set(a){{c.firstChild.textContent=a?a.getAttribute('aria-label'):'';c.lastChild.textContent=a?a.dataset.d:''}}
['mouseover','focusin'].forEach(function(e){{m.addEventListener(e,function(x){{var a=x.target.closest('a');if(a)set(a)}})}});m.addEventListener('mouseleave',function(){{set()}});m.addEventListener('focusout',function(){{set()}})}})()</script>"""


# =====================================================================
# PAGES
# =====================================================================
def cards(items):
    return "".join(f"<li><h3>{_(t)}</h3><p>{_(d)}</p></li>" for t, d in items)


def page_index():
    faq = "\n".join(f'      <details{" open" if i == 0 else ""}><summary>{escape(_(q))}</summary><p>{escape(_(a))}</p></details>' for i, (q, a) in enumerate(FAQ))
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": _(q), "acceptedAnswer": {"@type": "Answer", "text": _(a)}} for q, a in FAQ]}
    thesis = [
        ("Check Size", "€10K - €50K", "Initial investment per company"),
        ("Stage", "Pre-seed to Series A", "Early-stage focus with follow-on capacity"),
        ("Geography", "Global", "Location agnostic, talent first"),
        ("Sectors", "B2B Tech &amp; AI", "Focus on enterprise software, biotech, fintech, infrastructure"),
    ]
    look = [
        ("Builder Mindset", "Founders with the courage and resilience to build from scratch, who see problems as opportunities."),
        ("Real-World Impact", "Technology companies solving genuine pain points for businesses, not solutions searching for problems."),
        ("Coachable Ambition", "Teams that dream big but stay grounded, value honest feedback, and iterate quickly."),
    ]
    more = [
        ("Operational Expertise", "35+ years scaling telecoms, tech, and industrial companies. We've sat in your seat, from CEO to board member across multiple continents."),
        ("Strategic Network", "Direct access to decision-makers across telecommunications, enterprise software, pharma, and infrastructure. Warm intros that open doors."),
        ("Patient Capital", "Family office structure means no fund timelines, no pressure for premature exits. We move at the pace your business requires."),
    ]
    spec = "".join(f"<div><dt>{_(t)}</dt><dd><strong>{_(v)}</strong>{_(d)}</dd></div>" for t, v, d in thesis)
    team = [(TEAM_CHAIR["name"], TEAM_CHAIR["img"])] + [(n, img) for n, _r, img, _b in TEAM_MP + TEAM_PA]
    faces = "".join(f'<li><img src="assets/team/{img}.webp" alt="" width="480" height="480" loading="lazy"><strong>{n}</strong><span>{escape(_(TEAM_SHORT[n]))}</span></li>' for n, img in team)
    return head("index", [faq_ld], mosaic_css()) + header("index") + f"""
<section class="hero" aria-labelledby="hero-title">
  <div>
    <h1 id="hero-title">{_("Smart Capital")} {_("from Builders")}</h1>
    <p class="lead">{_("C Square Capital brings capital and hands-on operating experience to ambitious B2B technology and AI founders, from pre-seed to Series A.")}</p>
    <div class="actions"><a class="btn" href="mailto:{EMAIL}">{_("Send your deck")}</a><a class="btn btn-light" href="{href('portfolio')}">{_("View Portfolio")}</a></div>
  </div>
  {mosaic()}
</section>

<section class="section section-grey" aria-label="{_('Investment Thesis')}">
  <p class="statement">{_("Founded in 2025 by the Combes and Comets families, we bring our experience as operators in technology, finance, pharmaceuticals, and infrastructure to early-stage B2B technology and AI companies.")}</p>
  <dl class="spec">{spec}</dl>
</section>

<section class="section" aria-labelledby="look">
  <h2 id="look">{_("What We Look For")}</h2>
  <ul class="three">{cards(look)}</ul>
</section>

<section class="section section-navy" aria-labelledby="capital">
  <div class="brings"><h2 id="capital">{_("More Than Just Capital")}</h2>
  <ul>{cards(more)}</ul></div>
  <h3 class="faces-title">{_("Our Team")}</h3>
  <ul class="faces">{faces}</ul>
  <a class="more" href="{href('our-team')}">{_("Meet the team")}</a>
</section>

<section class="section faq" aria-labelledby="faq">
  <h2 id="faq">{_("Questions Founders Ask")}</h2>
  <div>
{faq}
  </div>
</section>

""" + cta() + footer()


def page_portfolio():
    def card(name, sector, desc, url):
        # the logo twice behind the text: a blurred copy for the coloured haze, and the logo itself, faded
        logo = "".join(f'<img class="{c}" src="assets/logos/{slug(name)}.webp" alt="" width="320" height="320" loading="lazy">' for c in ("haze", "logo"))
        return (f'  <li id="{slug(name)}" data-sector="{slug(sector)}"><a href="{url}" target="_blank" rel="noopener">{logo}'
                f'<span>{escape(_(sector))}</span><h2>{escape(name)}</h2><p>{escape(_(desc))}</p></a></li>')
    items = "\n".join(card(*c) for c in PORTFOLIO)
    count = Counter(c[1] for c in PORTFOLIO)
    sectors = sorted(count, key=lambda sec: (-count[sec], _(sec)))
    chips = "".join(f'<button type="button" aria-pressed="{"false" if key else "true"}" data-filter="{key}">{escape(label)} <span>{n}</span></button>'
                    for key, label, n in [("", _("All"), N)] + [(slug(sec), _(sec), count[sec]) for sec in sectors])
    ld = {
        "@context": "https://schema.org", "@type": "ItemList", "name": _("C Square Capital portfolio companies"),
        "numberOfItems": N,
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "item": {
                "@type": "Organization", "name": n, "description": _(d), "url": u, "knowsAbout": _(sec),
                "logo": f"{SITE}/assets/logos/{slug(n)}.webp", "funder": {"@id": f"{SITE}/#org"}}}
            for i, (n, sec, d, u) in enumerate(PORTFOLIO)
        ],
    }
    return head("portfolio", [ld]) + header("portfolio") + f"""
<section class="page-head">
  <h1>{_(f"{N} Companies Backed")}</h1>
  <p class="lead">{_("Backing exceptional founders building the future of B2B technology and AI. From biotech to fintech, these companies are solving real problems with breakthrough innovation.")}</p>
</section>

<div class="filter" role="group" aria-label="{_('Filter by sector')}" hidden>{chips}</div>
<ul class="companies" aria-label="{_('Portfolio companies')}">
{items}
</ul>
<script>(function(){{var f=document.querySelector('.filter'),l=document.querySelectorAll('.companies li');f.hidden=false;f.addEventListener('click',function(e){{var b=e.target.closest('button');if(!b)return;
f.querySelectorAll('button').forEach(function(x){{x.setAttribute('aria-pressed',x===b)}});l.forEach(function(c){{c.hidden=!!b.dataset.filter&&c.dataset.sector!==b.dataset.filter}})}})}})()</script>

""" + cta() + footer()


def person(name, role, img, bio, link):
    paragraphs = "".join(f"<p>{escape(_(b))}</p>" for b in bio)
    return f"""  <li id="{slug(name)}"><img src="assets/team/{img}.webp" alt="{escape(_("{name}, {role} at C Square Capital").format(name=name, role=_(role)))}" width="480" height="480">
    <div><h2>{escape(name)}</h2><span class="role">{escape(_(role))}</span>{paragraphs}{link}</div></li>"""


def page_team():
    c = TEAM_CHAIR
    wikipedia = f'<a class="more" href="{FR_WIKIPEDIA if LANG == "fr" else c["url"]}" target="_blank" rel="noopener">{_("View profile on Wikipedia")}</a>'
    people = [person(c["name"], c["role"], c["img"], c["bio"], wikipedia)]
    people += [person(n, r, img, [bio], li_link(n)) for n, r, img, bio in TEAM_MP + TEAM_PA]
    ld = {"@context": "https://schema.org", "@type": "Organization", "@id": f"{SITE}/#org", "name": "C Square Capital", "employee": team_people()}
    return head("our-team", [ld]) + header("our-team") + f"""
<section class="page-head">
  <h1>{_("Meet the Team")}</h1>
  <p class="lead">{_("Founders, operators, and industry veterans who've built, scaled, and exited companies across telecommunications, technology, pharmaceuticals, and infrastructure. We bring battle-tested experience to every partnership.")}</p>
</section>

<ul class="people">
{chr(10).join(people)}
</ul>

""" + cta() + footer()


def page_contact():
    items = [
        ("The Problem", "What pain point are you solving? Why now?"),
        ("Your Solution", "How does your product uniquely address this problem?"),
        ("Traction", "Revenue, users, partnerships: share what you've achieved so far"),
        ("The Team", "Who's building this? What makes your team special?"),
        ("The Ask", "How much are you raising? What terms?"),
    ]
    return head("contact") + header("contact") + f"""
<section class="page-head">
  <h1>{_("Let's Build")} {_("Together")}</h1>
  <p class="lead">{_("Whether you're raising your first round or looking for strategic partners who've been in your shoes, we'd love to hear from you.")}</p>
  <div class="actions"><a class="btn" href="mailto:{EMAIL}">{MAIL_ICON}{EMAIL}</a><a class="btn btn-light" href="{LINKEDIN}" target="_blank" rel="noopener">{LI_ICON}{_("Follow us on LinkedIn")}</a></div>
  <p class="note">{_("We reply within 2-3 business days")}</p>
</section>

<section class="section section-grey" aria-labelledby="include">
  <h2 id="include">{_("What to Include")}</h2>
  <ul class="include">{cards(items)}</ul>
  <p class="lead"><strong>{_("Not raising yet?")}</strong> {_("We're always happy to meet interesting founders early. Building relationships takes time, and we invest in people first.")}</p>
</section>
""" + footer()


def page_legal():
    company = [
        ("Company", _("C Square Capital, a French société civile with share capital of {capital}").format(capital=LEGAL["capital"][LANG])),
        ("Publication director", _("{name}, manager (gérant)").format(name=LEGAL["director"])),
        ("Email", f'<a href="mailto:{EMAIL}">{EMAIL}</a>'),
    ]
    rows = "".join(f"<div><dt>{_(k)}</dt><dd>{v}</dd></div>" for k, v in company)
    visits = "Visits are counted with Cloudflare Web Analytics, which uses no cookies and does not identify visitors." if ANALYTICS_TOKEN else "This site does not measure its audience."
    privacy = [
        ("When you write to us", "We use the information you send us (contact details, pitch deck, company data) to assess your project and reply to you. The legal basis is our legitimate interest in reviewing investment opportunities."),
        ("Who has access", "The partners and advisors of C Square Capital, and the providers we use for email, storage and document analysis, including artificial intelligence tools. Some are based in the United States. We do not sell your data."),
        ("How long we keep it", "Up to three years after our last contact, or for as long as we are an investor in your company."),
        ("Cookies and visits", visits + " Your browser may remember your choice of language. Our host keeps technical logs to run and secure the site."),
        ("Your rights", f"You can ask to access, correct or delete your data, or object to its use, by writing to {EMAIL}. You can also file a complaint with the CNIL (cnil.fr), the French data protection authority."),
    ]
    blocks = "".join(f"<h3>{_(t)}</h3><p>{_(p)}</p>" for t, p in privacy)
    return head("legal") + header("legal") + f"""
<section class="page-head">
  <h1>{_("Legal Notice & Privacy").replace("&", "&amp;")}</h1>
</section>

<section class="legal">
    <h2>{_("Publisher")}</h2>
    <dl>{rows}</dl>
    <h2>{_("Hosting")}</h2>
    <p>{HOST}</p>
    <h2>{_("Privacy")}</h2>
    {blocks}
</section>
""" + footer()


def page_404():
    h = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex">', head("404"))
    h = re.sub(r'<link rel="canonical"[^>]*>\n', '', h)
    return h + header("") + f"""
<section class="page-head not-found">
  <div>
    <h1>{_("Page not found")}</h1>
    <p class="lead">{_("This page doesn't exist or has moved.")}</p>
    <div class="actions"><a class="btn" href="{href('index')}">{_("Go to the home page")}</a><a class="btn btn-light" href="{href('portfolio')}">{_("View Portfolio")}</a></div>
  </div>
  {MARK_SVG}
</section>
""" + footer()


# =====================================================================
# BUILD
# =====================================================================
# old or mistyped addresses -> the right page
REDIRECTS = {
    "home": "/", "team": "/our-team", "about": "/our-team", "companies": "/portfolio",
    "investments": "/portfolio", "contact-us": "/contact", "fr/our-team": "/fr/equipe", "fr/team": "/fr/equipe",
}


def redirect_page(to):
    return (f'<!doctype html>\n<meta charset="utf-8">\n<title>C Square Capital</title>\n<link rel="canonical" href="{SITE}{to}">\n'
            f'<meta http-equiv="refresh" content="0; url={to}">\n<a href="{to}">{SITE}{to}</a>\n')


def build_pages(lang):
    """Write the pages of one language: English at the root, French under fr/."""
    global LANG
    LANG = lang
    out = OUT / "fr" if lang == "fr" else OUT
    out.mkdir(exist_ok=True)
    pages = {"index": page_index(), "portfolio": page_portfolio(), "our-team": page_team(), "contact": page_contact(), "legal": page_legal(), "404": page_404()}
    for name, html in pages.items():
        html = re.sub(r'\.(</p>|</dd>)', r'\1', html)  # no full stop at the end of paragraphs
        top, body = html.split("<body>")  # never break a line inside these names
        for words in ["C Square Capital", "série A", "Series A"]:
            body = re.sub(f">[^<]*{words}[^<]*<", lambda m: m[0].replace(words, words.replace(" ", "\u00a0")), body)
        html = f"{top}<body>{body}"
        html = re.sub(r'src="assets/([^"?]+\.webp)"', lambda m: f'src="assets/{m[1]}?v={asset_version(m[1])}"', html)
        if MODE != "preview":  # root-relative asset paths so every URL (incl. 404s) resolves
            html = html.replace('href="assets/', 'href="/assets/').replace('src="assets/', 'src="/assets/')
        else:  # preview: home page body-only (the preview host adds its own document shell)
            if lang == "fr":
                html = html.replace('href="assets/', 'href="../assets/').replace('src="assets/', 'src="../assets/')
            elif name == "index":
                html = re.sub(r'<!doctype html>\n<html lang="en">\n<head>\n|</head>\n<body>\n|</body>\n</html>\n', '', html)
        filename = "index" if name == "index" else path(name).rsplit("/", 1)[-1]
        (out / f"{filename}.html").write_text(html, encoding="utf-8")


def sitemap():
    today = date.today().isoformat()
    urls = []
    for p in PAGES:
        alternates = "".join(
            f'<xhtml:link rel="alternate" hreflang="{code}" href="{SITE}{path(p, lang)}"/>' for code, lang in [("en", "en"), ("fr", "fr"), ("x-default", "en")])
        urls += [f"  <url><loc>{SITE}{path(p, lang)}</loc><lastmod>{today}</lastmod>{alternates}</url>" for lang in ["en", "fr"]]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(urls) + "\n</urlset>\n")


GOOGLE_VERIFICATION = "google27788e87d2e4bcef.html"


def llms_txt():
    """Plain-text summary for AI assistants and agents that read the site."""
    global LANG
    LANG = "en"
    faq = "\n".join(f"- {q} {a}" for q, a in FAQ)
    return f"""# C Square Capital

> {META["index"]["desc"]}

## Investment criteria
- Stage: pre-seed to Series A
- Initial check: €10K to €50K, with follow-on capacity
- Sectors: B2B technology and AI (enterprise software, biotech, fintech, infrastructure)
- Geography: worldwide
- Traction: we look for companies with early traction, such as first revenue or paying customers

## FAQ
{faq}

## Pages
- [Home]({SITE}/)
- [Portfolio]({SITE}/portfolio): {N} companies
- [Team]({SITE}/our-team)
- [Contact]({SITE}/contact): {EMAIL}
- French version: {SITE}/fr/
"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "src" / "assets", OUT / "assets", ignore=shutil.ignore_patterns(".DS_Store"))
    if (ROOT / "src" / "favicon.ico").exists():
        shutil.copy(ROOT / "src" / "favicon.ico", OUT / "favicon.ico")
    build_pages("en")
    build_pages("fr")
    if MODE != "preview":
        (OUT / "sitemap.xml").write_text(sitemap())
        (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
        (OUT / "llms.txt").write_text(llms_txt())
        # Preuve de propriété pour Google Search Console (adrien@csquarecap.com) : ne pas supprimer.
        (OUT / GOOGLE_VERIFICATION).write_text(f"google-site-verification: {GOOGLE_VERIFICATION}")
        for old, to in REDIRECTS.items():
            (OUT / f"{old}.html").write_text(redirect_page(to))
    print(f"built {OUT}")


if __name__ == "__main__":
    main()
