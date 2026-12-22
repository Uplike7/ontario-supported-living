# Preview deployment — V5, 2026-12-20

Live preview for viewing only: https://ontario-supported-living-preview.pages.dev/

Cloudflare Pages project `ontario-supported-living-preview`, static `site/` only.
No functions, bindings, environment variables, analytics, accounts or form backends
(preview forms save only on the visitor's own device).

This is not a launch. The working name is not cleared, the community is not
open, examples are labelled, and real posting/joining/buying do not work.
Every page carries noindex/nofollow/noarchive, `robots.txt` disallows all,
and `_headers` repeats the noindex directive.

Deploy-safety edits (now applied in `build.py` itself, so a rebuild keeps them):
- Preview strip says "Preview · V5" instead of "Local preview".
- Public home (index.html) Watch links go to the public join/door page
  (`join.html`), not into the private family Watch space. Family-door pages
  keep their own `family-watch.html` links. The labelled preview switcher
  still reaches both doors for viewing.
- Template downloads ARE hosted as of V5: `site/downloads/` holds six NEW
  finished blank tools (4 CSVs + 2 printable HTML checklists), built for
  public download, blank by design, no client/resident data. (V4's unapproved
  draft local files remain unhosted — do not re-add them.)
- Moderation/admin preview contains no real data and is labelled internal
  host-only preview; it must never be operator-reachable at launch.

Rebuild: `python3 build.py` (self-contained; lesson prose lives in
`content/lessons/`). Deploy: `wrangler pages deploy site
--project-name ontario-supported-living-preview` via the vault-token wrapper.

V7 (2026-12-21, commit 55750af): Better Design pass — Editorial Warm tokens in
site/style.css (warm ink #2b2521, paper #f7f1e8, terracotta #99482f), strip
reads "Preview · V7". Preview redeployed and verified live (200, noindex
intact). Launch build rebuilt locally only, NOT deployed. Full report:
~/workspace/goals/managed-care-documentation-service-for-group-homes/files/better-design-v7-2026-12-21/REPORT.md

V8 (2026-12-21, commit 14232e0): full Better Design-directed overhaul via the
hosted connection — Interior design system (bezel #efeeea, ink #1b1b19,
Geist + Georgia display tier, nested radii, three-material panels/wells).
Public pages leave the app shell (15 public / 36 app). Terracotta fills
326 → 0. Strip reads "Preview · V8". Preview redeployed and verified live
(200, noindex + robots intact). Launch build rebuilt locally only, NOT
deployed. Independent benchmark audit 8.1/10, no preview blockers. Full
report: ~/workspace/goals/managed-care-documentation-service-for-group-homes/files/better-design-v8-2026-12-21/REPORT-RERUN.md

V8.1 (2026-12-21): leftover-clearance + extended Better Design review pass.
--faint contrast raised to 5.71:1 worst pair; sub-24px link targets fixed;
double-escaped &amp;amp; fixed at the source in build.py; homepage mobile
first screen restructured (both door CTAs inside the first viewport at
390x844 and 390x740). Better Design hosted review extended to guides index,
lesson, spaces, events, services and Discover/search: 0 critical; all
long-sentence, acronym and target-size findings fixed or adjudicated with
reasoning. Strip reads "Preview · V8.1". Preview redeployed and verified
live (200, noindex + robots intact). Launch build rebuilt locally only,
NOT deployed. Full report:
~/workspace/goals/managed-care-documentation-service-for-group-homes/files/community-v81-build-2026-12-21/REPORT.md

## V9 — 2026-12-21 (commit 899e125)

World-class platform build-out: onboarding completed (operator/family
welcome pages with first-week checklists), full pages for all operator
discussion spaces, event detail pages with on-device RSVP states,
notification preference toggles, richer search zero-result states,
skip link + reduced-motion + print CSS, image variant routing
(480w/800w) cutting page weight ~40-50%. 60 pages. Better Design
hosted review of new surfaces: 0 critical, long sentences fixed,
word/action-count adjudicated (56 hosted calls cumulative for
December). Independent audit: SHIP for preview, 60/80, no critical;
its one serious finding (page weight) fixed before deploy. Strip
reads "Preview · V9". Preview redeployed and verified live (200,
noindex + robots intact). Launch build rebuilt locally only, NOT
deployed. Full report:
~/workspace/goals/managed-care-documentation-service-for-group-homes/files/community-v9-build-2026-12-21/REPORT.md
Circle readiness pack (documents only, no signup):
~/workspace/goals/managed-care-documentation-service-for-group-homes/files/circle-readiness-2026-12-21/
