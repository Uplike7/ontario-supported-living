# Care community V4 — architecture and safety (2026-12-15)

One community, two doors: **Families & Loved Ones** and **Operators**.
Preview/design only. Nothing live, no account created, nothing spent, sent or posted.

Base: V3 preview (feed, spaces, Watch, Learn, events, members, notifications,
services inside; no AI card grids), `../v3/README.md`, `../v3/TECH-STACK.md`,
and the 2026-12-15 platform verdict locking Circle Professional as the test
platform to verify in trial — not to start yet. Platform detail is in
`CIRCLE-MAP.md` beside this file.

## Verdict first

Two doors can work in one Circle community **only if the doors are permission
walls, not navigation labels**:

1. **Private community at launch.** Public guidance, SEO and the door-choice
   page live on the owned website. Circle holds members only. That removes
   visitor leakage as a launch risk and keeps the owned home owned.
2. **No one holds both private doors.** Anyone with operator access is
   ineligible for private family spaces, and families never enter operator
   spaces. Dual-role people choose one door (below). Host/admin and named
   moderators are the disclosed exception.
3. **Everything member-written is held before it appears.** Pre-approval on
   all posts and comments at launch. No chat spaces, member DMs off, live
   questions pre-submitted — because Circle's documented pre-approval covers
   posts/comments, while chat, DMs and live chat are documented as
   report-based (see `CIRCLE-MAP.md`).
4. **Shared means safe and boring by design:** host announcements and
   occasional joint events with pre-submitted questions. No shared discussion
   feed, no vacancy board, no matching families to homes at launch.
5. **This doubles the moderation surface, it does not come free.** Honest
   hours are below. EPR's first paying customer is still first; this is
   background build/prep in parallel, not a second launch front.

Launch scope assumption, stated plainly so it is not a quiet narrowing: the
operator room in V3 is Ontario adult developmental services, 1–15 homes,
operating now. This architecture assumes the family door launches for the
same Ontario adult group-living world, so guidance matches one rulebook.
Children's services, retirement, long-term care, other provinces and broader
senior care are different rulebooks and later rooms. If Captain wants the
family door broader at launch, the guidance, safeguarding routes and
moderation hours in this file must be reworked first — that is a decision,
not a default.

## Spaces — 19 at launch, 1 spare

Circle Professional is reported as capped at 20 spaces (secondary pricing
readings; verify in trial what counts — see `CIRCLE-MAP.md`). V4 therefore
launches lean: services and public guidance stay on the owned website, Learn
& Files is one operator space, and there is no global member-directory space
unless trial testing proves it cannot leak across doors.

### Shared — 2 (both doors, host-led)

| # | Space | What it is | Hard limits |
|---|---|---|---|
| 1 | Announcements | Host posts: house rules, what changed, session dates once real | Intended host-only posting; comments pre-approved or off. No member announcements, no marketing |
| 2 | Shared Events | Occasional joint panels / information sessions that are safe for both doors | Topics and questions pre-submitted and screened; no case discussion, no pitches, no vacancy promotion |

### Families & Loved Ones — 8 (private to the family door)

| # | Space | What it is | Hard limits |
|---|---|---|---|
| 3 | Start Here | Welcome, house rules, crisis routes, how to ask safely, pinned guidance index | Host-led. States plainly: general information, not advice for one person; not monitored around the clock |
| 4 | Ask for Guidance | General questions about the system, choices and next steps | Pre-approved. No identifying detail about a loved one, home or worker; no medical, legal or benefits determination for an individual |
| 5 | Finding a Home | How the process works, questions to ask, what to look for on a visit, red flags in general terms | No listings, vacancies, recommendations of named homes, or introductions at launch |
| 6 | Funding & Paperwork | Plain-language explainers and general paperwork order | Blank checklists only. Never upload a real form, assessment, letter or financial document |
| 7 | Caregiver Support | Peer support for the strain of caring and waiting | Pre-approved, extra care in review. Peer support is not counselling or crisis care |
| 8 | Stories (moderated) | Opt-in stories, edited with the author before anything appears | Slowest queue, two-person check. Non-identifying or it does not run. Family-door only unless the author separately consents to a shared/public version |
| 9 | Events & Live Q&A | Family-only sessions | Questions pre-submitted and screened; no open mic case discussion; recording only with clear notice and consent rules |
| 10 | Watch | Short explainers for families | Host-published only at launch. Labelled honestly; nothing claimed filmed until it is |

### Operators — 9 (screened, private to the operator door)

| # | Space | What it is | Hard limits |
|---|---|---|---|
| 11 | Operator Start Here | Screening, house rules, no-client-information rule, first month | Host-led |
| 12 | Month-end & logs | Close routines, chase lists, shift-end writing systems | Systems, counts and hours only |
| 13 | QAM & policy | Whose rule is it, and where the proof lives | General information, not a compliance determination |
| 14 | Inspection readiness | File order and findability | No dressing anything up, no real files |
| 15 | People & training | Expiry systems, staff-file order | No personnel detail about any worker |
| 16 | Money & property | Paperwork systems for funds and belongings | No financial or medication advice, no real amounts tied to a person |
| 17 | Paper to system | Binders, spreadsheets and software staff actually use | No vendor selling; disclose interests |
| 18 | Learn & Files | Lessons plus blank tools | Blank by design. Master copies kept outside Circle |
| 19 | Operator Events & Live | Working sessions | Screened members only; no real records on screen, ever |
| 20 | *Spare* | Unallocated | Held for whatever trial proves counts as a space, or the first proven need. Not a region room by default |

Later, only on evidence: region rooms once a real cohort exists, other
sectors/provinces, a course space, or a member directory — each needs a space
slot (or a paid add-on/plan change), a moderation owner and a privacy test.

Not spaces, on purpose: chat rooms, a shared discussion feed, direct-message
networking, a vacancy/matching board, a complaints-about-named-homes room,
and services checkout. Services live on the owned website and are linked,
with different pages for each door.

## Permissions matrix

| Role | Owned public site | Shared (1–2) | Family private (3–10) | Operator private (11–19) | Notes |
|---|---|---|---|---|---|
| Visitor / logged out | Read public guidance; apply at a door | No | No | No | Circle is private at launch |
| Family member | Yes | Read; attend; comment only if pre-approved | Yes, own door only | **Never** — not visible, not searchable, no direct-URL access | Light screening (below) |
| Screened operator | Yes | Read; attend; identified as an operator in shared settings | **Never**, unless a family author has chosen a shared/public version of that specific item | Yes, own door only | No selling to families, in shared spaces or anywhere else in the community |
| Dual-role person (e.g. operator who is also a caregiver) | Yes | Yes, through the one chosen door | Only if they chose the family door and hold no operator access | Only if they chose the operator door | One private door at a time. Switching doors means losing the other door first, with host review |
| Guest speaker | Public pages | Named event only, time-limited where the platform allows | No | No | If time-limiting is not enforceable in Circle, the guest presents without a member account or is removed the same day |
| Moderator | Yes | As assigned | Only the door(s) they are named to moderate, disclosed to members | Only as assigned, disclosed | Prefer door-specific moderators; nobody moderates a door they compete or sell in without disclosure |
| Host / admin | Yes | Yes | Yes | Yes | Disclosed plainly in both Start Here spaces. Admin count kept minimal |

Rules that make the matrix real:

- **Families never see operator private content** — including space names in
  a sidebar, search results, feed items, notifications, email digests,
  member lists or profile activity. Same in reverse. Each of those surfaces
  is a trial test, not an assumption (`CIRCLE-MAP.md`).
- **Operators never see private family content unless the family author made
  a public/shared choice for that specific item.** Consent is per item,
  revocable before publication, and the shared version is re-moderated. A
  family post is never copied across doors by the host as "useful insight."
- Aggregate learning across doors is host-written, general and
  non-identifying ("families keep asking how visits work"), never quotes,
  screenshots or thinly disguised cases from a private door.
- Removal from a door removes its access group the same day. Screenshots by
  members cannot be technically prevented; house rules forbid sharing private
  door content outside, and a breach is removal. Say this honestly — private
  means access-controlled, not leak-proof.

## Onboarding — the door choice

The choice happens on the owned website, before Circle:

1. **"I'm here for a loved one" / "I run homes."** Two plain doors, each
   saying who it is for, who it is not for, that the other door is private,
   that posts are reviewed before they appear, and that this is never an
   emergency or reporting channel.
2. **Family application (light, humane screening):** name or chosen display
   name, email, Ontario connection, relationship in general terms, and
   declarations — not joining to sell, recruit, research or represent an
   operator; agrees to no identifying detail. Do not ask for the loved one's
   name, diagnosis, address, funding status or story. Collecting less is the
   safety feature.
3. **Operator application (screened, as V3):** Ontario, adult services,
   1–15 homes, operating now, role and organisation, verification against a
   public source where possible, conflict/vendor disclosure, and the
   no-client-information agreement. No home addresses.
4. **Conflict check before invite:** does this person belong at the other
   door, sell to either door, or already hold access? Dual-role applicants
   choose one door in writing.
5. **Individual email invite only**, carrying the correct access group and
   tag. No public or shareable invite links: Circle's own docs warn anyone
   with an invite link can join. No default onboarding access group that
   could hand a new member the wrong door.
6. **First session:** land in that door's Start Here; house rules, crisis
   routes, how review works and how long it takes, profile guidance (role
   and region at most — never an address, never a loved one's details).
7. **Waiting is honest:** if review capacity is full, applications pause with
   a plain notice. A queue nobody reads is worse than a closed door.

Identity honesty: family members may use a first name or display name;
operators are accountable under their real name and role in the operator
door and identified as operators in shared settings. Nobody poses as a peer.

## Moderation queues

One platform queue may be all Circle offers; operationally these are separate
queues with separate standards, even if worked from one dashboard (filtering
by space in trial is a test item).

| Queue | Standard | Target rhythm (stated to members, not promised around the clock) |
|---|---|---|
| Applications — family | Right door, no selling/research, declarations complete | Batched, e.g. twice a week at launch |
| Applications — operator | Screened and verified as V3 | Batched weekly; no same-day pressure |
| Family posts/comments | Identifying detail, individual advice, named-home claims, distress signals | Checked on stated days; Caregiver Support and Ask for Guidance first |
| Stories | Author consent, non-identifying, two-person check, author sees final edit | Slow by design; weeks, not days |
| Operator posts/comments | Client/personnel information, vendor selling, compliance claims | Checked on stated days |
| Shared events / Q&A questions | Safe for both doors, no cases, no pitches | Closed before the event; nothing live and unscreened |
| Reports and removals | Member reports, rule breaches, access removal | Same working day when seen; safeguarding route below overrides rhythm |

Moderation practice:

- **Pre-approval stays on for all posts and comments at launch.** Relaxing to
  first-post approval or trusted members is a later decision with evidence,
  door by door — and never for Stories, Caregiver Support or operator spaces
  where one identifying post is the harm.
- Reject with a kind, specific reason and a safe rewrite path ("remove the
  town and the date and this can run"). Templates help; a human sends them.
- Admins/moderators are exempt from Circle's flag-all settings per its docs,
  so staff accounts are the hole in the fence: minimal admins, no shared
  logins, MFA where available (verify in trial), and a second pair of eyes
  on Stories and safeguarding-adjacent posts.
- Uploads: intended off for members. If Circle cannot disable them cleanly,
  pre-approval catches them and attachments are rejected by rule. Blank
  tools are host-published only.
- A simple moderation log outside Circle: date, door, space, action, reason
  category. No copied post content, no client detail in the log itself.

## Safeguarding and crisis

This community is **not monitored around the clock, never an emergency line,
never a reporting channel, and never an investigator.** That sentence appears
at both doors, in both Start Here spaces, and in the posting guidance.

Fixed response when a post, application or message suggests abuse, neglect,
imminent harm or a reportable occurrence:

1. The content does not publish (pre-approval is what makes this possible).
2. The person gets the fixed escalate-now reply with real routes — not
   discussion, not questions about the case, not reassurance that the
   community will handle it.
3. No public thread, no peer investigation, no contacting a named home to
   "check." The host follows whatever legal duty applies to the host
   personally, on legal advice taken before launch — this file does not
   define that duty.
4. Log the category and action only. Review whether the member needs support
   routes, a pause, or removal for repeated unsafe posting.

Routes found 2026-12-15, to be re-verified against official Ontario/Canada
pages before anything is published: **911** for immediate danger; call or
text **988** (Suicide Crisis Helpline, Canada); **ReportON 1-800-575-2222**
for actual or suspected abuse and neglect of adults with a developmental
disability in Ontario (listed at https://www.cscn.ca/need-help-now).
Caregiver, mental-health and local routes belong on the owned guidance pages
once each number is verified at source. No number ships from this file alone.

Distress without imminent harm: approve only if safe for the room, reply with
warmth and routes, never diagnose, never counsel, never move to private DMs
for support. Moderators get a written script and permission to step back;
one person carrying every hard post is a design failure.

Children: the launch scope is adults. If a post suggests a child may need
protection, it does not publish and the fixed reply points to the proper
Ontario reporting route, verified with legal advice before launch.

## Privacy — no client records, no identifying stories

- **No client records anywhere in the community.** No names, initials plus
  details, photos, incident narratives, medication, behaviour plans,
  assessments, funding letters, home addresses, staff files or screenshots
  of any system containing real people. CareDocs stays separate and gated;
  per the 2026-12-15 security review it can hold no client records today,
  and the community never becomes its workaround.
- **"Anonymous" is tested, not trusted.** In a small sector, town + date +
  rare circumstance identifies a person or home. Moderators remove
  combinations, not just names.
- Family stories: the loved one is a person, not content. Where the person
  can consent, their consent matters, not only the author's; where they
  cannot, the bar is higher and the story is about the caregiver's experience
  in general terms. No photos of loved ones at launch.
- Profiles hold the minimum: display name, door-appropriate role, region at
  most. No addresses, no loved one's details, no home locations.
- Data practice before real accounts: privacy notice naming Circle as
  processor and where data sits (verify), terms, CASL-compliant email
  choices, export and deletion tested, retention for rejected applications
  and moderation logs, and a breach step-list. Master content and the member
  list export are kept outside Circle; rented plumbing, owned content.
- Captain's full legal name and home details stay off public surfaces, as
  elsewhere in his ventures.

## Services bridge — free first, nothing oversold

| Layer | Families | Operators | Status |
|---|---|---|---|
| Free guidance | Owned public explainers, Start Here index, Watch shorts, live Q&A | Lessons, blank tools, working sessions | The launch product. General information only |
| Community | Peer support and shared know-how | Screened peer room | Free, as decided 2026-12-15 |
| Paid services | None at launch | Documentation diagnostic / services on the owned site, linked from the operator door | Diagnostic price and scope still to be confirmed; not sellable from a preview. No CareDocs pilot deposit while records security is uncleared |
| Future navigation / referrals | Only if lawful, verified and disclosed | Only under the same bar | Not at launch, not promised |

Hard lines for any future navigation or referral work: verified providers
only, written criteria, disclosed fees or no fees, no payment for placement
of a vulnerable person without explicit legal advice, no using private family
posts to source clients, and no operator access to family demand. The moment
families suspect the family door exists to feed operators, both doors die.
Operator services are sold on operator value, in the operator door and on
the owned site — never in family or shared spaces.

## Time and moderation risk — honest hours

Estimates, not measurements; the 90-day test should log real hours.

| Stage | Estimate | What drives it |
|---|---|---|
| Prep before trial (rules, scripts, guidance, test script) | Muse drafts; Captain decisions in batches | Legal/insurance and name checks are the long poles, not the writing |
| Trial build and permission testing | Several focused days of build/test, inside a 14-day trial window | Two doors double the test matrix; do not start the trial until invites and content are ready |
| Quiet launch (25 operators, small family cohort) | **5–8 hours/week** total human time | Two application queues, pre-approval on stated days, one session rhythm, content |
| Active community (daily posts both doors, regular events) | **10–15 hours/week** | Caregiver Support and Stories are slow, human work; events need screening and hosting |
| Incident weeks | Unpredictable spikes | A safeguarding post, a privacy breach or a door conflict eats a day and cannot be batched |

Risks named plainly: pre-approval makes the community feel slow unless review
rhythm is stated and kept; the family door carries emotional weight the
operator room does not; one moderator is a single point of failure; and a
free community with paid operator services only pays if operators convert —
family goodwill is mission and distribution, not revenue, until a lawful
family offer exists. If hours crowd out EPR, the family door pauses intake
first. That order is decided now, not in a crisis.

## Automation — small, honest, human-gated

- **In Circle (documented):** individual invites carrying tags and access
  groups, onboarding welcome message/email and checklist, flag-all
  posts/comments, report thresholds, profanity/keyword filter as a net (not
  a moderator), moderation notifications.
- **Not assumed:** Circle Workflows/API automation. Secondary pricing
  readings place Workflows on Business and above, not Professional; treat
  them as unavailable until trial or checkout proves otherwise. No launch
  step may depend on them.
- **Outside Circle:** owned-site application forms that capture first and
  never fail closed on email, Brevo for business email per house rule
  (CASL-compliant, door-segmented, never cross-mailed), templates for
  approvals/rejections/fixed safeguarding replies, a weekly queue and hours
  summary prepared for Captain.
- **Never automated:** approving posts, judging identifying detail,
  safeguarding decisions, story consent, door conflicts, or replies to
  distressed people. Muse can draft and sort; a human decides and sends.

## Parallel with EPR

EPR's first paying customer comes first; the care platform pushes in the
background. In practice: this architecture, guidance drafts and the trial
test script can be prepared in parallel because they are cheap and reversible.
Starting the Circle trial, inviting members, or committing weekly moderation
hours cannot run ahead of EPR capacity and the gates below. One build slot at
a time; if the two compete for Captain's week, EPR wins and care intake waits.

## Launch gates

Nothing opens until each gate is cleared or Captain explicitly re-scopes it:

1. **Demand gate:** the approved 90-day test shape — 25 verified operators
   committed before opening the operator door; a defined small family cohort
   and its source, so the family door is not an echo or an unmoderated flood.
   Pass/kill measures restated for two doors, with real moderation hours logged.
2. **Name and domain:** business-name, domain and trademark checks. The V3
   name is a preview name only.
3. **Legal, insurance, privacy:** entity, terms, privacy notice, safeguarding
   duty advice, referral/navigation boundaries, insurance. No client records
   is a design rule, not a substitute for advice.
4. **Offer gate:** operator diagnostic price/scope decided; CareDocs pilot
   not sold and no deposit taken until records security clears.
5. **Platform gate:** Circle trial test script in `CIRCLE-MAP.md` passed with
   test accounts — door walls on every surface, pre-approval, DMs off, space
   count, export/deletion, billing terms confirmed at checkout.
6. **People gate:** named moderator cover for both doors and a step-back
   route; stated review rhythm Captain can actually keep beside EPR.
7. **Content gate:** Start Here, house rules, verified crisis routes and
   enough real guidance that neither door opens empty. No fake members,
   posts, counts, testimonials or filmed-video claims.
8. **Captain's go:** preview and exact member-facing text to Captain first,
   per standing rules, before anything is sent or published.

Nothing in this file was made live, signed up for, spent, sent or posted.
