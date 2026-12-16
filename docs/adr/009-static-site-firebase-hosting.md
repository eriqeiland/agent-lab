# ADR-009: Static Portfolio Site on Firebase Hosting with Custom Domain

- **Date:** 2026-12-16
- **Status:** Accepted
- **PAA exam section:** Section 5 (Security & governance)

## Context
The project needs a public portfolio page. It must be accessible (WCAG 2.1 AA), mobile-responsive,
cheap, and must not reveal private identifiers such as the GCP project ID.

## Decision
Ship a single static file (`site/index.html`) on Firebase Hosting behind a custom domain
(`<ORG_DOMAIN>` subdomain). No build step, no framework, no backend, no cookies.
Security headers (CSP, nosniff, frame deny, referrer, permissions policy) live in `firebase.json`
and are asserted by `app/tests/test_portfolio_site.py`.

## Consequences
- Near-zero cost and attack surface; deploys with one command.
- The default `<PROJECT_ID>.web.app` URL embeds the project ID, so only the custom domain is shared.
- CSP allows `'unsafe-inline'` for the single file. Moving to hashed or external assets would tighten it.
- Content updates require editing HTML. Revisit if publishing becomes frequent.
