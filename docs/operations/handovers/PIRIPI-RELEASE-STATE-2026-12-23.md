# Piripi Property release state — 23 December 2026

- Last verified public release: 7c55596854f04ef28ac566a1d16c5406033e92c7. Sticky enquiry cards across Buy, Sell, About and News; all CI checks passed.
- Footer candidate 1728aa90b75064d6ed36a63e731a1531b22a8669: static validation stopped release before deployment. Updated validators must match current stylesheet revision, keep sitemap main body free of direct contact links, and verify grouped navigation, licence and coloured social icon.
- Preserve canonical HTTPS bare domain, 19-page sitemap, contact form fallback and mobile layout. Do not publish unconfirmed package prices.
- Local source is the intended operational authority. GitHub is intended as public code backup only; never store confidential client communications, credentials, financial data or unpublished materials here.
- Transition: authenticate direct Pages deploy for the exact Piripi project, build from a pinned local checkout, reproduce static/browser tests, confirm public smoke and rollback, then disable automatic GitHub deployment triggers; verify backup pushes do not deploy. Current auto-deploy workflow remains until the direct path has been verified.
- Private client and correspondence records belong in the private CRM, not this public repository.
