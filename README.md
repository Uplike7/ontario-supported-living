# V4 — one community, two doors (2026-12-15)

Captain, Dec 15: the community must also serve people and families seeking
support for a loved one — "this is our go to for information and guidance."
V4 keeps the V3 design he approved ("Now we talking": Facebook Groups feed,
Instagram stories/profile/bottom nav, TikTok Watch, Circle spaces sidebar,
no AI card grids) and builds the two doors from `ARCHITECTURE.md` and
`CIRCLE-MAP.md` on top of it. Open `site/index.html`. Nothing live, sent or
spent.

## The walls are shown, not described

Each door renders only its own chrome. A family page's sidebar, mobile menu,
search index and notifications contain the 8 family spaces, the 2 shared
host-led spaces and the public guides — operator space names never appear.
The operator door is the mirror image. Verified by script (sidebar and
search-index leak checks, 0 leaks) and by exercising the searches: "passport"
in operator Discover returns 0; "month-end diagnostic" in family Discover
returns 0 with an honest empty state. The only way across in this preview is
the labelled preview switcher in the top strip; real members hold one private
door, dual-role people choose in writing.

19 spaces + 1 spare, as architected: 2 shared (Announcements, Shared
Events), 8 family (Start Here, Ask for Guidance, Finding a Home, Funding &
Paperwork, Caregiver Support, Stories, Events & Live Q&A, Watch), 9 operator
(Operator Start Here, the six V3 topic spaces, Learn & Files, Operator
Events & Live). No chat, no member DMs, no global directory, no vacancy
board — stated on the spaces pages, not quietly missing.

## Pages (49)

- **Public (13):** door-choice home, join/door choice, guidance index with
  working search, the 7 family guides embedded in full from `content/`
  (DSO, Passport, ODSP, finding a home, rights/complaints, turning 18,
  caregiver support), checklists & glossary, local-resources directory
  design (categories, working filter chips, official doors, empty state, one
  labelled example listing with no phone/address/URL), help & crisis routes.
- **Families (16):** feed, spaces, Start Here, Ask, Finding, Funding,
  Caregiver Support, Stories (empty by design — no example story), Watch,
  Events & Live Q&A incl. Shared Events, announcements, services, join
  (light screening, collects nothing about the loved one), profile,
  notifications, Discover.
- **Operators (20):** the V3 side preserved — feed, Watch, spaces, space,
  thread, Learn, 3 draft articles, events incl. Shared Events, files,
  members (now: no global directory), services, screening (now with conflict
  disclosure and one-door rule), profile, notifications, Discover,
  announcements, Operator Start Here, and moderation rebuilt as 7 separate
  queues with the fixed safeguarding response.

Crisis routing is visible on every page (strip under the header), in the
family/public rail, pinned in family spaces and at the foot of every guide.
Numbers are only those checked in `content/11` (9-1-1, 9-8-8, 8-1-1, 2-1-1,
Health atHome, Caregiver Helpline, Kids Help Phone, Hope for Wellness,
Ombudsman). ARCHITECTURE's ReportON number was deliberately NOT shipped —
that file says no number ships from it alone, and it is not in the checked
copy. Re-verify all numbers at source before launch.

## Honest preview

No fake members, counts, testimonials, records, listings, vacancies, dates
or identifying stories. Example post/poll/listing/notifications are labelled
fictional; Stories has no example at all. Videos planned, not filmed.
Services: family guidance free, nothing sold to families, future navigation
only if lawful/verified/disclosed and not promised; operator diagnostic
"[ Price to be confirmed ]", not sellable today; CareDocs gated, no deposit,
holds no client records. Working name shortened to "Ontario Supported
Living" (V3's operator-only name no longer fits) — still a preview name only,
domain/business-name/trademark clearance outstanding. Launch scope is
Ontario adult developmental services, stated on the pages; other sectors and
provinces are later rooms.

**Works locally:** all 3,198 local links/anchors (0 broken), one h1 per page,
door-scoped Discover and guidance search, filter chips (spaces, directory,
notifications, Learn, files, members), mobile Menu sheet per door, Like/Save
on-device, blank draft file links to the pack templates.
**Mock/disabled:** accounts, posting, comments, polls, applications, invites,
registration, real notifications, video, live, booking, every form except
search. Permission walls here are separate static pages — they prove the
design, not Circle. The CIRCLE-MAP trial test script (test accounts, every
surface, DMs off, pre-approval, space count) still gates any launch, as do
demand, name, legal/insurance/privacy, offer, moderator cover and Captain's
go. Moderation is linked only from the operator profile as a host-only
internal preview.

Rendered all 49 pages at 390 + 1280 in cached headless Chromium
(`screenshots/`, `measurements.json`): 98 renders, no horizontal overflow, 0
unclipped edge-crossers. Key pages eyeballed; short-cover artwork crowding and
a duplicate sidebar label caught and fixed, then re-rendered. Independent QA
still to follow. Rebuild: `python3 build.py` (style.css hand-kept; operator
lessons extracted from `../v2`, family guides from `content/`).
