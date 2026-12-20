# Circle map — V4 two doors (2026-12-15)

How `ARCHITECTURE.md` maps onto Circle Professional, what Circle's public
docs actually support, and what remains unproven until a trial. Design only:
no trial started, no account created, nothing spent.

Platform choice is inherited from the 2026-12-15 platform verdict: Circle
Professional is the test platform because its docs describe pre-approval of
posts and comments; Mighty was report-based on current docs. Do not start the
14-day trial until founding invites, content and this test script are ready.

## What Circle's public docs support (checked 2026-12-15)

| Capability | Documented position | Source |
|---|---|---|
| Space access: Open / Private / Secret | Open is visible to members (and visitors in a public community) and joinable voluntarily. Private: only members manually added, added via an access group, or granted access through an entry point. Secret: hidden from the sidebar for non-space members; only space members can see and access it | https://help.circle.so/p/basics/spaces/managing-space-access-and-visibility |
| Visitor visibility | Only for public communities; open/private spaces can be shown to logged-out visitors, secret spaces cannot | Same article |
| Public community | A setup option, and Circle's doc notes it is **unavailable on a trial plan** | https://help.circle.so/p/basics/community-access/set-up-a-public-community |
| Pre-approval | "Flag all new posts" and "Flag all new comments" automatically flag and hide member content until approved, except admins and moderators of that space/group. First-post/comment approval, moderate-after-rejection, and space-specific flagging also exist | https://help.circle.so/p/administration/moderation/manage-moderation-settings |
| Moderation plan level | Basic moderation on all plans; advanced moderation (profanity filter, reported, preemptive, space-specific) on Professional and above. Professional: up to 10 members assigned to moderate spaces/groups, per this doc | https://help.circle.so/p/administration/moderation/moderation-overview |
| Moderation coverage | Post/image spaces and event comments are in the moderation feature; live chat, chat spaces and direct messages are listed as **report** surfaces. Flagged members are restricted from chat, DMs and live sessions | Same article |
| Invites | Invite by email or import; an invite can assign tags, admin/moderation privileges, and free access to spaces/space groups via access groups | https://help.circle.so/p/audience/onboarding/send-an-invitation-to-add-a-member-to-your-community |
| Invite links | Generic and shareable — Circle warns anyone with the link can join. Links can apply tags and grant space access; default onboarding access also applies | https://help.circle.so/p/audience/onboarding/set-up-an-invitation-link |
| Onboarding | Custom invitation emails, sign-up form/profile fields, welcome message, onboarding access groups, new-member welcome space, welcome email, member checklist | https://help.circle.so/p/audience/onboarding/customizing-the-onboarding-experience |
| Direct messages | Admins can disable messaging for specific members; members can disable their own; admins can still DM a member. Messaging availability is described as manageable at community and account levels | https://help.circle.so/p/chat/dm/disable-direct-messages-for-your-account and https://help.circle.so/p/chat/dm/get-to-know-direct-messaging |
| Access groups in automation | Workflow actions include adding/removing members to access groups, with triggers such as joined community/space — but see plan caveat below | https://help.circle.so/p/workflows/workflow-setup/workflows-roadmap?locale=en |

## Unproven or secondary — trial must prove, design must not assume

- **20-space cap and what counts.** Professional at 20 spaces (3 admins,
  10 moderators, extra spaces reported at US$20/mo per 10) comes from
  secondary readings of Circle's pricing data, e.g.
  https://clientsandcontent.com/circle-pricing — not a quote. Unknown: whether
  courses, event spaces, member-directory spaces, chat or hidden spaces each
  count, and what a new community starts with by default. V4 holds space 20
  spare for exactly this.
- **Price and billing.** US$89/mo billed annually on Circle's pricing page per
  the platform verdict; US$99/mo month-to-month appears in pricing-page data
  readings but is not shown on the public page. Confirm monthly billing, tax,
  conversion, cancellation and add-ons at checkout before planning spend.
- **Workflows/API on Professional.** Secondary readings place Workflows and
  API on Business and above. V4 launch depends on neither.
- **Door-wall completeness.** Docs support secret spaces and access groups.
  They do not, in what was read, guarantee every surface: global feed, search,
  notifications, email digests, member directory, profile activity, mobile
  app, direct URLs, mentions, or event attendee lists. Each is a test below.
- **Host-only posting / comments off per space, member uploads off, live chat
  off, recording controls, time-limited guest access, queue filtering by
  space, staff MFA, data location, deletion and export completeness.** All
  intended in the architecture; none treated as proven here. Member CSV export
  was documented in secondary readings in the platform verdict — pull a real
  export in trial.
- **Course comments under pre-approval.** Not established in the docs read.
  Learn & Files therefore launches as a post space, not a course.
- **Community-wide DM off in one switch.** Docs clearly support per-member and
  member-chosen disabling and describe community-level management; the exact
  launch setting, and whether group DMs die with it, is a trial test. If DMs
  cannot be closed cleanly, that is a launch blocker to bring to Captain, not
  a detail to wave through.

## Community-level settings (intended)

| Setting | V4 position | Why |
|---|---|---|
| Community visibility | **Private** | Public guidance lives on the owned site; public setup also cannot be fully trialled, per Circle's doc |
| Public sign-up | Off | Doors are applied for on the owned site |
| Invite links | None public or shareable | Anyone with a link can join, per Circle |
| Default onboarding access group | **None** | A default could hand a new member the wrong door; access rides on the individual invite |
| Pre-approval | Flag all new posts + flag all new comments, community-wide at launch | Simplest safe setting; space-specific relaxation only later, with evidence |
| Reported moderation | On, low threshold; admin/mod report hides | Second net under pre-approval |
| Keyword/profanity filter | On, as a net for abuse, selling and contact-detail patterns | Never a substitute for review |
| Chat spaces | None created | Report-based, not pre-approved |
| Direct messages | Member DMs off; admin contact route stated | Report-based; also stops operator-to-family selling |
| Member directory | No global directory space at launch | Cross-door discovery risk; revisit only if trial proves door-scoped visibility |
| Gamification | Off or minimal | Points for posting about care is the wrong incentive |
| Paywalls in Circle | None at launch | Community is free; operator services sell on the owned site |

## Access groups, tags and space groups

Two access groups carry the walls; tags only label people.

| Access group | Spaces included | Given by |
|---|---|---|
| `FAMILY-CORE` | 1 Announcements, 2 Shared Events, 3–10 family spaces | Individual invite after family screening |
| `OPERATOR-CORE` | 1 Announcements, 2 Shared Events, 11–19 operator spaces | Individual invite after operator screening |
| *(none)* | Space 20 spare, unallocated | Host only until assigned |

- No member is ever in both core groups. Door switch = remove the old group,
  host review, then add the new one. Check group membership before every
  invite batch.
- Tags: operator tag visible on profiles if Circle's tag-visibility control
  works as documented, so operators are identified in shared settings; family
  tag hidden. Cohort/region tags only if they cannot identify a home or family.
- Space groups in the sidebar mirror the doors — Shared, Families & Loved
  Ones, Operators — with space-group visibility set so non-members of a group
  do not see it, where Circle offers that control. Circle's own examples warn
  that adding a member to a space group can grant all spaces in it, and
  recommend separate groups for secret spaces
  (https://help.circle.so/p/basics/community-access/examples-of-space-access-configuration-for-public-communities).
  Trial must confirm access groups, not sidebar grouping, are doing the work.

## Space-by-space map

Access key: **Private** = added members only, may still be listed;
**Secret** = hidden from non-space members. Both private doors use Secret so
the other door does not even see the room names. Shared spaces use Private
(both core groups added), never Open, so a future role or default cannot
wander in voluntarily.

| # | Space | Circle type (intended) | Access | Who is added | Posting / comments |
|---|---|---|---|---|---|
| 1 | Announcements | Post | Private | Both core groups | Host-only intended; flag-all covers it if not enforceable |
| 2 | Shared Events | Event | Private | Both core groups | Host-created events; questions pre-submitted off-platform or in pre-approved comments |
| 3 | Family Start Here | Post | Secret | `FAMILY-CORE` | Host-led; comments pre-approved |
| 4 | Ask for Guidance | Post | Secret | `FAMILY-CORE` | Members post; all pre-approved |
| 5 | Finding a Home | Post | Secret | `FAMILY-CORE` | Members post; all pre-approved; no named-home claims |
| 6 | Funding & Paperwork | Post | Secret | `FAMILY-CORE` | Members post; all pre-approved; no real documents |
| 7 | Caregiver Support | Post | Secret | `FAMILY-CORE` | Members post; all pre-approved, reviewed first |
| 8 | Stories (moderated) | Post | Secret | `FAMILY-CORE` | Host-published after consent and two-person check intended; flag-all is the backstop |
| 9 | Family Events & Live Q&A | Event | Secret | `FAMILY-CORE` | Host-created; screened questions; live chat off if possible |
| 10 | Watch | Post | Secret | `FAMILY-CORE` | Host-published intended; comments pre-approved |
| 11 | Operator Start Here | Post | Secret | `OPERATOR-CORE` | Host-led; comments pre-approved |
| 12 | Month-end & logs | Post | Secret | `OPERATOR-CORE` | Members post; all pre-approved |
| 13 | QAM & policy | Post | Secret | `OPERATOR-CORE` | Members post; all pre-approved |
| 14 | Inspection readiness | Post | Secret | `OPERATOR-CORE` | Members post; all pre-approved |
| 15 | People & training | Post | Secret | `OPERATOR-CORE` | Members post; all pre-approved |
| 16 | Money & property | Post | Secret | `OPERATOR-CORE` | Members post; all pre-approved |
| 17 | Paper to system | Post | Secret | `OPERATOR-CORE` | Members post; all pre-approved |
| 18 | Learn & Files | Post (not a course at launch) | Secret | `OPERATOR-CORE` | Host-published lessons and blank tools intended |
| 19 | Operator Events & Live | Event | Secret | `OPERATOR-CORE` | Host-created; no real records on screen |
| 20 | Spare | — | Secret / uncreated | Nobody | Held for space-count surprises or first proven need |

Public/private summary: **nothing in Circle is public at launch.** Public =
owned website guidance, door pages and services pages. Shared = spaces 1–2,
members of either door. Private family = 3–10. Private operator = 11–19.
A family item reaches operators only as a separately consented, re-moderated
shared/public version, published by the host.

Event caution: Circle lists event comments inside moderation and live chat as
a report surface. Until trial proves pre-approval on event comments and a way
to close live chat, Q&A questions are collected before the event (owned form
or pre-approved post) and read by the host. Attendee-list visibility across
doors in Shared Events is a test item; families are told before they RSVP what
other members can see.

## Trial test script — pass before any real invite

Use test accounts only: visitor/logged out, family test member, operator test
member, removed member, moderator, admin. Plant unique canary words in each
door (e.g. one nonsense word per private space) and hunt for them from the
wrong door.

1. **Walls:** sidebar, space lists, global/home feed, search (canary words,
   space names, member names), direct URLs copied from the other door,
   notifications, email digest, mobile app, profile pages and profile
   activity, mentions, member lists, event attendee lists. Family test member
   must find no operator private trace, and the reverse.
2. **Pre-approval:** member post and comment in every space type used (post,
   event comments, Watch, Learn & Files) stay hidden until approved; rejected
   content stays gone; moderator/admin exemption confirmed and noted.
3. **DMs and chat:** member-to-member and group DMs actually off, including
   cross-door; admin contact route works; no chat space exists by default.
4. **Live/events:** live chat can be closed or the event runs without it;
   recording notice/controls; RSVP visibility; guest access can be ended.
5. **Onboarding:** individual invite lands in the correct door only, with the
   correct tag and welcome space; no default access leaks in; a forwarded
   invite cannot be reused by another person (test, do not assume).
6. **Space count and plan:** what the 19 spaces count as, what defaults were
   created, admins/moderators/storage/live limits, Workflows/API availability,
   monthly vs annual billing, tax and cancellation at checkout.
7. **Controls:** host-only posting, comments off, member uploads off, queue
   filtering by space, staff MFA, moderator scoping to one door, removal
   taking effect everywhere the same day.
8. **Data:** member CSV export pulled and inspected, content export or master-copy routine proven, member deletion tested, data location and processor
   terms read for the privacy notice.
9. **Failure rule:** any cross-door leak, uncloseable DM/chat surface, or
   pre-approval gap stops the launch and goes to Captain with options
   (reconfigure, plan change, or platform rethink). No quiet workaround.

Record results with screenshots and dates in the goal workspace. A setting
existing in a menu is not proof; the test member's screen is.

## Cost shape, honestly

Professional is US$89/mo billed annually per Circle's pricing page as read in
the platform verdict — roughly a year committed, USD, taxes extra. The
reported US$99/mo monthly figure and US$20/mo per 10 extra spaces are
secondary pricing-data readings, unconfirmed until checkout. V4 is designed
to fit 20 spaces and avoid Business-tier automation so the test does not
quietly become a bigger plan. If trial proves the doors need Business, extra
spaces or paid add-ons, that is a Captain decision with the real number, not
an upgrade by drift.

Nothing was signed up for, spent, sent or posted in this mapping.
