# Portfolio & Substack Hub (`site/`)

WCAG 2.1 AA accessible static portfolio site (Dark Chocolate & Crisp Mint, `Questrial` + `Avenir Next / Proxima Nova / Plus Jakarta Sans`) designed for `$0` free-tier **Firebase Hosting** on Google Cloud.

## Deploy to Firebase Hosting (Cloud Shell or Local)
```bash
# Deploy directly to your GCP / Firebase project (no secrets in git)
npx -y firebase-tools@latest deploy --only hosting --project <PROJECT_ID> --non-interactive
```

## Connect a Custom Domain
1. Open **Firebase Console** -> **Hosting** -> **Add custom domain**.
2. Enter your apex domain (e.g. `example.com`) and add the two DNS A/TXT records at your registrar.
3. Firebase automatically provisions and renews the SSL certificate.

## Preview Locally
```bash
npx -y firebase-tools@latest emulators:start --only hosting
```
