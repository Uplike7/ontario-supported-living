# V4 independent QA — 2026-12-15

Checker did not build V4. Fresh renders in cached headless Chromium (not the
builder's screenshots/measurements): all 49 pages at 390×844 and 1280×900 =
98 renders + 2 mobile-menu shots in `qa-screenshots/`, raw data in
`qa-measurements.json`. Interactions exercised via CDP, not read from source.

## Verdict: PASS for Captain's preview. Not launch-ready (gates unchanged).

No blocking defect. Three trivial defects found, fixed and re-rendered (below);
remaining items are pre-launch, listed honestly.

## Measurements (after fixes, re-rendered all 98)
- 0 horizontal overflow, 0 unclipped edge-crossers at either width; exactly
  one h1 per page; lang set; no duplicate ids; 0 console errors.
- 3,235 links checked (local files + anchors): 0 broken. 17 external URLs,
  all official (ontario.ca, dsontario.ca, canada.ca, Ombudsman, MCCSS SOR,
  Ontario Caregiver) plus 2 operator-lesson sources. Note: README says 3,198
  local links — my count includes external/anchors differently; 0 broken either way.
- No images without alt (all artwork is SVG, aria-hidden or role=img+label);
  no unlabelled buttons/links/inputs after fix; focus-visible outline present;
  no body text under 11px.

## Interactions exercised
- Family Discover (22 rows): "passport" 4, "ODSP" 2, "crisis" 3;
  "month-end diagnostic", "QAM", "inspection readiness", "CareDocs" all 0
  with honest empty state.
- Operator Discover (19 rows): "month-end" 3; "passport", "ODSP",
  "caregiver support", "stories", "finding a home" all 0 + empty state.
- Guidance search: "passport" 3, nonsense 0 + empty state.
- Every filter chip on all 8 filter pages clicked: counts change correctly,
  aria-pressed flips, empty state appears where a category is empty
  (notifications Replies = 0).
- Mobile Menu (6 pages, all doors): opens, aria-expanded true, no overflow,
  Escape closes. Like toggles aria-pressed both ways.

## Door walls — leak check
- Family pages (16): no operator space name anywhere in body, sidebar,
  mobile menu, search index or notifications. Operator pages (20): mirror
  clean, except `admin.html` (see caveats). Public pages: no private space names.
- Only cross-door links are the labelled preview switcher in the top strip
  ("real members hold one door") and public join pages. Notifications both
  doors: own-door examples only, labelled fictional.
- Caveat 1: `admin.html` is host-only moderation but renders in operator
  chrome and is linked from the operator profile; it names family queues
  (Caregiver Support, Ask for Guidance). Fine for Captain judging a preview,
  must never be reachable by an operator account at launch.
- Caveat 2: public home Watch reels link into `family-watch.html` (a private
  space in the architecture). Preview convenience; at launch public shorts
  need a public home or no link.
- Caveat 3: `family-services.html` disclosure names the diagnostic and
  CareDocs (not space names, nothing sold, gated status stated). I judge
  this correct disclosure, but it sits against "never in family spaces"
  read literally — Captain's call.
- Static pages prove design, not Circle. CIRCLE-MAP trial test script still gates launch.

## Family guides accuracy
- Line-level diff of all 7 guides + checklists against `content/`: every
  substantive line present verbatim (only checklists' internal file
  references adapted). Amounts on site are exactly the source set
  ($5,665 / $45,604 / $1,436 / $40,000 / $50,000 / $10,000); no invented rates.
- Crisis numbers on site = content/11 set only: 9-1-1, 9-8-8, 8-1-1, 2-1-1,
  1-833-515-1234, 1-833-416-2273, 1-800-668-6868, 1-855-242-3310,
  1-800-263-1830 (+ ODSP 1-888-999-1142 / TTY in its guide). ReportON and
  its number correctly absent. I did NOT re-verify numbers/amounts at the
  official sources today — content/00's re-open-every-URL rule still gates launch.
- Every guide: general-information boundary up top, crisis block at foot,
  sources + checked date. No medical/legal/financial/eligibility advice for
  an individual found; transition guide explicitly refuses to steer on
  wills/trusts/POA. Serious Occurrence deadlines deliberately not printed.
- No fake listings/counts/stories: directory has 0 listings + one labelled
  example with no phone/address/URL; Stories empty by design; count scan
  found only "1–15 homes" (eligibility) and "25 verified founding people"
  (the gate). Videos "planned · not filmed" everywhere.

## Services / honesty
- Operator diagnostic "[ Price to be confirmed ]", not sellable today;
  CareDocs gated, no deposit, holds no client records, hardening not hidden
  in a pilot price. Families: nothing sold, navigation future/not promised.
- "Ontario Supported Living" labelled preview name only, clearance
  outstanding, on every sidebar + top strip. Ontario adult developmental
  services scope stated, not quietly narrowed.

## Design stranger test
Pass. It reads as a community app, not a brochure and not Captain's other
sites: Facebook Groups cover/tabs/composer/feed, Instagram story rings +
bottom nav, TikTok-style vertical Watch, Circle spaces sidebar, rails,
notifications, profiles, Discover. CSS check: no card-grid classes at all —
only shell, calendar and bottom-nav grids; content is feeds, rows and lists.
Families are first-class (public guides first, own feed/spaces/Watch/Q&A),
not a tab bolted onto operators. Honest weakness: illustrative SVG covers
repeat one interface-artwork motif heavily, and the empty community means
feeds are host posts + empty states — true, but Captain should judge whether
it feels alive enough. Preview strip + help strip take real mobile height.

## Fixed in QA (trivial, then full re-render)
1. Visible desktop scrollbar under group tabs (index/operators/families) —
   `scrollbar-width:none` + webkit rule in style.css.
2. Search inputs had placeholder only, icon-only search links unlabelled —
   aria-labels added in build.py.
3. Invalid SVG: negative-width rects in operator cover artwork (console
   errors on 20 pages) — `_bar()` width clamped in build.py. Visual unchanged.
Rebuilt with `python3 build.py`, re-rendered 98 + interactions: 0 console
errors, 0 broken links, scrollbar gone in screenshots.

## Remaining defects (pre-launch, not preview blockers)
1. Heading hierarchy skips on most pages (h1→h3/h4, rails use h4) — screen-reader order.
2. Operator help strip links to routes but prints no 9-1-1/9-8-8 numbers;
   README's "crisis routing visible on every page" is a link there, numbers
   only on family/public. Recommend numbers in both strips.
3. Directory chips cover 5 of 10 categories (community/health/money/daily/
   culture unfilterable) and the Crisis chip sits half-clipped in the
   desktop centre column with no scroll indicator.
4. Search is exact substring: "988"/"911" find nothing (index has 9-8-8),
   non-adjacent multi-word queries fail, no aria-live result count.
5. No skip-to-content link; menu sheet does not trap/return focus.
6. Admin-in-operator-chrome and public→family-Watch links (above).

Launch gates unchanged: demand/cohort, name/domain/trademark, legal/
insurance/privacy, diagnostic price/scope, Circle trial wall tests,
moderator cover, source re-verification, Captain's go. Nothing live, sent or spent.
