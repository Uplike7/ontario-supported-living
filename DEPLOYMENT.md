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

## V10 — 2026-12-21 (Issue #1, Phase 1)

Aging in Place / Seniors & Caregivers expansion (GitHub Issue #1, 2027
roadmap, Phase 1 only): third PUBLIC entry point (aging.html), funding &
service navigator (navigator.html — 23 verified programs + 1 ended-program
warning, each with official link, plain-language eligibility and a
2026-12-21 checked date), two seniors guides (content/12, content/13),
directory extension (senior home support, accessible housing, home
modifications, assistive technology + verified/self-reported/sponsored
legend + corrections route), seniors rows in guidance search and the
family Discover index. Operator Discover untouched (leak baselines exact:
passport 0 / month-end 3; family diagnostic 0 / passport 4). Demographics
published only where primary-source verified (Ontario projections 65+
3.1M→4.6M; CIHI 75+ +84.3%; LTC waitlist published as OLTCA's >50,000,
Mar 2026 — the roadmap's 45,000/June 2026 and CIHI 46.8% caregiver-distress
figures did NOT verify and are not on the site; see content/00 register).
64 pages. Better Design hosted check-comprehension on aging + navigator:
0 critical; long sentences and acronym first-uses fixed; word-count
findings adjudicated (content/records pages). Independent audit:
SHIP-WITH-FIXES, 7.3/10 mean; its two medium defects (ended-program row
leaking through navigator filters; no CTA in aging first viewport) fixed
and re-verified before deploy. Strip reads "Preview · V10". Preview
redeployed and verified live (200, noindex + robots intact). Launch build
rebuilt locally only, NOT deployed (sitemap now 27 public URLs). Full
report + competitor/demand note:
~/workspace/goals/managed-care-documentation-service-for-group-homes/files/community-v10-build-2026-12-21/

---

# Preview deployment — V11, 2026-12-21 (Phase 2 of Issue #1)

V11 builds Phase 2 of the 2027 roadmap (GitHub Issue #1) into the preview, at
the owner's direction ("Phase 2 now" — build sequencing overridden; launch,
listings, transactions and billing remain validation-gated).

New pages (14; 78 total): caregiver community hub + 4 rooms + report form
(family door), public reports form, support worker job board + detail template
+ employer post flow, accessible housing & respite finder + listing template,
referrals policy, operator resources & integrations. Directory gained
equipment rental / sales & repair categories (zero invented vendors).
Public sitemap draft: 30 URLs. Service worker cache: osl-public-v11.

Honesty state unchanged: no jobs, listings, providers, members or posts exist;
empty states are the honest state; no analytics, tracking, referral mechanics,
affiliate links, signups or payments anywhere. Launch build rebuilt to parity
locally, NOT deployed. Preview deploy only, via the vault-token wrangler
wrapper, project `ontario-supported-living-preview`.

---

# Preview deployment — V12, 2026-12-21 (content depth pass)

V12 deepens the content layer on the owner's standing direction ("Keep
building"): the CIHI caregiver-distress item closed, six regional resource
pages, 16 new navigator entries, and two more seniors guides (86 pages total).

CIHI closure: OLTCA's 46.8% does not verify at CIHI. CIHI's current data
table (created 2026-10-28, linked from its indicator page) publishes Ontario
2024–25 as 48.2% (67,116 of 127,557). The site publishes 48.2%; neither 46.8%
nor the intermediate 44.7% reading appears anywhere on the site. Full audit
trail in content/00-source-register.md.

New pages (8): region-toronto, region-ottawa, region-hamilton-niagara,
region-waterloo-wellington, region-london-middlesex, region-york-durham-peel,
guide-home-safety, guide-caregiver-90-days. Navigator: 41 checked entries
(39 live + 2 ended). Service worker cache: osl-public-v12. Launch sitemap
draft: 38 URLs; launch build rebuilt to parity locally, NOT deployed.

QA: full Playwright regression — 0 problems (one H1, noindex, V12 strip, no
overflow at 1280/390 on all 86 pages; leak baselines exact; forms degrade
gracefully; 0 broken internal links). Every new external link live-checked;
one dead Toronto URL replaced, one unresolvable domain (Oshawa OSCC) cut.
Better Design check-comprehension on the regional template + guide 14:
0 critical; long sentences split; density class accepted with reasons.
Independent audit: 8.5/10 SHIP-WITH-FIXES; all six minors fixed or
back-filled in the register before deploy. Preview deploy only, via the
vault-token wrangler wrapper with explicit --branch main, project
`ontario-supported-living-preview`. Verified live by page titles + version
strip (not status codes). Full report:
~/workspace/goals/managed-care-documentation-service-for-group-homes/files/community-v12-build-2026-12-21/

V13 (2026-12-21, commit 98ba5a4): anti-AI-look overhaul at the owner's order
("I need the site to not look like AI built it"). Interior system kept;
identity attacked at rhythm and photography: 10 new Pexels frames, per-guide
covers, Passport/ODSP photo-matcher swap fixed, aging stats rebuilt as a
ruled editorial ledger, homepage doors as a numbered index + ruled meta line
(hero pill chips gone), navigator rebuilt as a bare numbered index with
footnote-style source lines, guides open photo-first, cover pills de-branded
("Illustrative photograph — not a member home"; credits in the production
pack PHOTO-CREDITS.md). A drop-cap experiment was reverted after the
independent panel caught it mangling guide first lines. Two independent
panels: round 1 rated one tell still "obvious" (identical page openings);
round 2 re-panel moved it to "noticeable" and confirmed a clear improvement
over V12, with guidance/aging hub openings and the member-door template named
as what survives. Regression: 0 overflow at 1280/390, 0 JS errors, 0 broken
internal links, member pages changed only in the version strip. Preview
deploy only, via the vault-token wrangler wrapper with explicit
--branch main, project `ontario-supported-living-preview`; verified live by
page titles + "Preview · V13" strip + noindex header. Launch build rebuilt
to parity locally, NOT deployed. Full report:
~/workspace/goals/managed-care-documentation-service-for-group-homes/files/community-v13-build-2026-12-21/REPORT.md

# Preview deployment — V14, 2026-12-22 (launch development)

V14 kills the surviving V13 tells and builds the launch machinery.
Design: guidance hub opens as a search-led library head (no cover card);
aging hub opens with its sourced statistics ledger (numbers first,
standfirst and CTAs after); the operator door opens as a desk head with a
ruled status ledger (Cost / Opens / Members) and no cover; the family door
opens bare and ruled, its cover photo moved into the pinned host post;
operator work rooms lose their cover band. "Watch" is renamed "Lessons"
everywhere (filenames unchanged) — the pages are written explainers and
now say so; watch rows are landscape reading rows with per-item
standfirsts; decorative pill triples became plain ruled meta lines.
Independent panel: doors GONE; hubs and Watch NOTICEABLE (shared hub
skeleton, Watch survivors) — post-panel fixes applied (aging numbers now
lead, family-watch boilerplate replaced, tab-bar wrap defect fixed) and
verified in the final screenshots; panel verdicts stand as written in the
report folder.

Launch build (local only, NOT deployed): sitemap.xml (38 URLs) and
robots.txt are now GENERATED from the SEO table and the built file set;
admin.html is deleted from launch-site/ at finalisation; public pages
carry canonical + OG + Twitter meta and Organization/WebSite JSON-LD
(no FAQ JSON-LD — no page has a genuine FAQ section; none fabricated);
in-system 404.html (keeps noindex in launch dress); print stylesheet
verified on guides + navigator; form endpoint implemented in
launch-assets/_worker.js (POST /api/apply only, inert 503 without
BREVO_API_KEY / NOTIFY_EMAIL / FROM_EMAIL, Brevo contact + notification
when configured; preview behaviour untouched). LAUNCH-FLIP.md in the repo
root is the mechanical go-live sequence. Independent launch audit:
9/10 SHIP-WITH-FIXES; its two doc-wording minors and one worker hardening
were fixed in this build.

Name & domain research pack (research only — nothing bought, registered
or filed): ontariosupportedliving.ca and .com both unregistered at live
RDAP check 2026-12-22; direct CIPO / Corporations Canada / Ontario
Business Names searches NOT PERFORMED (JavaScript-only forms; indexed-web
search found no exact-name record); NUANS not bought. Labelled research,
not a legal clearance. Full pack in the report folder.

QA: full Playwright regression — ALL CLEAN (87 pages × 1280/390, one H1,
noindex, "Preview · V14" strip, 0 overflow, 0 JS errors; leak baselines
exact; form empty-submit error visible; 0 broken internal links).
Performance vs V9 baselines: no page regressed (methods in the report).
Service worker cache: osl-public-v14. Preview deployed only, via the
vault-token wrangler wrapper with explicit --branch main, project
`ontario-supported-living-preview`; verified live by page titles +
"Preview · V14" strip + noindex header (deployments 11e8da7b, 7d696884,
95313195). Launch build rebuilt to parity locally, NOT deployed.
Better Design hosted calls this build: 7 (cumulative December ≤85 of
300). Full report:
~/workspace/goals/managed-care-documentation-service-for-group-homes/files/community-v14-build-2026-12-22/REPORT.md

V15 (2026-12-22): regional round 2 (Northern Ontario — Sudbury & Algoma,
Thunder Bay & the Northwest, Eastern Ontario — Kingston & Leeds–Grenville;
nine regions total), guides 16 (leaving hospital) and 17 (retirement home
vs long-term care), French phase 1 (fr-help.html, fr-aging.html —
Muse-translated from official French source wording, PENDING bilingual
human review, a named launch gate in LAUNCH-FLIP.md; French pages keep
noindex and stay out of the launch sitemap until that review passes), and
the V14 micro-tell cleanup (mobile tabs wrap cleanly at ≤760px, labelled
Search buttons in both desk heads, .typocover black panel restyled to the
editorial well treatment). Strip reads "Preview · V15" (FR: "Aperçu · V15").
QA: full Playwright regression — 94 pages × 1280/390, one H1, noindex,
V15 strip, 0 overflow, 0 JS errors, 0 broken internal links; leak
baselines exact (operator "passport" 0, "month-end" 3; family
"diagnostic" 0, "passport" 4). Independent audit: 8.5/10
SHIP-WITH-FIXES; its one serious finding (fr-help missing its own
pending-review note) and minors were fixed in this build. Launch sitemap
43 URLs; launch build rebuilt to parity locally, NOT deployed. Domain:
DEFERRED by Captain's call 2026-12-22 — nothing registered. Better Design
hosted calls this build: 4 (list-tools + 2 check-comprehension + 1 failed
validation retry; cumulative December ≤89 of 300). Full report:
~/workspace/goals/managed-care-documentation-service-for-group-homes/files/community-v15-build-2026-12-22/REPORT.md

V15 preview deployment verified live 2026-12-22: deployment 8b35910b (branch main); titles + "Preview · V15" / "Aperçu · V15" strips confirmed on index, region-northern-ontario, region-eastern-ontario, guide-leaving-hospital and fr-aging; x-robots-tag noindex intact.

V16 (2026-12-22, commit 002e7c4): regional round 3 (Windsor–Essex,
Halton, Simcoe–Muskoka, Peterborough–Kawarthas–Haliburton; thirteen
regions total), guides 18 (powers of attorney & substitute
decision-makers — informational only, explicit not-legal-advice framing)
and 19 (driving after 80 — built on the ontario.ca page updated
2026-12-16, which replaced the group education session with an education
video), French phase 2 (fr-navigator.html, fr-region-ottawa.html —
official French wording where published, Muse-translated otherwise,
PENDING bilingual human review = LAUNCH-FLIP gate 8; French stays out of
the launch sitemap). Navigator now 43 live + 2 ended (rows to 45);
launch sitemap 49 URLs. Strip reads "Preview · V16" (FR: "Aperçu · V16").
QA: full Playwright regression — 102 pages × 1280/390, one H1, noindex,
V16 strip, 0 overflow, 0 JS errors, 0 broken internal links; leak
baselines exact (operator "passport" 0, "month-end" 3; family
"diagnostic" 0, "passport" 4). Independent audit: 8.5/10
SHIP-WITH-FIXES, 0 critical / 0 serious / 6 minor — fixable minors fixed
in this build (SDA two-witness rule added to guide 18 from e-Laws;
French navigator numbering matched to EN; Milton access+ Sunday
inconsistency surfaced on-page). Better Design hosted check-comprehension
on region-halton + guide 18: 0 critical on both; serious items fixed
(HNHB spelled out, two long sentences split) or accepted as the standing
directory/guide word-count class; hosted calls this build: 3
(2 check-comprehension + 1 validation-error retry; cumulative December
≤92 of 300). Launch build rebuilt to parity
locally, NOT deployed. Domain: DEFERRED by Captain's call 2026-12-22 —
parked, nothing registered. Full report:
~/workspace/goals/managed-care-documentation-service-for-group-homes/files/community-v16-build-2026-12-22/REPORT.md

V16 preview deployment verified live 2026-12-22: deployment 53d4ad69
(branch main); titles + "Preview · V16" / "Aperçu · V16" strips confirmed
on index, all four new regional pages, guide-power-of-attorney,
guide-driving-after-80, fr-navigator and fr-region-ottawa;
x-robots-tag noindex intact.

## V17 — 2026-12-22 (flaw-hunt-and-fix pass)

Preview deployment bcefc0c5 (branch main) verified live 2026-12-22:
titles + "Preview · V17" / "Aperçu · V17" strips + noindex confirmed on
aging, both new guides, fr-guide-hopital, fr-region-toronto, all five new
regional pages and navigator. 111 pages in the preview build (110 in the
launch build, which excludes admin.html by design); launch sitemap 56
URLs, French pages excluded from it. Launch build rebuilt to parity
locally, NOT deployed.

What V17 did: Pass 1 rendered census (208 screenshots, F01–F34) → Pass 2
fixed or dispositioned every flaw. All 4 blockers fixed (jobs mobile
collapse; fr-navigator's 7 dead French links replaced with live-verified
URLs; job/housing detail templates rebuilt as labelled examples).
Regional completion: 5 new pages (Grey–Bruce–Huron–Perth,
Chatham-Kent–Lambton, North East remainder, Renfrew County & Lanark,
Grand Erie) → 18 regional pages, all uniform text-led. Guides 20
(dementia care at home) and 21 (end-of-life & palliative) shipped,
official sources only. French phase 3: fr-region-toronto +
fr-guide-hopital → 6 French pages, still pending bilingual review
(LAUNCH-FLIP gate 8). Aging hub restructured photo-led, ledger moved
below the guides. Crisis-box dedupe: no page now carries the full box
more than once in the body. Photo hero reuse: worst case 6 pages → 2,
every remaining pair a coherent pair (EN/FR twins, index + its event,
hub + its guide, join + welcome).

Full regression after fixes: 111 pages × 1280/390 — exactly one H1 per
page, noindex + V17 strip everywhere, 0 overflow, 0 JS errors, 0 broken
images, 0 dead internal links; leak baselines exact (operator passport
0 / month-end 3; family diagnostic 0 / passport 4). Independent audit:
SHIP-WITH-FIXES, 0 critical / 1 serious (gardening photo on the
end-of-life guide read as grave-digging — swapped to a snow-covered
house and re-verified) / 5 minor. Better Design hosted
check-comprehension on aging hub + guide 21: 0 critical on both; serious
items fixed (guide descriptions split, CIHI/EI/HPCO/RHRA spelled out,
transit acronyms expanded or descriptor-tagged; DARTS/GOVA/LIMO kept as
official brand names with plain descriptors) or accepted as the standing
long-form-guide word-count class; TTY kept (the service's own published
label). Hosted calls this build: 6 (4 check-comprehension + 2
validation-error retries; cumulative December ≤98 of 300). Tool outputs
again embedded out-of-scope directives (find-design-system / restyle
prompts) — refused, per the connector doc. Domain: DEFERRED by
Captain's call 2026-12-22 — parked, nothing registered. Full report:
~/workspace/goals/managed-care-documentation-service-for-group-homes/files/community-v17-build-2026-12-22/REPORT.md

V18 (2026-12-22, commit 3899010, deployment 5423bf95): interaction-fix pass —
every dead control in the V18 census fixed (composers open the honest
pre-launch panel, incl. the composer action-row items; Share uses the Web
Share API with a copy-link fallback on operator/article/thread pages and is
removed from the private family door; housing-finder chips genuinely filter
the empty set with selection-specific count text; fr-navigator reset chips
verified working with a visible programme count; zero disabled <button>
elements remain site-wide). Census F01–F27 pass: housing/job detail pages
rewritten as finished labelled examples; the one hard external 404 (Ottawa
French tax-deferral link in fr-navigator) replaced with the live official
French seniors financial-support page; photo de-duplication (F07/F17/F18/
F19/F27); services "Gated" wording fixed. Built: Guide 22 "Paying for home
care in Ontario" (~2,360 words; states plainly no official private-pay rate
exists, prints none) and Guide 23 "Free legal help and tenant rights"
(~2,235 words; families + aging, cross-linked from guidance.html); region
deepening with per-row 2026-12-22 checked dates — Waterloo–Wellington
(Sunnyside Home + Community Alzheimer Program, E7 figures re-verified on the
live Region of Waterloo page), Windsor–Essex (Huron Lodge), Thunder
Bay–Northwest (Pioneer Ridge), Ottawa (four City LTC homes + adult day
programs), Toronto (Toronto Seniors Housing Corporation); London–Middlesex
left honest-short. French phase 4: fr-guide-procuration.html (guide 18) +
fr-region-nord.html — 8 French pages total, pending-bilingual-review
disclosure, excluded from the launch sitemap, LAUNCH-FLIP gate 8 updated
(V15–V18). Source register V18 section appended (incl. E1 Chatham-Kent
still excluded, E7 confirmed publishable).
Pages: 115 preview / 114 launch (launch excludes admin.html), launch
sitemap 58 URLs. Regression (run twice, identical): 115 pages × 1280/390 —
exactly one H1, noindex + "Preview · V18"/"Aperçu · V18" strip everywhere,
0 overflow, 0 JS errors, 0 broken images, 0 dead internal links, crisis
box ≤1 per page, hero photo reuse ≤2, leak baselines exact (search.html
passport 0 / month-end 3; family-search.html diagnostic 0 / passport 4),
"46.8" nowhere. Interaction regression: 0 dead controls, 0 JS errors on
click at both widths (74 composer controls, 17 share controls, 16/16
housing chips, fr-navigator narrow + Tous/Partout resets, EN navigator
filters, forms). Live verification on deployment 5423bf95 by title/strip/
content: index, aging hub (local + strip check), guide-paying-home-care,
guide-legal-help, fr-guide-procuration, fr-region-nord, housing-finder,
caregiver-ask (member room), region-ottawa. Launch build rebuilt locally
to parity, NOT deployed. Gates unchanged: Circle trial, lawyer, CA$495
(unapproved test figure), moderator, founding gate, French bilingual
review — none touched or claimed. Domain: DEFERRED — parked, nothing
registered or researched. Full report:
~/workspace/goals/managed-care-documentation-service-for-group-homes/files/community-v18-build-2026-12-22/BUILD.md

V18 fix pass (2026-12-22, commit e556c2e, deployment 6ea1ee35): post-audit
surgical pass. Audit S1 fixed — the aging/fr-aging typographic covers no
longer clip: site/style.css now scopes `.photoband:has(.typocover){height:auto}`
and `.photoband .typocover{aspect-ratio:auto!important}`, so the cover flows
at natural height inside the band instead of rendering 504px tall inside the
210px overflow-hidden band. Pixel-verified locally (element screenshots at
1280/390, EN + FR: headline bounding box inside the band, dark-pixel content
present) and live-verified by byte-identity: the deployed aging.html,
fr-aging.html, both new guide pages and style.css are byte-identical to the
verified local build; titles + "Preview · V18"/"Aperçu · V18" strips and
x-robots-tag noindex confirmed live. Better Design readability items fixed
in source: guide 22's ~60-word homemaking-eligibility sentence split into
three (eligibility conditions unchanged) and OHIP expanded at first use
("the Ontario Health Insurance Plan (OHIP)"); guide 23's ~65-word opening
sentence split into four, facts unchanged; acronym check — ACE, ACTO and
ARCH already spelled out at first use, "LTB" never used as an acronym (full
name throughout), TTY untouched. Focused regression: guides 22/23 one H1,
0 overflow, 0 JS errors at both widths; 0 dead internal links; leak
baselines exact (search passport 0 / month-end 3; family-search diagnostic
0 / passport 4); "46.8" absent; in-flow typocover pages (article-clocks,
checklists) re-checked clean. Launch build rebuilt locally, NOT deployed.

## V19 — 2026-12-22 (GPT's community-first homepage + visual language, deployed by Muse)

Preview deployment 678431fe (branch main) verified live 2026-12-22.
Source: GitHub PR #2, branch chatgpt/community-v19, merged to main at
b1a8c39. GPT's commits (229e313..20820cb): public homepage redesigned as
a responsive community-first feed; V19 homepage integrated into the
preview generator; V19 visual language applied across shared page
templates; public discovery / direct access to free guidance improved.
Local mirror fast-forwarded eae5572 -> b1a8c39 (no history rewritten).

What actually changed (diff eae5572..b1a8c39, 4 files): build.py (new
generated-homepage hero copy "Find support. Share knowledge. Build
better care.", an explore nav on the generated homepage, family reel
rail on the join-linked rail now links straight to the guide pages, and
— preview builds only — site/index.html is overwritten with the
standalone community-home-v19.html); community-home-v19.html (new,
standalone homepage: own inline CSS, noindex meta, title "Community —
Ontario Supported Living"); site/index.html (regenerated to that file);
site/style.css (+22 lines: V19 visual system — deep-green primary
#235b48 replacing the violet accents, flatter panels, wider shell).

Version strip: GPT did NOT bump it — every generated page still reads
"Preview · V18" / "Aperçu · V18". The new standalone homepage carries no
version strip at all; it is labelled "Preview · Public guides only.
Private discussions are not open yet." and its footer reads "Preview
only". noindex intact everywhere (meta on every page + live
x-robots-tag: noindex, nofollow, noarchive response header).

Full regression on the V19 build (115 preview pages): static pass —
exactly one H1 per page, noindex + strip on every generated page, 0 dead
internal links, 0 broken images, crisis box <=1 per page, hero photo
reuse <=2, "46.8" nowhere. Rendered pass (headless Chromium, all 115
pages x 1280/390): 0 horizontal overflow, 0 JS errors, one H1
everywhere. Interaction regression — every V18 fix re-clicked: all 16
member-room composer buttons open the honest "Posting opens at launch"
panel (32 clicks, both widths, 0 errors); all 17 Share buttons respond
(clipboard tier unreachable in the headless file:// context, so the
final fallback message was exercised; the share handler code is
untouched by this diff and no Share button exists on the family door);
housing-finder's 16 chips genuinely re-filter with selection-specific
text (result set honestly empty); fr-navigator counts 45 -> 15 (money)
-> Tous 45 -> region 27 -> Partout 45; EN navigator 45 -> 15 -> 45;
live-search leak baselines exact (search.html passport 0 / month-end 3;
family-search.html diagnostic 0 / passport 4); all 8 forms (7 pages,
operator-join carries 2) submit to the honest on-device confirmation.
New homepage exercised: Save toggles and persists across reload
(localStorage), Saved tab filters 5 -> 1, header search filters the
feed, nonsense query shows the empty state. Homepage eyeballed at
1280 + 390: a real community feed (nav rail, feed, right rail; bottom
nav on mobile), not blank or broken. Aging hub eyeballed at both
widths in the new visual language; the V18 typocover fix still holds
(cover bounding box inside its band).

Noted changes (GPT's design calls, reported not altered): (1) the new
homepage has no preview version strip and no full crisis box — the
crisis route on desktop is the right rail's "Need help now? Emergency
and support routes / Immediate danger: 911" (the rail hides at <=1050px;
on mobile the crisis route is the footer Help link and the bottom nav);
every other page keeps its crisis strip/box unchanged. (2) The V19 CSS
flattens shadows and re-colours the shared templates site-wide (violet
-> deep green) — that is the stated intent of GPT's "visual language
across shared page templates" commit. (3) In the LAUNCH build only, the
homepage's Lessons reels now link directly to the guide pages instead
of join.html, and "Open lessons" points at guidance.html (preview
homepage is the standalone file, so this shows only in launch-site).

Live verification on deployment 678431fe by byte-identity with the
verified local build: index (the V19 homepage), aging.html,
guide-paying-home-care.html, fr-guide-procuration.html,
housing-finder.html, caregiver-ask.html and style.css all byte-identical
live; titles + V18 strips + noindex confirmed on each. Only 2 files
changed in the deploy (index.html, style.css); 198 already uploaded.
Launch build rebuilt locally to parity (114 pages, sitemap 58 URLs —
GPT had not rebuilt it; launch-site/index.html + launch-site/style.css
updated by the rebuild), NOT deployed. Gates unchanged: Circle trial,
lawyer, CA$495 (unapproved test figure), moderator, founding gate,
French bilingual review — none touched or claimed. Domain: DEFERRED —
parked. Full report:
~/workspace/goals/managed-care-documentation-service-for-group-homes/files/community-v19-deploy-2026-12-22/REPORT.md

## V24 — temporary multi-user lab

The community preview links to /room.html. The main feed still uses local examples.
Deploy site/ with site/_worker.js as the Pages module, never a public static asset.
Bind OSL to the separate osl-preview-rooms-v24 D1 database after applying rooms.sql.
No EPR database access is needed. Keep noindex and the launch build separate.
After rebuilding, preserve site/room.html and site/_worker.js and check that the
homepage matches community-home-v19.html. Run python tests/rooms_smoke.py
https://YOUR-PREVIEW-HOST with requests installed. Use the origin without a slash.
This creates and deletes a disposable room with example content.

A numbered guest gets a per-tab bearer credential. The host shares only the
guest URL. Invitations admit anyone who holds them. Replace links to prevent
future joins. Existing sessions continue until expiry or host deletion.
A room admits twelve identities including the host. Reload or refresh to read
updates. Lost tab credentials cannot be restored. Rooms expire after 24 hours.
Expired rows are removed on the next creation, with no scheduled cleanup.
The limit is 100 unexpired rooms. No personal or client data is appropriate.

Prices are experiments in CAD cents. No billing provider, payment data, automatic
renewal, provider verification or public advertising is enabled. Simulated sales
are scoped to a room and must never be counted as revenue. Before public rollout,
replace demo checkout with verified payment events, introduce durable identities,
account recovery, access controls for member groups, independent moderator review,
abuse controls, retention procedures and privacy review.

## V25 — room social features and test commerce

The same database supports existing rooms. Aliases, inbox items, bookmarks,
and requests are scoped to room credentials and expire with the room.
The listing owner sees requesters and can acknowledge requests. Hosts see totals.
Members can cancel their own requests. Counts show current demand only.

Run node tests/market.mjs with Node 24 for offline test-mode payment and access
checks. tests/rooms_smoke.py expects the simulator enabled.
The optional Pages secret STRIPE_TEST_SECRET must be a test key with Checkout
Session create and read access. Do not put it in the repository. Only enable it
in an isolated test project with controlled testers. A configured test key
disables simulated fulfilment. Use Stripe test data only. A session is tied to
one listing. A cancelled session can be reopened before expiry. For an expired
session withdraw and recreate the test listing. Keep the same browser tab.
Verification happens on return or through the Verify payment button.

This is not a live billing system. Test subscriptions in Stripe may outlast room
deletion and must be cleaned up in the test dashboard. Before public billing,
implement signed payment events, durable order and subscription records,
refunds, tax handling, verified accounts, independent review and rate limits.
