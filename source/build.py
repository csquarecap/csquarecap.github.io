#!/usr/bin/env python3
"""Build the C Square Capital static site.

  python3 build.py            -> ../site/  (production, clean URLs: /portfolio, French under /fr/)
  python3 build.py preview    -> preview/  (links to portfolio.html, for local/artifact preview)

Edit the CONTENT section below to update the site, and its French text in fr.py, then rebuild.
"""
import hashlib, json, re, shutil, sys
from datetime import date
from html import escape
from pathlib import Path

import fr

ROOT = Path(__file__).parent
MODE = sys.argv[1] if len(sys.argv) > 1 else "prod"
OUT = ROOT / "preview" if MODE == "preview" else ROOT.parent / "site"
SITE = "https://csquarecap.com"
# Cloudflare Web Analytics token (measures visits without cookies, so no consent banner). Empty: no measurement
ANALYTICS_TOKEN = ""
LINKEDIN = "https://www.linkedin.com/company/csquarecap/"
EMAIL = "contact@csquarecap.com"

# Legal page. The registered office is left out on purpose: do not add an address or a phone number without Adrien's agreement.
LEGAL = {"capital": {"en": "€1,001.80", "fr": "1 001,80 €"}, "director": "Adrien Combes"}
HOST = "GitHub, Inc. (GitHub Pages), 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, United States, github.com"

# =====================================================================
# CONTENT
# =====================================================================
# (name, sector, description, website). Logo: logos-src/<slug>.png then run make_logos.py
PORTFOLIO = [
    ("Amera", "Healthcare", "Automating claims processing workflows for health insurance payers", "https://amerahealthsolutions.com/"),
    ("Andco", "Legal", "Agentic case workup for personal injury firms", "https://useandco.com"),
    ("Args", "Developer Tools", "Open-source GitHub alternative in Rust for OSS maintainers", "https://args.io"),
    ("Arzana", "Manufacturing", "Autonomous ERP for US manufacturers", "https://arzana.com"),
    ("Autoresearch", "AI Infrastructure", "Autoresearch-as-a-service for AI model optimization", "https://autoresearch.inc"),
    ("b-12", "Life Sciences", "AI powered automation for labs", "https://b12-labs.com/"),
    ("Booko", "Pricing", "Dynamic pricing software for service businesses", "https://bookoapp.com"),
    ("Bravi", "Home Services", "Automating communications for home services companies", "https://www.bravi.app/"),
    ("Brickwise", "Real Estate", "AI property manager for landlords and estate agents", "https://www.brickwiseai.com"),
    ("Caution", "Infrastructure", "Verifiable / confidential compute platform (open-core)", "https://caution.co"),
    ("CharacterQuilt", "Marketing", "Computer-use agents for enterprise marketing stacks", "https://characterquilt.com"),
    ("ClaimKit", "Professional Services", "AI-native professional services agency", "https://claimkit.co"),
    ("EffiGov", "Government", "Voice AI for local government", "https://www.effigov.com/"),
    ("Elimentary", "Fintech", "AI operations for private & structured credit", "https://www.elimentary.com"),
    ("GatherHQ", "Marketing", "An API for how buyers think", "https://www.gatherhq.com"),
    ("InstaAgent", "Marketing", "AI-native marketing agency for performance creative", "https://instaagent.com"),
    ("Jinko", "Travel", "Travel search & booking infrastructure for AI agents", "https://gojinko.com"),
    ("Karumi", "Sales", "AI-powered product demos", "https://www.karumi.ai/"),
    ("Koyal", "Media", "Personalized audio-to-video filmmaking platform", "https://koyal.ai"),
    ("LunaBill", "Healthcare", "Automating calls for healthcare billing teams", "https://lunabill.com/"),
    ("Mantle", "Robotics", "The pit crew for deployed machines and robots", "https://www.mantlemachines.com"),
    ("Metorial", "AI Infrastructure", "The open-source MCP integration platform for agentic AI", "https://metorial.com"),
    ("Nebula Security", "Cybersecurity", "AI-native autonomous vulnerability discovery & patching", "https://nebusec.ai"),
    ("Phases", "Robotics", "Robots for electronics assembly, deployed as a managed service", "https://www.phases.ai/"),
    ("Pintours AI", "Travel", "Personalized local travel guides", "https://pintours.ai"),
    ("Rapidfolio", "Fintech", "AI compliance operations for fintechs & banks", "https://rapidfolio.com"),
    ("Skillsync", "Developer Tools", "Publishing platform for AI agent skills", "https://skillsync.com"),
    ("TryNearby", "Restaurants", "Managed local-creator marketing for independent restaurants", "https://trynearby.com"),
    ("Veriad", "Productivity", "Turns any process into a step-by-step guide, then runs it", "https://www.veriad.com"),
    ("Zaplar", "Hospitality", "AI-native operating system for hotels", "https://zaplar.com"),
]

TEAM_CHAIR = {
    "name": "Michel Combes", "role": "Chairman & Founder", "img": "michel-combes",
    "url": "https://en.wikipedia.org/wiki/Michel_Combes", "linkedin": "",
    "bio": [
        "Former Fortune 500 CEO with over 35 years of executive leadership in telecommunications and technology. Michel is CEO of Lambda and a board member at Philip Morris, after serving as CEO of SoftBank International and leading global companies including Sprint, Altice, Vodafone, and Alcatel-Lucent.",
        "Michel brings strategic depth, operational excellence, and a lifelong passion for technology and innovation. His experience spans multiple continents, industries, and stages of company growth — from turnarounds to scale-ups to public markets.",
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
    ("Adrien Combes", "Managing Partner", "adrien-combes", "M&A background across TMT, healthcare, and fintech. Brings analytical rigor and financial discipline to investment decisions and portfolio support."),
    ("Thibault Combes", "Managing Partner", "thibault-combes", "Startup scaling experience through data, operations, and venture capital. Growth expert with a founder-first approach to early-stage support."),
    ("Olivier Comets", "Managing Partner", "olivier-comets", "Serial entrepreneur with multiple exits and ~20 patents. Deep product thinking and operational pragmatism for early-stage founders."),
]
TEAM_PA = [
    ("Antoine Comets", "Partner", "antoine-comets", "Experience scaling tech platforms and building data-driven products in global teams. Brings a builder's mindset and data expertise to help founders turn vision into scalable systems."),
    ("Marie-Pierre Comets", "Advisor", "marie-pierre-comets", "Career bridging science, executive roles in regulation, and innovation. Provides strategic oversight and bridges the gap between research, regulation, and entrepreneurship."),
]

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
        desc=f"The {N} B2B technology and AI startups backed by C Square Capital, including Brickwise, Karumi, Amera, LunaBill, Autoresearch, Metorial, Nebula Security and Zaplar.",
    ),
    "our-team": dict(
        path="/our-team", crumb="Our Team",
        title="Team: Michel Combes & Partners | C Square Capital",
        desc="Meet the operators behind C Square Capital, led by Chairman & Founder Michel Combes, CEO of Lambda and former CEO of SoftBank International.",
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
MARK_SQ = '<rect x="204" y="104" width="96" height="96"/>'
MARK_SVG = f'<svg viewBox="0 0 300 304" aria-hidden="true" focusable="false"><path d="{MARK_PATH}"/>{MARK_SQ}</svg>'
LI_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5ZM3 9.75h4V21H3V9.75Zm6.5 0h3.83v1.54h.06c.53-1 1.84-2.06 3.79-2.06 4.05 0 4.8 2.67 4.8 6.13V21h-4v-4.98c0-1.19-.02-2.72-1.66-2.72-1.66 0-1.91 1.3-1.91 2.63V21h-4V9.75Z"/></svg>'


def li_button(name, url):
    if not url:
        return ""
    return f'<a class="li-btn" href="{url}" target="_blank" rel="noopener" aria-label="{escape(_("{name} on LinkedIn").format(name=name))}">{LI_ICON}LinkedIn</a>'


MAIL_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="5" width="18" height="14"/><path d="m3.5 6 8.5 7 8.5-7"/></svg>'
EXT_ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>'
EXT_ICON = '<svg class="ext" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M5 11 11 5M6 5h5v5"/></svg>'


def href(page, lang=None):
    lang = lang or LANG
    if MODE == "preview":
        name = "index" if page == "index" else path(page, lang).rsplit("/", 1)[-1]
        prefix = "" if lang == LANG else ("fr/" if lang == "fr" else "../")
        return f"{prefix}{name}.html"
    return path(page, lang)


NAV = [("index", "Home"), ("portfolio", "Portfolio"), ("our-team", "Our Team"), ("contact", "Contact")]


def slug(name):
    return name.lower().replace(" ", "-")


def css_version():
    return hashlib.md5((ROOT / "src" / "assets" / "site.css").read_bytes()).hexdigest()[:8]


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
    return f"""\n<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "{ANALYTICS_TOKEN}"}}'></script>"""


def french_redirect(page):
    """English pages: send browsers set to French to the French page, unless the visitor chose English."""
    if LANG == "fr" or MODE == "preview":
        return ""
    # GitHub Pages serves this one 404 page for the whole site, French addresses included
    in_french = "location.pathname.startsWith('/fr/')||" if page == "404" else ""
    return ("<script>(function(){var l;try{l=localStorage.lang}catch(e){}"
            f"if({in_french}(l||navigator.language||'').slice(0,2)=='fr')location.replace('{path(page, 'fr')}'+location.hash)}})()</script>\n")


def head(page, extra_ld=None):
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
<meta name="theme-color" content="#13233a">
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
<link rel="icon" href="assets/favicon-192.png" sizes="192x192" type="image/png">
<link rel="icon" href="assets/favicon-96.png" sizes="96x96" type="image/png">
<link rel="icon" href="assets/favicon-48.png" sizes="48x48" type="image/png">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="preload" href="assets/fonts/libre-caslon-text.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css?v={css_version()}">
{ld}{analytics()}
</head>
<body>
<a class="skip" href="#main">{_("Skip to content")}</a>
"""


def brand():
    return f'<a class="brand" href="{href("index")}" aria-label="{_('C Square Capital, home')}">{MARK_SVG}<span class="brand-name"><b>C Square</b><small>CAPITAL</small></span></a>'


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
    return f"""<header class="site-header"><div class="wrap">{brand()}<nav class="nav" aria-label="{_('Main')}">{links}{lang_switch(page)}</nav></div></header>
<main id="main">
"""


def footer():
    explore = "".join(f'<li><a href="{href(p)}">{_(label)}</a></li>' for p, label in NAV)
    return f"""</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>{brand()}<p class="about">{_("Paris-based family office backing ambitious B2B technology and AI founders from pre-seed to Series A.")}</p></div>
      <div><h2>{_("Explore")}</h2><ul>{explore}</ul></div>
      <div><h2>{_("Get in Touch")}</h2><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="{LINKEDIN}" rel="noopener" target="_blank">LinkedIn</a></li></ul></div>
    </div>
    <div class="footer-base">
      <p>© {YEAR} C Square Capital. {_("All rights reserved.")}</p>
      <ul><li><a href="{href('legal')}">{_("Legal Notice & Privacy").replace("&", "&amp;")}</a></li><li>{_("Family Office")}</li><li>{_("Global Reach")}</li><li>{_("Early Stage")}</li></ul>
    </div>
  </div>
</footer>
</body>
</html>
"""


def cta(title, text, label):
    return f"""<section class="cta" aria-labelledby="cta-title">
  <div class="wrap">
    <div class="cta-card">
      {corner_mark()}
      <div><h2 id="cta-title">{_(title)}</h2><p>{_(text)}</p></div>
      <a class="btn btn-primary" href="{href('contact')}">{_(label)}{EXT_ARROW}</a>
    </div>
  </div>
</section>
"""


def corner_mark():
    return f'<svg class="corner" viewBox="0 0 300 304" aria-hidden="true"><path class="frame" d="{MARK_PATH}"/><rect class="square" x="204" y="104" width="96" height="96"/></svg>'


# =====================================================================
# PAGES
# =====================================================================
def page_index():
    logos = "".join(
        f'<li><a href="{href("portfolio")}#{slug(n)}"><img src="assets/logos/{slug(n)}.webp" alt="" width="320" height="320" loading="lazy"><span>{escape(n)}</span></a></li>'
        for n, _, _, _ in PORTFOLIO
    )
    faq = "\n".join(f'      <details{" open" if i == 0 else ""}><summary>{escape(_(q))}</summary><p>{escape(_(a))}</p></details>' for i, (q, a) in enumerate(FAQ))
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": _(q), "acceptedAnswer": {"@type": "Answer", "text": _(a)}} for q, a in FAQ]}
    return head("index", [faq_ld]) + header("index") + f"""
<section class="hero" aria-labelledby="hero-title">
  <div class="wrap">
    <div class="hero-copy">
      <p class="eyebrow">{_("Paris-based family office · Pre-seed to Series A")}</p>
      <h1 id="hero-title"><span>{_("Smart Capital")}</span> <span>{_("from Builders")}</span></h1>
      <p class="hero-lead">{_("C Square Capital brings capital and hands-on operating experience to ambitious B2B technology and AI founders, from pre-seed to Series A.")}</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="{href('portfolio')}">{_("View Portfolio")}</a>
        <a class="btn btn-ghost" href="{href('contact')}">{_("Get in Touch")}</a>
      </div>
    </div>
    <div class="hero-mark" aria-hidden="true">
      <svg viewBox="-2 -2 304 308"><path class="solid" d="{MARK_PATH}"/><path class="frame" d="{MARK_PATH}"/><rect class="square" x="204" y="104" width="96" height="96"/></svg>
    </div>
  </div>
  <div class="stats"><div class="wrap"><dl>
    <div><dt>{_("Companies")}</dt><dd>{N}</dd></div>
    <div><dt>{_("Partners")}</dt><dd>6</dd></div>
    <div><dt>{_("Founded")}</dt><dd>2025</dd></div>
  </dl></div></div>
</section>

<section class="section" aria-labelledby="philosophy">
  <div class="wrap">
    <div class="split">
      <div><p class="eyebrow">{_("Who we are")}</p><h2 class="h2" id="philosophy">{_("Investment Philosophy")}</h2></div>
      <p class="lead">{_("Founded in 2025 by the Combes and Comets families, we bring our experience as operators in technology, finance, pharmaceuticals, and infrastructure to early-stage B2B technology and AI companies.")}</p>
    </div>
    <div class="criteria">
      <h3 class="eyebrow">{_("What We Look For")}</h3>
      <ul>
        <li><span class="num">01</span><h4>{_("Builder Mindset")}</h4><p>{_("Founders with the courage and resilience to build from scratch, who see problems as opportunities.")}</p></li>
        <li><span class="num">02</span><h4>{_("Real-World Impact")}</h4><p>{_("Technology companies solving genuine pain points for businesses, not solutions searching for problems.")}</p></li>
        <li><span class="num">03</span><h4>{_("Coachable Ambition")}</h4><p>{_("Teams that dream big but stay grounded, value honest feedback, and iterate quickly.")}</p></li>
      </ul>
    </div>
  </div>
</section>

<section class="section section-white" aria-labelledby="thesis">
  <div class="wrap">
    <div class="sec-head"><p class="eyebrow">{_("How we invest")}</p><h2 class="h2" id="thesis">{_("Investment Thesis")}</h2></div>
    <dl class="spec">
      <div><dt>{_("Check Size")}</dt><dd><strong>{_("€10K - €50K")}</strong><span>{_("Initial investment per company")}</span></dd></div>
      <div><dt>{_("Stage")}</dt><dd><strong>{_("Pre-seed to Series A")}</strong><span>{_("Early-stage focus with follow-on capacity")}</span></dd></div>
      <div><dt>{_("Geography")}</dt><dd><strong>{_("Global")}</strong><span>{_("Location agnostic, talent first")}</span></dd></div>
      <div><dt>{_("Sectors")}</dt><dd><strong>{_("B2B Tech &amp; AI")}</strong><span>{_("Focus on enterprise software, biotech, fintech, infrastructure")}</span></dd></div>
    </dl>
  </div>
</section>

<section class="section" aria-labelledby="backed">
  <div class="wrap">
    <div class="backed-head">
      <div><p class="eyebrow">{_("Portfolio")}</p><h2 class="h2" id="backed">{_(f"{N} Companies Backed")}</h2></div>
      <a class="more" href="{href('portfolio')}">{_("View the full portfolio")}{EXT_ARROW}</a>
    </div>
    <ul class="logos">{logos}</ul>
  </div>
</section>

<section class="section section-navy" aria-labelledby="capital">
  {corner_mark()}
  <div class="wrap">
    <div class="pillars-head">
      <div><p class="eyebrow">{_("Beyond the check")}</p><h2 class="h2" id="capital">{_("More Than Just Capital")}</h2></div>
      <p>{_("We are operators first, investors second. Our value extends far beyond the check.")}</p>
    </div>
    <ul class="pillars">
      <li><span class="note">{_("Proven Track Record")}</span><h3>{_("Operational Expertise")}</h3><p>{_("35+ years scaling telecoms, tech, and industrial companies. We've sat in your seat — from CEO to board member across multiple continents.")}</p></li>
      <li><span class="note">{_("Global Reach")}</span><h3>{_("Strategic Network")}</h3><p>{_("Direct access to decision-makers across telecommunications, enterprise software, pharma, and infrastructure. Warm intros that open doors.")}</p></li>
      <li><span class="note">{_("Long-term Partners")}</span><h3>{_("Patient Capital")}</h3><p>{_("Family office structure means no fund timelines, no pressure for premature exits. We move at the pace your business requires.")}</p></li>
    </ul>
  </div>
</section>

<section class="section section-white" aria-labelledby="faq">
  <div class="wrap faq-wrap">
    <div class="sec-head"><p class="eyebrow">FAQ</p><h2 class="h2" id="faq">{_("Questions Founders Ask")}</h2></div>
    <div class="faq">
{faq}
    </div>
  </div>
</section>

""" + cta("Ready to scale together?", f"Join {N} companies already backed by C Square Capital.", "Start a Conversation") + footer()


def page_portfolio():
    def card(name, sector, desc, url):
        logo = f"assets/logos/{slug(name)}.webp"
        if (ROOT / "src" / logo).exists():
            # the same file twice: a blurred copy for the coloured haze, and the logo itself, faded
            mark = (f'<span class="mark" aria-hidden="true"><img class="smoke" src="{logo}" alt="" width="320" height="320" loading="lazy">'
                    f'<img class="logo" src="{logo}" alt="" width="320" height="320" loading="lazy"></span>')
        else:
            mark = f'<span class="mark mono" aria-hidden="true">{escape(name[0].upper())}</span>'
        return (f'      <li id="{slug(name)}"><a href="{url}" target="_blank" rel="noopener">{mark}'
                f'<span class="sector">{escape(_(sector))}</span><h2>{escape(name)}</h2><p>{escape(_(desc))}</p>'
                f'<span class="visit">{_("Visit website")}{EXT_ICON}</span></a></li>')
    items = "\n".join(card(*c) for c in PORTFOLIO)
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
<section class="page-head" aria-labelledby="page-title">
  <div class="wrap">
    <p class="eyebrow">{_("Portfolio")}</p>
    <h1 id="page-title">{_("Portfolio Companies")}</h1>
    <p>{_("Backing exceptional founders building the future of B2B technology and AI. From biotech to fintech, these companies are solving real problems with breakthrough innovation.")}</p>
    <p class="count"><b>{N}</b> {_("Active Investments")}</p>
  </div>
</section>

<section class="section section-white" aria-label="{_('Portfolio companies')}">
  <div class="wrap">
    <ul class="companies">
{items}
    </ul>
  </div>
</section>

""" + cta("Want to join our portfolio?", "We're actively looking for ambitious founders building B2B technology and AI companies at the pre-seed to Series A stage.", "Get in Touch") + footer()


def person(name, role, img, bio):
    return f"""<li class="person" id="{slug(name)}"><img src="assets/team/{img}.webp" alt="{escape(_("{name}, {role} at C Square Capital").format(name=name, role=_(role)))}" width="480" height="480" loading="lazy">
<h3>{escape(name)}</h3><span class="role">{escape(_(role))}</span><p>{escape(_(bio))}</p>{li_button(name, LINKEDIN_PROFILES.get(name, ""))}</li>"""


def page_team():
    c = TEAM_CHAIR
    mp = "\n".join(person(*p) for p in TEAM_MP)
    pa = "\n".join(person(*p) for p in TEAM_PA)
    ld = {"@context": "https://schema.org", "@type": "Organization", "@id": f"{SITE}/#org", "name": "C Square Capital", "employee": team_people()}
    return head("our-team", [ld]) + header("our-team") + f"""
<section class="page-head" aria-labelledby="page-title">
  <div class="wrap">
    <p class="eyebrow">{_("Our team")}</p>
    <h1 id="page-title">{_("Meet the Team")}</h1>
    <p>{_("Founders, operators, and industry veterans who've built, scaled, and exited companies across telecommunications, technology, pharmaceuticals, and infrastructure. We bring battle-tested experience to every partnership.")}</p>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="chair" id="{slug(c['name'])}">
      <figure><img src="assets/team/{c['img']}.webp" alt="{escape(_("{name}, {role} at C Square Capital").format(name=c['name'], role=_(c['role'])))}" width="480" height="480" fetchpriority="high"></figure>
      <div class="chair-body">
        <span class="role">{escape(_(c['role']))}</span>
        <h2>{c['name']}</h2>
        <p class="first">{escape(_(c['bio'][0]))}</p>
        <p>{escape(_(c['bio'][1]))}</p>
        <div class="chair-actions">
          <a class="li-btn" href="{FR_WIKIPEDIA if LANG == 'fr' else c['url']}" target="_blank" rel="noopener">{_("View profile on Wikipedia")}</a>
          {li_button(c['name'], c['linkedin'])}
        </div>
      </div>
    </div>

    <div class="group">
      <h2>{_("Managing Partners")}</h2>
      <ul class="people">{mp}</ul>
    </div>
    <div class="group">
      <h2>{_("Partner &amp; Advisor")}</h2>
      <ul class="people two">{pa}</ul>
    </div>
  </div>
</section>
""" + footer()


def page_contact():
    items = [
        ("The Problem", "What pain point are you solving? Why now?"),
        ("Your Solution", "How does your product uniquely address this problem?"),
        ("Traction", "Revenue, users, partnerships — share what you've achieved so far"),
        ("The Team", "Who's building this? What makes your team special?"),
        ("The Ask", "How much are you raising? What terms?"),
    ]
    lis = "\n".join(f"<li><h3>{_(t)}</h3><p>{_(d)}</p></li>" for t, d in items)
    return head("contact") + header("contact") + f"""
<section class="page-head page-head-contact" aria-labelledby="page-title">
  {corner_mark()}
  <div class="wrap">
    <p class="eyebrow">{_("Contact")}</p>
    <h1 id="page-title"><span>{_("Let's Build")}</span> <span>{_("Together")}</span></h1>
    <p>{_("Whether you're raising your first round or looking for strategic partners who've been in your shoes, we'd love to hear from you.")}</p>
  </div>
</section>

<section class="section channels-section" aria-label="{_('How to reach us')}">
  <div class="wrap">
    <div class="channels">
      <a class="channel" href="mailto:{EMAIL}"><span class="icon">{MAIL_ICON}</span><span class="label">{_("Email us")}</span><strong>{EMAIL}</strong><p>{_("Best for pitch decks and detailed inquiries")}</p><span class="go">{_("Send your deck")}{EXT_ARROW}</span></a>
      <a class="channel" href="{LINKEDIN}" target="_blank" rel="noopener"><span class="icon">{LI_ICON}</span><span class="label">{_("Connect on LinkedIn")}</span><strong>@csquarecap</strong><p>{_("Follow our portfolio updates and announcements")}</p><span class="go">{_("Follow C Square Capital")}{EXT_ARROW}</span></a>
    </div>
    <ul class="facts"><li><b>{_("2-3 business days")}</b>{_("Response time")}</li><li><b>Paris</b>{_("Based in Paris, investing globally")}</li><li><b>{_("€10K - €50K")}</b>{_("Initial check, pre-seed to Series A")}</li></ul>
  </div>
</section>

<section class="section section-white" aria-labelledby="include">
  <div class="wrap">
    <div class="sec-head"><p class="eyebrow">{_("Your pitch")}</p><h2 class="h2" id="include">{_("What to Include")}</h2></div>
    <ol class="include">{lis}</ol>
    <div class="early">{corner_mark()}<p><strong>{_("Not raising yet?")}</strong> {_("We're always happy to meet interesting founders early. Building relationships takes time, and we invest in people first.")}</p></div>
  </div>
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
<section class="page-head" aria-labelledby="page-title">
  <div class="wrap">
    <h1 id="page-title">{_("Legal Notice & Privacy").replace("&", "&amp;")}</h1>
  </div>
</section>

<section class="section section-white">
  <div class="wrap legal">
    <h2 class="h2">{_("Publisher")}</h2>
    <dl>{rows}</dl>
    <h2 class="h2">{_("Hosting")}</h2>
    <p>{HOST}</p>
    <h2 class="h2">{_("Privacy")}</h2>
    {blocks}
  </div>
</section>
""" + footer()


def page_404():
    h = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex">', head("404"))
    h = re.sub(r'<link rel="canonical"[^>]*>\n', '', h)
    return h + header("") + f"""
<section class="page-head"><div class="wrap">
  <h1>{_("Page not found")}</h1>
  <p>{_("This page doesn't exist or has moved.")}</p>
  <div class="hero-actions"><a class="btn btn-primary" href="{href('index')}">{_("Go to the home page")}</a><a class="btn btn-ghost" href="{href('portfolio')}">{_("View Portfolio")}</a></div>
</div></section>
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
        for old, to in REDIRECTS.items():
            (OUT / f"{old}.html").write_text(redirect_page(to))
    print(f"built {OUT}")


if __name__ == "__main__":
    main()
