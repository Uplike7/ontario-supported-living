# LAUNCH-FLIP — the exact go-live sequence for Ontario Supported Living

Written 2026-12-22 (V14). This file makes launch day mechanical: every change
that happens at the flip, in order, with the exact place it happens. Nothing
here is a decision — the decisions are the gates at the bottom, and they must
clear BEFORE step 1. If a gate is open, stop; the flip does not improvise.

Build facts this sequence relies on:

- `python3 build.py` → `site/` (the noindex preview; deploys ONLY to the
  `ontario-supported-living-preview` Pages project).
- `python3 build.py --launch` → `launch-site/` (production dress; NEVER
  deployed during preview life). The launch transform and finalisation are
  automatic — see "What the build already does" below.
- The preview project is never overwritten, repurposed or renamed. Production
  is a separate Pages project. The preview stays as the staging mirror.

## What the build already does (no manual steps at the flip)

`build.py --launch` already, automatically:

- Swaps every public page to its production title + meta description
  (the `SEO` table), adds canonical, Open Graph (incl. og:image) and Twitter
  card meta, and JSON-LD (Organization on index/aging, WebSite on index,
  Article on guides/lessons, DefinedTermSet on the glossary, ItemList on the
  guide/lesson/tool indexes). No page carries FAQ JSON-LD — no page on the
  site has a genuine FAQ section, and none was fabricated to get one.
- Removes `noindex` and the preview strip from public pages; swaps the
  footer preview wording for the production line. The 404 page keeps its
  `noindex` on purpose (a 404 should never be indexed) while losing the
  strip and gaining the production title.
- Generates `sitemap.xml` from the SEO table (49 URLs at V16) and
  `robots.txt` from the built file set (every non-public HTML page
  disallowed), both under `CANON_BASE`.
- Copies `launch-assets/_worker.js` into `launch-site/` (the form endpoint;
  inert without secrets — step 5).
- Injects `window.OSL_FORM_ENDPOINT="/api/apply"` into every launch page.
- Writes production `_headers` (nosniff, no-referrer).

## The flip, in order

1. **Domain.** Register the cleared domain (name/domain gate; research pack
   in the V14 report — research is not clearance; the lawyer pass stands).
   V15 note: Captain DEFERRED the domain purchase on 2026-12-22 ("not near
   ready for domain name") — this step waits until launch is actually near;
   do not register anything in the meantime.
   Add the domain to Cloudflare (registrar transfer or DNS delegation).
2. **CANON_BASE.** In `build.py`, change the one constant
   `CANON_BASE = "https://ontario-supported-living-preview.pages.dev"`
   to `https://<the real domain>`. Rebuild BOTH builds; re-run the full
   regression on the preview build; confirm the launch sitemap, robots,
   canonicals and og:urls all carry the real domain (grep `launch-site/`
   for `pages.dev` — the only allowed hits are none).
3. **Production Pages project.** Create a NEW Cloudflare Pages project for
   production (dashboard, on Captain's own device — the dashboard blocks
   the cloud browser; or wrangler with the vault token). Deploy:
   `wrangler pages deploy launch-site --project-name <production-project> --branch main`
   via the cf_wrangler wrapper. `launch-site/` contains `_worker.js`, so the
   deploy runs in Pages advanced mode: the worker serves `/api/apply` and
   passes everything else to the static assets (the ASSETS binding is
   automatic in advanced mode — no wrangler.toml needed).
4. **Custom domain.** Attach the domain to the production project
   (Pages → Custom domains). Wait for the certificate; verify
   `https://<domain>/` serves the production build (production title, no
   preview strip, canonical = the domain).
5. **Worker secrets (form wiring).** In the production Pages project →
   Settings → Environment variables (production), set:
   - `BREVO_API_KEY` — Brevo API key (secret).
   - `NOTIFY_EMAIL` — the inbox that receives application notifications.
   - `FROM_EMAIL` — a Brevo-verified sender on the real domain.
   - `BREVO_LIST_ID` — numeric Brevo list for applicants (optional but
     intended; create the list in Brevo first).
   The first three are required: until they exist, `/api/apply` answers
   503 and every form stays in its honest on-device mode ("not received yet — saved in your browser").
   That is the designed failure state, not a bug.
6. **Brevo domain authentication.** In Brevo: add the domain, publish the
   SPF/DKIM (and DMARC) DNS records Brevo gives, verify. Send a test mail
   to `NOTIFY_EMAIL` from `FROM_EMAIL` before the end-to-end form test.
7. **End-to-end form test.** Submit one real test application on each of
   family-join and operator-join (mark it TEST in the name field). Pass =
   the page says "Received — thank you", the Brevo contact exists, and the
   notification email arrived. Delete the test contact afterwards. If any
   leg fails, the launch pauses here — a form that silently eats an
   application is the one unforgivable failure.
8. **Circle connection points** (only when the Circle gate has cleared and
   the trial test script in CIRCLE-MAP.md has passed):
   - Circle is where members live. The site's member-door pages remain
     labelled simulations; they are disallowed in robots and are not the
     product. Do not "connect" them — replace their job:
   - `join.html`, `family-join.html`, `operator-join.html`: after a human
     approves an application (Brevo list is the queue), the invite goes out
     as an individual Circle email invite carrying the correct door's
     access group — never a shareable link (ARCHITECTURE.md onboarding).
   - The confirmation copy on the join pages ("Applications are reviewed
     in batches, and a human replies") already describes this flow; the
     only copy change at Circle go-live is adding the expected reply
     window once a real review rhythm exists. No structural change.
   - Shared spaces (Announcements, Shared Events) open in Circle only,
     host-led, per ARCHITECTURE.md.
9. **Crisis-route re-verification.** Before the announcement of launch, a
   person who did not write the pages re-opens every phone number and
   route on help.html and in the crisis blocks at its official source
   (content/00 rule). Any number that does not verify comes off or is
   corrected before launch, not after.
10. **Analytics decision (currently: none).** No analytics is installed in
    either build today, and none may be added silently. The decision is
    Captain's: (a) none at launch — distribution is measured by Brevo list
    growth and application counts; or (b) Cloudflare Web Analytics
    (cookieless, one beacon script) added to the launch transform only.
    Record the choice in DEPLOYMENT.md when made.
11. **admin.html.** The moderation preview page must never be publicly
    reachable in production. The launch build already removes it:
    `build.py --launch` deletes `admin.html` from `launch-site/` at
    finalisation (it names both doors' queues and renders in operator
    chrome). It stays in the preview build only. At the flip, verify its
    absence from the production deploy (step 12).
12. **Post-flip verification.** On the real domain, check: homepage +
    guidance + aging + one guide + navigator (200, production title,
    canonical/OG correct, no preview strip); `robots.txt` and
    `sitemap.xml` live and correct; a missing URL returns 404.html WITH a
    404 status; one guide and the navigator print cleanly (print CSS);
    service worker registers (cache `osl-public-v14` at V14 — bump the
    cache name in `site/sw.js` at every future release that changes the
    public shell); the preview project still serves the preview.
13. **Announce nothing until 1–12 pass.** Outreach (founding invites) is a
    separate, Captain-approved step with its own exact-text gate.

## Rollback

Production and preview are separate projects. A bad flip is rolled back by
redeploying the previous known-good `launch-site/` build to the production
project, or by pausing the production project — the preview, the repo and
the Brevo list are untouched either way. Domain DNS changes are the only
slow-to-reverse step; make them last within step 4's window.

## Gates that must clear BEFORE step 1 (unchanged by V14)

1. Circle Professional trial passed (CIRCLE-MAP.md test script) — Captain's go.
2. Name and domain cleared (lawyer pass; V14 research pack is input, not clearance).
3. Legal / insurance / privacy review (entity, terms, privacy notice, safeguarding duty).
4. Operator diagnostic price and scope decided (CA$495 remains an unapproved test figure).
5. Named moderator cover for both doors + a stated review rhythm (5–8 hrs/week at quiet launch).
6. Founding gate: 25 verified operators committed; a defined small family founding cohort.
7. Captain's explicit go, with preview + exact member-facing text approved first.
8. French bilingual human review (V15–V18): fr-help.html, fr-aging.html,
   fr-navigator.html, fr-region-ottawa.html, fr-region-toronto.html,
   fr-guide-hopital.html, fr-guide-procuration.html and fr-region-nord.html
   are Muse-translated from official French source
   wording and are NOT launch-final. They carry noindex and are excluded
   from the sitemap until a bilingual human reviewer passes them; at the
   flip they either pass and are added to the SEO table, or they do not
   ship.
