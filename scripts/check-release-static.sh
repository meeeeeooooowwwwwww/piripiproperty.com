#!/usr/bin/env bash
# Local equivalent of the existing pinned CI validation gate.
set -euo pipefail
test -s public/index.html
test -s public/social-preview.jpg
grep -q 'og:image' public/index.html
grep -q 'Corrie Piripi' public/index.html
grep -q 'application/ld+json' public/index.html
grep -Fq '<meta property="og:site_name" content="Piripi &amp; Sons Real Estate">' public/index.html
for page in public/index.html public/contact/index.html public/sitemap/index.html; do
  grep -Fq 'Piripi &amp; Sons Real Estate' "$page"
  ! grep -Fq 'Piripi Property Limited' "$page"
  ! grep -Fq 'registration pending' "$page"
  grep -Fq 'https://piripiproperty.com/social-preview.jpg?v=' "$page"
done
python - <<'PY'
import json
import pathlib
import re
for path in pathlib.Path("public").rglob("index.html"):
    doc = path.read_text()
    match = re.search(r'<script type="application/ld\+json">([^<]+)</script>', doc)
    assert match, f"Missing JSON-LD: {path}"
    graph = json.loads(match.group(1))["@graph"]
    assert any(item.get("@type") == "Brand" and item.get("name") == "Piripi & Sons Real Estate" for item in graph), f"Wrong brand schema: {path}"
    assert any(item.get("@type") == "Person" and item.get("name") == "Corrie Piripi" for item in graph), f"Person absent: {path}"
PY
! grep -q 'noindex' public/index.html
grep -Fq 'class="home-landing"' public/index.html
test -s public/robots.txt
test -s public/sitemap.xml
test -s public/international/index.html
test -s public/privacy/index.html
test -s public/about/corrie-piripi/index.html
test -s public/assets/corrie-piripi-professional.webp
grep -Fq 'src="/assets/corrie-piripi-professional.webp"' public/about/corrie-piripi/index.html
grep -Fq 'href="/about/corrie-piripi/"' public/index.html
! grep -Fq '>Menu</button>' public/index.html
! grep -Fq '>Menu</button>' public/contact/index.html
! grep -Fq '>Menu</button>' public/sitemap/index.html
! grep -Fq '>Menu</button>' public/international/index.html
grep -Fq 'https://piripiproperty.com/about/corrie-piripi/' public/sitemap.xml
grep -Fq 'Real Estate Business, 25 Jan 2016' public/about/corrie-piripi/index.html
test -s public/sell/index.html
test -s public/sell/property-appraisal/index.html
test -s public/guides/choosing-a-real-estate-agent/index.html
grep -Fq 'https://piripiproperty.com/international/' public/sitemap.xml
grep -Fq 'href="/international/"' public/sitemap/index.html
grep -Fq 'href="/international/"' public/index.html
grep -Fq 'href="/international/"' public/contact/index.html
grep -Fq 'https://www.linz.govt.nz/guidance/overseas-investment' public/international/index.html
grep -Fq '<link rel="canonical" href="https://piripiproperty.com/international/">' public/international/index.html
test -s public/contact/index.html
test -s public/sitemap/index.html
grep -Fq 'tel:+64221748354' public/contact/index.html
grep -Fq '>+64 22 174 8354</a>' public/contact/index.html
grep -Fq '>corrie@piripiproperty.com</a>' public/contact/index.html
! grep -Fq 'Email: corrie@piripiproperty.com' public/contact/index.html
grep -Fq 'https://piripiproperty.com/contact/' public/sitemap.xml
grep -Fq 'https://piripiproperty.com/sitemap/' public/sitemap.xml
test -s public/_headers
test -s public/assets/site.css
grep -Fq 'class="home-proof__identity"' public/index.html
grep -Fq 'class="home-proof__portrait"' public/index.html
grep -Fq 'seo-about-landing' scripts/build_content_pages.py
grep -Fq 'seo-corrie-profile' scripts/build_content_pages.py
grep -Fq 'height:auto;' public/assets/site.css
grep -Fq 'grid-template-areas:"identity portrait" "details portrait"' public/assets/site.css
test -s public/assets/brand/logo-horizontal-transparent.svg
test -s public/assets/brand/mark-gold.svg
test -s public/favicon.svg
test -s public/favicon.ico
test -s public/favicon-32.png
test -s public/apple-touch-icon.png
test -s public/site.webmanifest
! grep -Fq 'mask-image:' public/assets/site.css
grep -Fq 'grid-template-columns:minmax(0,1.72fr) minmax(324px,.98fr)' public/assets/site.css
grep -Fq 'align-items:stretch' public/assets/site.css
grep -Fq 'object-fit:contain' public/assets/site.css
grep -Fq '@media (max-width:840px)' public/assets/site.css
grep -Fq 'class="hero__layout"' public/index.html
grep -Fq 'id="property-enquiry-form"' public/index.html
grep -Fq 'id="enquiry-phone" name="phone" type="tel"' public/index.html
grep -Fq 'id="enquiry-message" name="message" rows="3" maxlength="1500"' public/index.html
grep -Fq 'name="phone"' public/index.html
grep -Fq '"Phone: " + phone' functions/api/enquiry.js
grep -Fq 'action="/api/enquiry"' public/index.html
test -s functions/api/enquiry.js
grep -Fq 'api.brevo.com/v3/smtp/email' functions/api/enquiry.js
! grep -Fq 'cpiripi@gmail.com' functions/api/enquiry.js
test -s public/assets/enquiry-form.js
grep -Fq "social-preview.jpg?v=${GITHUB_SHA:0:12}" public/index.html
grep -Fq "social-preview.jpg?v=${GITHUB_SHA:0:12}" public/contact/index.html
grep -Fq "social-preview.jpg?v=${GITHUB_SHA:0:12}" public/sitemap/index.html
grep -Fq 'Cache-Control: no-cache' public/_headers
test -s public/assets/piripi-and-sons-real-estate.jpg
echo "265acac99618176a7d2239a05546697996ea576704b5bfc5b2a646e6c6328a91  public/assets/piripi-and-sons-real-estate.jpg" | sha256sum -c -
grep -Fq "/assets/piripi-and-sons-real-estate.jpg" public/index.html
grep -Fq 'body.home {min-height:100dvh;display:flex;flex-direction:column}' public/assets/site.css
grep -Fq 'class="site-header"' public/index.html
grep -Fq 'class="site-header"' public/contact/index.html
grep -Fq 'class="site-header"' public/sitemap/index.html
grep -Fq 'href="/assets/site.css?v=20261223-footer-navigation"' public/index.html
grep -Fq 'class="inner-page contact-page"' public/contact/index.html
grep -Fq 'body.contact-page {height:auto;min-height:100dvh;overflow:visible}' public/assets/site.css
for page in public/index.html public/contact/index.html public/sitemap/index.html; do
  grep -Fq 'class="site-footer__sitemap" href="/sitemap/"' "$page"
  ! sed -n '/<header class="site-header">/,/<\/header>/p' "$page" | grep -Fq '/sitemap/'
done
grep -Fq 'href="tel:+64221748354"' public/index.html
grep -Fq 'src="/assets/enquiry-form.js?v=20261207-corrie-enquiry"' public/index.html
grep -Fq "connect-src 'self'" public/_headers
! sed -n '/<main /,/<\/main>/p' public/sitemap/index.html | grep -q 'href="tel:'
! sed -n '/<main /,/<\/main>/p' public/sitemap/index.html | grep -q 'href="mailto:'
grep -q 'GTM-555PWRPR' public/index.html
grep -q 'googletagmanager.com' public/_headers
grep -q 'piripiproperty' wrangler.toml
for page in public/index.html public/contact/index.html public/sitemap/index.html public/buy/index.html public/sell/index.html public/about/index.html public/news/index.html; do
  grep -Fq 'aria-label="Footer navigation"' "$page"
  grep -Fq 'id="instagram-gradient"' "$page"
  grep -Fq 'class="site-footer__licence"' "$page"
done
python scripts/check_seo.py
node --test tests/enquiry-function.test.mjs
echo "Validated the isolated Piripi Property release."
