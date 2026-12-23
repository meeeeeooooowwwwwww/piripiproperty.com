#!/usr/bin/env python3
"""Build source-controlled, SEO-readable Piripi content pages (stdlib only)."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "content" / "pages.json"
PUBLIC = ROOT / "public"
HOST = "https://piripiproperty.com"
PREVIEW = f"{HOST}/social-preview.jpg?v=brand-20261113"

def esc(value: object) -> str:
    return html.escape(str(value), quote=True)

def render_link(href: str, label: str, cls: str = "") -> str:
    external = href.startswith("http")
    if external and not href.startswith("https://"):
        raise ValueError(f"Non-HTTPS external link: {href}")
    if not external and not (href.startswith("/") and "//" not in href):
        raise ValueError(f"Invalid relative link: {href}")
    extras = ' target="_blank" rel="noopener noreferrer"' if external else ""
    class_attr = f' class="{esc(cls)}"' if cls else ""
    return f'<a href="{esc(href)}"{class_attr}{extras}>{esc(label)}</a>'

def nav(current: str) -> str:
    links = [
        ("/", "Home", ""),
        ("/sell/", "Sell", "sell"),
        ("/buy/", "Buy", "buy"),
        ("/about/", "About", "about"),
        ("/news/", "News", "news"),
        ("/contact/", "Contact", "contact"),
    ]
    content = []
    for route, title, section in links:
        active = (not section and current == "") or (section and (current == section or current.startswith(section + "/")))
        attr = ' aria-current="page"' if active else ""
        content.append(f'<a href="{route}"{attr}>{esc(title)}</a>')
    return (
        '<header class="site-header"><div class="site-header__inner"><div class="site-header__identity">'
        '<a class="site-header__brand" href="/" aria-label="Piripi and Sons Real Estate home">'
        '<img src="/assets/brand/mark-gold.svg" alt="" width="30" height="30">'
        '<span>PIRIPI &amp; SONS<small>REAL ESTATE</small></span></a><div class="site-header__trust"><a href="https://publicregister.rea.govt.nz/licence/?licenceid=89872421-bd62-f111-a826-6045bdc2f158&amp;empid=" target="_blank" rel="noopener noreferrer nofollow" aria-label="Verify Corrie Piripi’s New Zealand Agent licence 20211438 on the Real Estate Authority public register"><span class="site-header__trust-check" aria-hidden="true">✓</span> NZ Licensed Agent <span class="site-header__trust-id">REA 20211438</span></a></div></div>'
        '<button class="site-header__toggle" type="button" aria-controls="main-site-nav" '
        'aria-expanded="false" aria-label="Open navigation"><span class="site-header__toggle-bars" aria-hidden="true"><span></span><span></span><span></span></span></button>'
        '<nav class="site-header__nav" id="main-site-nav" aria-label="Main navigation">'
        + "".join(content) + '</nav></div></header>'
    )

def breadcrumbs(page: dict) -> list[tuple[str, str]]:
    path = page["path"]
    result = [("Home", "/")]
    if path.startswith("sell/"): result.append(("Sell", "/sell/"))
    elif path.startswith("guides/"): result.append(("Guides", "/guides/"))
    elif path.startswith("about/"): result.append(("About", "/about/"))
    elif path.startswith("areas/"): result.append(("Areas", "/areas/christchurch/"))
    elif path.startswith("news/"): result.append(("News", "/news/"))
    if result[-1][1] != "/" + path + "/":
        result.append((page["h1"], "/" + path + "/"))
    return result

def render(page: dict) -> str:
    path = page["path"]
    canonical = f"{HOST}/{path}/"
    crumbs = breadcrumbs(page)
    crumb_html = " / ".join(render_link(href, name) if i < len(crumbs) - 1 else esc(name)
                          for i, (name, href) in enumerate(crumbs))
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": f"{HOST}/#website",
             "url": f"{HOST}/", "name": "Piripi & Sons Real Estate", "inLanguage": "en-NZ"},
            {"@type": "Brand", "@id": f"{HOST}/#brand",
             "name": "Piripi & Sons Real Estate", "url": f"{HOST}/",
             "logo": f"{HOST}/assets/brand/logo-horizontal-transparent.svg"},
            {"@type": "Person", "@id": f"{HOST}/#corrie-piripi",
             "name": "Corrie Piripi", "url": f"{HOST}/about/corrie-piripi/",
             **({"image": HOST + page["portrait"]} if page.get("portrait") else {})},
            {"@type": "WebPage", "@id": canonical + "#webpage",
             "url": canonical, "name": page["title"], "description": page["description"],
             "inLanguage": "en-NZ", "isPartOf": {"@id": f"{HOST}/#website"},
             "about": {"@id": f"{HOST}/#brand"},
             "dateModified": page["lastReviewed"],
             **({"primaryImageOfPage": {"@type": "ImageObject", "url": HOST + page["portrait"]}} if page.get("portrait") else {})},
        ],
    }
    if len(crumbs) > 1:
        schema["@graph"].append({
            "@type": "BreadcrumbList",
            "@id": canonical + "#breadcrumbs",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": name, "item": HOST + href}
                for i, (name, href) in enumerate(crumbs)
            ]
        })
    jsonld = json.dumps(schema, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    sections = []
    for i, section in enumerate(page["sections"], start=1):
        paragraphs = "".join(f"<p>{esc(p)}</p>" for p in section["paragraphs"])
        bullets = ""
        if section.get("bullets"):
            bullets = "<ul>" + "".join(f"<li>{esc(item)}</li>" for item in section["bullets"]) + "</ul>"
        refs = ""
        if section.get("refs"):
            refs = ('<p class="source-note"><em>* Sources: ' +
                " · ".join(render_link(ref["url"], ref["label"]) for ref in section["refs"]) +
                '.</em></p>')
        if path == "news" and section.get("image"):
            img = section["image"]
            if not img.startswith("/assets/"): raise ValueError("News image must be local and approved")
            credit = esc(section.get("imageCredit", ""))
            if section.get("imageCreditUrl"):
                credit = render_link(section["imageCreditUrl"], section["imageCredit"])
            sections.append(f'<article class="news-card" aria-labelledby="section-{i}"><figure class="news-card__image"><img src="{esc(img)}" alt="{esc(section.get("imageAlt", ""))}" loading="lazy" decoding="async"><figcaption>{credit}</figcaption></figure><div class="news-card__copy"><h2 id="section-{i}">{esc(section["heading"])}</h2>{paragraphs}{bullets}{refs}</div></article>')
            continue
        sections.append(f'<section class="seo-section" aria-labelledby="section-{i}">'
                        f'<div class="seo-section__title"><span class="seo-section__index" aria-hidden="true">{i:02d}</span>'
                        f'<h2 id="section-{i}">{esc(section["heading"])}</h2></div>'
                        f'{paragraphs}{bullets}{refs}</section>')
    related = ""
    if page.get("related"):
        related = ('<nav class="seo-related" aria-label="Related information">'
                   '<h2>Explore related information</h2><ul>' +
                   "".join("<li>" + render_link(x["href"], x["text"]) + "</li>"
                           for x in page["related"]) + "</ul></nav>")
    cta = page["cta"]
    lead = (f'<aside class="seo-cta" aria-labelledby="seo-cta-title">'
            f'<h2 id="seo-cta-title">{esc(cta["title"])}</h2>'
            f'<p>{esc(cta["text"])}</p>'
            f'{render_link(cta["url"], cta["label"], "seo-cta-link")}'
            '<p><a href="tel:+64221748354">Call Corrie</a> · <a href="mailto:corrie@piripiproperty.com">Email Corrie</a></p></aside>')
    photo = page.get("portrait")
    profile = path in ("about/corrie-piripi", "about")
    if photo and (not photo.startswith("/assets/") or not photo.endswith(".webp")):
        raise ValueError("Invalid portrait asset: " + photo)
    if profile and not photo:
        raise ValueError("Portrait required for about/profile page")
    quick_contact = ('<p><a href="tel:+64221748354">Call Corrie</a> · <a href="mailto:corrie@piripiproperty.com">Email Corrie</a></p>' if path in ("sell", "buy") else "")
    intro_markup = (f'<header class="seo-intro">'
                    f'<span class="eyebrow">{esc(page["kicker"])}</span>'
                    f'<h1>{esc(page["h1"])}</h1>'
                    f'<p class="intro">{esc(page["intro"])}</p>'
                    f'{quick_contact}'
                    f'</header>')
    if photo:
        image = (f'<figure class="profile-hero__portrait">'
                 f'<img src="{esc(photo)}" width="900" height="1125" '
                 f'alt="{esc(page.get("portraitAlt","Corrie Piripi"))}" '
                 f'loading="eager" decoding="async" fetchpriority="high">'
                 f'<figcaption>Corrie Piripi <span>Property &amp; people</span></figcaption>'
                 f'</figure>')
        intro_markup = f'<div class="profile-hero">{intro_markup}{image}</div>'
    highlights = ""
    if page.get("highlights"):
        highlights = '<div class="profile-highlights" aria-label="Historical career and community milestones">' + "".join(
            f'<div class="profile-highlights__item"><span>{esc(item["label"])}</span><p>{esc(item["text"])}</p></div>'
            for item in page["highlights"]
        ) + '</div>'
    early_cta = path in ("buy", "sell", "about", "news")
    before_columns = "" if early_cta else intro_markup + highlights
    column_intro = intro_markup + highlights if early_cta else ""
    columns_class = "seo-columns seo-columns--early-cta" if early_cta else "seo-columns"
    page_class = (" seo-profile seo-about-landing" if path == "about" else
                  " seo-profile seo-corrie-profile" if path == "about/corrie-piripi" else
                  " seo-profile" if photo else "")
    signature_head = (
        '  <link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '  <link href="https://fonts.googleapis.com/css2?family=Pinyon+Script&display=swap" rel="stylesheet">\n'
    ) if profile else ""
    full = f'''<!doctype html>
<html lang="en-NZ">
<head>
  <script async src="https://www.googletagmanager.com/gtm.js?id=GTM-555PWRPR"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
  </script>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="theme-color" content="#000000">
  <meta name="description" content="{esc(page["description"])}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="en_NZ">
  <meta property="og:site_name" content="Piripi &amp; Sons Real Estate">
  <meta property="og:url" content="{canonical}">
  <meta property="og:title" content="{esc(page["title"])}">
  <meta property="og:description" content="{esc(page["description"])}">
  <meta property="og:image" content="{PREVIEW}">
  <meta property="og:image:alt" content="Piripi &amp; Sons Real Estate logo and team photograph">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(page["title"])}">
  <meta name="twitter:description" content="{esc(page["description"])}">
  <meta name="twitter:image" content="{PREVIEW}">
  <title>{esc(page["title"])}</title>
  <script type="application/ld+json">{jsonld}</script>
  <link rel="icon" type="image/svg+xml" href="/favicon.svg?v=2">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png?v=2">
  <link rel="shortcut icon" href="/favicon.ico?v=2">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=2">
  <link rel="manifest" href="/site.webmanifest">
{signature_head}  <link rel="stylesheet" href="/assets/site.css?v=20261223-footer-navigation">
  <script src="/assets/site-nav.js?v=20261117-seo" defer></script>
</head>
<body class="inner-page seo-page seo-{esc(page["category"])}{page_class}">
  <a class="skip-link" href="#main-content">Skip to main content</a>
  {nav(path)}
  <div class="seo-shell">
    <main id="main-content" class="seo-main">
      <div class="seo-breadcrumb" aria-label="Breadcrumbs">{crumb_html}</div>
      {before_columns}
      <div class="{columns_class}">
        <article class="seo-content">{column_intro}{''.join(sections)}{related}</article>
        {lead}
      </div>
      <p class="seo-reviewed"><em>* General information reviewed {esc(page["lastReviewed"])}; check current official guidance. Specific legal, financial, tax or immigration advice should come from a qualified adviser.</em></p>
    </main>
  </div>
  <footer class="site-footer" aria-label="Site footer"><div class="site-footer__inner">
    <div class="site-footer__grid">
      <div class="site-footer__group"><h2>Explore</h2><nav class="site-footer__links" aria-label="Footer navigation"><a href="/">Home</a><a href="/buy/">Buy a property</a><a href="/sell/">Sell a property</a><a href="/about/">About us</a><a href="/news/">News</a><a href="/guides/">Property guides</a><a href="/areas/christchurch/">Christchurch</a><a class="site-footer__international" href="/international/">International</a></nav></div>
      <div class="site-footer__group"><h2>Talk to Corrie</h2><div class="site-footer__links"><a href="/contact/">Contact &amp; enquiries</a><a href="tel:+64221748354">022 174 8354</a><a href="mailto:corrie@piripiproperty.com">corrie@piripiproperty.com</a><a class="site-footer__social" href="https://www.instagram.com/corrie_piripi/" target="_blank" rel="noopener noreferrer nofollow" aria-label="Corrie Piripi on Instagram"><svg width="23" height="23" viewBox="0 0 24 24" fill="none" aria-hidden="true" focusable="false"><defs><linearGradient id="instagram-gradient" x1="2" y1="24" x2="22" y2="0" gradientUnits="userSpaceOnUse"><stop stop-color="#feda75"/><stop offset=".3" stop-color="#fa7e1e"/><stop offset=".58" stop-color="#d62976"/><stop offset=".8" stop-color="#962fbf"/><stop offset="1" stop-color="#4f5bd5"/></linearGradient></defs><rect x="1" y="1" width="22" height="22" rx="6" fill="url(#instagram-gradient)"/><rect x="5" y="5" width="14" height="14" rx="4" stroke="#fff" stroke-width="1.7"/><circle cx="12" cy="12" r="3.4" stroke="#fff" stroke-width="1.7"/><circle cx="16.7" cy="7.4" r="1.1" fill="#fff"/></svg><span>Instagram</span></a></div></div>
      <div class="site-footer__group"><h2>Professional standards</h2><p class="site-footer__licence"><a href="https://publicregister.rea.govt.nz/licence/?licenceid=89872421-bd62-f111-a826-6045bdc2f158&amp;empid=" target="_blank" rel="noopener noreferrer nofollow">Corrie Piripi — licensed real estate agent under the REAA 2008 (REA licence 20211438)</a></p><div class="site-footer__links site-footer__resources"><a href="https://www.rea.govt.nz/real-estate-professionals/obligations/the-code-of-conduct/" target="_blank" rel="noopener noreferrer nofollow">REA Code of Conduct</a><a href="https://www.settled.govt.nz/" target="_blank" rel="noopener noreferrer nofollow">Settled NZ property guidance</a></div></div>
    </div>
    <div class="site-footer__bottom"><span>&copy; 2026 Piripi &amp; Sons Real Estate</span><div class="site-footer__right"><a class="site-footer__privacy" href="/privacy/">Privacy</a><a class="site-footer__sitemap" href="/sitemap/">Sitemap</a><a href="https://americafirst.co.nz/" target="_blank" rel="noopener noreferrer">Website by America First Limited</a></div></div>
  </div></footer>
</body>
</html>
'''
    return full

def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    if data.get("schemaVersion") != 1:
        raise SystemExit("Unexpected content schema version")
    seen_paths, seen_titles = set(), set()
    for page in data["pages"]:
        path = page["path"]
        if not re.fullmatch(r"[a-z0-9-]+(?:/[a-z0-9-]+)*", path):
            raise ValueError("Unsafe page path: " + path)
        if path in seen_paths or page["title"].lower() in seen_titles:
            raise ValueError("Duplicate page path or title: " + path)
        seen_paths.add(path)
        seen_titles.add(page["title"].lower())
        if not page["description"] or len(page["description"]) > 170 or not page["sections"]:
            raise ValueError("Incomplete content: " + path)
        if not page["related"] or not page["lastReviewed"]:
            raise ValueError("Missing links or editorial date: " + path)
        for section in page["sections"]:
            for ref in section.get("refs", []):
                if urlparse(ref["url"]).scheme != "https":
                    raise ValueError("Non-HTTPS reference on " + path)
        target = PUBLIC / path / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(page), encoding="utf-8")
        print("GENERATED", "/" + path + "/", target.stat().st_size, "bytes")
    xml_urls = ["/", "/contact/", "/international/", "/sitemap/"]
    xml_urls += ["/" + p["path"] + "/" for p in data["pages"]]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path in xml_urls:
        lines.append(f'  <url><loc>{HOST}{path}</loc></url>')
    lines.append('</urlset>')
    (PUBLIC / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("GENERATED", len(xml_urls), "sitemap URLs")

if __name__ == "__main__":
    main()
