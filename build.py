#!/usr/bin/env python3
"""V4 community preview: one community, two doors (families + operators).
Built on the Captain-approved V3 social-app design; architecture in
ARCHITECTURE.md / CIRCLE-MAP.md, family guides in content/. Operator lessons
still extracted from ../v2. Rebuild: python3 build.py (style.css hand-kept)."""
import pathlib, re, calendar, html, sys
BASE = pathlib.Path(__file__).resolve().parent
SITE = BASE/"site"; V2 = BASE/"content"/"lessons"  # V5: lesson prose vendored into this repo (was a sibling v2 folder, lost in the repo split)
SITE.mkdir(parents=True, exist_ok=True)

# ================= V6: launch build mode + form endpoint =================
# Preview build (default):  python3 build.py           -> site/        (noindex, on-device preview forms)
# Launch build:             python3 build.py --launch  -> launch-site/ (indexable public layer, SEO applied)
# Captain approved editing/running this repo's code on Dec 21, 2026: "Go ahead — edit and run the site repo code".
LAUNCH = "--launch" in sys.argv
OUT = BASE/"launch-site" if LAUNCH else SITE
OUT.mkdir(parents=True, exist_ok=True)
# FORM WIRING (launch build only): forms POST to this same-origin route, served by
# the launch build's _worker.js (launch-assets/_worker.js, copied into launch-site/
# at launch finalisation). The worker is INERT without its Brevo secrets: it answers
# 503 and the form keeps its honest on-device save + "not received yet" message, so
# a submission is never silently lost. Wiring = setting the worker's secrets at
# launch (LAUNCH-FLIP.md), not editing this constant. Preview builds never inject it.
FORM_ENDPOINT = "/api/apply"
# PLACEHOLDER canonical base — swap to the real custom domain at launch, in this one place.
CANON_BASE = "https://ontario-supported-living-preview.pages.dev"
CONF_H = "Saved on this device — applications open at launch" if LAUNCH else "Saved on this device — preview only"
CONF_P = ("Applications are not being received yet: the form endpoint is not connected, so nothing was sent. "
          "Your answers were saved only in this browser so they are not lost — download a copy below. "
          "When applications open, this same form will send.") if LAUNCH else (
          "This form works as a preview: your answers were saved only in this browser (localStorage). "
          "Nothing was transmitted, no account was created, and applications open for real at launch.")

def find_attr(*parts):
    """Build a data-find search-index attribute. The data tables carry HTML
    entities (&amp;) in titles because the same strings render as HTML;
    decode first, then escape once. Escaping the raw string produced
    &amp;amp; in the index (V8 leftover, fixed V8.1 at the source)."""
    return ' data-find="' + html.escape(html.unescape(" ".join(parts)), quote=True) + '"'

I = {  # simple stroke icons (24 viewBox)
 "home":'<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6h5v6"/>',
 "feed":'<rect x="3" y="3" width="18" height="18" rx="5"/><path d="M3 9h18M9 21V9"/>',
 "users":'<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.4 3.4-5 6.5-5s5.7 1.6 6.5 5"/><circle cx="17.5" cy="9" r="2.6"/><path d="M16 15.2c2.7.2 4.7 1.7 5.5 4.8"/>',
 "play":'<path d="M7 4.5v15l13-7.5z"/>',
 "video":'<rect x="2.5" y="5" width="19" height="14" rx="4"/><path d="m10 9.5 5 2.5-5 2.5z"/>',
 "cal":'<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/>',
 "folder":'<path d="M3 7a2 2 0 0 1 2-2h4l2 2.5h8A2 2 0 0 1 21 9.5V18a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
 "brief":'<rect x="3" y="7.5" width="18" height="12.5" rx="3"/><path d="M9 7.5V6a3 3 0 0 1 3-3h0a3 3 0 0 1 3 3v1.5M3 13h18"/>',
 "search":'<circle cx="11" cy="11" r="7"/><path d="m20.5 20.5-4.6-4.6"/>',
 "bell":'<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.5 3h-15z"/><path d="M10 21a2.2 2.2 0 0 0 4 0"/>',
 "msg":'<path d="M21 12a8 8 0 0 1-8 8H4l2.2-3.2A8 8 0 1 1 21 12z"/>',
 "heart":'<path d="M12 20.5S3.5 15.4 3.5 9.6A4.8 4.8 0 0 1 12 6.4a4.8 4.8 0 0 1 8.5 3.2c0 5.8-8.5 10.9-8.5 10.9z"/>',
 "comment":'<path d="M21 11.5a8.5 8.5 0 0 1-12.4 7.5L3 21l2-5.6A8.5 8.5 0 1 1 21 11.5z"/>',
 "share":'<path d="M13 5.5 20 12l-7 6.5v-4C7 14.5 4.5 16 3 19c0-7 3.5-11 10-11.5z"/>',
 "save":'<path d="M6 3.5h12V21l-6-4.2L6 21z"/>',
 "lock":'<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>',
 "pin":'<path d="M9 3.5h6l-1 7 3.5 3.5H6.5L10 10.5z"/><path d="M12 14v7"/>',
 "dots":'<circle cx="5" cy="12" r="1.4"/><circle cx="12" cy="12" r="1.4"/><circle cx="19" cy="12" r="1.4"/>',
 "check":'<path d="m4.5 12.5 5 5 10-11"/>',
 "chev":'<path d="m9 5 7 7-7 7"/>',
 "plus":'<path d="M12 5v14M5 12h14"/>',
 "book":'<path d="M5 3.5h13A1.5 1.5 0 0 1 19.5 5v15.5H6.5A2.5 2.5 0 0 1 4 18V5A1.5 1.5 0 0 1 5 3.5z"/><path d="M4 18a2.5 2.5 0 0 1 2.5-2.5h13"/>',
 "file":'<path d="M6 2.5h8L19 7.5v14H6z"/><path d="M14 2.5v5h5M9 13h6M9 17h6"/>',
 "dl":'<path d="M12 3.5v11m0 0 4.5-4.5M12 14.5 7.5 10"/><path d="M4 19.5h16"/>',
 "shield":'<path d="M12 3 5 5.5v6c0 4.5 3 7.8 7 9.5 4-1.7 7-5 7-9.5v-6z"/><path d="m9 11.5 2.2 2.2L15.5 9.5"/>',
 "poll":'<path d="M5 20V10M12 20V4M19 20v-8"/>',
 "img":'<rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="9" cy="10" r="2"/><path d="m4 18 5-5 3.5 3.5L16 13l4 4"/>',
 "live":'<circle cx="12" cy="12" r="3"/><path d="M6.5 6.5a8 8 0 0 0 0 11M17.5 6.5a8 8 0 0 1 0 11M4 4a12 12 0 0 0 0 16M20 4a12 12 0 0 1 0 16"/>',
 "clock":'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
 "pinloc":'<path d="M12 21s-7-5.6-7-11a7 7 0 0 1 14 0c0 5.4-7 11-7 11z"/><circle cx="12" cy="10" r="2.6"/>',
 "eye":'<path d="M2.5 12S6 5 12 5s9.5 7 9.5 7-3.5 7-9.5 7-9.5-7-9.5-7z"/><circle cx="12" cy="12" r="3"/>',
 "compass":'<circle cx="12" cy="12" r="9.5"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>',
 "thumb":'<path d="M7 21V10H4v11zM7 10l4.5-7c2 0 3 1.2 2.7 3.2L13.5 10H20l-1.2 9a2 2 0 0 1-2 2H7"/>',
 "menu":'<path d="M4 7h16M4 12h16M4 17h16"/>',
}
def ic(n, cls=""):
    f = ' fill' if n in ("play",) else ''
    return f'<svg class="ic {cls}{f}" viewBox="0 0 24 24" aria-hidden="true">{I[n]}</svg>'

# --- polished interface artwork (no real home/person/record; labelled in UI) ---
# Direction: the product itself, drawn the way Circle/Linear draw covers --
# gradient mesh, fine dot grid, glass interface panels, real topic structure
# (rule layers, clocks, checklist, live stage). No clip-art figures, no fake
# people, counts, photography or filmed video.
import itertools as _it
_UID=_it.count(1)
PAL={"desk":("#241a4d","#241a4d","#7c3aed","#22d3ee","#f59e0b"),
 "clock":("#0a2e29","#0a2e29","#0d9488","#5eead4","#fbbf24"),
 "binder":("#33102a","#33102a","#db2777","#fb7185","#fbbf24"),
 "phone":("#201423","#201423","#e94f2a","#fb923c","#7c3aed"),
 "table":("#101f42","#101f42","#2563eb","#38bdf8","#34d399"),
 "door":("#2e1c07","#2e1c07","#d97706","#fbbf24","#0d9488")}
def _bg(kind,w,h):
    u=next(_UID); a,b,c,d,e=PAL[kind]
    return u,f"""<defs>
    <linearGradient id="g{u}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset=".55" stop-color="{b}"/><stop offset="1" stop-color="{a}"/></linearGradient>
    <radialGradient id="r{u}"><stop offset="0" stop-color="{c}" stop-opacity=".22"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>
    <radialGradient id="q{u}"><stop offset="0" stop-color="{d}" stop-opacity=".14"/><stop offset="1" stop-color="{d}" stop-opacity="0"/></radialGradient>
    <pattern id="d{u}" width="34" height="34" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.6" fill="#ffffff" opacity=".16"/></pattern>
    <linearGradient id="s{u}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e9e7f2"/></linearGradient>
    <filter id="b{u}" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="18"/></filter></defs>
    <rect width="{w}" height="{h}" fill="url(#g{u})"/>
    <circle cx="{w*.86}" cy="{h*.08}" r="{max(w,h)*.46}" fill="url(#r{u})"/>
    <circle cx="{w*.05}" cy="{h*.98}" r="{max(w,h)*.38}" fill="url(#q{u})"/>
    <rect width="{w}" height="{h}" fill="url(#d{u})"/>
    <path d="M0 {h*.78} C {w*.3} {h*.58}, {w*.55} {h*1.02}, {w} {h*.66} L{w} {h} L0 {h} Z" fill="#000000" opacity=".18"/>"""
def _panel(u,x,y,w,h,r=26):
    return (f'<rect x="{x+8}" y="{y+18}" width="{w}" height="{h}" rx="{r}" fill="#05030d" opacity=".42" filter="url(#b{u})"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#s{u})"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="none" stroke="#ffffff" stroke-opacity=".7"/>')
def _bar(x,y,w,h=11,c="#c9c5d6",o=1): return f'<rect x="{x}" y="{y}" width="{max(0,w)}" height="{h}" rx="{h/2}" fill="{c}" opacity="{o}"/>'
def _check(cx,cy,r,c):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/><path d="M{cx-r*.45} {cy} l{r*.32} {r*.34} l{r*.62} -{r*.68}" stroke="#fff" stroke-width="{max(2.4,r*.18)}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
def _txt(x,y,t,size=17,c="#17131f",w=800,ls=1.6,anchor="start"):
    return f'<text x="{x}" y="{y}" font-family="-apple-system,Segoe UI,Inter,Noto Sans,Arial,sans-serif" font-size="{size}" font-weight="{w}" letter-spacing="{ls}" fill="{c}" text-anchor="{anchor}">{t}</text>'
def _glyph(name,cx,cy,scale,c="#fff",sw=1.9):
    return f'<g transform="translate({cx-12*scale} {cy-12*scale}) scale({scale})" stroke="{c}" stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round">{I[name]}</g>'

# --- V6 photography: real Pexels photographs (selection + credits: production pack PHOTO-CREDITS.md).
# Photos are editorial illustration only — never presented as our members, homes or records.
PHOTO = {  # kind -> (file, alt, credit)
 "hero": ("hero-toronto-street.jpg","A leafy Toronto residential street of classic brick houses in fall colour","Irina Yankovaya via Pexels"),
 "desk": ("lesson-month-end.jpg","Hands sorting paperwork on an organised desk","Ron Lach via Pexels"),
 "binder": ("lesson-qam.jpg","Binders, papers and stationery on a tidy desk","Mikhail Nilov via Pexels"),
 "phone": ("guide-odsp.jpg","Hands managing paperwork on a desk, close view","kaboompics via Pexels"),
 "snow-shovel": ("snow-shovel.jpg","A man clearing snow with a snowblower outside a Toronto-area home at dusk","Anurag Jamwal via Pexels"),
 "snow-walk": ("snow-walk.jpg","A person in a yellow jacket walking a snowy Toronto sidewalk in winter","Deep B. via Pexels"),
 "snow-house": ("snow-house.jpg","A snow-covered house on a Toronto residential street","Anurag Jamwal via Pexels"),
 "garden-hands": ("garden-hands.jpg","Older hands working in a garden, seen in partial profile","Greta Hoffman via Pexels"),
 "main-street": ("main-street.jpg","Storefronts along King Street in London, Ontario","Scott Webb via Pexels"),
 "ottawa-street": ("ottawa-street.jpg","A busy downtown Ottawa street with pedestrians crossing","Josh Eleazar via Pexels"),
 "hamilton-street": ("hamilton-street.jpg","A residential street in Hamilton, Ontario","Armando Ascorve Morales via Pexels"),
 "winter-couple": ("winter-couple.jpg","An older couple walking together on a wet Toronto sidewalk","Edward Lizada via Pexels"),
 "bills-couple": ("bills-couple.jpg","A couple at a kitchen table going over household bills with a calculator","Mikhail Nilov via Pexels"),
 "desk-papers": ("desk-papers.jpg","Paperwork, a calculator and pens spread across a working desk, seen from above","Skylar Kang via Pexels"),
 "table": ("services-box.jpg","Hands arranging papers and notebooks into a box","cottonbro studio via Pexels"),
 "joinop": ("directory-toronto.jpg","A red streetcar passing Victorian-style buildings in Toronto","Scott Webb via Pexels"),
 "joinfam": ("guide-start-here.jpg","A Toronto residential street lined with older homes and leafless trees","Jill Evans via Pexels"),
 "families": ("door-families.jpg","A two-storey brick house among winter shrubs on a snowy day","Ozge Alpaslan via Pexels"),
 "operators": ("door-operators.jpg","A historic brick house behind a small wooden fence and front garden in Toronto","Jhonatan C Cely via Pexels"),
 "door": ("door-operators.jpg","A historic brick house behind a small wooden fence and front garden in Toronto","Jhonatan C Cely via Pexels"),
}
def _img(file, alt, w, h, eager=False):
    load = ' fetchpriority="high"' if eager else ' loading="lazy"'
    if eager: src = f"img/{file}"
    elif w <= 540: src = f"img/th/{file}"   # V9: 480w variants for thumbs
    elif w <= 760 or h >= 600: src = f"img/md/{file}"   # V9.1: 800w variants for rails + post media
    else: src = f"img/{file}"
    return f'<img class="ph" src="{src}" alt="{alt}" width="{w}" height="{h}" style="aspect-ratio:{w}/{h}"{load}>'
def _typo(big, small, w, h):
    return f'<div class="typocover" style="aspect-ratio:{w}/{h}" role="img" aria-label="{small}"><span class="tb">{big}</span><span class="ts">{small}</span></div>'

def houses_svg(w=1200,h=420,img="hero",**kw):
    f,a,c = PHOTO[img]
    return _img(f,a,w,h,eager=True)

def scene(kind,w=1200,h=675):
    if kind=="clock":
        return _typo("1 hr · 24 hrs","Serious Occurrence clocks, in general terms",w,h)
    f,a,c = PHOTO.get(kind, PHOTO["desk"])
    return _img(f,a,w,h)

THUMBS={"month-end":("desk",),"qam":("binder",),"inspection":("door",),"people":("table",),"money":("phone",),"paper":("phone",),"announce":("table",),"start":("door",)}
def gthumb(kind): return ""  # V6: thumbnails removed — lists are text rows

SPACES=[
 ("month-end","Month-end &amp; logs","desk","Close routines, chase lists, shift-end writing, and where a missing entry first becomes visible."),
 ("qam","QAM &amp; policy","binder","Quality Assurance Measures (QAM): whose rule is it — regulation, contract, policy or habit — and where does the proof live?"),
 ("inspection","Inspection readiness","door","File order and findability, without dressing anything up for the visit."),
 ("people","People &amp; training","table","Expiry systems and staff-file order. Systems only; no personnel detail."),
 ("money","Money &amp; property","phone","Paperwork systems for funds and belongings. No financial or medication advice."),
 ("paper","Paper to system","clock","Honest talk about binders, spreadsheets and software staff actually use."),
]
ARTICLES=[
 ("article-month-end.html","Month-end, honestly","A close you can time, count and fix — without sharing a single record.","Month-end","7 min read","desk"),
 ("article-qam-log.html","Adult QAM does not prescribe your daily log","Four layers sit on every form you use. Only one of them is the regulation.","Law · Funder · Policy","8 min read","binder"),
 ("article-clocks.html","Serious Occurrence clocks, in general terms","One hour and twenty-four hours are not paperwork deadlines. They are rehearsal problems.","Readiness","7 min read","clock"),
]
NAME="Ontario Supported Living"

NAV=[("operators.html","Feed","home","vio","feed"),("watch.html","Lessons","book","coral","watch"),
 ("spaces.html","Spaces","users","teal","spaces"),("education.html","Learn","book","pink","learn"),
 ("events.html","Events &amp; live","cal","amber","events"),("resources.html","Files &amp; tools","folder","blue","files"),
 ("members.html","Membership","users","vio","members"),("services.html","Services","brief","dark","services"),
 ("search.html","Discover","compass","grey","search")]
# --- V4 two doors: families + operators -----------------------------------
# Permission walls, not labels (ARCHITECTURE.md): each door's sidebar, search
# and notifications show only its own spaces plus the two shared, host-led
# spaces. The preview switcher in the top strip is for judging the preview;
# a real member holds one private door only.
def fam_scene(label, kind="desk", w=1200, h=675, steps=()):
    """V6: real photography matched on the label (ordered substring rules, most
    specific first); typographic cover where no honest photo fits."""
    lab = label.strip().lower()
    if "rights" in lab:
        return _typo("Know the floor","Rights, complaints, and where to go next",w,h)
    for sub, f, a in FAM_KEYS:
        if sub in lab:
            return _img(f, a, w, h)
    if kind == "clock":
        return _typo("In order","First things first, in plain language",w,h)
    f, a, c = PHOTO.get(kind, PHOTO["desk"])
    return _img(f, a, w, h)

# Ordered: first substring match on the lowercased label wins.
FAM_KEYS = [
 ("passport", "guide-passport.jpg", "Files, a calculator and a plant on a neatly arranged desk"),
 ("odsp", "guide-odsp.jpg", "Hands managing paperwork in close view, folders and forms on a desk"),
 ("start here", "guide-start-here.jpg", "A Toronto residential street lined with older homes and leafless trees"),
 ("families", "door-families.jpg", "A two-storey brick house among winter shrubs on a snowy day"),
 ("finding", "guide-finding-home.jpg", "A red-brick Victorian-style house framed by greenery under a blue sky"),
 ("transition", "guide-transition.jpg", "A neighbourhood path leading toward houses after rainfall in Toronto"),
 ("turning", "guide-transition.jpg", "A neighbourhood path leading toward houses after rainfall in Toronto"),
 ("caregiver", "guide-caregiver.jpg", "White hydrangeas in the front garden of a classic Toronto house"),
 ("care", "garden-hands.jpg", "Older hands working in a garden, seen in partial profile"),
 ("checklist", "tools-folders.jpg", "Colourful folders and a pen arranged on a wooden table"),
 ("local", "directory-toronto.jpg", "A red streetcar passing Victorian-style buildings in Toronto"),
 ("stories", "services-box.jpg", "Hands arranging papers and notebooks into a box"),
 ("q&a", "door-families.jpg", "A two-storey brick house among winter shrubs on a snowy day"),
 ("funding", "guide-passport.jpg", "Files, a calculator and a plant on a neatly arranged desk"),
 ("guidance", "hero-toronto-street.jpg", "A leafy Toronto residential street of classic brick houses in fall colour"),
 ("home", "guide-finding-home.jpg", "A red-brick Victorian-style house framed by greenery under a blue sky"),
]
def fthumb(label,kind): return ""  # V6: thumbnails removed — lists are text rows

# V13: per-guide cover overrides — the label-matching in fam_scene put the same
# photograph on most guide heroes. Each guide gets its own frame; covers stay
# illustrative, never a real person, home or record.
GUIDE_COVER={
 "guide-passport.html": ("desk-papers.jpg","Paperwork, a calculator and pens spread across a working desk, seen from above"),
 "guide-odsp.html": ("guide-odsp.jpg","Hands managing paperwork in close view, folders and forms on a desk"),
 "guide-aging-home.html": ("winter-couple.jpg","An older couple walking together on a wet Toronto sidewalk"),
 "guide-respite-seniors.html": ("garden-hands.jpg","Older hands working in a garden, seen in partial profile"),
 "guide-home-safety.html": ("snow-walk.jpg","A person in a yellow jacket walking a snowy Toronto sidewalk in winter"),
 "guide-caregiver-90-days.html": ("bills-couple.jpg","A couple at a kitchen table going over household bills with a calculator"),
 "guide-power-of-attorney.html": ("tools-folders.jpg","Colourful folders and a pen arranged on a wooden table"),
 "guide-rights.html": ("ottawa-street.jpg","A busy downtown Ottawa street with pedestrians crossing"),
 "guide-leaving-hospital.html": ("hamilton-street.jpg","A residential street in Hamilton, Ontario"),
 "guide-retirement-vs-ltc.html": ("main-street.jpg","Storefronts along King Street in London, Ontario"),
 "guide-dementia-home.html": ("guide-caregiver.jpg","A house behind white hydrangea bushes in summer"),
 "guide-end-of-life.html": ("snow-house.jpg","A snow-covered house on a Toronto residential street"),
 "guide-driving-after-80.html": ("snow-walk.jpg","A person in a yellow jacket walking a snowy Toronto sidewalk in winter"),
 "guide-paying-home-care.html": ("bills-couple.jpg","A couple at a kitchen table going over household bills with a calculator"),
 "guide-legal-help.html": ("ottawa-street.jpg","A busy downtown Ottawa street with pedestrians crossing"),
}
def guide_cover(fname,t,k,steps=()):
    ov=GUIDE_COVER.get(fname)
    if ov: return _img(ov[0],ov[1],1200,560)
    return fam_scene(t,k,w=1200,h=560,steps=steps)

GUIDES=[
 ("guide-start-here.html","01-start-here-developmental-services-dso.md","Start here: finding developmental services in Ontario","Developmental Services Ontario (DSO) is the door — eligibility, the three proofs, the assessor meetings, and what applying does and does not promise.","Start here","desk",("DSO is the door","Three kinds of proof","Assessor meetings","Stay in touch")),
 ("guide-passport.html","02-passport-and-funding.md","Passport funding, in plain language","A reimbursement program: amounts as ontario.ca printed them, what it can pay for, and the paperwork rhythm.","Funding","clock",("Eligibility first","Spending plan","Receipts, weekly","Claim on time")),
 ("guide-odsp.html","03-odsp-basics.md","ODSP basics for families","The Ontario Disability Support Program (ODSP), in plain language. The monthly income system, separate from DSO and Passport — who can qualify, and what to report.","Funding","binder",("Apply early","Report everything","Prescribed classes","Keep copies")),
 ("guide-finding-home.html","04-finding-choosing-a-group-home.md","Finding and choosing a group home — and the questions to ask","The options Ontario names, funded versus private oversight, and what to look for on a visit.","Finding a home","door",("Know the options","Funded or private?","Visit twice","Ask in writing")),
 ("guide-rights.html","05-rights-complaints-serious-occurrence.md","Rights, complaints, and Serious Occurrences — the family view","Speaking up is built into the rules: complaints policies, notification, and where to go next.","Rights","table",("Know the floor","Use the process","Keep dated facts","Escalate if needed")),
 ("guide-transition.html","06-transition-youth-to-adult-aging-parents.md","Turning 18, and planning as parents age","Start at 16, not 18 — and write the plan down while there is time to argue about it kindly.","Transitions","phone",("Apply at 16","One folder","Six months before 18","Plan as you age")),
 ("guide-caregiver.html","07-caregiver-support-and-burnout.md","Caregiver support: getting help before you break","Real Ontario doors for the person doing the caring — respite, helplines, and your own health.","Caregivers","binder",("You count too","Helpline, 24/7","Respite is real","Your own doctor")),
]
# V10 (Issue #1 Phase 1): seniors guides — a separate list so the "seven guides"
# counts in the family door are untouched. Rendered in the V10 block below.
AGING_GUIDES=[
 ("guide-aging-home.html","12-aging-in-place-at-home.md","Aging in place at home in Ontario: the doors, in order","Ontario Health atHome first, then community supports, equipment, changes to the home, and the money underneath — each door named, with its official source.","Aging in place","home",("Assess first","Equipment before buying","Apply before renovating","Stay connected")),
 ("guide-respite-seniors.html","13-respite-and-breaks-caring-for-a-senior.md","Respite and breaks when you care for a senior in Ontario","Planned, regular relief is part of the care plan. Respite and adult day programs, the Caregiver Helpline, peer support, and the tax credit that recognises the caring.","Caregivers","binder",("Breaks are care","Start small","Write the routine","File your taxes")),
 ("guide-home-safety.html","14-making-a-home-safer.md","Making a home safer for aging in place in Ontario","Most falls that put a senior in hospital happen at home, and most falls are preventable. Room by room, the body side of the work, and the Ontario programs that help pay for the bigger changes.","Home safety","home",("Bathroom first","Light and rails","Stronger legs","Apply before work")),
 ("guide-caregiver-90-days.html","15-caregiver-first-90-days.md","A caregiver's first 90 days in Ontario","Nobody plans to become a caregiver. The load-bearing things, in order: one assessment, one helpline, the work and money questions, the paperwork conversation, and the first break — booked.","Caregivers","binder",("Assess first","Helpline saved","Work and money","Book the break")),
 ("guide-leaving-hospital.html","16-leaving-hospital.md","Leaving hospital in Ontario: discharge, home care, and what happens next","Discharge planning, the atHome coordinator in hospital, what alternate level of care (ALC) means, convalescent and short-stay options, and what official sources say about charges and refusing a bed offer.","Hospital & discharge","phone",("Plan in writing","Home First","Short stays exist","Know the charges"),"2026-12-22"),
 ("guide-retirement-vs-ltc.html","17-retirement-home-vs-long-term-care.md","Retirement home or long-term care in Ontario: how they actually differ","Different laws, different regulators, different money: Retirement Homes Regulatory Authority (RHRA)-licensed rental housing with care you buy, versus funded 24-hour nursing care you reach only through Ontario Health atHome.","Choosing care","door",("Different laws","Different money","Apply differently","Check the licence"),"2026-12-22"),
 ("guide-power-of-attorney.html","18-power-of-attorney-and-sdm.md","Powers of attorney and substitute decision-makers in Ontario","The two documents — continuing for property, and for personal care — and when each starts working. Plus the free official kit, what capable means, the ranked list the law uses when there is no document, and the Public Guardian and Trustee as backstop.","Paperwork & decisions","binder",("Two documents","Free kit exists","Ranked list","Backstop named"),"2026-12-22"),
 ("guide-driving-after-80.html","19-driving-after-80.md","Driving after 80 in Ontario: the renewal, the medical review, and the family conversation","Renewal every two years from 80 — the education video, vision test and screening exercise — plus mandatory medical reporting, how a medical review actually runs, and the one official move families have.","Driving & mobility","phone",("Every two years","Video, not a class","Doctors must report","One official move"),"2026-12-22"),
("guide-dementia-home.html","20-dementia-care-at-home.md","Dementia care at home in Ontario: safety, wandering, and getting help","The Alzheimer Society of Ontario on making a home safer, on walking about and getting lost, and on behaviour as communication. Plus the atHome assessment, respite, and the point where home may no longer be enough.","Dementia at home","home",("Safety first","Plan for wandering","Behaviour is communication","Assessment opens doors"),"2026-12-22"),
("guide-end-of-life.html","21-end-of-life-and-palliative.md","End of life and palliative care in Ontario: the supports, in order","What palliative care is and how to reach it through Ontario Health atHome, hospice residences and the Hospice Palliative Care Ontario (HPCO) directory. Plus Employment Insurance (EI) compassionate care benefits, what Ontario's official page says about medical assistance in dying, and where bereavement support lives.","End of life","phone",("Palliative care first","One phone call in","Hospice is a place","Support after a death"),"2026-12-22"),
("guide-paying-home-care.html","22-paying-for-home-care.md","Paying for home care in Ontario: what the province pays for, what it doesn't, and what private care really involves","The money questions behind home care: what the province pays for if you qualify, the co-payments that can still apply, family-managed care, what OHIP does not pay for at home, and claiming attendant care at tax time. No official source publishes private-pay rates — the guide says so instead of quoting one.","Money & care","clock",("Assess first","Co-payments exist","No official rate","Keep receipts"),"2026-12-22"),
("guide-legal-help.html","23-legal-help-tenant-rights.md","Free legal help and tenant rights in Ontario care homes and retirement homes","A person in a care home is a tenant in law. The Landlord and Tenant Board's care-home rules, the RHRA/LTB split for retirement homes, and the free legal clinics — Legal Aid Ontario, ACE, ACTO and ARCH — with their phone numbers. General information, not legal advice.","Rights & legal help","table",("Tenant in law","90 days' notice","Two regulators","Free clinics"),"2026-12-22"),
]
def aging_guide_rows(cat_attr=False):
    r=""
    for n,g in enumerate(AGING_GUIDES,1):
        h,src,t,d,cat,k,steps = g[:7]
        chk = g[7] if len(g)>7 else "2026-12-21"
        a=find_attr(t,d,cat) if cat_attr else ""
        r+=f'''<a class="row"{a} href="{h}">{fthumb(cat,k)}<span class="grow"><b class="t">{n}. {t}</b><p>{d}</p>
        <p class="rowmeta"><span class="cat">{cat}</span><span>Free · public</span><span class="srcnote">Checked {chk} · official sources</span></p></span>
        <span class="chev">{ic("chev")}</span></a>'''
    return r
FAM_SPACES=[
 ("family-start.html","Start Here","desk","Start here","Welcome, house rules, crisis routes, how to ask safely, and the guidance index."),
 ("family-ask.html","Ask for Guidance","phone","Ask safely","General questions about the system, choices and next steps. Reviewed before anything appears."),
 ("family-finding.html","Finding a Home","door","Finding a home","How the process works and what to look for on a visit. No listings, no named homes."),
 ("family-funding.html","Funding &amp; Paperwork","clock","Funding","Passport, ODSP and paperwork order, in plain language. Blank checklists only."),
 ("family-support.html","Caregiver Support","binder","Caregivers","Peer support for the strain of caring and waiting. Not counselling, not crisis care."),
 ("family-stories.html","Stories","table","Stories","Opt-in stories, edited with the author first. Non-identifying, or it does not run."),
 ("family-events.html","Events &amp; Live Q&amp;A","table","Live Q&A","Family-only sessions with questions submitted and screened beforehand."),
 ("family-watch.html","Lessons","phone","Lessons","Written explainers for families — read them now. No video is claimed."),
]
CRISIS_ROWS=[("Immediate danger","Call 9-1-1."),
 ("Thinking about suicide, or worried about someone","Call or text 9-8-8 — Canada's Suicide Crisis Helpline, 24/7, bilingual."),
 ("Health advice, not an emergency","Health811 — dial 8-1-1, 24/7."),
 ("Local community and social services","Dial 2-1-1."),
 ("Ontario Health atHome","1-833-515-1234."),
 ("Ontario Caregiver Helpline","1-833-416-2273, 24/7 — information and referrals, not a crisis or counselling line.")]
def crisis_block(compact=False):
    rows="".join(f'<p><b>{t}:</b> {d}</p>' for t,d in (CRISIS_ROWS[:3] if compact else CRISIS_ROWS))
    return f'''<div class="crisis"><p class="ct">{ic("shield","sm")} Need help right now?</p>{rows}
    <p class="cf">This community is not monitored around the clock and cannot send help. <a href="help.html"><b>All help &amp; crisis routes</b></a></p></div>'''

# V15 French phase 1: the crisis block in French. Service names are the
# OFFICIAL French names, read on the services' own French pages on
# 2026-12-22 (register, V15 section): Santé à domicile Ontario (not
# "Santé Ontario à domicile"), 9-8-8 : Ligne d'aide en cas de crise de
# suicide, Santé811, ligne d'aide aux personnes aidantes de l'Ontario.
CRISIS_ROWS_FR=[("Danger immédiat","Composez le 9-1-1."),
 ("Vous pensez au suicide, ou vous vous inquiétez pour quelqu'un","Appelez ou textez le 9-8-8 — la Ligne d'aide en cas de crise de suicide du Canada, 24 heures sur 24, 7 jours sur 7, en français et en anglais."),
 ("Conseils de santé, sans urgence","Santé811 — composez le 8-1-1, 24 heures sur 24."),
 ("Services communautaires et sociaux près de chez vous","Composez le 2-1-1."),
 ("Santé à domicile Ontario","1-833-515-1234."),
 ("Ligne d'aide aux personnes aidantes de l'Ontario","1-833-416-2273, 24 heures sur 24 — information et orientation; ce n'est ni une ligne de crise ni une ligne de soutien psychologique.")]
def crisis_block_fr(compact=False):
    rows="".join(f'<p><b>{t} :</b> {d}</p>' for t,d in (CRISIS_ROWS_FR[:3] if compact else CRISIS_ROWS_FR))
    return f'''<div class="crisis"><p class="ct">{ic("shield","sm")} Besoin d'aide dès maintenant ?</p>{rows}
    <p class="cf">Cette communauté n'est pas surveillée jour et nuit et ne peut envoyer d'aide. <a href="fr-help.html"><b>Toutes les ressources d'aide et de crise</b></a></p></div>'''

DOOR_NAV={
 "public":[("index.html","Home","home","vio","feed"),("guidance.html","Family guidance","book","pink","guidance"),
  ("aging.html","Aging in place","home","teal","aging"),("navigator.html","Funding navigator","compass","blue","navigator"),
  ("checklists.html","Checklists &amp; glossary","file","blue","checklists"),("directory.html","Local resources","pinloc","teal","directory"),
  ("jobs.html","Support worker jobs","brief","amber","jobs"),("housing-finder.html","Housing &amp; respite finder","pinloc","teal","finder"),
 ("help.html","Help &amp; crisis routes","shield","coral","help"),("join.html","Join — choose a door","plus","vio","join")],
 "family":[("families.html","Feed","home","vio","feed"),("family-watch.html","Lessons","book","coral","watch"),
  ("family-spaces.html","Spaces","users","teal","spaces"),("guidance.html","Guidance","book","pink","guidance"),
  ("family-events.html","Events &amp; live Q&amp;A","cal","amber","events"),("directory.html","Local resources","pinloc","blue","directory"),
  ("family-services.html","Services","brief","dark","services"),("caregiver-community.html","Caregiver community","users","pink","caregiver"),
 ("family-search.html","Discover","compass","grey","search")],
 "operator":NAV}
DOOR_META={
 "public":("Ontario · Adult developmental services","guidance.html","Search the family guides…","help.html","join.html","Join"),
 "family":("Families &amp; Loved Ones · private door","family-search.html","Search your spaces and guides…","family-notifications.html","family-ask.html","Ask for guidance"),
 "operator":("Operators · private door","search.html","Search spaces, lessons, files…","notifications.html","operator-join.html","Request a seat")}

def sidebar(active, door="operator"):
    rows="".join(f'<a class="nrow {"on" if k==active else ""}" href="{h}"><span class="nic {c}">{ic(i)}</span>{t}</a>' for h,t,i,c,k in DOOR_NAV[door])
    foot=f'<p class="sidefoot">“{NAME}” is a preview name only. Domain, business-name and trademark clearance are outstanding.<br><br>Never post identifying information about a person. General information only.</p>'
    if door=="public":
        short=["Start here — DSO","Passport funding","ODSP basics","Finding a home","Rights &amp; complaints","Turning 18","Caregiver support"]
        guides="".join(f'<a class="srow" href="{g[0]}">{fthumb(g[4],g[5])}<span>{short[i]}<small>Guide {i+1} of 7 · free</small></span></a>' for i,g in enumerate(GUIDES))
        return f'''<aside class="side"><h4>Public — no account needed</h4>{rows}
        <h4>Two private doors</h4>
        <a class="srow" href="families.html">{fthumb("Families","binder")}<span>Families &amp; Loved Ones<small>Private · guidance &amp; support</small></span>{ic("lock","sm lock")}</a>
        <a class="srow" href="operators.html">{gthumb("desk")}<span>Operators<small>Private · screened</small></span>{ic("lock","sm lock")}</a>
        <p class="sidenote">One private door per person. Neither door can see the other's spaces, posts, search or notifications.</p>
        <h4>Family guides · free</h4>{guides}
        <h4>Aging in place · new</h4>
        <a class="srow" href="aging.html">{fthumb("Seniors","home")}<span>Aging in Place &amp; Seniors<small>Staying home, respite, senior caregivers</small></span></a>
        <a class="srow" href="navigator.html">{fthumb("Navigator","door")}<span>Funding &amp; service navigator<small>Programs, official links, checked dates</small></span></a>{foot}</aside>'''
    if door=="family":
        sp="".join(f'<a class="srow" href="{h}">{fthumb(lab,k)}<span>{t}<small>Family door only · empty</small></span>{ic("lock","sm lock")}</a>' for h,t,k,lab,d in FAM_SPACES)
        return f'''<aside class="side"><h4>Families &amp; Loved Ones</h4>{rows}
        <h4>Shared · host-led</h4>
        <a class="srow" href="family-announcements.html">{gthumb("table")}<span>Announcements<small>From the host, to both doors</small></span></a>
        <a class="srow" href="family-events.html#shared">{gthumb("table")}<span>Shared Events<small>Occasional · screened first</small></span></a>
        <h4>Your spaces · private</h4>{sp}
        <p class="sidenote">{ic("lock","sm")} Operators cannot see these spaces — not the names, posts, search results or notifications. You cannot see theirs either.</p>
        <h4>One rulebook, for now</h4>
        <a class="srow" href="family-spaces.html#later"><span class="nic teal" style="width:38px;height:38px;border-radius:10px;display:grid;place-items:center">{ic("pinloc")}</span><span>Ontario · Adult developmental services<small>Other sectors and provinces, later rooms</small></span></a>
        {foot}</aside>'''
    sp="".join(f'<a class="srow" href="{"space-month-end.html" if s=="month-end" else "spaces.html#"+s}">{gthumb(kind)}<span>{t}<small>Operator door only · empty</small></span>{ic("lock","sm lock")}</a>' for s,t,kind,d in SPACES)
    return f'''<aside class="side"><h4>Operators</h4>{rows}
    <h4>Shared · host-led</h4>
    <a class="srow" href="operator-announcements.html">{gthumb("table")}<span>Announcements<small>From the host, to both doors</small></span></a>
    <a class="srow" href="events.html#shared">{gthumb("table")}<span>Shared Events<small>Occasional · no pitches, no cases</small></span></a>
    <h4>Your spaces · private</h4>
    <a class="srow" href="operator-start.html">{gthumb("door")}<span>Operator Start Here<small>Screening &amp; house rules</small></span>{ic("lock","sm lock")}</a>{sp}
    <a class="srow" href="education.html">{gthumb("binder")}<span>Learn &amp; Files<small>Lessons and blank tools, one space</small></span>{ic("lock","sm lock")}</a>
    <a class="srow" href="events.html">{gthumb("table")}<span>Operator Events &amp; Live<small>Working sessions · date set with founding group</small></span>{ic("lock","sm lock")}</a>
    <p class="sidenote">{ic("lock","sm")} Families cannot see these spaces, and you cannot see theirs. No selling to families, anywhere in the community.</p>
    <h4>One rulebook, for now</h4>
    <a class="srow" href="spaces.html#regions"><span class="nic teal" style="width:38px;height:38px;border-radius:10px;display:grid;place-items:center">{ic("pinloc")}</span><span>Ontario · Adult developmental services<small>Region rooms later, once a group exists</small></span></a>
    {foot}</aside>'''

def rail(door="operator", crisis=True):
    if door in ("family","public"):
        guides="".join(f'<a class="lrow" href="{g[0]}">{fthumb(g[4],g[5])}<span><b>{g[2].split(" — ")[0]}</b><small>{g[4]} · official sources, checked 2026-12-20</small></span></a>' for g in GUIDES[:4])
        crisis_sec = ('<section class="rsec">' + crisis_block(compact=True) + '</section>') if crisis else ''
        return f'''<aside class="rail">
        {crisis_sec}
        <section class="rsec"><h4>Start in order</h4><ul class="check">
          <li><span class="cbox"></span><span><a href="guide-start-here.html"><b>DSO is the door</b></a><small>Eligibility and the three proofs</small></span></li>
          <li><span class="cbox"></span><span><a href="checklists.html"><b>First-month checklist</b></a><small>One folder, one calendar, one contact list</small></span></li>
          <li><span class="cbox"></span><span><a href="guide-caregiver.html"><b>Help for you, too</b></a><small>Respite and the caregiver helpline</small></span></li>
          <li><span class="cbox"></span><span><a href="{"family-ask.html" if door=="family" else "join.html"}"><b>{"Ask a general question" if door=="family" else "Choose your door"}</b></a><small>Reviewed before anything appears</small></span></li></ul></section>
        <section class="rsec"><h4>Guides <a href="guidance.html">All seven</a></h4>{guides}</section>
        <section class="rsec rules"><h4>The hard line</h4>
          <p><b>Share your experience, not their file.</b> No names, photos, addresses, assessments or identifying stories about a loved one.</p>
          <p style="margin-top:9px">General information only — never medical, legal or eligibility advice for one person. Not monitored around the clock.</p></section>
        </aside>'''
    return f'''<aside class="rail">
    <section class="rsec"><h4>Coming up <a href="events.html">Calendar</a></h4>
      <a class="lrow" href="events.html"><span class="datebox"><span>DATE</span><b>TBC</b></span>
      <span><b>Month-End Without the Chase</b><small>Live working session · 45 min · date set when the founding group confirms</small></span></a>
      <p style="font-size:12.5px;color:var(--mut)">No session has run yet, so no attendance is claimed.</p></section>
    <section class="rsec"><h4>Getting started</h4><ul class="check">
      <li><span class="cbox"></span><span><a href="operator-join.html"><b>Request a seat</b></a><small>Screened: Ontario, 1–15 homes, operating now</small></span></li>
      <li><span class="cbox"></span><span><a href="article-month-end.html"><b>Read the first lesson</b></a><small>Month-end, honestly — 7 minutes</small></span></li>
      <li><span class="cbox"></span><span><a href="resources.html"><b>Grab a blank tool</b></a><small>Chase list, clock map, self-check</small></span></li>
      <li><span class="cbox"></span><span><a href="profile.html"><b>Set up your profile</b></a><small>Role, region, homes — never an address</small></span></li></ul></section>
    <section class="rsec"><h4>Files people will need <a href="resources.html">All files</a></h4>
      {''.join(f'<a class="lrow" href="resources.html"><span class="nic {c}" style="width:38px;height:38px;border-radius:10px;display:grid;place-items:center">{ic("file")}</span><span><b>{t}</b><small>{s}</small></span></a>' for t,s,c in [("Month-end chase list","Blank tool · CSV","vio"),("Law–funder–policy clock map","Blank tool · CSV","teal"),("Documentation self-check","Blank tool · printable","coral")])}
    </section>
    <section class="rsec rules"><h4>The hard line</h4>
      <p><b>Systems, counts and hours only.</b> No names, initials plus details, photos, incident narratives or home addresses — including “anonymous” stories that are still identifiable in a small sector.</p>
      <p style="margin-top:9px">Not monitored around the clock. This is never an emergency line or a reporting channel. <a href="help.html" style="color:var(--vio-d);font-weight:750">Help routes</a></p></section>
    </aside>'''

TOPNAV={"public":[("index.html","Home","home","feed"),("guidance.html","Guidance","book","guidance"),("directory.html","Local resources","pinloc","directory"),("help.html","Help","shield","help"),("join.html","Join","plus","join")],
 "family":[("families.html","Feed","home","feed"),("family-watch.html","Lessons","book","watch"),("family-spaces.html","Spaces","users","spaces"),("family-events.html","Events","cal","events"),("family-search.html","Discover","compass","search")],
 "operator":[("operators.html","Feed","home","feed"),("watch.html","Lessons","book","watch"),("spaces.html","Spaces","users","spaces"),("events.html","Events","cal","events"),("search.html","Discover","compass","search")]}
MENUS={
 "public":[("guidance.html","Family guidance","book","pink","guidance","Seven free guides, official sources"),
  ("aging.html","Aging in place &amp; seniors","home","teal","aging","Staying home, respite, senior caregivers"),
  ("navigator.html","Funding &amp; service navigator","compass","blue","navigator","Ontario and federal programs, official links"),
  ("checklists.html","Checklists &amp; glossary","file","blue","checklists","First month, DSO, Passport, visits"),
  ("directory.html","Local resources","pinloc","teal","directory","Design only — no listings yet"),
  ("help.html","Help &amp; crisis routes","shield","coral","help","9-1-1 · 9-8-8 · 8-1-1 · 2-1-1"),
  ("jobs.html","Support worker jobs","brief","amber","jobs","Board structure — no listings yet"),
  ("housing-finder.html","Housing &amp; respite finder","pinloc","teal","finder","Finder structure — no listings yet"),
  ("referrals.html","Referrals policy","shield","teal","referrals","Relevant, disclosed, consent first — or not at all"),
  ("join.html","Join — choose a door","plus","vio","join","Families, or operators. One door")],
 # V15 French phase 1: the public menu in French for the two French pages.
 # Labels are translated; destinations stay the English pages except the two
 # French twins (fr-aging, fr-help), and the rows say so where it matters.
 "public-fr":[("guidance.html","Guidance pour les familles","book","pink","guidance","Sept guides gratuits, sources officielles (en anglais)"),
  ("fr-aging.html","Vieillir chez soi et aînés","home","teal","aging","Rester chez soi, répit, aidants naturels"),
  ("fr-navigator.html","Navigateur des programmes et du financement","compass","blue","navigator","Programmes ontariens et fédéraux, liens officiels — en français"),
  ("checklists.html","Listes de contrôle et glossaire","file","blue","checklists","Premier mois, DSO, Passeport, visites (en anglais)"),
  ("directory.html","Ressources locales","pinloc","teal","directory","Structure seulement — aucune inscription pour l'instant"),
  ("fr-help.html","Aide et ressources d'urgence","shield","coral","help","9-1-1 · 9-8-8 · 8-1-1 · 2-1-1"),
  ("jobs.html","Emplois de préposés aux services de soutien","brief","amber","jobs","Structure du tableau — aucune offre pour l'instant"),
  ("housing-finder.html","Recherche de logement et de répit","pinloc","teal","finder","Structure seulement — aucune inscription pour l'instant"),
  ("referrals.html","Politique de références","shield","teal","referrals","Pertinent, divulgué, consentement d'abord — sinon rien"),
  ("join.html","Se joindre — choisir une porte","plus","vio","join","Familles ou exploitants. Une seule porte")],
 "family":[("guidance.html","Guidance","book","pink","guidance","Seven guides, official sources"),
  ("checklists.html","Checklists &amp; glossary","file","blue","checklists","Blank, printable order"),
  ("family-events.html","Events &amp; live Q&amp;A","cal","amber","events","Date set with the founding group"),
  ("family-announcements.html","Announcements","bell","vio","announce","Shared, host-led"),
  ("directory.html","Local resources","pinloc","teal","directory","Verified listings only — none yet"),
  ("family-services.html","Services","brief","dark","services","Free guidance; nothing sold to families"),
  ("caregiver-community.html","Caregiver community","users","pink","caregiver","Seniors &amp; caregivers room — preview simulation"),
  ("jobs.html","Support worker jobs","brief","amber","jobs","Board structure — no listings yet"),
  ("housing-finder.html","Housing &amp; respite finder","pinloc","teal","finder","Finder structure — no listings yet"),
  ("family-search.html","Discover","compass","grey","search","Your door and the guides only"),
  ("family-notifications.html","Notifications","bell","coral","notifications","Examples only"),
  ("family-profile.html","Your profile","users","teal","profile","Preview; no account exists"),
  ("help.html","Help &amp; crisis routes","shield","coral","help","9-1-1 · 9-8-8 · real doors")],
 "operator":[("education.html","Learn","book","pink","learn","Lessons, shorts and the classroom"),
  ("resources.html","Files &amp; tools","folder","blue","files","Blank tools that download"),
  ("services.html","Services","brief","dark","services","Gated and labelled; nothing buyable"),
  ("operator-resources.html","Resources &amp; integrations","folder","blue","opres","What exists, what is planned — CareDocs stated plainly"),
  ("jobs.html","Support worker jobs","brief","amber","jobs","Board structure — founding employers first"),
  ("events.html","Events &amp; live","cal","amber","events","Date set with the founding group"),
  ("operator-announcements.html","Announcements","bell","vio","announce","Shared, host-led"),
  ("members.html","Membership","users","vio","members","No members yet; no global directory"),
  ("search.html","Discover","compass","grey","search","Your door only"),
  ("notifications.html","Notifications","bell","coral","notifications","Examples only"),
  ("profile.html","Your profile","users","teal","profile","Preview; no account exists"),
  ("operator-join.html","Request a seat","plus","vio","join","Working preview form — saves on this device only")]}

def page(title, active, main, with_rail=True, door="operator", rail_crisis=True,
         desc="One Ontario community: families and loved ones, screened operators running 1–15 homes, and a public entry point for aging in place, seniors and their caregivers.",
         lang="en", twin=None):
    sb,search_href,search_txt,bell_href,cta_href,cta_txt = DOOR_META[door]
    # V15: French phase 1 — chrome strings for the two French public pages
    # (fr-help.html, fr-aging.html). Only the visible chrome is translated;
    # program names inside the content follow the official French wording.
    FR = (lang=="fr")
    if FR and door=="public":
        sb = "Ontario · Vieillir chez soi, aînés et aidants naturels"
        search_txt = "Rechercher dans les guides…"
        bell_href = "fr-help.html"
        cta_txt = "Se joindre"
    topnav="".join(f'<a class="{"on" if k==active else ""}" href="{h}" aria-label="{t}">{ic(i)}</a>' for h,t,i,k in TOPNAV[door])
    if door=="family":
        bn_items=[("families.html","Feed","home","feed"),("family-watch.html","Lessons","book","watch")]
        bn_center=f'<a class="create" href="family-ask.html" aria-label="Ask for guidance"><i>{ic("plus")}</i>Ask</a>'
        bn_4=f'<a class="{"on" if active=="spaces" else ""}" href="family-spaces.html">{ic("users")}Spaces</a>'
        prof="family-profile.html"
    elif door=="public" and FR:
        bn_items=[("index.html","Accueil","home","feed"),("guidance.html","Guides","book","guidance")]
        bn_center=f'<a class="create" href="join.html" aria-label="Se joindre — choisir une porte"><i>{ic("plus")}</i>Se joindre</a>'
        bn_4=f'<a class="{"on" if active=="directory" else ""}" href="directory.html">{ic("pinloc")}Local</a>'
        prof="join.html"
    elif door=="public":
        bn_items=[("index.html","Home","home","feed"),("guidance.html","Guides","book","guidance")]
        bn_center=f'<a class="create" href="join.html" aria-label="Join — choose a door"><i>{ic("plus")}</i>Join</a>'
        bn_4=f'<a class="{"on" if active=="directory" else ""}" href="directory.html">{ic("pinloc")}Local</a>'
        prof="join.html"
    else:
        bn_items=[("operators.html","Feed","home","feed"),("watch.html","Lessons","book","watch")]
        bn_center=f'<a class="create" href="operator-join.html" aria-label="Request a seat"><i>{ic("plus")}</i>Join</a>'
        bn_4=f'<a class="{"on" if active=="spaces" else ""}" href="spaces.html">{ic("users")}Spaces</a>'
        prof="profile.html"
    bn="".join(f'<a class="{"on" if k==active else ""}" href="{h}">{ic(i)}{t}</a>' for h,t,i,k in bn_items)
    bn+=bn_center+bn_4
    bn+=f'<button type="button" id="menu-btn" class="{"on" if active not in ("feed","watch","spaces","guidance","directory") else ""}" aria-expanded="false" aria-controls="mobile-menu">{ic("menu")}Menu</button>'
    menu_src = MENUS["public-fr"] if (FR and door=="public") else MENUS[door]
    menu_rows="".join(f'<a class="mrow {"on" if k==active else ""}" href="{h}"><span class="nic {c}">{ic(i)}</span><span>{t}<small>{d}</small></span>{ic("chev","sm")}</a>' for h,t,i,c,k,d in menu_src)
    mobile_menu=f'''<div class="msheet" id="mobile-menu" hidden><div class="mback" data-close></div>
     <section class="mpanel" aria-label="{"Toutes les sections de cette porte" if FR else "All sections in this door"}"><div class="mhead"><b>Menu</b><button type="button" class="iconbtn" data-close aria-label="{"Fermer le menu" if FR else "Close menu"}">✕</button></div>
     {menu_rows}<p class="mfoot">{"Aperçu seulement. Ce menu ne montre que cette porte — l'autre porte privée n'y figure jamais." if FR else "Preview only. This menu shows this door only — the other private door is never listed here."}</p></section></div>'''
    sw=" · ".join(f'<a class="{"on" if door==k else ""}" href="{h}">{t}</a>' for k,h,t in
        [("public","index.html","Public"),("family","families.html","Families"),("operator","operators.html","Operators")])
    swreg=('<script>if("serviceWorker" in navigator&&location.protocol.indexOf("http")==0){navigator.serviceWorker.register("sw.js").catch(function(){})}</script>' if door=="public" else "")
    langline=""
    if twin:
        langline=(f'<br><span class="plang">Langue : <a href="{twin}">English</a> · <b>Français</b></span>' if FR else
                  f'<br><span class="plang">Language: <b>English</b> · <a href="{twin}">Français</a></span>')
    if FR:
        strip=f'''<div class="pstrip"><b>Aperçu · V18</b> &nbsp;Pas encore lancé · nom non approuvé · rien n'a été publié ni acheté<span class="psx"> · les exemples sont identifiés</span><br><span class="pswitch">Aperçu — changer de porte : {sw}</span>{langline}</div>'''
        sitefoot=f'''<footer class="sitefoot"><nav aria-label="Site"><a href="privacy.html">Confidentialité</a><a href="terms.html">Conditions et règles</a><a href="fr-help.html">Aide et ressources d'urgence</a><a href="referrals.html">Politique de références</a><a href="join.html">Se joindre</a></nav><p>Aperçu seulement — pas encore lancé. « {NAME} » est un nom provisoire; les approbations sont en cours. Ce site ne recueille encore aucune demande réelle. La plupart des pages sont en anglais pour l'instant.</p></footer>'''
    else:
        strip=f'''<div class="pstrip"><b>Preview · V18</b> &nbsp;Not launched · name not cleared · nothing posted or bought yet<span class="psx"> · examples are labelled</span><br><span class="pswitch">Preview switcher: {sw}</span>{langline}</div>'''
        sitefoot=f'''<footer class="sitefoot"><nav aria-label="Site"><a href="privacy.html">Privacy Policy</a><a href="terms.html">Terms &amp; Community Rules</a><a href="help.html">Help &amp; crisis routes</a><a href="referrals.html">Referrals policy</a><a href="join.html">Join</a></nav><p>Preview only — not launched. “{NAME}” is a preview name; clearance is outstanding. Nothing here collects real applications yet.</p></footer>'''
    if door=="public":
        body_shell=f'<div class="pubwrap"><main class="pmain" id="main">{main}</main></div>'
    else:
        body_shell=f'<div class="shell">{sidebar(active,door)}<main class="main" id="main">{main}</main>{rail(door, crisis=rail_crisis) if with_rail else ""}</div>'
    if FR:
        helpstrip=f'<div class="helpstrip">{ic("shield","sm")}<span><b>Besoin d\'aide dès maintenant ?</b> Danger immédiat <b>9-1-1</b> · Crise suicidaire <b>9-8-8</b> · <a href="fr-help.html">Toutes les ressources d\'aide</a></span></div>'
    else:
        helpstrip=(f'<div class="helpstrip">{ic("shield","sm")}<span><b>Need help now?</b> Immediate danger <b>9-1-1</b> · Suicide crisis <b>9-8-8</b> · <a href="help.html">All help routes</a></span></div>'
               if door!="operator" else
               f'<div class="helpstrip">{ic("shield","sm")}<span>Never an emergency line or a reporting channel, and not monitored around the clock. <a href="help.html">Help &amp; reporting routes</a></span></div>')
    return f'''<!doctype html><html lang="{"fr-CA" if FR else "en-CA"}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} — {NAME} ({"aperçu" if FR else "preview"})</title><meta name="description" content="{desc}">
<meta name="robots" content="noindex"><meta name="theme-color" content="#1b1b19"><link rel="manifest" href="manifest.webmanifest"><link rel="stylesheet" href="style.css"></head><body>
<a class="skip" href="#main">{"Aller au contenu principal" if FR else "Skip to main content"}</a>
{strip}
<header class="top"><div class="topin">
 <a class="logo" href="index.html"><span class="mark"><i>{ic("home")}</i></span>
 <span><span class="nm">{NAME}</span><br><span class="sb">{sb}</span></span></a>
 <a class="searchbar" href="{search_href}">{ic("search","sm")} {search_txt}</a>
 <nav class="topnav" aria-label="Primary">{topnav}</nav>
 <div class="topacts"><a class="iconbtn" href="{bell_href}" aria-label="{"Aide et ressources d'urgence" if FR else ("Help and crisis routes" if door=="public" else "Notifications")}">{ic("shield" if door=="public" else "bell")}</a>
 <a class="btn" href="{cta_href}">{cta_txt}</a>
 <a class="av grey" href="{prof}" aria-label="{"Aperçu de votre profil" if FR else "Your profile preview"}">You</a></div>
</div>{helpstrip}</header>
{body_shell}{sitefoot}
<nav class="bottomnav" aria-label="Mobile">{bn}</nav>{mobile_menu}
<script>
document.querySelectorAll('[data-like]').forEach(b=>b.addEventListener('click',()=>{{
 b.classList.toggle('liked');b.setAttribute('aria-pressed',b.classList.contains('liked'));}}));
document.querySelectorAll('[data-filter]').forEach(bar=>{{
 const empty=document.getElementById('filter-empty');
 bar.querySelectorAll('button.fchip').forEach(c=>c.addEventListener('click',()=>{{
  bar.querySelectorAll('button.fchip').forEach(x=>{{x.classList.remove('on');x.setAttribute('aria-pressed','false')}});
  c.classList.add('on');c.setAttribute('aria-pressed','true');
  const f=c.dataset.f;let n=0;
  document.querySelectorAll('[data-cat]').forEach(r=>{{const show=!f||r.dataset.cat.split(' ').includes(f);
   r.style.display=show?'':'none';if(show&&r.dataset.row!==undefined)n++}});
  if(empty)empty.style.display=n?'none':'';}}));}});
const menuBtn=document.getElementById('menu-btn'),sheet=document.getElementById('mobile-menu');
if(menuBtn&&sheet){{const set=o=>{{sheet.hidden=!o;menuBtn.setAttribute('aria-expanded',o);document.body.style.overflow=o?'hidden':''}};
 menuBtn.addEventListener('click',()=>set(sheet.hidden));
 sheet.querySelectorAll('[data-close]').forEach(el=>el.addEventListener('click',()=>set(false)));
 document.addEventListener('keydown',e=>{{if(e.key==='Escape')set(false)}});}}
const q=document.getElementById('q');
if(q){{const run=()=>{{const v=q.value.toLowerCase().trim();let n=0;
 document.querySelectorAll('[data-find]').forEach(r=>{{const s=!v||r.dataset.find.toLowerCase().includes(v);r.style.display=s?'':'none';if(s)n++}});
 const nr=document.getElementById('nores');if(nr)nr.style.display=n?'none':'';}};
 q.addEventListener('input',run);}}
document.querySelectorAll('[data-preview-form]').forEach(f=>{{
 const wrap=f.parentElement;const err=wrap?wrap.querySelector('[data-err]'):null;const conf=wrap?wrap.querySelector('[data-confirm]'):null;
 f.addEventListener('input',e=>{{if(e.target.hasAttribute&&e.target.hasAttribute('aria-invalid'))e.target.removeAttribute('aria-invalid')}});
 f.addEventListener('submit',e=>{{e.preventDefault();
  const missing=[...f.querySelectorAll('[required]')].filter(el=>(el.type==='checkbox'?!el.checked:!el.value.trim()));
  f.querySelectorAll('[aria-invalid]').forEach(el=>el.removeAttribute('aria-invalid'));
  if(missing.length){{missing.forEach(el=>el.setAttribute('aria-invalid','true'));if(err){{err.hidden=false;err.textContent=missing.length+(missing.length===1?' field':' fields')+' to fix — nothing is saved until the form is complete.'}}missing[0].focus();return}}
  if(err)err.hidden=true;
  const data={{}};new FormData(f).forEach((v,k)=>{{data[k]=v}});data.saved_at=new Date().toISOString();
  try{{localStorage.setItem('osl-preview-'+f.dataset.previewForm,JSON.stringify(data))}}catch(_){{}}
  const EP=window.OSL_FORM_ENDPOINT||'';if(EP){{fetch(EP,{{method:'POST',body:new FormData(f)}}).then(r=>{{if(r.ok&&conf){{conf.querySelector('h3').textContent='Received — thank you';conf.querySelector('p').textContent='Your application was sent. Applications are reviewed in batches, and a human replies.'}}}}).catch(()=>{{}});}}
  if(conf){{conf.hidden=false;conf.innerHTML='<h3>{CONF_H}</h3><p>{CONF_P}</p><p style="margin-top:10px"><button type="button" class="btn grey" data-export>Download a copy of my preview application</button></p>';
   const b=conf.querySelector('[data-export]');if(b)b.addEventListener('click',()=>{{const blob=new Blob([JSON.stringify(data,null,2)],{{type:'application/json'}});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='ontario-supported-living-preview-application.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)}});}}
  if(conf)conf.scrollIntoView({{behavior:'smooth',block:'center'}});}});}});
document.querySelectorAll('[data-pref]').forEach(el=>{{
 const key='osl-pref-'+el.dataset.pref;
 try{{const v=localStorage.getItem(key);if(v!==null)el.checked=(v==='1');}}catch(_){{}}
 el.addEventListener('change',()=>{{try{{localStorage.setItem(key,el.checked?'1':'0');}}catch(_){{}}}});}});
document.querySelectorAll('[data-rsvp]').forEach(group=>{{
 const key='osl-rsvp-'+group.dataset.rsvp;const state=group.querySelector('[data-rsvp-state]');
 const btns=[...group.querySelectorAll('button[data-choice]')];
 const apply=v=>{{btns.forEach(b=>{{const on=b.dataset.choice===v;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on);}});
  if(state)state.textContent=v?('Your answer on this device: '+v+'. Nothing is sent — registration opens at launch.'):'You have not answered on this device yet.';}};
 let saved=null;try{{saved=localStorage.getItem(key);}}catch(_){{}}
 apply(saved||'');
 btns.forEach(b=>b.addEventListener('click',()=>{{const v=b.dataset.choice;try{{localStorage.setItem(key,v);}}catch(_){{}}apply(v);}}));}});
document.querySelectorAll('[data-share]').forEach(b=>{{const orig=b.innerHTML;
 b.addEventListener('click',async()=>{{const url=location.href,title=document.title;
  if(navigator.share){{try{{await navigator.share({{title:title,url:url}});}}catch(_){{}}return;}}
  let ok=false;
  try{{await navigator.clipboard.writeText(url);ok=true;}}catch(_){{try{{const ta=document.createElement('textarea');ta.value=url;ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();ok=document.execCommand('copy');ta.remove();}}catch(__){{}}}}
  b.innerHTML=ok?'✓ Link copied':'Copy the address from your address bar to share this page';
  setTimeout(()=>{{b.innerHTML=orig;}},2600);}});}});
document.querySelectorAll('[data-composer]').forEach(b=>{{const sec=b.closest('.composer');const note=sec?sec.querySelector('[data-composer-note]'):null;
 const tog=()=>{{if(!note)return;const open=note.hidden;note.hidden=!open;b.setAttribute('aria-expanded',String(open));
  if(open)note.scrollIntoView({{behavior:'smooth',block:'nearest'}});}};
 b.addEventListener('click',tog);
 b.addEventListener('keydown',e=>{{if(e.key==='Enter'||e.key===' '){{e.preventDefault();tog();}}}});}});
</script>{swreg}</body></html>'''


def filterbar(items):
    b="".join(f'<button type="button" class="fchip {"on" if i==0 else ""}" data-f="{f}" aria-pressed="{"true" if i==0 else "false"}">{t}</button>' for i,(t,f) in enumerate(items))
    return f'<div class="filterbar" data-filter role="group" aria-label="Filter this preview list">{b}</div>'
def filter_empty(msg="Nothing in this part of the preview yet."):
    return f'<div class="empty" id="filter-empty" style="display:none"><span class="nic vio">{ic("search")}</span><h3>Nothing here yet</h3><p>{msg}</p></div>'

def actions(note="Preview — reactions stay on this device"):
    return f'''<div class="pacts">
    <button class="pact" data-like aria-pressed="false">{ic("heart")} Like</button>
    <a class="pact" href="thread.html">{ic("comment")} Comment</a>
    <button class="pact" data-share title="Share this page — opens your device's share sheet, or copies the link">{ic("share")} Share</button>
    <button class="pact" data-like aria-pressed="false">{ic("save")} Save</button></div>'''

def phead(av,cls,who,meta,tags=""):
    return f'''<div class="pad"><div class="phead"><span class="av {cls}">{av}</span>
    <span><span class="who">{who} {tags}</span><span class="meta">{meta}</span></span>
    <span class="more">{ic("dots")}</span></div></div>'''

# ---- V6 launch SEO layer (from production pack launch-drafts/seo-layer.md) ----
# page -> (title, meta description, og:type, json-ld kind)
SEO = {
 "index.html": ("Ontario Supported Living — One Community for Ontario Families and Small Group-Home Operators","A free Ontario community with two private doors: plain-language guides and peer support for families of adults with developmental disabilities, and a screened room for operators running 1–15 homes.","website","org"),
 "guidance.html": ("Family Guidance for Developmental Services in Ontario — Ontario Supported Living","Seven free, plain-language guides for Ontario families: DSO applications, Passport funding, ODSP, finding a group home, complaints, turning 18, and caregiver support. Checked against official sources.","website","guides"),
 "guide-start-here.html": ("How to Apply for DSO in Ontario: Eligibility, the 3 Proofs, and What Happens Next — Ontario Supported Living","Applying to Developmental Services Ontario, step by step: who is eligible, the three proofs you need, what the assessor meetings involve, and a checklist to use before you call.","article","article"),
 "guide-passport.html": ("Passport Funding in Ontario: $5,665–$45,604, What It Pays For, and How Claims Work — Ontario Supported Living","Ontario's Passport program in plain language: current amounts, what Passport can pay for, how claiming actually works, and the deadlines that make families lose money.","article","article"),
 "guide-odsp.html": ("ODSP Asset Limits and Basics for Ontario Families ($40,000 / $50,000, Explained Plainly) — Ontario Supported Living","ODSP for families, without the legal language: asset limits, exempt assets, how ODSP fits with DSO and Passport, and when to apply. General information, not legal advice.","article","article"),
 "guide-finding-home.html": ("Finding a Group Home in Ontario: How Homes Are Offered, and the Questions to Ask on a Visit — Ontario Supported Living","There is no public list of Ontario group homes. Here is how homes are actually offered through DSO, what housing navigators do, and a visit scorecard for judging a home in person.","article","article"),
 "guide-rights.html": ("How to Complain About a Group Home in Ontario: Agency, Ministry, ReportON — Which Door for Which Problem — Ontario Supported Living","Something wrong at a group home? Which door fits which problem: the agency's own process, Serious Occurrences, ReportON (1-800-575-2222), the ministry, and 911 — and what to write down first.","article","article"),
 "guide-transition.html": ("Turning 18 in Ontario with a Developmental Disability: The 16-to-18 Timeline — Ontario Supported Living","DSO at 16, ODSP at 17½, Passport at 18 — one dated timeline for the move from children's to adult services in Ontario, plus planning as parents age.","article","article"),
 "guide-caregiver.html": ("Caregiver Burnout in Ontario: Respite Routes for Families of Adults with Developmental Disabilities — Ontario Supported Living","For the person doing the caring: signs of burnout, funded respite routes in Ontario (Passport, agency respite, 211), and where to get support before you break.","article","article"),
 "checklists.html": ("Checklists and Glossary for Ontario Developmental Services — Ontario Supported Living","Printable checklists (first month, DSO application, home visit) and a plain-language glossary of the terms Ontario families and operators actually meet.","website","terms"),
 "directory.html": ("Local Resources for Developmental Services in Ontario — Ontario Supported Living","The real doors, in one place: DSO offices, 211, Ontario Health atHome, the Caregiver Helpline, and the Ombudsman — verified contacts, no listings for sale.","website","none"),
 "help.html": ("Help and Crisis Routes in Ontario — Ontario Supported Living","Need help now: 911, 988, 811, 211, ReportON and caregiver routes for Ontario developmental-services families. This community is not monitored around the clock and cannot send help.","website","none"),
 "privacy.html": ("Privacy Policy — Ontario Supported Living","What this community collects (application fields only), why, where it is held, how long unapproved applications are kept, and how to ask for your information or its deletion.","website","none"),
 "terms.html": ("Terms and Community Rules — Ontario Supported Living","The rules both doors run on: screening, pre-approval, no client or resident information ever, one private door per person, and how moderation works.","website","none"),
 "join.html": ("Join Ontario Supported Living — Choose Your Door: Families, or Operators","Two doors, one community. Families join for guidance and peer support; operators running 1–15 Ontario homes apply for the screened operator room. One private door per person.","website","none"),
 "family-join.html": ("Join the Family Door — Ontario Supported Living","Apply for the family door: guidance, peer support, and plain-language answers for Ontario families of adults with developmental disabilities. Light screening; nothing is asked about your loved one.","website","none"),
 "operator-join.html": ("Request a Seat — Operators of 1–15 Ontario Homes — Ontario Supported Living","A screened, private room for small Ontario operators: QAM paperwork, Serious Occurrence clocks, month-end logs, inspection readiness. Founding group of 25 verified operators.","website","none"),
 "education.html": ("Learn: Lessons for Small Ontario Group-Home Operators — Ontario Supported Living","Short, practical lessons for operators of small Ontario homes: month-end close, QAM and daily logs, Serious Occurrence clocks — written from the paperwork as it actually works.","website","lessons"),
 "article-month-end.html": ("Month-End Close for Ontario Group Homes: A Checklist for Logs, MARs, SO Reconciliation and Sign-Off — Ontario Supported Living","A month-end you can time, count and fix: the close routine for daily logs, MARs, plan reviews, Serious Occurrence reconciliation, and finance sign-off in a small Ontario home.","article","article"),
 "article-qam-log.html": ("QAM and Regulation 299/10 in Ontario: What Inspectors Check, and the Daily Log Habits That Build the Evidence — Ontario Supported Living","Four layers sit on every form you use — regulation, funder, policy, habit — and only one is the law. How daily log discipline builds QAM evidence all year.","article","article"),
 "article-clocks.html": ("Serious Occurrence Reporting in Ontario: The 1-Hour and 24-Hour Clocks, and Who Calls Whom — Ontario Supported Living","Level 1 within one hour, Level 2 within twenty-four: the Serious Occurrence clocks in general terms, the category triggers, and a call order for the middle of the night.","article","article"),
 "resources.html": ("Files and Blank Tools for Ontario Group-Home Operators — Ontario Supported Living","Free blank tools, built for public download: month-end chase list, law–funder–policy clock map, training expiry tracker, inspection readiness checklist, documentation self-check. Blank by design — no real records, ever.","website","tools"),
 "services.html": ("Operator Services: Documentation Health Check and Diagnostic — Ontario Supported Living","Free first: a Documentation Health Check for founding operators. Then, when priced and opened by the host, a one-home diagnostic — gap list, clock map, fix order. Nothing is sold to families.","website","none"),
 "aging.html": ("Aging in Place, Seniors & Caregivers in Ontario — Ontario Supported Living","A public entry point for Ontarians staying home as they age, and the family and friends who help them: plain-language guides, respite routes, and a funding navigator checked against official sources.","website","org"),
 "navigator.html": ("Ontario Funding & Service Navigator for Seniors and Caregivers — Ontario Supported Living","Ontario and federal programs for home care, respite, accessibility, mobility and benefits — plain-language eligibility, official links, region filters, and the date each entry was checked. Programs decide eligibility; this navigator never promises it.","website","none"),
 "guide-aging-home.html": ("Aging in Place at Home in Ontario: Ontario Health atHome, Equipment, Home Modifications — Ontario Supported Living","The doors in order for staying home longer in Ontario: the atHome assessment, community support services, the Assistive Devices Program, the Home and Vehicle Modification Program, and the federal renovation credits.","article","article"),
 "guide-respite-seniors.html": ("Respite and Breaks When You Care for a Senior in Ontario — Ontario Supported Living","Planned, regular relief is part of the care plan: Ontario Health atHome respite, adult day programs, the Ontario Caregiver Helpline, peer support, and the Canada Caregiver Credit.","article","article"),
 "guide-home-safety.html": ("Making a Home Safer for Aging in Place in Ontario: Falls, Grab Bars, ADP and Home Modifications — Ontario Supported Living","Most falls that put a senior in hospital happen at home, and most falls are preventable. A room-by-room safety pass, the body side of the work, and the Ontario programs that help pay: ADP, the Home and Vehicle Modification Program, and the federal Home Accessibility Tax Credit.","article","article"),
 "guide-caregiver-90-days.html": ("A Caregiver's First 90 Days in Ontario: Assessment, Helpline, EI Caregiving Benefits, Powers of Attorney — Ontario Supported Living","The load-bearing things, in order, for someone who has just become a caregiver in Ontario: the atHome assessment, the Caregiver Helpline, EI caregiving benefits, the Canada Caregiver Credit, powers of attorney, and booking the first break.","article","article"),
 "guide-leaving-hospital.html": ("Leaving Hospital in Ontario: Discharge Planning, ALC, Convalescent Care and the $400 Fee — Ontario Supported Living","How hospital discharge works in Ontario: the atHome coordinator, Home First, what alternate level of care means, convalescent and short-stay options, the chronic care co-payment, the $400-a-day fee after a discharge order, and the bed-offer rules in hospital versus at home.","article","article"),
 "guide-retirement-vs-ltc.html": ("Retirement Home vs Long-Term Care in Ontario: RHRA, Costs, Eligibility and How to Apply — Ontario Supported Living","The most confused decision in Ontario senior care, from official sources: retirement homes are private rental housing regulated by the RHRA with no government funding and no eligibility criteria; long-term care is funded 24-hour nursing care reached only through Ontario Health atHome, with capped accommodation charges.","article","article"),
 "guide-power-of-attorney.html": ("Powers of Attorney and Substitute Decision-Makers in Ontario: The Two Documents and the Ranked List — Ontario Supported Living","Ontario's two powers of attorney — continuing for property, and for personal care — when each starts working, the free official kit, what capable means, the Health Care Consent Act's ranked substitute decision-maker list, and the Public Guardian and Trustee as backstop. General information, not legal advice.","article","article"),
 "guide-driving-after-80.html": ("Driving After 80 in Ontario: The Two-Year Renewal, Vision Test, Screening Exercise and Medical Review — Ontario Supported Living","Licence renewal from age 80 in Ontario, from the current official page: every two years, the education video, vision test and 5-minute screening exercise at ServiceOntario, the $36 fee — plus mandatory medical reporting under Highway Traffic Act s. 203 and how the medical review works.","article","article"),
 "region-toronto.html": ("Toronto — Local Seniors & Caregiver Resources — Ontario Supported Living","Toronto's official doors for seniors and caregivers: Ontario Health atHome (Toronto), the Toronto Seniors Helpline, Wheel-Trans, 211 Toronto, the Toronto healthline and Seniors Active Living Centres.","none","none"),
 "region-ottawa.html": ("Ottawa — Local Seniors & Caregiver Resources — Ontario Supported Living","Ottawa's official doors for seniors and caregivers: Ontario Health atHome (Ottawa), the City's older-adults hub and property tax deferrals, Para Transpo, 211 and the Champlain healthline.","none","none"),
 "region-hamilton-niagara.html": ("Hamilton–Niagara — Local Seniors & Caregiver Resources — Ontario Supported Living","Hamilton and Niagara's official doors for seniors and caregivers: Ontario Health atHome (Hamilton Niagara Haldimand Brant), Hamilton's 55+ services, DARTS accessible transit, Niagara Region seniors and specialized transit, and the Hamilton Niagara Haldimand Brant healthline.","none","none"),
 "region-waterloo-wellington.html": ("Waterloo–Wellington — Local Seniors & Caregiver Resources — Ontario Supported Living","Waterloo Region and Wellington County's official doors for seniors and caregivers: Ontario Health atHome (Waterloo Wellington), MobilityPLUS, the Kitchener tax deferral, Guelph and Wellington transit, and the Waterloo Wellington healthline.","none","none"),
 "region-london-middlesex.html": ("London–Middlesex — Local Seniors & Caregiver Resources — Ontario Supported Living","London and Middlesex County's official doors for seniors and caregivers: Ontario Health atHome (South West), the City's older-adult services and Dearness Home, specialized transit, London's property-tax rules, and the Southwest healthline.","none","none"),
 "region-york-durham-peel.html": ("York–Durham–Peel — Local Seniors & Caregiver Resources — Ontario Supported Living","York, Durham and Peel's official doors for seniors and caregivers: three Ontario Health atHome branches, York Region Transit paratransit, Durham Region Transit specialized services, TransHelp, Whitby's 55+ Recreation Centre, and Brampton's free 65+ recreation membership.","none","none"),
 "region-northern-ontario.html": ("Northern Ontario — Sudbury & Algoma — Local Seniors & Caregiver Resources — Ontario Supported Living","Northern Ontario's official doors for seniors and caregivers: Ontario Health atHome North East, 211 North, GOVA Plus paratransit and Sault Ste. Marie Parabus, the Northern Health Travel Grant, and French-language services across the North East.","none","none"),
 "region-thunder-bay-northwest.html": ("Thunder Bay & the Northwest — Local Seniors & Caregiver Resources — Ontario Supported Living","Thunder Bay and the Northwest's official doors for seniors and caregivers: Ontario Health atHome North West, 211 North, Lift+ paratransit, the Thunder Bay 55 Plus Centre, and the Northern Health Travel Grant.","none","none"),
 "region-eastern-ontario.html": ("Eastern Ontario — Kingston & Leeds–Grenville — Local Seniors & Caregiver Resources — Ontario Supported Living","Eastern Ontario's official doors for seniors and caregivers: Ontario Health atHome South East, 211 Eastern Region, Kingston Access Bus, Brockville Para Transit, Kingston's older adult services and the Seniors Association Kingston Region.","none","none"),
 "region-windsor-essex.html": ("Windsor–Essex — Local Seniors & Caregiver Resources — Ontario Supported Living","Windsor and Essex County's official doors for seniors and caregivers: Ontario Health atHome Erie St. Clair, the Erie St. Clair healthline, the County's Sun Parlor Home and seniors programs, Windsor's 60 Plus and tax deferral, and Transit Windsor's specialized service.","none","none"),
 "region-halton.html": ("Halton — Local Seniors & Caregiver Resources — Ontario Supported Living","Halton's official doors for seniors and caregivers, with the split named plainly: Mississauga Halton atHome for Milton, Oakville and Halton Hills, HNHB for Burlington; Halton Region's older-adult programs, adult day programs and full property tax deferral; and four municipal specialized transit services.","none","none"),
 "region-simcoe-muskoka.html": ("Simcoe–Muskoka — Local Seniors & Caregiver Resources — Ontario Supported Living","Simcoe County and Muskoka's official doors for seniors and caregivers: Ontario Health atHome North Simcoe Muskoka, the NSM healthline, Simcoe County seniors services, Barrie's 55+ centres and Specialized Transit, Muskoka's long-term care homes and its one-vehicle transit pilot.","none","none"),
 "region-peterborough-kawarthas.html": ("Peterborough–Kawarthas–Haliburton — Local Seniors & Caregiver Resources — Ontario Supported Living","Peterborough, Kawartha Lakes and Haliburton's official doors for seniors and caregivers: Ontario Health atHome Central East, the Central East healthline, Age-friendly Peterborough, the Accessible Van Service, LIMO specialized transit in Lindsay, and the municipal tax help in Peterborough and Kawartha Lakes.","none","none"),
 "region-grey-bruce-huron-perth.html": ("Grey–Bruce–Huron–Perth — Local Seniors & Caregiver Resources — Ontario Supported Living","Grey, Bruce, Huron and Perth's official doors for seniors and caregivers: Ontario Health atHome South West through its Owen Sound and Stratford offices, the South West healthline, the counties' own long-term care homes, Stratford Parallel Transit, PC Connect and 211.","none","none"),
 "region-chatham-kent-lambton.html": ("Chatham-Kent–Lambton — Local Seniors & Caregiver Resources — Ontario Supported Living","Chatham-Kent and Lambton's official doors for seniors and caregivers: Ontario Health atHome Erie St. Clair in Chatham and Sarnia, Riverview Gardens, Lambton's three county homes, the Strangway Centre, Chatham Specialized Transit, Sarnia Care-A-Van and Huron Shores Area Transit.","none","none"),
 "region-north-east.html": ("North East — Nipissing, Parry Sound, Cochrane & Timiskaming — Local Seniors & Caregiver Resources — Ontario Supported Living","The rest of the North East's official doors for seniors and caregivers: Ontario Health atHome (North East), French-language services, district housing and seniors services, specialized transit in North Bay and Timmins, and the Northern Health Travel Grant.","none","none"),
 "region-renfrew-lanark.html": ("Renfrew County & Lanark — Local Seniors & Caregiver Resources — Ontario Supported Living","Renfrew County and Lanark's official doors for seniors and caregivers: Ontario Health atHome Champlain and South East — the county split, named plainly — Bonnechere Manor, Miramichi Lodge, Lanark Lodge, the Carleton Place Station active living centre, 211 and the healthlines.","none","none"),
 "region-grand-erie.html": ("Grand Erie — Brant, Brantford, Haldimand & Norfolk — Local Seniors & Caregiver Resources — Ontario Supported Living","Grand Erie's official doors for seniors and caregivers: Ontario Health atHome (Hamilton Niagara Haldimand Brant) in Brantford, Brantford's 55+ programs and Brantford Lift, Brant Transit, Ride Norfolk, Norview Lodge, Grandview Lodge and the HNHB healthline.","none","none"),
 "guide-dementia-home.html": ("Dementia Care at Home in Ontario: Safety, Wandering, Responsive Behaviours and Getting Help — Ontario Supported Living","Dementia care at home in Ontario, from official sources: making a home safer, planning for wandering, behaviour as communication, the Alzheimer Society of Ontario, First Link, and the Ontario Health atHome assessment. General information, checked 2026-12-22.","article","article"),
 "guide-end-of-life.html": ("End of Life and Palliative Care in Ontario: Hospice Routes, EI Compassionate Care, MAID Facts and Bereavement — Ontario Supported Living","End-of-life and palliative supports in Ontario, stated factually from official sources: palliative care and hospice through Ontario Health atHome, EI compassionate care benefits, what Ontario's official page says about medical assistance in dying, and bereavement supports. Checked 2026-12-22.","article","article"),
 "guide-paying-home-care.html": ("Paying for Home Care in Ontario: What the Province Pays For, Co-Payments, Private Care and Attendant Care at Tax Time — Ontario Supported Living","Who pays for home care in Ontario, from official sources: the Ontario Health atHome assessment, what the province pays for if you qualify, community-service co-payments, family-managed care, what OHIP does not cover at home, and the Canada Revenue Agency's attendant-care rules. No official private-pay rate exists, and the guide says so. Checked 2026-12-22.","article","article"),
 "guide-legal-help.html": ("Free Legal Help and Tenant Rights in Ontario Care Homes and Retirement Homes: LTB, RHRA and Legal Clinics — Ontario Supported Living","Care-home tenant rights from the Landlord and Tenant Board's own brochure — the information package, the five-day cancellation, 90 days' notice for care-charge increases — plus the RHRA/LTB split for retirement homes and the free clinics: Legal Aid Ontario, ACE, ACTO and ARCH. General information, not legal advice. Checked 2026-12-22.","article","article"),
 "jobs.html": ("Support Worker Jobs in Ontario — Ontario Supported Living","A careful job board for support work in Ontario: clear roles, regions and hours, safeguarding duties printed for both sides. No listings yet — founding employers first; the board never certifies a worker.","website","none"),
 "housing-finder.html": ("Accessible Housing and Respite Finder for Ontario — Ontario Supported Living","A finder for accessible housing and respite stays in Ontario, with a before-you-commit checklist drawn from official Ontario sources. No listings yet — places appear only after verification.","website","none"),
 "referrals.html": ("Referrals Policy — Ontario Supported Living","How referrals would ever work here: only when relevant, always disclosed, only with consent, and never by automatically sharing anyone's personal information.","website","none"),
}
PUBLIC_PAGES = set(SEO)

def _ld(name, title, desc, url):
    import json as _json
    kind = SEO[name][3]
    if kind == "none": return ""
    if kind == "org":
        d = {"@context":"https://schema.org","@type":"Organization","name":NAME,"url":CANON_BASE+"/",
             "description":desc,"areaServed":"Ontario, Canada"}
    elif kind == "article":
        d = {"@context":"https://schema.org","@type":"Article",
             "headline":title.replace(" — Ontario Supported Living",""),
             "url":url,"inLanguage":"en-CA",
             "isPartOf":{"@type":"WebSite","name":NAME,"url":CANON_BASE+"/"},
             "about":"Developmental services in Ontario"}
    elif kind == "terms":
        md = (BASE/"content"/"08-checklists-and-glossary.md").read_text()
        terms = [t.strip() for t in re.findall(r"^- \*\*(.+?)\*\*", md, re.M)]
        d = {"@context":"https://schema.org","@type":"DefinedTermSet","name":"Ontario developmental services glossary",
             "hasDefinedTerm":[{"@type":"DefinedTerm","name":t} for t in terms]}
    else:
        items = {"guides": [(g[2], CANON_BASE+"/"+g[0][:-5]) for g in GUIDES],
                 "lessons": [(a[1], CANON_BASE+"/"+a[0][:-5]) for a in ARTICLES],
                 "tools": [("Month-end chase list", CANON_BASE+"/resources"),
                           ("Law–funder–policy clock map", CANON_BASE+"/resources"),
                           ("Training expiry tracker", CANON_BASE+"/resources"),
                           ("Inspection readiness checklist", CANON_BASE+"/resources"),
                           ("Documentation self-check", CANON_BASE+"/resources")]}[kind]
        d = {"@context":"https://schema.org","@type":"ItemList",
             "itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"url":u} for i,(n,u) in enumerate(items)]}
    return _json.dumps(d, ensure_ascii=False)

def launch_transform(name, content):
    if name == "404.html":
        # The error page ships in production dress but stays out of the index:
        # strip the preview strip and footer wording, keep its noindex meta.
        content = re.sub(r'<div class="pstrip">.*?</div>\s*', '', content, count=1, flags=re.S)
        content = re.sub(r"<title>.*?</title>", "<title>Page not found — Ontario Supported Living</title>", content, count=1)
        content = content.replace("Preview only — not launched. “Ontario Supported Living” is a preview name; clearance is outstanding. Nothing here collects real applications yet.",
                                  "Ontario Supported Living — a free Ontario community for families and screened operators. Applications are reviewed by a human, in batches.")
        content = content.replace('</body>', f'<script>window.OSL_FORM_ENDPOINT="{FORM_ENDPOINT}";</script></body>', 1)
        return content
    if name in PUBLIC_PAGES:
        title, desc, ogt, _k = SEO[name]
        content = re.sub(r"<title>.*?</title>", "<title>"+title+"</title>", content, count=1)
        content = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="'+desc+'">', content, count=1)
        content = content.replace('<meta name="robots" content="noindex">', '', 1)
        content = re.sub(r'<div class="pstrip">.*?</div>\s*', '', content, count=1, flags=re.S)
        url = CANON_BASE + ("/" if name == "index.html" else "/" + name[:-5])
        ogimg = CANON_BASE + "/img/hero-toronto-street.jpg"
        head = (f'<link rel="canonical" href="{url}">'
                f'<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">'
                f'<meta property="og:type" content="{ogt}"><meta property="og:url" content="{url}">'
                f'<meta property="og:image" content="{ogimg}"><meta property="og:site_name" content="{NAME}">'
                f'<meta property="og:locale" content="en_CA">'
                f'<meta name="twitter:card" content="summary_large_image">'
                f'<meta name="twitter:title" content="{title}"><meta name="twitter:description" content="{desc}">'
                f'<meta name="twitter:image" content="{ogimg}">')
        ld = _ld(name, title, desc, url)
        if ld: head += f'<script type="application/ld+json">{ld}</script>'
        if name == "index.html":
            import json as _json2
            ws = {"@context":"https://schema.org","@type":"WebSite","name":NAME,"url":CANON_BASE+"/",
                  "inLanguage":"en-CA","publisher":{"@type":"Organization","name":NAME,"url":CANON_BASE+"/"}}
            head += f'<script type="application/ld+json">{_json2.dumps(ws, ensure_ascii=False)}</script>'
        content = content.replace('</head>', head + '</head>', 1)
        content = content.replace("Preview only — not launched. “Ontario Supported Living” is a preview name; clearance is outstanding. Nothing here collects real applications yet.",
                                  "Ontario Supported Living — a free Ontario community for families and screened operators. Applications are reviewed by a human, in batches.")
    else:
        content = re.sub(r"<title>(.*?) — Ontario Supported Living \(preview\)</title>", r"<title>\1 — Ontario Supported Living</title>", content, count=1)
    content = content.replace('</body>', f'<script>window.OSL_FORM_ENDPOINT="{FORM_ENDPOINT}";</script></body>', 1)
    return content

def write(name, content):
    if LAUNCH: content = launch_transform(name, content)
    (OUT/name).write_text(content); print(name, len(content))

# ---------------- FEED ----------------
stories_data=[("Start here","door","operator-start.html",1),("Month-end","desk","space-month-end.html",1),
 ("QAM & policy","binder","spaces.html#qam",1),("Lessons","phone","watch.html",1),
 ("Live session","table","events.html",0),("Files","clock","resources.html",0),("Learn","binder","education.html",0)]
stories="".join(f'''<a class="story" href="{h}"><span class="ring {"" if on else "plain"}"><span>{t[:1]}</span></span><small>{t}</small></a>''' for t,k,h,on in stories_data)

reels_data=[("Time one home, together","Written explainer · read it now","desk"),
 ("Whose rule is it, really?","Written explainer · read it now","binder"),
 ("Roles decided on a calm day","Written explainer · read it now","clock"),
 ("The binder half the team works around","Written explainer · read it now","phone"),
 ("Findable beats dressed up","Written explainer · read it now","door")]
def reel_rail():
    r="".join(f'''<a class="reel" href="education.html"><span class="rimg">{scene(k,480,300)}</span>
     <span class="rcap"><b>{t}</b><small>{s}</small></span></a>''' for t,s,k in reels_data)
    return f'''<section><div class="secthead"><h2>Lessons</h2><a href="watch.html">Open lessons</a></div>
    <div class="reels">{r}</div>
    <p style="font-size:12.5px;color:var(--mut);padding:2px 2px 0">These topics are published as written explainers you can read now. No video has been filmed and none is claimed — the artwork is illustrative cover art only.</p></section>'''

index_main=f'''
<section class="surface deskhead">
 <div class="body">
  <div class="deskrow">
   <div class="grow">
    <h1>Operators</h1>
    <p class="gmeta">{ic("lock","sm")} <b>Private door</b> · Screened members only · Ontario · Adult developmental services · 1–15 homes · Families cannot see this</p>
    <p class="desc">A free community for operators running supported group-living or intensive-support homes — peer help, short teaching, blank tools and a monthly live working session. Optional paid operator help is clearly labelled, client information never goes in here, and nothing is ever sold to families.</p>
   </div>
   <dl class="dstatus">
    <div><dt>Cost</dt><dd>Free</dd></div>
    <div><dt>Opens</dt><dd>At 25 verified founding people</dd></div>
    <div><dt>Members</dt><dd>None yet</dd></div>
   </dl>
  </div>
  <div class="gacts"><a class="btn" href="operator-join.html">{ic("plus","sm")} Request a seat</a>
  <a class="btn grey" href="education.html">{ic("book","sm")} Start learning</a>
  <a class="btn grey" href="search.html" aria-label="Search the operator door">{ic("search","sm")} Search</a></div>
  <nav class="tabs"><a class="on" href="operators.html">Feed</a><a href="watch.html">Lessons</a><a href="spaces.html">Spaces</a><a href="education.html">Learn</a><a href="events.html">Events</a><a href="resources.html">Files</a><a href="members.html">Membership</a><a href="services.html">Services</a></nav>
 </div>
</section>


<div class="feed">
 <section class="surface composer">
  <div class="in"><span class="av grey">You</span><button class="box" data-composer aria-expanded="false">Ask operators something… (posting opens for screened members)</button></div>
  <div class="composer-note" data-composer-note hidden><p><b>Posting opens at launch, for screened members.</b> This community is still a preview — there are no accounts and no posts yet, so this box cannot take a post today. When the feed opens, screened operator members write here, and a human reviews every post before it appears. Until then, the working parts of this door are the <a href="education.html" style="color:var(--vio-d);font-weight:700">lessons</a>, the blank tools and each space's pinned rules.</p></div>
  <div class="acts">
   <span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("live")} Go live</span>
   <span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("img")} Photo / video</span>
   <span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("poll")} Poll</span>
   <span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("file")} Blank file</span>
  </div>
  <p style="font-size:12px;color:var(--faint);padding:2px 4px 6px">Composer is a preview. Uploads would start off, post approval on, and identifying detail comes down first.</p>
 </section>

 <article class="surface post">
  <div class="pinbar">{ic("pin","sm")} Pinned by the host</div>
  {phead("H","dark","Host","Announcements · preview wording",'<span class="tag vio">Host</span><span class="tag">Disclosed interest</span>')}
  <div class="pad"><h3>Before anyone posts: what this room is, and what never goes in it</h3>
  <div class="txt"><p>One rulebook — Ontario adult developmental services — so the answers you get are about your regulation, your funder and your month-end, not somebody else's sector.</p>
  <p><b>Systems, counts and hours only.</b> No names, no photos, no incident stories, no home addresses. General information only: you, your funder, your lawyer and your clinicians make the determinations.</p>
  <p>The room opens when 25 verified founding people are committed. Fewer than that, it does not open and the clock never starts.</p></div></div>
  {actions()}
  <div class="comments"><div class="write"><span class="av grey sm">You</span><span class="box">Comments open for screened members…</span></div></div>
 </article>

 <article class="surface post">
  {phead("EX","teal","Example operator","Month-end &amp; logs · fictional layout example, no date",'<span class="tag ex">Example post</span>')}
  <div class="pad"><h3><a href="thread.html">Where do you catch a missing entry: next morning, or month-end?</a></h3>
  <div class="txt"><p>Ours is already old when somebody finds it. What daily or weekly routine catches gaps sooner, without adding another form for staff to fill in?</p>
  <p>Happy to compare counts and hours. Nothing about any person or home, obviously.</p></div></div>
  <div class="reactline"><span class="rdots"><i style="background:#b4441a">{ic("heart")}</i><i style="background:#292524">{ic("thumb")}</i></span> Reactions and reply counts appear here once real members exist — none are invented.</div>
  {actions()}
  <div class="comments">
   <div class="comment"><span class="av dark sm">H</span><div><div class="bub"><b>Host <span class="tag vio">Preview wording</span></b>
   Try naming three things before adding any tool. Name the owner of the close. Name what a finished month contains. Name the first checkpoint where a gap should surface. Late entries stay labelled late, with the actual writing time.</div>
   <div class="cacts"><span>Like</span><span>Reply</span><span><a href="article-month-end.html" style="color:var(--vio-d)">Month-end, honestly</a></span></div></div></div>
   <div class="write"><span class="av grey sm">You</span><span class="box">Write a comment… (disabled in preview)</span></div>
  </div>
 </article>

 {reel_rail()}

 <article class="surface post">
  {phead("H","dark","Host","Learn · draft lesson, host preview &amp; fact check pending",'<span class="tag vio">Lesson</span>')}
  <div class="pad"><div class="txt"><p>First lesson in the classroom. Every small operator knows the shape of the first week of the month. A new month is already running while the old one is still open on somebody's desk. So we time it before we fix it.</p></div></div>
  <a class="media" href="article-month-end.html">{scene("desk")}
   <span class="cap"><small>LEARN · MONTH-END · 7 MIN READ</small><b>Month-end, honestly</b></span></a>
  {actions()}
 </article>

 <article class="surface post">
  {phead("EX","pink","Example poll","Paper to system · fictional layout example",'<span class="tag ex">Example poll</span>')}
  <div class="pad"><h3>What does your team actually write in at shift end?</h3>
  <div class="poll">{''.join(f'<div class="opt"><span class="dot"></span>{o}</div>' for o in ["Binders, then somebody re-types it","A spreadsheet one person owns","Software half the team uses","Software the whole team uses"])}</div>
  <p style="font-size:12.5px;color:var(--mut);padding-top:10px">Voting is disabled and no percentages are shown — nobody has voted, because nobody is here yet.</p></div>
  {actions()}
 </article>

 <article class="surface post">
  {phead("H","dark","Host","Events &amp; live · founding session",'<span class="tag coral">Live session</span>')}
  <div class="pad"><h3><a href="event-month-end.html">Month-End Without the Chase</a></h3>
  <div class="txt"><p>A planned 45-minute working session each month: brief teaching, operators comparing systems, a short close. Blank material and fictional examples only — nothing on screen from a real home.</p></div></div>
  <a class="media" href="events.html">{scene("table")}<span class="play"><i>{ic("play")}</i></span><span class="dur">45 min · planned</span></a>
  <div class="pad" style="padding-top:13px;display:flex;gap:9px;flex-wrap:wrap"><a class="btn" href="event-month-end.html">See the session</a><a class="btn grey" href="event-month-end.html">RSVP on the session page</a></div>
  {actions()}
 </article>

 <article class="surface post">
  {phead("H","dark","Host","Files &amp; tools · blank tools",'<span class="tag teal">File</span>')}
  <div class="pad"><div class="txt"><p>Tools, not ebooks. Every file is blank by design: adapt it inside your organization, and never share a filled copy — here or anywhere.</p></div></div>
  <a class="linkrow" href="resources.html"><span class="lt">{scene("binder",480,360)}</span>
   <span class="lb"><small>Files</small><b>Month-end chase list, clock map, self-check and more</b><p>Draft templates from the pack. None is approved for public download yet.</p></span></a>
  {actions()}
 </article>

 <article class="surface post">
  {phead("H","dark","Host","Learn · draft lesson, host preview &amp; fact check pending",'<span class="tag vio">Lesson</span>')}
  <div class="pad"><h3><a href="article-qam-log.html">Adult QAM does not prescribe your daily log</a></h3>
  <div class="txt"><p>Four layers sit on every form you use. Only one of them is the regulation. Source every field before you shorten anything.</p></div></div>
  <a class="linkrow" href="article-qam-log.html"><span class="lt">{scene("binder",480,360)}</span>
   <span class="lb"><small>Law · Funder · Policy</small><b>What QAM does not prescribe</b><p>8 min read · sources and limits printed in the article</p></span></a>
  {actions()}
 </article>

 <section class="surface"><div class="empty"><span class="nic vio">{ic("users")}</span>
  <h3>That's the whole feed — honestly</h3>
  <p>There are no members or posts yet, so there is no activity to scroll. The examples above show how it will read, and they come out before opening.</p>
  <p style="margin-top:16px"><a class="btn" href="operator-join.html">Request a founding seat</a></p></div></section>
</div>'''
write("operators.html", page("Feed","feed",index_main))

# ---------------- SPACES / SPACE / THREAD ----------------
def sheet(head, body): return f'<section class="surface sheet">{head}{body}</section>'
def shead(title, desc, crumb=""):
    return f'<div class="shead">{f"<p class=crumb>{crumb}</p>" if crumb else ""}<h1>{title}</h1><p class="desc">{desc}</p></div>'

space_rows=""
SPACE_PAGES={"month-end":"space-month-end.html","qam":"space-qam.html","inspection":"space-inspection.html","people":"space-people.html","money":"space-money.html","paper":"space-paper.html"}
for s,t,k,d in SPACES:
    href=SPACE_PAGES[s]
    space_rows+=f'''<a class="row" data-cat="operator" data-row id="{s}" href="{href}">{gthumb(k)}
    <span class="grow"><b class="t">{t}</b><p>{d}</p>
    <p style="margin-top:6px"><span class="tag">Private</span> <span class="tag">Systems only</span> <span class="tag">Post approval on</span></p></span>
    <span class="end"><span class="tag">Empty</span></span><span class="chev">{ic("chev")}</span></a>'''
write("spaces.html", page("Spaces","spaces", sheet(
 shead("Spaces","Two shared, host-led spaces and nine private operator spaces — one rulebook, nineteen spaces across both doors. There are no members or posts yet, so there are no activity counts and no seeded questions. Family spaces are not listed here, because in the real community this door cannot see them at all."),
 filterbar([("All spaces",""),("Shared","shared"),("Operator door","operator"),("Later","later")]) + f'''
 <p class="sectlabel" data-cat="shared">Shared · host-led · both doors</p>
 <a class="row" data-cat="shared" data-row href="operator-announcements.html">{gthumb("table")}<span class="grow"><b class="t">Announcements</b><p>House rules, what changed, session dates once they are real. Host posts only.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" data-cat="shared" data-row href="events.html#shared">{gthumb("table")}<span class="grow"><b class="t">Shared Events</b><p>Occasional joint information sessions. Questions screened first; no cases, no pitches, no vacancy promotion.</p></span><span class="chev">{ic("chev")}</span></a>
 <p class="sectlabel" data-cat="operator">Operator door · nine · private</p>
 <a class="row" data-cat="operator" data-row href="operator-start.html">{gthumb("door")}<span class="grow"><b class="t">Operator Start Here</b><p>Screening, the no-client-information rule, and how the first month works.</p></span><span class="end"><span class="tag">Empty</span></span><span class="chev">{ic("chev")}</span></a>
 {space_rows}
 <a class="row" data-cat="operator" data-row href="education.html">{gthumb("binder")}<span class="grow"><b class="t">Learn &amp; Files</b><p>Lessons plus blank tools, one space. Blank by design; master copies kept outside the platform.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" data-cat="operator" data-row href="events.html">{gthumb("table")}<span class="grow"><b class="t">Operator Events &amp; Live</b><p>Working sessions for screened members. No real records on screen, ever.</p></span><span class="chev">{ic("chev")}</span></a>
 <p class="sectlabel" data-cat="later" id="regions">Later rooms · regions &amp; other rulebooks</p>
 <div class="row" data-cat="later" data-row><span class="nic teal" style="width:56px;height:56px;border-radius:13px;display:grid;place-items:center">{ic("pinloc")}</span>
  <span class="grow"><b class="t">Ontario region rooms</b><p>The Greater Toronto Area (GTA), Hamilton–Niagara, London, Ottawa, North and the rest. A room opens only once a real group exists — never three people and an echo.</p></span><span class="tag">Later</span></div>
 <div class="row" data-cat="later" data-row><span class="nic grey" style="width:56px;height:56px;border-radius:13px;display:grid;place-items:center">{ic("lock")}</span>
  <span class="grow"><b class="t">Other sectors, other rooms</b><p>Children's services, retirement, long-term care and other provinces run different rulebooks. Not a judgement — different rooms, later, if this one works.</p></span><span class="tag">Later</span></div>
 <div class="row" data-cat="later" data-row><span class="nic grey" style="width:56px;height:56px;border-radius:13px;display:grid;place-items:center">{ic("lock")}</span>
  <span class="grow"><b class="t">No chat, no DMs, no global directory</b><p>Chat and direct messages cannot be reviewed before they appear, so they do not exist at launch. One space is held spare for whatever the platform trial proves counts.</p></span><span class="tag">By design</span></div>
 <p class="note"><b>Not monitored around the clock.</b> A forum is never an emergency line or a reporting channel. Anything suggesting abuse, neglect, imminent harm or a reportable occurrence gets the fixed escalate-now response, and nobody investigates in public. <a href="help.html" style="color:var(--vio-d);font-weight:750">Help routes</a></p>''')))

write("space-month-end.html", page("Month-end & logs","spaces", f'''
<section class="surface ghead"><div class="cover" style="height:150px">{scene("desk",1200,400)}<span class="covtag">Illustrative photograph</span></div>
 <div class="body"><p class="crumb"><a href="spaces.html">Spaces</a> › Month-end &amp; logs</p>
 <h1>Month-end &amp; logs</h1>
 <p class="gmeta">{ic("lock","sm")} <b>Private space</b> · Systems, counts and hours only · Post approval on</p>
 <p class="desc">Close routines, chase lists, shift-end writing, and where a missing entry first becomes visible.</p>
 <nav class="tabs"><a class="on" href="space-month-end.html">Discussion</a><a href="education.html">Lessons</a><a href="resources.html">Files</a><a href="members.html">Membership</a></nav></div></section>
<div class="feed">
 <section class="surface composer"><div class="in"><span class="av grey">You</span><button class="box" data-composer aria-expanded="false">Write something… (screened members only)</button></div>
 <div class="acts"><span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("img")} Photo / video</span><span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("poll")} Poll</span><span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("file")} Blank file</span></div>
 <div class="composer-note" data-composer-note hidden><p><b>Posting opens at launch, for screened members.</b> This community is still a preview — there are no accounts and no posts yet, so this box cannot take a post today. When this space opens, screened operator members write here, and a human reviews every post before it appears.</p></div></section>
 <section class="surface sheet"><p class="sectlabel">Topics</p>
  <a class="row" href="thread.html"><span class="av teal">EX</span>
   <span class="grow"><b class="t">Where do you catch a missing entry: next morning, or month-end?</b>
   <p>Illustrative layout only · no person, home, date or case behind it · no reply or view counts invented</p></span>
   <span class="tag ex">Example</span></a>
  <div class="empty"><span class="nic vio">{ic("comment")}</span><h3>No real topics yet</h3>
  <p>One clearly fictional example so the reading experience can be judged. It is not a member, not a question anyone asked, and it would be removed before opening.</p></div>
 </section>
</div>'''))

write("thread.html", page("Example thread","spaces", f'''
<p class="crumb" style="padding:2px 4px 10px"><a href="spaces.html">Spaces</a> › <a href="space-month-end.html">Month-end &amp; logs</a> › Example thread</p>
<article class="surface post">
 {phead("EX","teal","Example operator","Month-end &amp; logs · fictional, no date",'<span class="tag ex">Example post</span>')}
 <div class="pad"><h1 class="threadtitle">Where do you catch a missing entry: next morning, or month-end?</h1>
 <div class="txt"><p>Ours is already old when somebody finds it. What daily or weekly routine catches gaps sooner, without adding another form for staff to fill in?</p>
 <p>Happy to compare counts and hours. Nothing about any person or home, obviously.</p></div></div>
 <div class="reactline">{ic("eye","sm")} No view, reply or reaction counts are invented in this preview.</div>
 {actions()}
 <div class="comments" style="border-top:1px solid var(--line);padding-top:14px">
  <div class="comment"><span class="av dark sm">H</span><div><div class="bub"><b>Host <span class="tag vio">Host</span> <span class="tag">Disclosed interest</span></b>
  Try naming three things before adding any tool. Name the owner of the close. Name what a finished month contains. Name the first checkpoint where a gap should surface. In the draft article we time one home — assembly, missing or late items, duplicate versions, chasing hours — because the fix depends on which of those is actually eating the week.
  <br><br>Counts and systems only in here, please. Late entries stay labelled late, with the actual writing time.</div>
  <div class="cacts"><span>Like</span><span>Reply</span><span><a href="article-month-end.html" style="color:var(--vio-d)">Month-end, honestly</a></span><span><a href="resources.html" style="color:var(--vio-d)">Blank chase list</a></span></div></div></div>
  <div class="write"><span class="av grey sm">You</span><span class="box">Your reply — disabled in preview. Posting would open only for screened members, after the launch gates clear, with post approval on.</span></div>
 </div>
</article>
<section class="surface sheet" style="margin-top:14px"><p class="sectlabel">Keep going</p>
 <a class="row" href="article-month-end.html">{gthumb("desk")}<span class="grow"><b class="t">Month-end, honestly</b><p>Draft lesson · 7 min read</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="resources.html">{gthumb("binder")}<span class="grow"><b class="t">Month-end chase list</b><p>Blank tool · CSV file</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="events.html">{gthumb("table")}<span class="grow"><b class="t">Month-End Without the Chase</b><p>Working session · date set with the founding group</p></span><span class="chev">{ic("chev")}</span></a>
</section>'''))

# ---- V9: detail pages for the remaining operator discussion spaces ----
def op_space(file, slug, title, kind, desc, rules, links, first_action, empty_title="No topics yet"):
    linkrows="".join(f'<a class="row" href="{h}">{gthumb(k)}<span class="grow"><b class="t">{t}</b><p>{d}</p></span><span class="chev">{ic("chev")}</span></a>' for h,t,d,k in links)
    rules_html="".join(f"<p>{r}</p>" for r in rules)
    write(file, page(title.replace("&amp;","&"),"spaces", f'''
<section class="surface ghead">
 <div class="body" style="padding-top:18px"><p class="crumb"><a href="spaces.html">Spaces</a> › {title}</p>
 <h1>{title}</h1>
 <p class="gmeta">{ic("lock","sm")} <b>Private space</b> · Operator door only · Post approval on</p>
 <p class="desc">{desc}</p>
 <nav class="tabs"><a class="on" href="{file}">Discussion</a><a href="education.html">Lessons</a><a href="resources.html">Files</a><a href="members.html">Membership</a></nav></div></section>
<div class="feed">
 <section class="surface composer"><div class="in"><span class="av grey">You</span><button class="box" data-composer aria-expanded="false">Write something… (screened members only)</button></div>
 <div class="acts"><span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("img")} Photo / video</span><span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("poll")} Poll</span><span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("file")} Blank file</span></div>
 <div class="composer-note" data-composer-note hidden><p><b>Posting opens at launch, for screened members.</b> This community is still a preview — there are no accounts and no posts yet, so this box cannot take a post today. When this space opens, screened operator members write here, and a human reviews every post before it appears.</p></div>
 <p style="font-size:12px;color:var(--faint);padding:2px 4px 6px">Composer is a preview. Uploads would start off, post approval on, and identifying detail comes down first.</p></section>
 <article class="surface post"><div class="pinbar">{ic("pin","sm")} Pinned by the host · the rules of this room</div>
  {phead("H","dark","Host",title+" · preview wording",'<span class="tag vio">House rules</span>')}
  <div class="pad"><div class="txt">{rules_html}</div></div>
  {actions()}</article>
 <section class="surface sheet"><p class="sectlabel">Start with these</p>{linkrows}
  <div class="empty"><span class="nic vio">{ic("comment")}</span><h3>{empty_title}</h3>
  <p>{first_action}</p></div>
 </section>
</div>'''))

op_space("space-qam.html","qam","QAM &amp; policy","binder",
 "Quality Assurance Measures (QAM): whose rule is it — regulation, contract, policy or habit — and where does the proof live?",
 ["<b>Source every field before you shorten anything.</b> Four layers sit on every form: the regulation, the funder contract, your own policy, and habit. Only one of them is the law.",
  "<b>General information only.</b> Nothing here is a compliance determination for your home — that call belongs to you, your funder and your lawyer.",
  "<b>Systems, counts and hours only.</b> No real files, no inspection stories that identify a home, no screenshots of any system."],
 [("article-qam-log.html","Adult QAM does not prescribe your daily log","Draft lesson · 8 min read","binder"),
  ("article-clocks.html","Serious Occurrence clocks, in general terms","Draft lesson · 7 min read","clock"),
  ("resources.html","Law–funder–policy clock map","Blank tool · CSV","binder")],
 "When this room opens, the first topic is a system question, not a case: which field on your busiest form have you never sourced? Bring the layer you think it belongs to — regulation, contract, policy or habit — and the room works it through with you.", empty_title="No topics yet")
op_space("space-inspection.html","inspection","Inspection readiness","door",
 "File order and findability, without dressing anything up for the visit.",
 ["<b>Readiness is a filing system, not a performance.</b> If a record cannot be found on an ordinary Tuesday, it does not exist for an inspector either.",
  "<b>No dressing anything up.</b> No backdating, no completing another person's record, no recreating what was never written. Late stays labelled late.",
  "<b>No real files.</b> Talk about order, owners and checkpoints — never the contents of a person's file."],
 [("resources.html","Inspection-readiness checklist","Blank tool · CSV","binder"),
  ("article-month-end.html","Month-end, honestly","Draft lesson · 7 min read","desk"),
  ("resources.html","Documentation self-check","Blank tool · printable","binder")],
 "When this room opens, the first topic is a findability test you can run this week: pick five records your home produces and time how long each takes to find. Bring the times — counts only — and compare systems.", empty_title="Nothing posted yet")
op_space("space-people.html","people","People &amp; training","table",
 "Expiry systems and staff-file order. Systems only; no personnel detail about any worker, ever.",
 ["<b>Systems, not people.</b> No names, no situations, no “one of my staff…” stories. If a post could identify a worker, it does not belong here.",
  "<b>Expiries are a calendar problem.</b> Dates, owners and lead time — the fix is a tracker and a rhythm, not a better memory.",
  "<b>No employment advice for a specific case.</b> General systems only; your HR and legal questions go to your own advisors."],
 [("resources.html","Training expiry tracker","Blank tool · CSV","binder"),
  ("article-clocks.html","Serious Occurrence clocks, in general terms","Roles decided on a calm day · 7 min read","clock"),
  ("education.html","Learn &amp; Files","Lessons plus blank tools","binder")],
 "When this room opens, the first topic is your expiry horizon: how many days before a training or check expires does your current system warn you — and who owns the warning? Bring the number of days, not the names.", empty_title="No threads yet")
op_space("space-money.html","money","Money &amp; property","phone",
 "Paperwork systems for funds and belongings. Counts and process only — no financial or medication advice, and no real amounts tied to a person.",
 ["<b>Process, never a person's money.</b> No amounts tied to anyone, no account details, no photos of belongings or receipts with names.",
  "<b>No financial or medication advice.</b> How a count is witnessed, logged and reconciled is a system question; what a person should do with their money is not this room's call.",
  "<b>Two signatures, one rhythm.</b> If your system depends on one trusted person remembering, it is not a system yet."],
 [("resources.html","Month-end chase list","The four numbers and the checkpoint · CSV","binder"),
  ("article-month-end.html","Month-end, honestly","Draft lesson · 7 min read","desk"),
  ("space-month-end.html","Month-end &amp; logs","The close-routines room","desk")],
 "When this room opens, the first topic is the count: walk your money-and-property paperwork from transaction to filed proof and count the hands it passes through. Bring the count and where it stalls — never an amount.", empty_title="No counts shared yet")
op_space("space-paper.html","paper","Paper to system","clock",
 "Honest talk about binders, spreadsheets and the software staff actually use — what survives a busy shift, and what only looks good in a demo.",
 ["<b>What staff actually use wins.</b> A perfect system nobody opens at 2 a.m. is a binder with extra steps.",
  "<b>No vendor selling.</b> If you sell, build or resell a tool discussed here, disclose the interest in the post — or do not post. Undisclosed pitches are removed.",
  "<b>Compare workflows, not screenshots.</b> No screenshots of any live system; describe the steps in words, with counts and hours."],
 [("education.html","Learn &amp; Files","Lessons plus blank tools","binder"),
  ("resources.html","Files &amp; tools","Blank tools, ready to download","binder"),
  ("space-month-end.html","Month-end &amp; logs","Where the paperwork lands","desk")],
 "When this room opens, the first topic is a show-your-workflow: describe your shift-end writing path step by step — where it starts, who touches it, where it sleeps. Words and counts only, no screenshots.", empty_title="No workflows posted yet")

# ---------------- WATCH ----------------
vids=""
for t,s,k,href in [("Time one home, together","Assembly, gaps, duplicates, chasing hours — the four numbers.","desk","article-month-end.html"),
 ("Whose rule is it, really?","Regulation, contract, policy or habit. Source the field first.","binder","article-qam-log.html"),
 ("Roles decided on a calm day","Short clocks are rehearsal problems, in general terms only.","clock","article-clocks.html")]:
    vids+=f'''<article class="wrow"><a class="wth" href="{href}" aria-label="Read: {t}">{scene(k,640,360)}</a>
     <div class="wbd"><h3>{t}</h3><p>{s}</p>
     <p style="margin-top:10px"><a class="btn grey" style="padding:8px 14px" href="{href}">Read the lesson</a></p></div></article>'''
write("watch.html", page("Lessons","watch", f'''
<div class="secthead"><h1 class="watchtitle">Lessons</h1><a href="education.html">All lessons</a></div>
<p style="font-size:13.5px;color:var(--mut);padding:0 2px 14px">Short teaching for the way operators actually read between shifts. <b>No video has been filmed, and none is claimed.</b> Each topic below is a finished written explainer — open it and read it now. Blank material and fictional examples only, ever.</p>
<div class="watchfeed">{vids}</div>'''))

# ---------------- LEARN + ARTICLES ----------------
pillars=[("Month-end","Draft in this preview.","desk","article-month-end.html","Draft"),
 ("The log at shift end","","phone","","Planned"),
 ("Law, funder, policy","Draft in this preview.","binder","article-qam-log.html","Draft"),
 ("Serious Occurrence readiness","Draft in this preview, in general terms.","clock","article-clocks.html","Draft"),
 ("Staff files and screening","","table","","Planned"),
 ("Money and property paperwork","","phone","","Planned"),
 ("Paper to system","","desk","","Planned"),
 ("Small-operator basics","","door","","Planned")]
prows=""
for i,(t,d,k,h,st) in enumerate(pillars,1):
    inner=f'''{gthumb(k)}<span class="grow"><b class="t">{i}. {t}</b><p>{d}</p></span>
    <span class="tag {"vio" if st=="Draft" else ""}">{st}</span>{f'<span class="chev">{ic("chev")}</span>' if h else ic("lock","sm")}'''
    cat="draft" if st=="Draft" else "planned"
    prows+= f'<a class="row" data-cat="{cat}" data-row href="{h}">{inner}</a>' if h else f'<div class="row" data-cat="{cat}" data-row>{inner}</div>'
arows="".join(f'''<a class="row" data-cat="draft" data-row href="{h}">{gthumb(k)}<span class="grow"><b class="t">{t}</b><p>{d}</p><p style="margin-top:5px"><span class="tag">{c}</span> <span class="tag amber">Draft · preview pending</span></p></span>
 <span class="end"><small style="color:var(--mut)">{r}</small></span></a>''' for h,t,d,c,r,k in ARTICLES)
write("education.html", page("Learn","learn", f'''
{reel_rail()}
<section class="surface sheet" style="margin-top:16px">
 {shead("Learn","Short lessons for operators, written from the paperwork as it actually works. Each one names its sources, labels practice opinion as opinion, and prints its limits in the article itself. The drafts below are awaiting the host's preview and fact check.")}
 {filterbar([("All lessons",""),("Drafts in preview","draft"),("Planned","planned")])}
 <nav class="tabs" style="margin:0 22px 6px;border-top:0"><a href="watch.html">Shorts</a><a href="events.html">Live</a><a href="resources.html">Blank tools</a></nav>
 {arows}
 <p class="sectlabel" data-cat="draft planned">The classroom · eight pillars, one a week</p>
 <p class="note" data-cat="draft planned" style="border:0;background:#fff;padding-top:4px">The planned teaching map for the 90-day test — twelve articles if the cadence holds, each tied to a blank tool or a forum question. Planned means planned: none of the unwritten pieces is dressed up as published.</p>
 {prows}
</section>'''))

def extract_prose(fname):
    t=(V2/fname).read_text()
    i=t.find('<div class="prose">'); assert i>=0, fname
    j=i+len('<div class="prose">'); depth=1; k=j
    for m in re.finditer(r'<div\b|</div>', t[j:]):
        depth += 1 if m.group(0).startswith('<div') else -1
        if depth==0: k=j+m.start(); break
    body=t[j:k]
    body=body.replace('href="blog.html"','href="education.html"').replace('href="forum.html"','href="spaces.html"')
    # QA 2026-12-15: AlayaCare source units are organizations, not respondents
    body=body.replace("found 68% naming limited staff time and capacity as the biggest barrier to quality care, 41% reporting paper-based logs, and 34% calling manual data entry and reconciliation their biggest billing and reporting friction.",
      "reported 68% of organizations identifying limited staff time and capacity as their single biggest barrier to quality care, 41% of organizations using paper-based logs, and 34% identifying manual data entry and reconciliation as their biggest source of billing and reporting friction. The n=164 is professionals who responded; those findings are reported by the source at the organization level, so they are not a headcount of respondents.")
    # standfirst
    sm=re.search(r'<p class="standfirst">(.*?)</p>', t, re.S)
    return (sm.group(1).strip() if sm else ""), body

for h,t,d,c,r,k in ARTICLES:
    stand, body = extract_prose(h)
    others="".join(f'<a class="row" href="{oh}">{gthumb(ok)}<span class="grow"><b class="t">{ot}</b><p>{oc} · {orr}</p></span><span class="chev">{ic("chev")}</span></a>'
                   for oh,ot,od,oc,orr,ok in ARTICLES if oh!=h)
    write(h, page(t,"learn", f'''
<article class="surface sheet">
 <div class="shead"><p class="crumb"><a href="education.html">Learn</a> › {c}</p>
 <h1>{t}</h1><p class="desc">{stand or d}</p>
 <div class="phead" style="margin-top:16px"><span class="av dark">H</span>
 <span><span class="who">Host <span class="tag amber">Draft · host preview &amp; fact check pending</span></span>
 <span class="meta">Ontario · Adult developmental services · {r} · General information · Sources below</span></span></div></div>
 <div class="media" style="margin:0">{scene(k)}<span class="covtag" style="position:absolute;right:12px;bottom:12px;background:rgba(10,8,18,.72);color:#fff;font-size:11px;font-weight:700;padding:5px 10px;border-radius:7px">Illustrative cover · no real home, person or record</span></div>
 <div class="prose">{body}</div>
 {actions()}
 <div class="comments"><div class="write"><span class="av grey sm">You</span><span class="box">Discuss this lesson… (screened members, at launch)</span></div></div>
</article>
<section class="surface sheet" style="margin-top:14px"><p class="sectlabel">Next lessons</p>{others}</section>'''))

# ---------------- EVENTS / FILES / MEMBERS ----------------
cal=calendar.Calendar(firstweekday=6)
weeks=cal.monthdayscalendar(2026,12)
cells="".join(f'<span class="dow">{d}</span>' for d in ["SUN","MON","TUE","WED","THU","FRI","SAT"])
for wk in weeks:
    for d in wk:
        cells+= '<span class="d"></span>' if d==0 else (f'<span class="d today"><i>{d}</i></span>' if d==15 else f'<span class="d">{d}</span>')
write("events.html", page("Events & live","events", f'''
<section class="surface ghead"><div class="cover" style="height:170px">{scene("table",1200,440)}<span class="covtag">Illustrative photograph — not a member home or person</span></div>
 <div class="body"><p class="gmeta"><span class="tag coral">Live working session</span><span class="tag teal">Founding session</span></p>
 <h1>Month-End Without the Chase</h1>
 <p class="desc" style="margin-top:7px">A 45-minute working session each month: brief teaching, operators comparing systems, a short close. The first date is set when the founding group confirms — that is the designed state, not a missing detail. Blank material and fictional examples only — nothing on screen from a real home.</p>
 <div class="gacts"><a class="btn" href="operator-join.html">Request a founding seat</a><a class="btn grey" href="event-month-end.html">Full session page &amp; RSVP</a><a class="btn grey" href="article-month-end.html">Read the lesson first</a></div>
 <nav class="tabs"><a class="on" href="events.html">Upcoming</a><a href="watch.html">Replays &amp; shorts</a><a href="education.html">Lessons</a></nav></div></section>
<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">First session · founding group</p>
 <div class="row"><span class="nic amber" style="width:48px;height:48px;border-radius:12px;display:grid;place-items:center">{ic("cal")}</span>
  <span class="grow"><b class="t">Time one home, together</b>
  <p>Assembly time, missing or late items, duplicates, chasing hours. The session shows how to get the four numbers in one month — and how to read the pattern without sharing a single record.</p>
  <p style="margin-top:7px"><span class="tag">45 minutes</span> <span class="tag teal">Date set when the founding group confirms</span> <span class="tag teal">Blank material</span></p></span></div>
 <div class="formpad" style="border-top:1px solid var(--line);padding-top:18px">
  <p style="font-size:14px;color:#3d3d38"><b>How the session runs:</b> 10 minutes of teaching, then 25 minutes comparing systems with blank material on screen. The last 10 minutes close, and name one fix to try. Registration opens with the founding group — seats are requested on the <a href="operator-join.html" style="color:var(--vio-d);font-weight:700">screening page</a>, and the <a href="privacy.html" style="color:var(--vio-d);font-weight:700">Privacy Policy</a> explains what an application collects.</p></div>
 <p class="sectlabel" id="shared">Shared Events · both doors · host-led</p>
 <div class="row"><span class="nic amber" style="width:48px;height:48px;border-radius:12px;display:grid;place-items:center">{ic("cal")}</span>
  <span class="grow"><b class="t">Occasional joint information sessions</b>
  <p>Topics safe for both doors, questions pre-submitted and screened, operators identified as operators. No case discussion, no pitches, no vacancy promotion, no selling to families. The first one is scheduled once both founding groups exist.</p></span><span class="tag teal">Format set · date follows the founding groups</span></div>
 <p class="sectlabel">Honest small print</p>
 {''.join(f'<div class="row"><span class="nic grey" style="width:36px;height:36px;border-radius:50%;display:grid;place-items:center">{ic("check","sm")}</span><span class="grow"><p style="color:#3d3d38;font-size:14px">{x}</p></span></div>' for x in [
  "No attendance is claimed, because no session has run.",
  "Recording member discussion would require agreement first.",
  "Future topics come from members, once a real group exists.",
  "The session is teaching and peer comparison — not advice about any live situation."])}
</section>'''))

def rsvp_block(key, note):
    return f'''<div class="rsvp" data-rsvp="{key}">
 <p class="sectlabel">Your seat — on this device</p>
 <div class="rsvpbtns" role="group" aria-label="RSVP — preview, saved on this device only">
  <button type="button" class="btn grey" data-choice="Seat requested" aria-pressed="false">Request a seat</button>
  <button type="button" class="btn grey" data-choice="Interested" aria-pressed="false">I'm interested</button>
  <button type="button" class="btn grey" data-choice="Can't make it" aria-pressed="false">Can't make it</button>
 </div>
 <p data-rsvp-state style="font-size:13.5px;color:var(--mut);margin-top:10px">You have not answered on this device yet.</p>
 <p style="font-size:13.5px;color:var(--mut);margin-top:6px">{note}</p></div>'''

write("event-month-end.html", page("Month-End Without the Chase — session","events", f'''
<p class="crumb" style="padding:2px 4px 10px"><a href="events.html">Events</a> › Month-End Without the Chase</p>
<section class="surface ghead"><div class="cover" style="height:170px">{scene("binder",1200,440)}<span class="covtag">Illustrative photograph — not a member home or person</span></div>
 <div class="body"><p class="gmeta"><span class="tag coral">Live working session</span><span class="tag teal">Operator door</span></p>
 <h1>Month-End Without the Chase</h1>
 <p class="desc" style="margin-top:7px">The monthly 45-minute working session for screened operators. The first date is set when the founding group confirms — that is the designed state, not a missing detail.</p>
 <div class="gacts"><a class="btn grey" href="article-month-end.html">Read the lesson first</a><a class="btn grey" href="events.html">All events</a></div></div></section>
<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">How the 45 minutes run</p>
 {''.join(f'<div class="row"><span class="nic amber" style="width:40px;height:40px;border-radius:50%;display:grid;place-items:center">{ic("clock","sm")}</span><span class="grow"><b class="t">{t}</b><p>{d}</p></span></div>' for t,d in [
  ("10 minutes — teaching","One idea from the month-end lesson, worked on a fictional example. Nothing from a real home is ever on screen."),
  ("25 minutes — compare systems","Operators compare close routines using blank material: assembly time, missing or late items, duplicates, chasing hours."),
  ("10 minutes — close","One fix to try before next month, named out loud. No homework pile, no recording of member discussion without agreement first.")])}
 <p class="sectlabel">Bring</p>
 {''.join(f'<div class="row"><span class="nic teal" style="width:34px;height:34px;border-radius:50%;display:grid;place-items:center">{ic("check","sm")}</span><span class="grow"><p style="color:#3d3d38;font-size:14px">{x}</p></span></div>' for x in [
  "Your four numbers, from the lesson: assembly time, missing or late items, duplicates, chasing hours — counts only.",
  "One blank copy of your chase list or clock map, if you use one. Never a filled copy.",
  "Nothing about any person, home or live situation. The session is teaching and peer comparison, not advice about a live case."])}
 <div class="formpad" style="border-top:1px solid var(--line);padding-top:18px">{rsvp_block("event-month-end","No attendance list exists, because no session has run and no member has joined. At launch, requesting a seat sends your name to the host only. Who else could see the attendee list is a platform-trial test item. You would be told exactly who can see it before you RSVP.")}</div>
</section>'''))

files=[("Month-end chase list","The four numbers and the checkpoint, on one blank sheet.","Blank tool · CSV","downloads/month-end-chase-list.csv","vio","month-end"),
 ("Law–funder–policy clock map","Source every field before you shorten anything.","Blank tool · CSV","downloads/law-funder-policy-clock-map.csv","teal","readiness"),
 ("Training expiry tracker","Dates and owners, without personnel detail travelling.","Blank tool · CSV","downloads/training-expiry-tracker.csv","pink","people"),
 ("Documentation self-check","A blank, honest look at where the system stands.","Blank tool · printable","downloads/documentation-self-check.html","coral","readiness"),
 ("Inspection-readiness checklist","File order and findability, nothing dressed up.","Blank tool · CSV","downloads/inspection-readiness-checklist.csv","blue","readiness")]
frows="".join(f'''<a class="row" data-cat="{cat}" data-row href="{h}"><span class="nic {c}" style="width:48px;height:48px;border-radius:12px;display:grid;place-items:center">{ic("file")}</span>
 <span class="grow"><b class="t">{t}</b><p>{d}</p><p>{s} · blank by design</p></span>{ic("dl")}</a>''' for t,d,s,h,c,cat in files)
write("resources.html", page("Files & tools","files", sheet(
 shead("Files","Real blank tools, ready to download. Every one is blank by design: adapt it inside your organization, and never share a filled copy — here or anywhere."),
 filterbar([("All files",""),("Month-end","month-end"),("Readiness","readiness"),("People","people")]) + f'''
 {frows}
 <div class="row" data-cat="readiness" data-row><span class="nic grey" style="width:48px;height:48px;border-radius:12px;display:grid;place-items:center">{ic("lock")}</span>
  <span class="grow"><b class="t">Serious Occurrence clock &amp; roles worksheet</b><p>Held for the host's free-versus-paid decision. Not released in this preview.</p></span><span class="tag">Held</span></div>
 <a class="row" data-cat="month-end readiness people" data-row href="downloads/family-first-month-checklist.html"><span class="nic dark" style="width:48px;height:48px;border-radius:12px;display:grid;place-items:center">{ic("file")}</span>
  <span class="grow"><b class="t">Family first-month checklist</b><p>A printable blank checklist for families — one folder, one calendar, one contact list. Blank tool · printable.</p></span>{ic("dl")}</a>''')))

write("members.html", page("Membership","members", sheet(
 shead("Membership","Screened people, not agencies: operating now, Ontario adult developmental-services supported group living, 1–15 homes, with operations or budget say. No global member directory at launch — any directory would be door-scoped only, and only if platform trial testing proves it cannot leak across doors."),
 filterbar([("Everyone in preview",""),("Host","host"),("Example layout","example")]) + f'''
 <p class="note" style="border:0;background:#fff;padding-top:0">Role and region filters arrive with real screened members; there is nobody to filter by role yet.</p>
 <div class="row" data-cat="host" data-row><span class="av dark">H</span><span class="grow"><b class="t">Host</b><p>Runs the room · disclosed interest in the paid services</p></span><span class="tag vio">Host</span></div>
 <p class="sectlabel" data-cat="example">How a member row will look</p>
 <div class="row" data-cat="example" data-row><span class="av teal">EX</span><span class="grow"><b class="t">Example operator</b>
  <p>Owner · region only, never an address · homes count shown as a band</p>
  <p style="margin-top:5px"><span class="tag">Month-end &amp; logs</span> <span class="tag">Paper to system</span></p></span>
  <span class="tag ex">Example · not a real member</span></div>
 <div class="empty"><span class="nic vio">{ic("users")}</span><h3>No members yet</h3>
 <p>Fewer than 25 verified founding people committed means the room does not open and the clock never starts. No directory is padded, no count is invented.</p>
 <p style="margin-top:16px"><a class="btn" href="operator-join.html">Request a founding seat</a></p></div>''')))

# ---------------- SERVICES / JOIN ----------------
def svc(icon,cls,tag,title,desc,items,price,note,cta):
    lis="".join(f'<li>{ic("check")}<span>{x}</span></li>' for x in items)
    return f'''<div class="row" style="align-items:flex-start"><span class="nic {cls}" style="width:52px;height:52px;border-radius:14px;display:grid;place-items:center">{ic(icon)}</span>
    <span class="grow"><span class="tag {cls if cls in ("vio","teal","coral","amber") else ""}">{tag}</span>
    <b class="t" style="margin-top:7px;font-size:17px">{title}</b><p style="font-size:14px;color:#3d3d38">{desc}</p>
    <ul class="ticklist">{lis}</ul>
    <p style="margin-top:13px"><span class="price">{price}</span> <span class="svcmeta">{note}</span></p>
    <p style="margin-top:11px">{cta}</p></span></div>'''
write("services.html", page("Services","services", sheet(
 shead("Services","What an operator can actually get here, stated plainly. The community and the lessons are free. The 30-minute triage call is free and capped at four a month. The one paid step being tested — a documentation diagnostic for one home — is not on sale yet: no price is published, and nothing can be bought until the host approves its scope and price and the contract, insurance, privacy and tax gates clear."),
 svc("users","teal","Always free","The community itself",
  "Screened spaces, sourced teaching, blank tools and a monthly 45-minute working session for Ontario adult developmental-services operators running 1–15 homes. Free education is real education, not a teaser with the useful page torn out.",
  ["Operator spaces — systems, counts and hours only","Lessons with sources and limits printed in them","Blank checklists to adapt inside your organization"],
  "Free","No card, no trial clock. Opening waits for 25 verified founding people and the launch gates.",
  '<a class="btn" href="operator-join.html">Request a seat</a>')
 + svc("clock","vio","Free · Capped","30-minute triage call",
  "Your current system, where month-end hurts, and who approves what. A decision-maker conversation, not a diagnosis — and no records on the call, ever.",
  ["Maximum four calls a month during the test","Owner, executive director or manager with budget say","Honest answer if the diagnostic is not worth your money"],
  "Free","Capped so recruiting and moderation do not get eaten. Booking opens at launch; register interest below meanwhile.",
  '<a class="btn grey" href="#interest">Register interest</a>')
 + svc("search","coral","The one paid step in the test","Documentation diagnostic",
  "Blank templates and process for one home. Every field is sourced to regulation, contract, policy or habit. Checkpoints, owners and duplicates are mapped. You get a written gap list, clock map and fix order you can act on with or without us.",
  ["Blank templates and process only — no client-record review at this stage","Written gaps, clock map and a sequenced fix order","Extra homes for the same operator as a second scope","No compliance determination, and no promise about any inspection"],
  "Not offered yet","Founding members hear first. No price is set, nothing is charged or booked, and there is nothing to buy today.",
  '<a class="btn grey" href="#interest">Register interest</a>')
 + svc("shield","amber","Not on sale","CareDocs pilot",
  "CareDocs cannot hold client records today. A records pilot would need functionality, hosting, access controls, backups and an independent security review verified for that use. It would also need contract, privacy and insurance gates — and operator and, where required, funder authorization.",
  ["No deposit invited, no waitlist pressure, no software-only price","Hardening is its own scoped project, never hidden inside a pilot price","A pilot counts in the test only if it is genuinely deliverable"],
  "Not for sale","Saying so plainly is the point. A deposit for an undeliverable pilot would prove nothing.",
  '<span class="tag ex">Gated — not for sale, and not bookable</span>')
 + f'''<p class="sectlabel">Not in this test</p>
 <div class="row"><span class="grow"><b class="t">Cut, on purpose</b>
 <p style="font-size:14px">QAM and policy readiness sprints, Serious Occurrence workflow installs and team documentation training appeared in an earlier draft. They are <b>not offers in the current test, which is built around the diagnostic</b>. At most they are possible future second scopes, pending the host's explicit approval, pricing and the same legal and insurance gates. The teaching about those topics stays free in Learn.</p></span></div>
 <p class="sectlabel">Families, and future navigation</p>
 <div class="row"><span class="grow"><p style="font-size:14px">Nothing is sold to families, operator services are never pitched in family or shared spaces, and private family posts are never used to source clients. Any future navigation or referral work happens only if lawful, verified and disclosed. It needs written criteria, disclosed fees or no fees, and explicit legal advice before any payment touches a placement. Not at launch, not promised.</p></span></div>
 <p class="sectlabel" id="interest">Register interest — preview form</p>
 <div class="formpad"><form data-preview-form="services" novalidate>
  <label class="f">Name<input name="name" required autocomplete="name"></label>
  <label class="f">Work email<input type="email" name="email" required autocomplete="email"></label>
  <label class="f">Organization<input name="organization"></label>
  <label class="f">I am interested in<select name="interest" required><option value="">Choose one</option><option>30-minute triage call (free)</option><option>Documentation diagnostic — tell me when it opens</option><option>Community updates only</option></select></label>
  <label class="f" style="display:flex;gap:11px;align-items:flex-start;font-weight:600"><input type="checkbox" name="agree" required style="width:24px;height:24px;flex:none"> I understand nothing is for sale today, and I will not send client information.</label>
  <p class="ferr" data-err role="alert" hidden></p>
  <button class="btn" type="submit" style="width:100%;justify-content:center;padding:14px">Save my interest on this device</button></form>
  <div class="confirm" data-confirm hidden></div>
  <p style="font-size:13px;color:var(--mut);margin-top:12px">Preview form: saves on this device only, nothing is transmitted. At launch this form will follow the <a href="privacy.html" style="color:var(--vio-d);font-weight:700">Privacy Policy</a>.</p></div>
 <p class="sectlabel">Boundaries on every rung</p>
 {''.join(f'<div class="row"><span class="nic coral" style="width:34px;height:34px;border-radius:50%;display:grid;place-items:center">{ic("shield","sm")}</span><span class="grow"><p style="color:#3d3d38;font-size:14px">{x}</p></span></div>' for x in [
  "No backdating, and no completing or signing another person's record",
  "No medication-record signing or behaviour-plan approval",
  "No Serious Occurrence decisions or filing for an operator",
  "No legal, clinical, behavioural, employment or compliance determinations",
  "No client records in the community, the triage or the diagnostic",
  "No personal health information into consumer AI"])}''')))

write("operator-join.html", page("Request a seat","feed", f'''
<section class="surface ghead"><div class="cover" style="height:140px">{houses_svg(1200,380,img="joinop")}<span class="covtag">Illustrative photograph</span></div>
 <div class="body" style="padding-bottom:18px"><h1>Request a seat</h1>
 <p class="desc" style="margin-top:7px">Screening exists so the room stays one rulebook — Ontario adult developmental services, 1–15 homes, operating now. One private door per person: operator access makes you ineligible for the private family spaces.</p>
 <div class="progress"><i style="width:33%"></i></div>
 <p class="gmeta"><b>Step 1 of 3</b> · Screening &nbsp;→&nbsp; House rules &nbsp;→&nbsp; Host review</p></div></section>
<section class="surface sheet" style="margin-top:14px">
 <p class="note" style="border:0"><b>Working preview form:</b> it saves on this device only — nothing is transmitted, no account is created, and applications open for real at launch. Read the <a href="privacy.html"><b>Privacy Policy</b></a> and <a href="terms.html"><b>Terms &amp; Community Rules</b></a>.</p>
 <div class="formpad"><form data-preview-form="operator" novalidate>
  <label class="f">Name<input name="name" required autocomplete="name"></label>
  <label class="f">Organization<input name="organization" required></label>
  <label class="f">Role<select name="role" required><option>Owner</option><option>Executive director</option><option>Program manager</option><option>Residence manager</option></select></label>
  <label class="f">Homes and Ontario region<input name="homes_region" required><small>Count and region only. No home addresses, ever.</small></label>
  <label class="f">Work email for this enquiry<input type="email" name="email" required autocomplete="email"></label>
  <label class="f">One operational headache<textarea rows="3" name="headache"></textarea><small>Systems only. No client information, no live situations.</small></label>
  <label class="f">Conflicts and vendor interests<input name="conflicts"><small>Anything you sell to operators or families, disclosed up front. Dual-role applicants choose one door in writing.</small></label>
  <label class="f" style="display:flex;gap:11px;align-items:flex-start;font-weight:600"><input type="checkbox" name="agree" required style="width:24px;height:24px;flex:none"> I agree to the no-client-information rule and the general-information limits.</label>
  <p class="ferr" data-err role="alert" hidden></p>
  <button class="btn" type="submit" style="width:100%;justify-content:center;padding:14px">Save my preview application</button></form>
  <div class="confirm" data-confirm hidden></div>
 </div>
 <p class="sectlabel">After you apply</p>
 <a class="row" href="operator-welcome.html"><span class="nic vio" style="width:44px;height:44px;border-radius:12px;display:grid;place-items:center">{ic("compass")}</span>
  <span class="grow"><b class="t">The whole path, on one page</b><p>Steps 2 and 3, what the invite carries, and your first week inside — read it before or after you apply.</p></span><span class="chev">{ic("chev")}</span></a>
 <p class="sectlabel">Email is separate</p>
 <div class="formpad"><p style="font-size:14px;color:var(--mut);margin-bottom:14px">Screening would never double as mailing-list consent. A future digest needs its own unchecked opt-in naming teaching, tools, live invitations and occasional labelled offers, with identification and a working unsubscribe.</p>
  <form data-preview-form="digest" novalidate>
  <label class="f">Digest email<input type="email" name="email" required autocomplete="email"></label>
  <label class="f" style="display:flex;gap:11px;font-weight:600"><input type="checkbox" name="consent" required style="width:24px;height:24px;flex:none"> Yes, send the digest described above.</label>
  <p class="ferr" data-err role="alert" hidden></p>
  <button class="btn grey" type="submit">Save my opt-in on this device</button></form>
  <div class="confirm" data-confirm hidden></div></div>
 <p class="sectlabel">Who the founding 25 are</p>
 <div class="row"><span class="grow"><p style="font-size:14px;color:#3d3d38">Verified people, not agencies: screened, operating now, Ontario adult developmental-services supported group living, 1–15 homes, with operations or budget say. Fewer than 25 committed means the room does not open and the clock never starts.</p></span></div>
 <p class="sectlabel">What screening is not</p>
 {''.join(f'<div class="row"><span class="nic grey" style="width:34px;height:34px;border-radius:50%;display:grid;place-items:center">{ic("check","sm")}</span><span class="grow"><p style="color:#3d3d38;font-size:14px">{x}</p></span></div>' for x in [
  "Not email consent","Not a client record, and never a place for one","Not a scraped or imported list",
  "Not a judgement on excluded sectors — different rulebooks, later rooms"])}
</section>'''))

# ---------------- PROFILE / NOTIFICATIONS / SEARCH / ADMIN ----------------
write("profile.html", page("Your profile","profile", f'''
<section class="surface sheet">
 <div class="prof">
  <div class="topr"><span class="ring"><span class="av grey">You</span></span>
   <div><h1>Your profile <span class="tag ex">Preview</span></h1>
   <p class="handle">Role · Ontario region · homes as a band</p>
   <div class="pstats"><div><b>—</b>posts</div><div><b>—</b>spaces</div><div><b>—</b>saved</div></div></div></div>
  <p class="bio">No account exists in this preview, so there are no counts to show. At launch a profile carries your name, role, region and the spaces you are in — never a home address, never anything about a person you support.</p>
  <div class="gacts"><span class="srcnote">Profile editing opens with real accounts at launch — there is nothing to edit in a preview.</span><a class="btn" href="operator-join.html">Request a seat</a></div>
  <nav class="tabs"><a class="on" href="profile.html">Posts</a><a href="watch.html">Saved shorts</a><a href="resources.html">Files</a><a href="notifications.html">Notifications</a></nav>
 </div>
 <div class="empty"><span class="nic vio">{ic("img")}</span><h3>Nothing posted yet</h3>
 <p>Your questions, answers and saved lessons would live here, visible to screened members only.</p></div>
 <p class="sectlabel">Host only · internal preview</p>
 <a class="row" href="admin.html"><span class="nic dark" style="width:40px;height:40px;border-radius:50%;display:grid;place-items:center">{ic("shield")}</span>
  <span class="grow"><b class="t">Moderation queues</b><p>Internal host/admin preview for judging the workflow. Not a public member feature, and no queue items are invented.</p></span>
  <span class="tag ex">Internal preview</span><span class="chev">{ic("chev")}</span></a>
 <p class="sectlabel">Settings that matter here</p>
 {''.join(f'<div class="row"><span class="nic {c}" style="width:40px;height:40px;border-radius:50%;display:grid;place-items:center">{ic(i)}</span><span class="grow"><b class="t">{t}</b><p>{d}</p></span><span class="tag">At launch</span></div>' for i,c,t,d in [
  ("bell","vio","Notifications","Replies to you, session reminders, one digest — each switchable, none bundled into screening."),
  ("shield","teal","Privacy","Members-only by default. Export and deletion routes must exist before real accounts do."),
  ("lock","coral","Security","Real authentication with MFA for staff is a launch gate, not a later nice-to-have.")])}
</section>'''))

write("notifications.html", page("Notifications","feed", sheet(
 shead("Notifications","Replies, session reminders and host announcements from your door and the shared spaces only. Family activity can never appear here."),
 filterbar([("All",""),("Replies","replies"),("Events","events"),("Host","host")]) + f'''
 <p class="sectlabel" data-cat="host events">How one will look</p>
 <div class="row" data-cat="host" data-row><span class="av dark">H</span><span class="grow"><p style="color:#3d3d38;font-size:14.5px"><b>Host</b> pinned the house rules in <b>Announcements</b>.</p><p>No date — fictional layout example</p></span><span class="tag ex">Example</span></div>
 <div class="row" data-cat="events" data-row><span class="nic coral" style="width:40px;height:40px;border-radius:50%;display:grid;place-items:center">{ic("live")}</span>
  <span class="grow"><p style="color:#3d3d38;font-size:14.5px">A live session reminder lands here once the founding group sets the first date.</p><p>Founding group first</p></span><span class="tag ex">Example</span></div>
 {filter_empty("No replies exist in this preview, because no members or posts do.")}
 <div class="empty"><span class="nic vio">{ic("bell")}</span><h3>Nothing here yet</h3>
 <p>No members and no posts yet, so there are no notifications. When the room opens, replies and reminders land here — push and email stay opt-in per type, with a working unsubscribe.</p></div>
 <p class="sectlabel">Your switches</p>
 <div class="formpad" style="padding-top:4px">
 {''.join(f'<label class="prefrow"><span><b>{t}</b><small>{d}</small></span><input type="checkbox" data-pref="{k}" checked></label>' for k,t,d in [
  ("np-op-replies","Replies to you","A member or the host replies to your post or comment."),
  ("np-op-events","Session reminders","The monthly working session, and the shared sessions — one reminder each, never a drip."),
  ("np-op-host","Host announcements","House rules, what changed, dates once they are real."),
  ("np-op-digest","Weekly digest by email","A separate opt-in from screening, with a working unsubscribe. Never bundled.")])}
 <p style="font-size:13px;color:var(--mut);margin-top:10px">Preview: switches save on this device only, so the control can be judged. At launch they would set your real notification preferences, per type — off means off.</p></div>''')))

find_items=[]
for s,t,k,d in SPACES: find_items.append((t,d,"Space",SPACE_PAGES[s],k))
for h,t,d,c,r,k in ARTICLES: find_items.append((t,d,"Lesson · "+c,h,k))
find_items += [("Month-End Without the Chase","45-minute live working session. Date set when the founding group confirms.","Event","event-month-end.html","table"),
 ("Files & blank tools","Chase list, clock map, expiry tracker, self-check, checklist.","Files","resources.html","binder"),
 ("Lessons","Written explainers — read them now. No video is claimed.","Lessons","watch.html","phone"),
 ("Documentation diagnostic","The one proposed paid step. Not sellable today; price to be confirmed.","Services","services.html","desk"),
 ("CareDocs pilot","Gated. CareDocs cannot hold client records today.","Services","services.html","door"),
 ("Request a seat","Screening: Ontario, 1–15 homes, operating now.","Join","operator-join.html","door"),
 ("After you apply — the whole path","Steps 2 and 3, what the invite carries, and your first week inside.","Join","operator-welcome.html","door"),
 ("Membership","No members yet. Opens at 25 verified founding people.","Membership","members.html","table"),
 ("Operator Start Here","Screening, house rules, the first month.","Space","operator-start.html","door"),
 ("Announcements","Shared, host-led. House rules and what changed.","Shared","operator-announcements.html","table"),
 ("Resources & integrations","What exists today, what is planned, and the honest CareDocs position — no client records, no pilot deposit.","Services","operator-resources.html","folder"),
 ("Shared Events","Occasional joint sessions, questions screened first. None scheduled.","Shared","events.html#shared","table")]
srows="".join(f'''<a class="row" href="{h}"{find_attr(t,d,c)}>{gthumb(k)}
 <span class="grow"><b class="t">{t}</b><p>{d}</p></span><span class="tag">{c}</span></a>''' for t,d,c,h,k in find_items)
write("search.html", page("Discover","search", f'''
<section class="surface sheet">
 <div class="shead"><h1>Discover</h1>
 <p class="desc">Search your door and the shared spaces — spaces, lessons, files, events and services. <b>Family spaces are not in this index</b>, and in the real community they are not visible, searchable or reachable from here. This search actually works, on this device.</p>
 <div style="display:flex;gap:10px;align-items:center;background:#f0efec;border-radius:99px;padding:4px 8px 4px 18px;margin-top:16px">{ic("search")}
 <input id="q" type="search" aria-label="Search" placeholder="Try “month-end”, “QAM”, “diagnostic”…" style="border:0;background:transparent;padding:11px 4px;color:var(--ink)"></div></div>
 <div class="stories" style="padding:4px 22px 12px">{stories}</div>
 {srows}
 <div class="empty" id="nores" style="display:none"><span class="nic vio">{ic("search")}</span><h3>Nothing matches</h3><p>The preview is small on purpose. Try a space, a lesson or a file name — or start from one of these:</p>
 <p style="margin-top:14px;display:flex;gap:9px;flex-wrap:wrap;justify-content:center"><a class="btn grey" href="spaces.html">All spaces</a><a class="btn grey" href="education.html">Lessons</a><a class="btn grey" href="resources.html">Files &amp; tools</a><a class="btn grey" href="events.html">Events</a></p>
 <p style="margin-top:12px">Family spaces are never in this index — that is the wall working, not a gap in the search.</p></div>
</section>'''))

# ---- V9: onboarding path pages (apply -> screened -> welcomed -> first post) ----
def welcome_checklist(items):
    rows="".join(f'''<label class="wcheck"><input type="checkbox" data-pref="{k}" style="width:24px;height:24px;flex:none">
     <span><b>{t}</b><small>{d}</small></span><a class="btn grey" href="{h}" style="flex:none">Open</a></label>''' for k,t,d,h in items)
    return f'''<div class="formpad" style="padding-top:6px">{rows}
    <p style="font-size:13px;color:var(--mut);margin-top:12px">Preview: ticks save on this device only, so you can judge the path. At launch this checklist would live in your door's Start Here, carried by your invite.</p></div>'''

write("operator-welcome.html", page("After you apply","join", f'''
<section class="surface ghead"><div class="cover" style="height:140px">{houses_svg(1200,380,img="operators")}<span class="covtag">Illustrative photograph</span></div>
 <div class="body" style="padding-bottom:18px"><h1>After you apply: the whole path</h1>
 <p class="desc" style="margin-top:7px">Three steps, no surprises. This page is the map the join form points to. It shows what screening checks, what the invite carries, and exactly what your first week inside looks like.</p>
 <div class="progress"><i style="width:100%"></i></div>
 <p class="gmeta"><b>Step 1</b> Application &nbsp;→&nbsp; <b>Step 2</b> House rules &nbsp;→&nbsp; <b>Step 3</b> Host review &amp; invite</p></div></section>
<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">The three steps</p>
 {''.join(f'<div class="row"><span class="nic {c}" style="width:44px;height:44px;border-radius:12px;display:grid;place-items:center">{ic(i)}</span><span class="grow"><b class="t">{t}</b><p>{d}</p></span></div>' for i,c,t,d in [
  ("file","vio","Step 1 — Application (the join form)","Ontario, adult developmental services, 1–15 homes, operating now, role and region. Count and region only — no home addresses, ever. In this preview the form saves on your device and sends nothing."),
  ("book","teal","Step 2 — House rules, before any invite","The no-client-information rule, one private door per person, and the general-information limits — printed in the Terms & Community Rules, agreed on the form itself. Nobody is invited past a rule they have not seen."),
  ("users","amber","Step 3 — Host review, then an individual invite","A human checks the right door, conflicts and vendor interests, and whether you already hold the other door. Invites are individual, by email, carrying only the operator door's access. No public or shareable invite links, ever. If review capacity is full, applications pause with a plain notice.")])}
 <p class="sectlabel">Your first week inside</p>
 {welcome_checklist([
  ("wk-op-start","Read Operator Start Here","Screening, the no-client-information rule, and how the first month works.","operator-start.html"),
  ("wk-op-lesson","Read the first lesson: Month-end, honestly","Seven minutes. Time one home before trying to fix it.","article-month-end.html"),
  ("wk-op-tool","Take one blank tool","The chase list, clock map or self-check — blank by design, adapted inside your organization.","resources.html"),
  ("wk-op-event","Answer the first session page","Month-End Without the Chase — request a seat or mark interest on the session page.","event-month-end.html"),
  ("wk-op-post","Write your first post","A system question in Month-end & logs: a routine, a count, a checkpoint. No people, no homes, no cases.","space-month-end.html")])}
 <p class="sectlabel">What a good first post looks like</p>
 <div class="row"><span class="grow"><p style="font-size:14px;color:#3d3d38">“Where do you catch a missing entry: next morning, or month-end?” — a routine, compared in counts and hours. That is the whole genre: <b>systems, counts and hours only</b>. A post that names a person, a home or a live situation is removed kindly, with a rewrite path. The note reads: “remove the town and the date and this can run.”</p></span></div>
 <p style="margin-top:16px"><a class="btn" href="operator-join.html">Back to the application</a> <a class="btn grey" href="operator-start.html">Preview Start Here</a></p>
</section>'''))
write("family-welcome.html", page("After you apply","join", f'''
 <div class="body" style="padding-bottom:18px"><h1>After you apply: the whole path</h1>
 <p class="desc" style="margin-top:7px">Three steps, no surprises. This page is the map the join form points to. It shows what the light screening checks, what the invite carries, and exactly what your first week inside looks like.</p>
 <div class="progress"><i style="width:100%"></i></div>
 <p class="gmeta"><b>Step 1</b> Door check &nbsp;→&nbsp; <b>Step 2</b> House rules &nbsp;→&nbsp; <b>Step 3</b> Host review &amp; invite</p></div></section>
<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">The three steps</p>
 {''.join(f'<div class="row"><span class="nic {c}" style="width:44px;height:44px;border-radius:12px;display:grid;place-items:center">{ic(i)}</span><span class="grow"><b class="t">{t}</b><p>{d}</p></span></div>' for i,c,t,d in [
  ("file","vio","Step 1 — Door check (the join form)","Who you are in general terms and your Ontario connection. Never your loved one's name, diagnosis, address, funding status or story — collecting less is the safety feature. In this preview the form saves on your device and sends nothing."),
  ("book","teal","Step 2 — House rules, before any invite","The no-identifying-detail rule and the general-information limits, printed in the Terms & Community Rules and agreed on the form itself. Nobody is invited past a rule they have not seen."),
  ("users","amber","Step 3 — Host review, then an individual invite","A human checks the right door and the declarations (not selling, recruiting, researching or representing an operator). Invites are individual, by email, carrying only the family door's access. No public or shareable invite links, ever. Applications are reviewed in batches; if capacity is full, intake pauses with a plain notice.")])}
 <p class="sectlabel">Your first week inside</p>
 {welcome_checklist([
  ("wk-fam-start","Read Start Here","House rules, crisis routes, and how to ask safely — the map, in one page.","family-start.html"),
  ("wk-fam-guide","Read Guide 1: Developmental Services Ontario (DSO) is the door","Eligibility, the three proofs, the meetings — with official sources.","guide-start-here.html"),
  ("wk-fam-list","Take the first-month checklist","One folder, one calendar, one contact list. Blank and printable.","checklists.html"),
  ("wk-fam-event","Answer the first session page","DSO, Step by Step — request a seat or mark interest, and submit a general question in advance.","event-dso.html"),
  ("wk-fam-post","Ask your first question","In Ask for Guidance: the system, the step and the general situation — never a name, town plus date, or document.","family-ask.html")])}
 <p class="sectlabel">What a good first question looks like</p>
 <div class="row"><span class="grow"><p style="font-size:14px;color:#3d3d38">“We have the DSO meetings coming up. What should we actually bring?” — general, answerable, nothing about your family in it. A human reviews every post before it appears. A mistake gets caught kindly, before anyone sees it. A moderator will help you rewrite, not just refuse.</p></span></div>
 <p style="margin-top:16px"><a class="btn" href="family-join.html">Back to the application</a> <a class="btn grey" href="family-start.html">Preview Start Here</a></p>
</section>''', door="family"))

# ================= V4: public door, families, shared, moderation ==========
CONTENT = BASE/"content"
def md_inline(s):
    s=html.escape(s.strip())
    s=re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s=re.sub(r'(?<!\*)\*([^*]+?)\*(?!\*)', r'<i>\1</i>', s)
    s=re.sub(r'`([^`]+?)`', r'<code>\1</code>', s)
    s=re.sub(r'(https?://[^\s·<]+)', lambda m: f'<a href="{m.group(1).rstrip(".,)")}" rel="noopener">{m.group(1).rstrip(".,)")}</a>'+m.group(1)[len(m.group(1).rstrip(".,)")):], s)
    s=s.replace("see our Start Here guide",'<a href="guide-start-here.html">see our Start Here guide</a>')
    s=s.replace("our leaving-hospital guide",'<a href="guide-leaving-hospital.html">our leaving-hospital guide</a>')
    s=s.replace("See our caregiver guide",'<a href="guide-caregiver.html">See our caregiver guide</a>')
    s=s.replace("guide 04",'<a href="guide-finding-home.html">the group-home guide</a>')
    s=s.replace("guides 01–07",'<a href="guidance.html">the seven family guides</a>')
    s=s.replace("<code>00-README-and-source-register.md</code>","the official source register behind the guides")
    return s
def md_to_html(text):
    lines=text.splitlines(); out=[]; i=0; title=""
    while i<len(lines):
        ln=lines[i].rstrip()
        if not ln.strip(): i+=1; continue
        if ln.startswith("# "): title=ln[2:].strip(); i+=1; continue
        if ln.startswith("## "): out.append(f"<h2>{md_inline(ln[3:])}</h2>"); i+=1; continue
        if ln.startswith("### "): out.append(f"<h3>{md_inline(ln[4:])}</h3>"); i+=1; continue
        if re.match(r'^- \[[ x]\] ', ln):
            items=[]
            while i<len(lines) and re.match(r'^- \[[ x]\] ', lines[i]):
                items.append(f'<li><span class="cbox"></span><span>{md_inline(re.sub(r"^- \[[ x]\] ","",lines[i]))}</span></li>'); i+=1
            out.append('<ul class="check mdcheck">'+"".join(items)+"</ul>"); continue
        if ln.startswith("- "):
            items=[]
            while i<len(lines) and lines[i].startswith("- ") and not re.match(r'^- \[[ x]\] ', lines[i]):
                items.append(f"<li>{md_inline(lines[i][2:])}</li>"); i+=1
            out.append("<ul>"+"".join(items)+"</ul>"); continue
        if re.match(r'^\d+\. ', ln):
            items=[]
            while i<len(lines) and re.match(r'^\d+\. ', lines[i]):
                items.append(f"<li>{md_inline(re.sub(r'^[0-9]+[.] ','',lines[i]))}</li>"); i+=1
            out.append("<ol>"+"".join(items)+"</ol>"); continue
        para=[ln]; i+=1
        while i<len(lines) and lines[i].strip() and not re.match(r'^(#|- |\d+\. )', lines[i]):
            para.append(lines[i].rstrip()); i+=1
        p=md_inline(" ".join(para))
        cls=' class="fine"' if p.startswith("<i>") or p.startswith("<b>Sources") else ""
        out.append(f"<p{cls}>{p}</p>")
    return title, "\n".join(out)

def guide_rows(cat_attr=False):
    r=""
    for n,(h,src,t,d,cat,k,steps) in enumerate(GUIDES,1):
        a=find_attr(t,d,cat) if cat_attr else ""
        r+=f'''<a class="row"{a} href="{h}">{fthumb(cat,k)}<span class="grow"><b class="t">{n}. {t}</b><p>{d}</p>
        <p class="rowmeta"><span class="cat">{cat}</span><span>Free · public</span><span class="srcnote">Checked 2026-12-20 · official sources</span></p></span>
        <span class="chev">{ic("chev")}</span></a>'''
    return r

# ---- the seven guides + checklists, as real public pages ----
for idx,(h,src,t,d,cat,k,steps) in enumerate(GUIDES):
    mtitle, body = md_to_html((CONTENT/src).read_text())
    assert mtitle, src
    nxt=GUIDES[idx+1] if idx+1<len(GUIDES) else None
    others=(f'<a class="row" href="{nxt[0]}">{fthumb(nxt[4],nxt[5])}<span class="grow"><b class="t">Next: {nxt[2]}</b><p>{nxt[3]}</p></span><span class="chev">{ic("chev")}</span></a>' if nxt else "")
    others+=f'''<a class="row" href="checklists.html">{fthumb("Checklists","clock")}<span class="grow"><b class="t">Checklists &amp; glossary</b><p>The blank, printable order behind every guide.</p></span><span class="chev">{ic("chev")}</span></a>
    <a class="row" href="families.html">{fthumb("Families","binder")}<span class="grow"><b class="t">Families &amp; Loved Ones</b><p>The private family door, in preview. Guidance stays public and free either way.</p></span><span class="chev">{ic("chev")}</span></a>'''
    write(h, page(t.split(" — ")[0],"guidance", f'''
<article class="surface sheet">
  <div class="media" style="margin:0">{guide_cover(h,t,k,steps=steps)}<span class="covtag" style="position:absolute;right:12px;bottom:12px;background:rgba(10,8,18,.72);color:#fff;font-size:11px;font-weight:700;padding:5px 10px;border-radius:7px">Illustrative cover · no real person, home or record</span></div>
 <div class="shead"><p class="crumb"><a href="guidance.html">Family guidance</a> › {cat} · Guide {idx+1} of 7</p>
 <h1>{mtitle}</h1><p class="desc">{d}</p>
 <div class="phead" style="margin-top:16px"><span class="av dark">H</span>
 <span><span class="who">Host <span class="tag teal">Checked 2026-12-20</span></span>
 <span class="meta">Ontario · Adult developmental services · General information · Official sources re-checked 2026-12-20, printed in the guide</span></span></div></div>
 <div class="prose">{body}</div>
 <div class="pad" style="padding:0 22px 18px">{crisis_block(compact=True)}</div>
</article>
<section class="surface sheet" style="margin-top:14px"><p class="sectlabel">Keep going</p>{others}</section>''', door="public"))

_t,_b = md_to_html((CONTENT/"08-checklists-and-glossary.md").read_text())
write("checklists.html", page("Checklists & glossary","checklists", f'''
<article class="surface sheet">
 <div class="shead"><p class="crumb"><a href="guidance.html">Family guidance</a> › Checklists</p>
 <h1>Checklists and glossary</h1><p class="desc">Blank order for the first month, the DSO meetings, a Passport year, visiting a home and raising a concern — plus the words the systems use, in plain language. Print it blank; never share a filled copy.</p>
 <p class="gmeta" style="margin-top:10px"><span class="tag teal">Free · public</span><span class="tag teal">Checked 2026-12-20 · official sources</span><span class="tag">Blank by design</span></p><p style="margin-top:12px"><a class="btn grey" href="downloads/family-first-month-checklist.html" download>Download the printable first-month checklist</a></p></div>
 <div class="media" style="margin:0">{fam_scene("First month","clock",1200,340,steps=("First month, in order","DSO meetings","Passport year","Visiting a home"))}</div>
 <div class="prose">{_b}</div>
 <div class="pad" style="padding:0 22px 18px">{crisis_block(compact=True)}</div>
</article>
<section class="surface sheet" style="margin-top:14px"><p class="sectlabel">The guides behind these lists</p>{guide_rows()}</section>''', door="public"))

write("guidance.html", page("Family guidance","guidance", f'''
<section class="libhead">
 <p class="eyebrow">Public · Free · No account needed</p>
 <h1>Family guidance</h1>
 <p class="stand">The go-to, in order, for people in Ontario supporting an adult loved one with a developmental disability. Official sources named, limits printed in the guide, nothing sold. General information only — programs decide eligibility, and amounts and rules change, so check the official page before acting.</p>
 <div class="bigsearch">{ic("search")}
 <input id="q" type="search" aria-label="Search" placeholder="Search the guides — try “Passport”, “ODSP”, “complaints”…" style="border:0;background:transparent;padding:11px 4px;color:var(--ink)"></div>
 <p class="srcnote" style="margin-top:10px">Seven guides, in the order families need them — each names its official sources and the date they were checked.</p>
</section>
<section class="bare">
 <div class="secthead"><h2>Seven guides — read in order, or jump to the fire</h2></div>
 {guide_rows(cat_attr=True)}
 <a class="row" data-find="Legal help tenant rights care home retirement home landlord tenant board RHRA legal aid clinic lawyer free" href="guide-legal-help.html">{fthumb("Rights","table")}<span class="grow"><b class="t">From the aging door: free legal help &amp; tenant rights</b><p>Care-home and retirement-home tenant rights, and the free legal clinics — a guide many families here need too, shelved with the aging guides.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" data-find="Checklists glossary first month DSO Passport visiting home concern words" href="checklists.html">{fthumb("Checklists","clock")}<span class="grow"><b class="t">Checklists &amp; glossary</b><p>Blank order, and the systems' words in plain language.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" data-find="Local resources directory DSO 211 Health atHome verified listings" href="directory.html">{fthumb("Local","door")}<span class="grow"><b class="t">Local resources</b><p>Official doors now; verified listings only, later. No listing is invented.</p></span><span class="chev">{ic("chev")}</span></a>
 <div class="empty" id="nores" style="display:none"><span class="nic vio">{ic("search")}</span><h3>Nothing matches</h3><p>Try DSO, Passport, ODSP, home, rights, 18 or caregiver.</p></div>
 <p class="note"><b>Where this stops:</b> children's services, retirement, long-term care and other provinces run different rulebooks. Where a need is mainly health or home care, the guides route to Ontario Health atHome, Health811 or 211 instead of pretending DSO covers everything.</p>
</section>
<section class="surface sheet" style="margin-top:14px;overflow:hidden">
 <div class="cover" style="height:132px">{_img("winter-couple.jpg","An older couple walking together on a wet Toronto sidewalk",1200,400)}<span class="covtag">Illustrative photograph — not a member home</span></div>
 <p class="sectlabel">Aging in place · new — seniors &amp; their caregivers</p>
 <a class="row" data-find="Aging in place seniors caregivers entry point staying home" href="aging.html">{fthumb("Seniors","home")}<span class="grow"><b class="t">Aging in Place &amp; Seniors — the entry point</b><p>Routes for seniors, families, caregivers and operators, with the numbers behind the door.</p></span><span class="chev">{ic("chev")}</span></a>
 {aging_guide_rows(cat_attr=True)}
 <a class="row" data-find="Funding service navigator programs benefits OAS GIS drug dental respite equipment Ontario federal" href="navigator.html">{fthumb("Navigator","door")}<span class="grow"><b class="t">Funding &amp; service navigator</b><p>Ontario and federal programs with official links and checked dates. Programs decide eligibility — the navigator never promises it.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" data-find="Local resources by region Toronto Ottawa Hamilton Niagara Waterloo Wellington London Middlesex York Durham Peel atHome 211 healthline" href="aging.html#regions">{fthumb("Local","pinloc")}<span class="grow"><b class="t">Local doors, by region</b><p>Eighteen regional pages — from Toronto and Ottawa to Grey–Bruce–Huron–Perth, Chatham-Kent–Lambton and Grand Erie — each routing to that region's official atHome access, 211, healthline, seniors centres and accessible transit, with its checked date printed.</p></span><span class="chev">{ic("chev")}</span></a>
</section>
<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">Phase 2 · built as preview — finding work, housing and respite</p>
 <a class="row" data-find="Support worker jobs board PSW personal support respite companion employment founding employers" href="jobs.html">{fthumb("Jobs","brief")}<span class="grow"><b class="t">Support worker jobs</b><p>A careful board for support work — roles, regions, hours, safeguarding duties on both sides. No listings yet.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" data-find="Accessible housing respite finder step-free roll-in shower short stay verify before you commit" href="housing-finder.html">{fthumb("Finder","pinloc")}<span class="grow"><b class="t">Accessible housing &amp; respite finder</b><p>Search by region, type and accessibility features — and a before-you-commit checklist from official Ontario sources. No listings yet.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" data-find="Referrals policy consent disclosure no automatic sharing personal information" href="referrals.html">{fthumb("Policy","shield")}<span class="grow"><b class="t">Referrals policy</b><p>Only when relevant, disclosed, and with consent — never automatic sharing of anyone's personal information.</p></span><span class="chev">{ic("chev")}</span></a>
</section>''', door="public"))

# ---- help / crisis / safeguarding ----
def listrows(items, icon="check", cls="grey"):
    return "".join(f'<div class="row"><span class="nic {cls}" style="width:34px;height:34px;border-radius:50%;display:grid;place-items:center">{ic(icon,"sm")}</span><span class="grow"><p style="color:#3d3d38;font-size:14px">{x}</p></span></div>' for x in items)
write("help.html", page("Help & crisis routes","help", sheet(
 shead("Help &amp; crisis routes","This community is not a crisis, clinical or emergency service, is not monitored around the clock, and cannot send help. The people below can. Numbers were checked 2026-12-15 against official sources and must be re-verified before any launch."),
 f'''<div class="pad" style="padding:2px 22px 18px">{crisis_block()}</div>
 <p class="sectlabel">Abuse, neglect, or safety concerns about a service</p>
 <div class="row"><span class="grow"><p style="font-size:14.5px;color:#2a2a27">If someone may be in immediate danger or a crime may have occurred, call <b>9-1-1</b> or your local police. You can also raise concerns through the agency's complaints process — funded agencies must have one, must give you their written policy on request, and must not put services at risk because you complained. If that does not resolve it, Ontario says the ministry regional office will work with the agency, and the ministry contact page has a feedback form. Ombudsman Ontario (<b>1-800-263-1830</b> in Ontario) can help with some social-services complaints, free and confidentially, and will tell you who can help if it cannot.</p>
 <p style="font-size:14.5px;color:#2a2a27;margin-top:10px">Do not post names, photos, addresses or documents identifying a resident in the community — moderators will remove them to protect the person, and point you to the routes above. <a href="guide-rights.html" style="color:var(--vio-d);font-weight:750">Read the rights and complaints guide</a></p></span></div>
 <p class="sectlabel">Kids Help Phone · Hope for Wellness</p>
 <div class="row"><span class="grow"><p style="font-size:14.5px;color:#2a2a27"><b>Kids Help Phone:</b> 1-800-668-6868. <b>Hope for Wellness Help Line</b> (all Indigenous peoples across Canada): 1-855-242-3310. Concerns about a child in need of protection belong with the local children's aid society or Indigenous child and family well-being agency and, in immediate danger, 9-1-1 — never a community thread. Exact wording needs qualified legal advice before launch.</p></span></div>
 <p class="sectlabel">How the community itself stays safe</p>
 {listrows([
  "<b>Protect the person you support.</b> No full names, photos, addresses, school or home names, health records, assessments, benefit letters, or identifying stories about another person. Share your experience, not their file.",
  "<b>Everything member-written is reviewed before it appears</b> at launch — posts and comments, both doors. No chat rooms, member direct messages off, live questions submitted and screened first.",
  "<b>No medical, clinical, legal or financial advice.</b> “What happened for us” is welcome; “you should take / sign / transfer” is not.",
  "<b>No crisis counselling by members.</b> Respond with kindness and the pinned numbers; alert a moderator.",
  "<b>No selling in the family door.</b> No homes, workers, products or “DM me” offers. A verified directory only, when it exists.",
  "<b>No harassment, discrimination or outing.</b> In the shared, host-led spaces the two doors meet as people; disputes about a specific agency go through complaints routes, not pile-ons.",
  "<b>Private means access-controlled, not leak-proof.</b> Screenshots cannot be technically prevented; house rules forbid sharing private-door content outside, and a breach is removal.",
  "Moderators may remove content, pause threads and restrict accounts to keep people safe, and will say why in general terms. Nobody here investigates a case."],
  icon="shield", cls="coral")}
 <p class="note">Sources, accessed 2026-12-15: canada.ca suicide prevention · ontario.ca home and community care · ontariocaregiver.ca helpline · MCCSS policy directives · ombudsman.on.ca. No number ships at launch without being re-opened at source by a person who did not write this page.</p>'''), door="public", twin="fr-help.html"))

# ---- directory design: categories, filters, empty state, one labelled example ----
DIR_CATS=[("Start here (official)","DSO offices, Passport agencies, ODSP offices, Ontario Health atHome, 211, Health811, Ombudsman Ontario.","official"),
 ("Housing and residential","Funded group living, supported independent living, Host Family agencies, housing navigators — funded or private status always shown.","housing"),
 ("Day, work, and community","Community participation, employment supports, recreation, adult day programs.","community"),
 ("Respite and caregiver support","Respite providers, caregiver groups, peer support.","caregiver"),
 ("Senior home support","Home support for seniors — personal support, companionship, housekeeping, nursing. Funded, agency or private-pay status always shown; who pays is never hidden.","senior"),
 ("Accessible housing","Housing built or adapted for accessibility — separate from funded group living, and labelled as housing, not care.","access"),
 ("Home modifications","Ramps, lifts, bathroom and kitchen changes, widened doors. The funding routes (modification program, tax credits) are in the navigator.","mods"),
 ("Assistive technology","Mobility aids, hearing and communication technology, monitoring and safety devices — and the programs that help pay for them.","tech"),
 ("Equipment rental","Wheelchairs, hospital beds, lifts and daily-living equipment rented by the day, week or month — delivery, pickup and sanitising terms printed on the listing, or it does not run.","equip rental"),
 ("Equipment sales &amp; repair","New and refurbished equipment sales, fitting, service and repair. Warranty and return terms printed on the listing; a sale is never presented as a clinical recommendation.","equip sales"),
 ("Health and home care","Home care, therapies, dental and vision routes, mental-health and dual-diagnosis supports. Information only.","health"),
 ("Planning and rights","Person-directed planning, legal information clinics, advocacy, complaints routes.","rights"),
 ("Money and benefits","ODSP, Passport and RDSP information. Official links only; no advisers sold as vetted.","money"),
 ("Transport, food, and daily life","Accessible transit, meals, community supports.","daily"),
 ("Culture, faith, and language","Services in specific languages, Indigenous-led services, cultural community organisations — only with the organisation's agreement.","culture"),
 ("Crisis","The fixed, non-commercial block. Never paid, never ranked.","crisis")]
dir_rows="".join(f'''<div class="row" data-cat="{c}" data-row><span class="nic {"coral" if c=="crisis" else "teal"}" style="width:44px;height:44px;border-radius:12px;display:grid;place-items:center">{ic("shield" if c=="crisis" else "pinloc")}</span>
 <span class="grow"><b class="t">{t}</b><p>{d}</p></span><span class="tag">Listings open at launch</span></div>''' for t,d,c in DIR_CATS)
write("directory.html", page("Local resources","directory", f'''
<section class="surface sheet">
 {shead("Local resources","A signpost, not an inspector, referrer, booking service or guarantee. 211 Ontario and DSO already do province-wide referral; this adds curation and plain language without pretending to replace them. <b>No listing exists yet</b> — listings appear only after verification, and none is invented to fill the page.")}
 <div class="pad" style="padding:0 22px 16px">{crisis_block(compact=True)}</div>
 {filterbar([("All categories",""),("Official","official"),("Housing","housing"),("Senior support","senior"),("Modifications","mods"),("Equipment","equip"),("Caregiver","caregiver"),("Rights","rights"),("Crisis","crisis")])}
 <p class="note" style="border:0;background:#fff;padding-top:0">At launch: region, category, funded vs private, language, age served and accessibility filters. No star ratings, and no vacancy claims unless a provider updates them on a stated date and accepts responsibility in writing. The chips above filter the category list on this device.</p>
 <p class="sectlabel">Official doors you can use today</p>
 {''.join(f'<div class="row"><span class="nic blue" style="width:40px;height:40px;border-radius:50%;display:grid;place-items:center">{ic("compass")}</span><span class="grow"><b class="t">{t}</b><p>{d}</p></span><span class="tag teal">Verified 2026-12-15</span></div>' for t,d in [
   ("Developmental Services Ontario","The application door for provincially funded adult developmental services. dsontario.ca"),
   ("2-1-1","Local community and social services, province-wide."),
   ("Ontario Health atHome","1-833-515-1234 — home care and community support access."),
   ("Ontario Caregiver Helpline","1-833-416-2273, 24/7 — information and referrals, not a crisis line."),
   ("Ombudsman Ontario","1-800-263-1830 in Ontario — some social-services complaints, free and confidential.")])}
 {dir_rows}
 <p class="sectlabel">What the labels will mean</p>
 <div class="row"><span class="grow"><p style="font-size:14.5px;color:#2a2a27"><span class="tag teal">Verified</span> Checked against an official source or confirmed directly with the provider — name, status, area served, access route and contact — with the date and method printed on the listing. Re-verified at least every six months; expired listings are hidden, not left to rot.</p>
 <p style="font-size:14.5px;color:#2a2a27;margin-top:8px"><span class="tag">Self-reported</span> Information the provider supplied that we have not independently confirmed. It is labelled as self-reported wherever it appears, and it is never presented as checked.</p>
 <p style="font-size:14.5px;color:#2a2a27;margin-top:8px"><span class="tag ex">Sponsored</span> Paid placement, if it is ever offered, will carry this label on the listing itself. Sponsorship never changes the order of unpaid results, never appears in the Crisis or Start-here categories, and never buys a "verified" label. No sponsored listing exists today.</p></span></div>
 <p class="sectlabel">Wrong, out of date, or unsafe?</p>
 <div class="row"><span class="grow"><b class="t">Corrections and reports</b>
 <p>Every listing will carry a "Report a problem with this listing" route. Corrections go to the host, who checks them against the source and fixes or hides the listing — safety-related reports first, before routine updates. A complaint about a service itself belongs with the agency, the ministry or the Ombudsman (routes in <a href="help.html" style="color:var(--vio-d);font-weight:750">Help &amp; crisis routes</a>); this directory does not adjudicate, but a verified serious concern can pause a listing pending review. In this preview the route is a working on-device form — <a href="reports.html" style="color:var(--vio-d);font-weight:750">Report a listing or concern</a> — which saves only in your browser and transmits nothing until launch wiring exists.</p></span></div>
 <p class="sectlabel">How a listing will look</p>
 <div class="row"><span class="av grey">EX</span><span class="grow"><b class="t">Example listing — not a real organisation</b>
  <p>Category · area served · funded / private / charity status · what they do in two plain sentences · who it is for · how to access · languages · fees as published · source · <b>verified on [date] by [method]</b> · next review date.</p>
  <p style="margin-top:5px"><span class="tag ex">Example · no phone, address or URL</span></p></span></div>
 <div class="empty"><span class="nic vio">{ic("pinloc")}</span><h3>Listings appear only after verification</h3>
 <p>Official sources linked and dated; providers confirmed directly; member suggestions unpublished until checks pass. Re-verified at least every six months, hidden when expired. Operator-members' own services would be labelled member-operated, get no ranking boost, and be approved by family-door moderators — not sales.</p></div>
</section>''', door="public"))

# V18: genuine cross-links between aging guides (not just the next-in-list chain)
AGING_XLINKS={
 "guide-respite-seniors.html":[("guide-leaving-hospital.html","Short stays and convalescent care — in the leaving-hospital guide","The short-stay detail — respite and convalescent beds, how long they run and what they cost — lives in the hospital-discharge guide's short-stay sections.","phone")],
 "guide-leaving-hospital.html":[("guide-legal-help.html","If a discharge decision needs advice — the legal-help guide","Free legal clinics, and what to do when you want advice on a specific discharge or placement decision rather than general information.","table")],
 "guide-retirement-vs-ltc.html":[("guide-legal-help.html","The tenant-rights side, in full — the legal-help guide","The Landlord and Tenant Board's care-home rules, the RHRA/LTB split, and the free legal clinics, in one guide.","table")],
 "guide-legal-help.html":[("guide-paying-home-care.html","The money side — paying for home care","What the province pays for, what it doesn't, family-managed care, and claiming attendant care at tax time.","clock")],
}
# ================= V10: Aging in Place / Seniors & Caregivers (Issue #1, Phase 1) ==========
# A third, PUBLIC entry point — not a third private door. The two private doors,
# their spaces and their search indexes are untouched. Everything here is public
# guidance in the shared resource layer. Every program and figure below was
# verified against its primary source on 2026-12-21 (register: content/00).
for idx,_g in enumerate(AGING_GUIDES):
    h,src,t,d,cat,k,steps = _g[:7]
    chk = _g[7] if len(_g)>7 else "2026-12-21"
    mtitle, body = md_to_html((CONTENT/src).read_text())
    assert mtitle, src
    nxt=AGING_GUIDES[idx+1] if idx+1<len(AGING_GUIDES) else None
    twin = {"guide-leaving-hospital.html":"fr-guide-hopital.html","guide-power-of-attorney.html":"fr-guide-procuration.html"}.get(h)
    others=(f'<a class="row" href="{nxt[0]}">{fthumb(nxt[4],nxt[5])}<span class="grow"><b class="t">Next: {nxt[2]}</b><p>{nxt[3]}</p></span><span class="chev">{ic("chev")}</span></a>' if nxt else "")
    for xh,xt,xd,xk in AGING_XLINKS.get(h,[]):
        others+=f'<a class="row" href="{xh}">{fthumb("Guide",xk)}<span class="grow"><b class="t">{xt}</b><p>{xd}</p></span><span class="chev">{ic("chev")}</span></a>'
    others+=f'''<a class="row" href="navigator.html">{fthumb("Navigator","door")}<span class="grow"><b class="t">Funding &amp; service navigator</b><p>Every program in these guides, in one list — official links, plain-language eligibility, checked dates.</p></span><span class="chev">{ic("chev")}</span></a>
    <a class="row" href="aging.html">{fthumb("Seniors","home")}<span class="grow"><b class="t">Aging in Place &amp; Seniors</b><p>The entry point: routes for seniors, families, caregivers and operators.</p></span><span class="chev">{ic("chev")}</span></a>'''
    write(h, page(t.split(" — ")[0],"aging", f'''
<article class="surface sheet">
  <div class="media" style="margin:0">{guide_cover(h,t,k,steps=steps)}<span class="covtag" style="position:absolute;right:12px;bottom:12px;background:rgba(10,8,18,.72);color:#fff;font-size:11px;font-weight:700;padding:5px 10px;border-radius:7px">Illustrative cover · no real person, home or record</span></div>
 <div class="shead"><p class="crumb"><a href="aging.html">Aging in place</a> › {cat} · Guide {idx+1} of {len(AGING_GUIDES)}</p>
 <h1>{mtitle}</h1><p class="desc">{d}</p>
 <div class="phead" style="margin-top:16px"><span class="av dark">H</span>
 <span><span class="who">Host <span class="tag teal">Checked {chk}</span></span>
 <span class="meta">Ontario · Aging in place and senior caregiving · General information · Official sources re-checked {chk}, printed in the guide</span></span></div></div>
 <div class="prose">{body}</div>
 <div class="pad" style="padding:0 22px 18px">{crisis_block(compact=True)}</div>
</article>
<section class="surface sheet" style="margin-top:14px"><p class="sectlabel">Keep going</p>{others}</section>''', door="public", twin=twin))

# ---- the navigator: verified programs only, each with source + checked date ----
NAV_CATS=[("homecare","Home &amp; community care"),("respite","Respite &amp; caregiver support"),("access","Accessibility &amp; mobility"),("money","Money &amp; benefits"),("housing","Housing &amp; home")]
NAV_PROGRAMS=[
 ("Ontario Health atHome — home and community care","homecare","varies","Province-wide · services vary locally",
  "For people of all ages in Ontario who need care at home, at school or in the community — seniors, people with chronic conditions or disabilities, and people recovering after hospital. Care coordinators assess needs, decide eligibility, and build the care plan.",
  "Call 1-833-515-1234. If you qualify, the Ontario government pays for home care; community support services can carry a client co-payment. No doctor's referral is needed to ask for an assessment.",
  "https://www.ontario.ca/page/home-community-care","ontario.ca"),
 ("Community support services, respite and adult day programs","respite","varies","Province-wide · availability and fees are local",
  "For seniors and other adults who need support to live at home, and for their caregivers. Accessed through Ontario Health atHome (1-833-515-1234), which assesses and connects you; each local program sets its own criteria.",
  "Services include meal services, transportation, caregiver support and respite services, adult day programs, friendly visiting, security checks, foot care and home maintenance. The official page warns some carry a fee and some are offered only in larger communities.",
  "https://www.ontario.ca/page/home-community-care","ontario.ca"),
 ("EI caregiving benefits — time away from work","respite","province","Federal · Canada-wide",
  "For a family member — or someone considered to be like family — who is away from work to provide care or support to a critically ill or injured adult, or to a person who requires end-of-life care. The person cared for does not have to live with you or be a blood relative; a doctor or nurse practitioner must certify the condition. Service Canada decides.",
  "The family caregiver benefit for adults pays for up to 15 weeks to care for a critically ill or injured person aged 18 or older. Compassionate care benefits pay for up to 26 weeks to care for a person with a significant risk of death within 26 weeks. Weeks can be shared between eligible caregivers.",
  "https://www.canada.ca/en/services/benefits/ei/caregiving.html","canada.ca"),
 ("Health811","homecare","province","Province-wide",
  "For anyone in Ontario who needs non-urgent health advice or help finding local health services. No OHIP number is required.",
  "Call 8-1-1 or chat online, free and confidential, 24 hours a day: a registered nurse, in English and French with interpretation in many languages. It does not diagnose and never replaces 9-1-1 in an emergency.",
  "https://health811.ontario.ca","health811.ontario.ca"),
 ("211 Ontario","homecare","province","Province-wide · referrals are local",
  "For anyone looking for community, social, health or government services — the free information-and-referral starting point, including seniors' programs.",
  "Dial 2-1-1: free, confidential, answered live by Community Navigators 24/7, in English and French and 150+ languages by interpreter. Also by text, chat, email and online search.",
  "https://on.211.ca","on.211.ca"),
 ("Seniors Active Living Centres","homecare","varies","Province-wide · each centre is local",
  "For older adults who want social, learning, recreation and wellness programs in their community, in person or online.",
  "More than 300 centres run 400+ programs across Ontario. Find yours at ontario.ca/SeniorsCentre, through your municipality, or by calling 2-1-1.",
  "https://www.ontario.ca/SeniorsCentre","ontario.ca"),
 ("Veterans Independence Program (VIP)","homecare","province","Federal · Canada-wide",
  "For eligible Veterans — and, for housekeeping and grounds maintenance, certain survivors and primary caregivers — who need help to stay independent at home. Veterans Affairs Canada decides.",
  "Annual, tax-free funding for grounds maintenance, housekeeping, meal preparation, personal care, professional health and support services, transportation and home adaptations. It does not replace other federal, provincial or municipal programs.",
  "https://www.veterans.gc.ca/en/housing-and-home-life/help-home/veterans-independence-program","veterans.gc.ca"),
 ("Assistive Devices Program (ADP)","access","province","Province-wide",
  "For Ontario residents with a valid health card and a long-term physical disability who need customized equipment (such as wheelchairs or hearing aids) or specialized supplies. The equipment must be needed for six months or longer; the program decides, including device-specific criteria.",
  "ADP pays 75% of the approved price and does not consider your income. If you receive Ontario Works, the Ontario Disability Support Program (ODSP) or Assistance for Children with Severe Disabilities (ACSD), it can pay 100%. It does not cover repairs, grab bars, stair lifts, bath aids, ramps or hospital beds. Contact adp@ontario.ca, 1-800-268-6021.",
  "https://www.ontario.ca/page/assistive-devices-program","ontario.ca"),
 ("Home and Vehicle Modification Program","access","province","Province-wide",
  "For permanent Ontario residents — children and adults, including seniors — whose disability impedes mobility and substantially restricts daily living, within the program's household-income rules. A service coordinator decides eligibility. Funded by the Ontario Ministry for Seniors and Accessibility; administered by Disability Can (formerly March of Dimes Canada).",
  "Up to a lifetime maximum of $15,000 for home modifications and up to $15,000 for vehicle modifications every 10 years. You must first use other funding you qualify for, and work started before approval is not reimbursed — apply before work begins.",
  "https://www.ontario.ca/page/home-and-vehicle-modification-program","ontario.ca"),
 ("Accessible Parking Permit","access","varies","Province-wide permit · parking rules are municipal",
  "For people whose mobility is limited by a permanent or temporary disability. A regulated health-care practitioner must certify a listed condition; ServiceOntario decides.",
  "There is no cost to get, renew or replace the permit. A permanent permit lasts five years and renews without re-certification. The permit belongs to the person, not the vehicle — and each municipality's bylaws set the actual parking privileges.",
  "https://www.ontario.ca/page/get-accessible-parking-permit","ontario.ca"),
 ("Ontario Seniors' Public Transit Tax Credit","access","province","Ontario only",
  "For people who were 65 or older on the last day of the previous tax year and live in Ontario at the end of the tax year. A refundable tax credit for public transit costs — it is claimed on the tax return, so keep your fare receipts.",
  "Claim up to $3,000 a year in eligible fares and receive up to $450. Eligible: Ontario and municipal public transit, including Metrolinx, and specialized public transit services for people with disabilities. Not eligible: long-haul and private services such as Via Rail and ride-hailing.",
  "https://www.ontario.ca/page/ontario-seniors-public-transit-tax-credit","ontario.ca"),
 ("Northern Health Travel Grant","homecare","regional","Northern Ontario districts only",
  "For residents of the Algoma, Cochrane, Kenora, Manitoulin, Nipissing, Parry Sound, Rainy River, Sudbury, Thunder Bay and Timiskaming districts who are insured under the Ontario Health Insurance Plan (OHIP) and referred to specialist services or ministry-funded procedures not available locally. The ministry decides.",
  "You must travel at least 100 km one-way to the nearest specialist or facility, and apply within 12 months of treatment. The grant pays 41 cents per kilometre of round-trip distance; meals and taxis are not covered.",
  "https://www.ontario.ca/page/northern-health-travel-grant-program","ontario.ca"),
 ("Ontario Drug Benefit (ODB) and the Seniors Co-Payment Program","money","province","Province-wide",
  "ODB is for OHIP-insured Ontario residents aged 65 and over — you join automatically on the first day of the month after you turn 65. The Seniors Co-Payment Program is an extra reduction for ODB seniors with lower incomes; you must apply for that part.",
  "Standard senior cost: the first $100 of prescription costs each program year (August 1–July 31), then up to $6.11 per prescription, for more than 5,900 covered medications filled in Ontario. Co-Payment Program members pay no deductible and up to $2 per prescription; its income thresholds rose to $25,480 (single) and $42,290 (couple) on August 1, 2026 and are now adjusted yearly for inflation.",
  "https://www.ontario.ca/page/get-coverage-prescription-drugs","ontario.ca"),
 ("Trillium Drug Program","money","province","Province-wide",
  "For Ontario residents with a valid health card whose prescription costs are high compared with household income, who do not already qualify for ODB and do not have insurance paying 100% of drug costs. Any age — it matters most before 65.",
  "The official rule of thumb: apply if you spend about 4% or more of your after-tax household income on prescriptions. The deductible is usually about 4% of after-tax household income, split quarterly; after it, up to $2 per drug. Apply by September 30 to be reimbursed for the previous program year.",
  "https://www.ontario.ca/page/get-help-high-prescription-drug-costs","ontario.ca"),
 ("GAINS — Guaranteed Annual Income System","money","province","Ontario only",
  "For low-income Ontario seniors who already receive the federal Old Age Security pension and the Guaranteed Income Supplement. Ontario decides from federal and tax information.",
  "A monthly, non-taxable top-up — up to $92 a month for the July 2026–June 2027 benefit year. There is no application if you receive OAS and GIS, but you must file your tax return every year by April 30. Paid on or about the 25th of each month.",
  "https://www.ontario.ca/page/guaranteed-annual-income-system-payments-seniors","ontario.ca"),
 ("Ontario Trillium Benefit — energy and property tax credits","money","province","Ontario only",
  "For Ontario residents who pay property tax or rent for their main residence, live on a reserve and pay home energy costs, or live in a public long-term care home and pay for accommodation. The Ontario Energy and Property Tax Credit is one of three credits the Trillium Benefit pays together. The CRA decides from your tax return.",
  "For the July 2026 to June 2027 benefit year, the energy and property tax credit pays up to $1,488 if you are 65 or older ($1,307 at ages 18–64). You apply by filing your tax return and the ON-BEN form every year — file even with no income.",
  "https://www.ontario.ca/page/ontario-trillium-benefit","ontario.ca"),
 ("Old Age Security (OAS) pension","money","province","Federal · Canada-wide",
  "A monthly federal pension for people 65 and over, based mainly on age and years lived in Canada after 18 — not on work history. Forty years in Canada after 18 means a full pension; ten years, if you live in Canada, means a partial one. Service Canada decides.",
  "Maximum monthly payment for October–December 2026: $762.50 at ages 65–74 and $838.75 at 75 and over — the pension rises automatically by 10% the month after your 75th birthday. Amounts are indexed four times a year.",
  "https://www.canada.ca/en/services/benefits/publicpensions/old-age-security/benefit-amount.html","canada.ca"),
 ("Guaranteed Income Supplement (GIS)","money","province","Federal · Canada-wide",
  "A monthly, tax-free top-up paid on top of OAS to OAS pensioners with low income. You must qualify for OAS first; the amount depends on your income and marital situation and is recalculated each July from your tax return — filing taxes is essential.",
  "For October–December 2026, a single, widowed or divorced pensioner with income under $23,112 can receive up to $1,138.90 a month. The official page is blunt: maximum amounts are not guaranteed — your actual amount depends on your income.",
  "https://www.canada.ca/en/services/benefits/publicpensions/old-age-security/guaranteed-income-supplement/benefit-amount.html","canada.ca"),
 ("Allowance and Allowance for the Survivor","money","province","Federal · Canada-wide",
  "The two OAS-program benefits for people aged 60 to 64 — too young for OAS. The Allowance is for the spouse or partner of someone who receives OAS and is eligible for GIS. The Allowance for the Survivor is for a widowed 60-to-64-year-old who has not remarried or entered a new common-law relationship. Both are income-tested and stop at 65.",
  "Maximums for October–December 2026: up to $1,448.06 a month for the Allowance (combined income under $42,768) and up to $1,726.18 for the Allowance for the Survivor (income under $31,152). Since October 1, 2025, people under a sponsorship agreement cannot receive these benefits during the sponsorship.",
  "https://www.canada.ca/en/services/benefits/publicpensions/old-age-security/guaranteed-income-supplement/allowance-survivor/eligibility.html","canada.ca"),
 ("Canada Pension Plan (CPP) retirement pension","money","province","Federal · Canada-wide",
  "A monthly, taxable retirement pension based on your contributions, earnings and the age you start it — startable from 60 to 70, with 65 as the standard age. Service Canada decides; it is separate from OAS.",
  "Maximum at age 65: $1,507.65 a month (January 2026). The official average for new beneficiaries at 65 was $858.34 (July 2026) — most people receive less than the maximum.",
  "https://www.canada.ca/en/services/benefits/publicpensions/cpp/payment-amounts.html","canada.ca"),
 ("Canadian Dental Care Plan (CDCP)","money","province","Federal · Canada-wide",
  "Federal help with oral-health costs for Canadian residents of any age who have no access to private dental insurance and lower family income. Seniors were the first group enrolled, but it is not seniors-only. The plan decides.",
  "All four must hold: no access to private dental insurance or coverage, a tax return filed in Canada by you (and a spouse or partner), adjusted family net income under $90,000, and Canadian residency for tax purposes. Coverage runs in annual periods ending June 30, with renewal required.",
  "https://www.canada.ca/en/services/benefits/dental/dental-care-plan/qualify.html","canada.ca"),
 ("Disability Tax Credit (DTC)","money","province","Federal · Canada-wide",
  "A non-refundable federal tax credit for a person with a severe and prolonged impairment in physical or mental functions — or a supporting family member they depend on. Approval also opens the door to the Registered Disability Savings Plan and the Canada Disability Benefit. The CRA, not the medical practitioner, decides.",
  "Apply with Form T2201: Part A by you, Part B by a medical practitioner. Being approved is about how the impairment affects daily life — marked restrictions in things like walking, hearing, dressing, feeding or mental functions — not about a diagnosis name alone.",
  "https://www.canada.ca/en/revenue-agency/services/forms-publications/publications/rc4064/disability-related-information.html","canada.ca"),
 ("Canada Disability Benefit (CDB)","money","province","Federal · Canada-wide",
  "For people with disabilities aged 18 to 64 who have been approved for the Disability Tax Credit, are Canadian residents for income tax purposes, and have filed their federal tax return — a spouse or partner must have filed too, where applicable. Service Canada decides.",
  "Payments began in July 2025. For July 2026 to June 2027 the maximum is $204.20 a month, based on the 2025 tax return; the amount is income-tested, re-evaluated every year and adjusted for inflation. Disability Tax Credit approval is the door — see that entry.",
  "https://www.canada.ca/en/services/benefits/disability/canada-disability-benefit.html","canada.ca"),
 ("Canada Caregiver Credit","money","province","Federal · Canada-wide",
  "A non-refundable federal tax credit if you support a spouse, partner or dependant who has a mental or physical infirmity and relies on you regularly for food, shelter and clothing. It is a different, lower bar than the Disability Tax Credit, and no T2201 is automatically required.",
  "Amounts on the CRA page when checked on 2026-12-21: $2,687 on the main dependant lines and up to $8,601 for a spouse or eligible dependant. Claimed on the tax return (Schedule 5); the CRA may ask for a signed statement from a medical practitioner.",
  "https://www.canada.ca/en/revenue-agency/services/tax/individuals/topics/about-your-tax-return/tax-return/completing-a-tax-return/deductions-credits-expenses/canada-caregiver-amount.html","canada.ca"),
 ("Free tax clinics — Community Volunteer Income Tax Program","money","province","Federal · Canada-wide",
  "For people with a modest income and a simple tax situation — pension, benefits and employment income fit; self-employment, rental income and capital gains do not. Community organizations host the clinics and set their own thresholds around the program's suggested levels (about $40,000 for one person).",
  "Volunteers at free clinics complete and file your return with you — in person, by drop-off, or by phone or video. Filing is what keeps GIS, GAINS, the Trillium Benefit and the caregiver credit alive, so this free help protects real money.",
  "https://www.canada.ca/en/revenue-agency/services/tax/individuals/community-volunteer-income-tax-program.html","canada.ca"),
 ("Ontario Electricity Support Program (OESP)","money","province","Province-wide",
  "A monthly credit on the electricity bill for households whose size and after-tax income fall within the program's levels. It is not seniors-specific — seniors qualify on the same income test. You must apply; the program decides.",
  "Standard credits run $35–$75 a month, with higher credits ($52–$113) for Indigenous households, electric-heat users and people using certain electricity-intensive medical devices. Credits last two years before reapplying — or five years if you are 65 or over.",
  "https://www.oeb.ca/rates-and-your-bill/help-low-income-consumers/ontario-electricity-support-program","oeb.ca"),
 ("Low-Income Energy Assistance Program (LEAP)","money","province","Ontario only",
  "For people behind on their electricity or natural gas bill who face disconnection and meet the program's income levels for their household size. It is emergency help for a bill in arrears, not ongoing support.",
  "Up to $650 toward an electricity or natural gas bill — $780 for electricity if your home is heated electrically — and never more than you owe. The grant is paid directly to your utility, not to you. You apply through a listed intake agency; once it notifies your utility, disconnection is paused while it decides.",
  "https://www.oeb.ca/consumer-information-and-protection/bill-assistance-programs/low-income-energy-assistance-program","oeb.ca"),
 ("Home renovation tax credits — federal (HATC &amp; MHRTC)","housing","province","Federal · Canada-wide",
  "Two different credits for a qualifying person who is 65 or older, or eligible for the Disability Tax Credit. The Home Accessibility Tax Credit (HATC) helps pay for permanent renovations that make an existing home safer or more accessible. The Multigenerational Home Renovation Tax Credit (MHRTC) is for creating a self-contained secondary unit so that person can live with family. The CRA decides both.",
  "HATC: claim up to $20,000 a year in eligible expenses, as a non-refundable credit. MHRTC: refundable, 14.5% of up to $50,000 in qualifying costs (maximum $7,250), once per qualifying person in their lifetime. From the 2026 tax year, the same expense can no longer be claimed as both a home accessibility expense and a medical expense.",
  "https://www.canada.ca/en/revenue-agency/services/tax/individuals/topics/about-your-tax-return/tax-return/completing-a-tax-return/deductions-credits-expenses/line-31285-home-accessibility-expenses.html","canada.ca"),
 ("Toronto property tax increase cancellation and deferral","housing","regional","City of Toronto only",
  "For Toronto homeowners who own and occupy their principal residence and are low-income seniors (65+, or 60–64 receiving GIS or the Allowance; the deferral and rebates also include people 50+ receiving a registered pension) or people receiving disability benefits. The City decides. Other municipalities run their own programs, or none — there is no single Ontario-wide deferral.",
  "Combined household income must not exceed $62,000, and you must reapply every year. Cancellation removes the year's tax increase; deferral postpones it. The City is not accepting 2026 applications — it will begin accepting applications for these programs in spring 2027.",
  "https://www.toronto.ca/services-payments/property-taxes-utilities/property-tax/property-tax-water-solid-waste-relief-and-rebate-programs/property-tax-and-utility-relief-program/","toronto.ca"),
 ("Ontario Senior Homeowners' Property Tax Grant","housing","province","Ontario only",
  "For low-to-moderate income seniors who paid Ontario property tax on a home they owned and occupied as their principal residence, were 64 or older at the previous December 31, and were Ontario residents. Income limits: under $50,000 for a single senior, under $60,000 combined for a couple.",
  "Up to $500 a year, based on adjusted family net income — the full $500 at $35,000 or less (single) or $45,000 or less (couple). Claim it on your tax return with the ON-BEN form, reporting the property tax you paid on line 61120.",
  "http://www.ontario.ca/page/senior-homeowners-property-tax-grant","ontario.ca"),
 ("Energy Affordability Program — free home energy upgrades","housing","province","Ontario only",
  "For income-eligible Ontarians who own, rent or lease their home and hold the utility account — including residents of eligible social housing and any on-reserve community member. Income limits rise with household size; for the full-support stream, one person means $49,233 before tax or less. Save on Energy decides.",
  "Everything is free: an in-home energy assessment and, depending on the home, insulation, draft proofing, a smart thermostat, efficient appliances, lighting and more. Enbridge Gas runs a partner program, the Home Winterproofing Program, delivered together with this one. Phone 1-844-770-3148.",
  "https://www.saveonenergy.ca/For-Your-Home/Energy-Affordability-Program","saveonenergy.ca"),
 ("City of Ottawa — Property Tax Deferral Program","housing","regional","City of Ottawa only",
  "For low-income older adults and low-income people with disabilities who own their home in Ottawa. The City runs two deferral programs — full and partial — and you must apply every year to establish or confirm eligibility. The City decides.",
  "A deferral postpones property taxes rather than cancelling them. Ottawa also runs a matching deferral for water utility charges for the same groups. Program contact: taxdeferralprogram@ottawa.ca, 613-580-2444.",
  "https://ottawa.ca/en/living-ottawa/taxes/property-taxes/tax-adjustments-rebates-and-deferrals/full-property-tax-deferral-program","ottawa.ca"),
 ("City of Hamilton — Tax Assistance Programs","housing","regional","City of Hamilton only",
  "For Hamilton homeowners who occupy their home as their principal residence and have owned it at least one year. The 2026 cycle uses 2025 tax assessments: the rebate and both deferrals use a combined owner-and-spouse income limit of $44,568.",
  "Three programs on one city page: a Seniors (65+) Tax Rebate of $241 (assessed value at or below $505,694), plus a $175 seniors utility rebate with a metered water account; a deferral of the tax increase only, interest-free; and a full tax deferral at 4.45% interest for 2026 (application fee $200 plus HST; annual renewal $100 plus HST). Apply by mail or in person — emailed applications are no longer accepted.",
  "https://www.hamilton.ca/home-neighbourhood/property-taxes/property-tax-billing/tax-assistance-programs","hamilton.ca"),
 ("City of Mississauga — tax rebate for residents with low income","housing","regional","City of Mississauga only",
  "For Mississauga residents who own and live in their home, are 65 or older or have a disability, have a low income, and receive an income-tested benefit such as the Guaranteed Income Supplement or ODSP. Non-spouse co-owners must all receive GIS or ODSP.",
  "An annual property tax rebate — the City's own older-adults financial assistance guide states $601 at the 2026 rate. Apply every year by December 31; past years cannot be claimed. Qualifying also brings the City's stormwater charge subsidy. It is a rebate, not a deferral.",
  "https://mississauga.ca/services-and-programs/property-taxes/apply-for-a-tax-rebate/tax-rebate-for-residents-with-low-income/","mississauga.ca"),
 ("City of Vaughan — Elderly Homeowners Tax Assistance","housing","regional","City of Vaughan only",
  "For Vaughan residents aged 65 or older who receive the Guaranteed Income Supplement and have owned and occupied their Vaughan home for over one year. The City decides.",
  "A tax credit of $406 for the 2027 tax year — an outright grant, with no repayment. Applications for the 2027 tax year are due by March 31, 2027, and are made every year. Vaughan also runs a separate property tax deferral for seniors and people with disabilities, applied for annually by September 30.",
  "https://www.vaughan.ca/residential/property-tax-assessment/tax-payments-and-assistance","vaughan.ca"),
 ("Niagara Region — deferral of property tax increases","housing","regional","Niagara Region only",
  "For Niagara homeowners who are 65 or older and receive the Guaranteed Income Supplement, or who have a disability and receive ODSP — and who have owned and occupied their principal residence in Niagara for at least one year, with property taxes paid in full. The Region decides.",
  "The program defers the annual tax increase — not the whole bill — until it becomes payable under the program's rules. Apply by February 28 of the following year through your local city or town tax office.",
  "https://www.niagararegion.ca/government-and-council/budget-and-finance/property-taxes","niagararegion.ca"),
 ("City of Brampton — Property Tax Assistance Program","housing","regional","City of Brampton only",
  "For Brampton homeowners who are 65 or older and receive the Guaranteed Income Supplement, or who receive ODSP — who have owned their home for at least one year and occupy it as their principal residence in the Residential/Farm class. The City decides.",
  "A property tax rebate of $590 for 2026, indexed to inflation. Apply every year by December 31. It is a rebate, not a deferral.",
  "https://www.brampton.ca/EN/residents/Taxes-Assessment/taxation/Pages/tax-adjustments-rebates.aspx","brampton.ca"),
 ("City of Markham — seniors tax assistance and deferral","housing","regional","City of Markham only",
  "For Markham homeowners aged 65 or older who receive the Guaranteed Income Supplement; the deferral also covers low-income people with disabilities. Principal residence only. The City decides.",
  "Two programs on one city page: a Low-Income Seniors Property Tax Assistance Program (late charges on arrears forgiven, plus an interest-free repayment plan) and a Seniors and Low-Income Tax Deferral Program that defers the yearly tax increase — total deferred and outstanding amounts are capped at 75% of the assessed value, and you apply by September 30.",
  "https://www.markham.ca/permits-licences-taxes/property-taxes/tax-relief-and-rebates","markham.ca"),
 ("Durham Region — reassessment deferral for low-income seniors","housing","regional","Durham Region only",
  "For Durham homeowners aged 65 or older who receive the Guaranteed Income Supplement, or who are eligible for ODSP, on a principal residence in Durham Region. The Region sets the program; your local municipality administers it.",
  "The program defers reassessment-related property tax increases that exceed 5% or $100. Apply through your local city or town tax office — the Region's property tax page explains the program and links onward.",
  "https://www.durham.ca/regional-government/property-taxes/","durham.ca"),
 ("City of Windsor — tax deferral for low-income seniors and people with disabilities","housing","regional","City of Windsor only",
  "For owners of a single-family home in Windsor that is their principal residence, where the owner or spouse is a low-income senior aged 65 or older receiving the Guaranteed Income Supplement (or Ontario Works), or a low-income person with a disability receiving ODSP. The City decides.",
  "The program defers the annual tax increase only — not the whole bill. Amounts approved are not due and carry no penalty or interest during the deferral; the deferred amount becomes payable when the property is sold or passes to someone other than the eligible person or their spouse. Applications are due by the last day of February for the previous year's increase (for 2026, on or before February 28, 2027). Contact 311 or 519-255-2489.",
  "https://www.citywindsor.ca/city-hall/taxes-and-assessment/tax-rebates-and-relief","citywindsor.ca"),
 ("Halton Region — full property tax deferral for older adults","housing","regional","Halton Region only",
  "For Halton homeowners who are at least 65, have lived in the home as their principal residence for the last four years, have combined pre-tax gross income (applicant plus the property's registered owners) under $69,500, have previous years' taxes paid in full, own no other property in Halton, and are not in another deferral or rebate program. Every registered owner must qualify. The Region decides.",
  "The whole annual tax bill can be deferred, interest-free, under By-law 20-16: a one-time $200 administration fee is added to the deferral; the initial application is free and renewal each year by September 30 is free. The 2026 application period has concluded; a new form is expected in spring 2027. Apply through your local town or city hall.",
  "https://www.halton.ca/the-region/finance-and-transparency/property-taxes/older-adults-property-tax-deferral-program","halton.ca"),
 ("City of Peterborough — property tax assistance credit","housing","regional","City of Peterborough only",
  "For Peterborough homeowners who owned and occupied their home from January 1 to December 31 of the previous year and meet one of: a low-income senior 65 or older receiving GIS or GAINS; a low-income senior aged 55–64 with combined taxable income under $30,000 a year; or a low-income person with a disability receiving ODSP. By-law 24-083. The City decides.",
  "A tax credit of $424. The deadline on the City's page is Friday, February 5, 2027. Questions: 705-742-7777 ext. 1865 or tax@peterborough.ca. This is the City's program — no separate County of Peterborough program was verified.",
  "https://www.peterborough.ca/TaxAssistance","peterborough.ca"),
 ("City of Kawartha Lakes — tax rebate for low-income seniors and people with disabilities","housing","regional","City of Kawartha Lakes only",
  "For eligible low-income seniors and property owners with disabilities in the City of Kawartha Lakes. The City decides.",
  "A rebate of up to $300, applied as a credit to future tax instalments (no refunds) — on a monthly pre-authorized plan it lands on the reconciliation payment; on an instalment plan, on the September instalment. The City's page still shows the 2026 cycle (deadline June 30, 2026, now past) — check the page for the current cycle before relying on a date. City phone: 705-324-9411 or 1-888-822-2225.",
  "https://www.kawarthalakes.ca/property-environment/property-taxes/tax-rebates","kawarthalakes.ca"),
]
NAV_CAT_LABEL=dict(NAV_CATS)
nav_rows="".join(f'''<div class="row" data-ncat="{c}" data-nreg="{rg}"{find_attr(nm,who,facts)}>
 <span class="idxn sm">{i:02d}</span><span class="grow"><b class="t">{nm}</b><p>{who}</p>
 <p style="margin-top:6px">{facts}</p>
 <p style="margin-top:7px"><span class="tag">{NAV_CAT_LABEL[c]}</span> <span class="tag teal">{rlab}</span> <span class="srcnote">Checked 2026-12-21 · {src}</span></p></span>
 <span style="flex:none"><a class="btn grey" href="{url}" rel="noopener">Official page</a></span></div>''' for i,(nm,c,rg,rlab,who,facts,url,src) in enumerate(NAV_PROGRAMS,1))
def _chips(bar_id, items):
    return f'<div class="filterbar" id="{bar_id}" role="group" aria-label="Filter the navigator">' + "".join(
      f'<button type="button" class="fchip {"on" if i==0 else ""}" data-nv="{v}" aria-pressed="{"true" if i==0 else "false"}">{t}</button>' for i,(t,v) in enumerate(items)) + "</div>"
write("navigator.html", page("Funding & service navigator","navigator", f'''
<section class="surface sheet">
 {shead("Funding &amp; service navigator","Ontario and federal programs for staying at home, getting care, adapting a home and making the money reach. Each one is checked against its official source — the checked date is printed on the entry — with the official link beside it. <b>This is general information, not an eligibility decision:</b> every program decides for itself, and nothing here promises that you qualify. This site is a community project — it is not a government service and is not affiliated with any program listed.")}
</section>
<section class="bare navlist">
 <div class="navtools">
  <div style="display:flex;gap:10px;align-items:center;background:#f0efec;border-radius:99px;padding:4px 8px 4px 18px">{ic("search")}
  <input id="nq" type="search" aria-label="Search the navigator" placeholder="Search programs — try “respite”, “wheelchair”, “dental”, “Toronto”…" style="border:0;background:transparent;padding:11px 4px;color:var(--ink)"></div>
  <p class="sectlabel" style="padding-left:0">By need</p>
  {_chips("ncatbar",[("All needs","all")]+[(lbl,v) for v,lbl in NAV_CATS])}
  <p class="sectlabel" style="padding-left:0">By region</p>
  {_chips("nregbar",[("All of Ontario","all"),("Province-wide","province"),("Varies locally","varies"),("Specific regions only","regional")])}
  <p id="ncount" class="note" style="border:0;background:transparent;padding-left:0" role="status"></p>
 </div>
 <div style="padding:10px 4px 2px">{crisis_block(compact=True)}</div>
 {nav_rows}
 <div class="empty" id="nores" style="display:none"><span class="nic vio">{ic("search")}</span><h3>Nothing matches that combination</h3><p>Try clearing the search, or widening the region filter. If a program should be here and is not, it may not have passed verification — we would rather leave a gap than guess.</p></div>
 <p class="sectlabel">Programs that have ended</p>
 <div class="row" data-ncat="housing" data-nreg="province"{find_attr("Ontario Seniors Home Safety Tax Credit ended 2021 2022 home safety renovation")}><span class="idxn sm">44</span><span class="grow"><b class="t">Ontario Seniors' Home Safety Tax Credit — ended</b>
 <p>People still search for this one, so it is named here plainly: Ontario's own seniors' finances page lists it for the <b>2021 and 2022 tax years only</b>. Expenses from 2023 on do not qualify under it. The federal Home Accessibility Tax Credit (above) covers some of the same ground today.</p>
 <p style="margin-top:5px"><span class="tag ex">Ended · do not plan around it</span> <span class="srcnote">Checked 2026-12-21 · ontario.ca</span></p></span>
 <span style="flex:none"><a class="btn grey" href="https://www.ontario.ca/page/seniors-finances" rel="noopener">Official page</a></span></div>
 <div class="row" data-ncat="housing" data-nreg="province"{find_attr("Canada Greener Homes Loan closed ended energy retrofit loan")}><span class="idxn sm">45</span><span class="grow"><b class="t">Canada Greener Homes Loan — closed</b>
 <p>The federal interest-free retrofit loan is closed: its official page states funding is fully committed and no new applications can be approved — October 1, 2025 was the last day to apply. Approved loans are unaffected. The Save on Energy Energy Affordability Program (above) is the live Ontario route for free home energy upgrades.</p>
 <p style="margin-top:5px"><span class="tag ex">Closed · do not plan around it</span> <span class="srcnote">Checked 2026-12-21 · canada.ca</span></p></span>
 <span style="flex:none"><a class="btn grey" href="https://www.canada.ca/en/environment-climate-change/services/energy-efficiency/home-energy-efficiency/canada-greener-homes-initiative/canada-greener-homes-loan.html" rel="noopener">Official page</a></span></div>
 <p class="note"><b>How this page is kept honest:</b> every entry was checked against its official source in December 2026, and each entry prints its own checked date. The set is reviewed at least every six months, and whenever a program announces a change. Amounts are the official figures for the period stated on the entry. If an official page ever disagrees with this page, the official page is right. Review dates and sources for every entry are kept in the site's source register.</p>
</section>
<script>
(function(){{
 var rows=[].slice.call(document.querySelectorAll('[data-ncat]'));
 var cat='all', reg='all', q='';
 function apply(){{ var n=0; rows.forEach(function(r){{ var ok=(cat==='all'||r.dataset.ncat===cat)&&(reg==='all'||r.dataset.nreg===reg)&&(!q||(r.dataset.find||'').toLowerCase().indexOf(q)>-1); r.style.display=ok?'':'none'; if(ok)n++; }});
  var nr=document.getElementById('nores'); if(nr)nr.style.display=n?'none':'';
  var cnt=document.getElementById('ncount'); if(cnt)cnt.textContent=n+' of '+rows.length+' programs shown'; }}
 function wire(id,set){{ var bar=document.getElementById(id); if(!bar)return;
  bar.querySelectorAll('button').forEach(function(b){{ b.addEventListener('click',function(){{ bar.querySelectorAll('button').forEach(function(x){{x.classList.remove('on');x.setAttribute('aria-pressed','false');}}); b.classList.add('on'); b.setAttribute('aria-pressed','true'); set(b.dataset.nv); apply(); }}); }}); }}
 wire('ncatbar',function(v){{cat=v;}}); wire('nregbar',function(v){{reg=v;}});
 var inp=document.getElementById('nq'); if(inp)inp.addEventListener('input',function(){{ q=inp.value.toLowerCase().trim(); apply(); }});
 apply();
}})();
</script>''', door="public", twin="fr-navigator.html"))

write("aging.html", page("Aging in Place & Seniors","aging", f'''
<div class="photoband" style="margin-top:0">{_typo("Staying home, longer","Aging in place in Ontario — the guides, the programs and the local doors, checked against official sources",1200,560)}</div>
<section class="bare" style="padding-top:18px">
 <p class="gmeta">{ic("home","sm")} <b>Public entry point</b> · Free · No account needed for the guides and navigator</p>
 <h1 style="font-family:Georgia,serif;font-size:34px;line-height:1.15;margin-top:8px">Aging in place, seniors &amp; caregivers</h1>
</section>
<section class="bare" style="padding-top:16px">
 <p class="desc" style="font-size:15.5px;color:var(--mut);max-width:720px">For Ontarians who want to stay in their own home as they age, and for the family members and friends who help them do it. Plain-language guidance and a funding and service navigator, checked against official sources. Behind the family door, peer support from people doing the same work. This is a community project, not a government service, and it is not affiliated with any program it links to.</p>
 <div class="gacts" style="margin-top:12px"><a class="btn" href="navigator.html">Open the funding &amp; service navigator</a><a class="btn grey" href="guide-aging-home.html">Start with the guides</a></div>
</section>
<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">Start where you are</p>
 <a class="row" href="guide-aging-home.html">{fthumb("Aging","home")}<span class="grow"><b class="t">I'm a senior, planning to stay home</b><p>The doors in order: assessment, help in the home, equipment, changes to the house, staying connected.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="guide-respite-seniors.html">{fthumb("Caregivers","binder")}<span class="grow"><b class="t">I care for a parent, spouse or friend</b><p>Respite and adult day programs, the Caregiver Helpline, peer support — and the tax credit that recognises the caring.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="navigator.html">{fthumb("Navigator","door")}<span class="grow"><b class="t">I need to know what help and money exist</b><p>The funding &amp; service navigator: Ontario and federal programs, plain-language eligibility, official links, region filters.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="directory.html">{fthumb("Local","door")}<span class="grow"><b class="t">I'm looking for services near me</b><p>The local resources directory — now including senior home support, accessible housing, home modifications and assistive technology. Listings appear only after verification; none exists yet.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="operator-join.html">{fthumb("Operators","desk")}<span class="grow"><b class="t">I run senior or home-care services</b><p>Operators use the operator door — screened, private, and never able to see the family door. Senior-services operators are welcome in the same room as the roadmap grows.</p></span><span class="chev">{ic("chev")}</span></a>
</section>
<section class="bare">
 <div class="secthead"><h2>Twelve guides for this door</h2><span class="srcnote" style="margin-left:auto">Free · checked 2026-12-21–22</span></div>
 {aging_guide_rows()}
</section>
<section class="surface sheet" id="regions" style="margin-top:14px">
 <p class="sectlabel">Local doors, by region · official links only · each page shows its checked date</p>
 <a class="row" href="region-toronto.html">{fthumb("Toronto","pinloc")}<span class="grow"><b class="t">Toronto</b><p>Ontario Health atHome (Toronto), the Toronto Seniors Helpline, Wheel-Trans, 211 Toronto and the Toronto healthline.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-ottawa.html">{fthumb("Ottawa","pinloc")}<span class="grow"><b class="t">Ottawa</b><p>atHome (Ottawa), the City's older-adults hub and tax deferrals, Para Transpo, 211 and the Champlain healthline.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-hamilton-niagara.html">{fthumb("Hamilton–Niagara","pinloc")}<span class="grow"><b class="t">Hamilton–Niagara</b><p>atHome (Hamilton Niagara Haldimand Brant), Hamilton's 55+ services, DARTS accessible transit, Niagara Region seniors and specialized transit, the Hamilton Niagara Haldimand Brant healthline.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-waterloo-wellington.html">{fthumb("Waterloo–Wellington","pinloc")}<span class="grow"><b class="t">Waterloo–Wellington</b><p>atHome (Waterloo Wellington), MobilityPLUS, the Kitchener tax deferral, Guelph and Wellington transit, the Waterloo Wellington healthline.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-london-middlesex.html">{fthumb("London–Middlesex","pinloc")}<span class="grow"><b class="t">London–Middlesex</b><p>atHome (South West), the City's older-adult services and the Dearness Home, specialized transit, London's tax rules stated plainly, the Southwest healthline.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-york-durham-peel.html">{fthumb("York–Durham–Peel","pinloc")}<span class="grow"><b class="t">York–Durham–Peel</b><p>Three atHome branches, York Region Transit paratransit, Durham Region Transit specialized services, TransHelp, Whitby's 55+ centre, Brampton's free 65+ membership.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-northern-ontario.html">{fthumb("Northern Ontario","pinloc")}<span class="grow"><b class="t">Northern Ontario — Sudbury &amp; Algoma</b><p>atHome North East, 211 North, GOVA Plus paratransit, Sault Ste. Marie Parabus, the Northern Health Travel Grant, French-language services.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-thunder-bay-northwest.html">{fthumb("Thunder Bay &amp; the Northwest","pinloc")}<span class="grow"><b class="t">Thunder Bay &amp; the Northwest</b><p>atHome North West, 211 North, Lift+ paratransit, the 55 Plus Centre, the Northern Health Travel Grant.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-eastern-ontario.html">{fthumb("Eastern Ontario","pinloc")}<span class="grow"><b class="t">Eastern Ontario — Kingston &amp; Leeds–Grenville</b><p>atHome South East, 211 Eastern Region, Kingston Access Bus, Brockville Para Transit, Kingston's older adult services.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-windsor-essex.html">{fthumb("Windsor–Essex","pinloc")}<span class="grow"><b class="t">Windsor–Essex</b><p>atHome Erie St. Clair, the County's Sun Parlor Home, Windsor's 60 Plus, the tax deferral, Transit Windsor's specialized service.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-halton.html">{fthumb("Halton","pinloc")}<span class="grow"><b class="t">Halton</b><p>Two atHome branches — the split named plainly — Halton Region's older-adult programs and full tax deferral, four municipal specialized transit services.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-simcoe-muskoka.html">{fthumb("Simcoe–Muskoka","pinloc")}<span class="grow"><b class="t">Simcoe–Muskoka</b><p>atHome North Simcoe Muskoka, Simcoe County seniors services, Barrie's 55+ centres and Specialized Transit, Muskoka's homes and transit pilot.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-peterborough-kawarthas.html">{fthumb("Peterborough–Kawarthas–Haliburton","pinloc")}<span class="grow"><b class="t">Peterborough–Kawarthas–Haliburton</b><p>atHome Central East, Age-friendly Peterborough, the Accessible Van Service, LIMO specialized transit in Lindsay, municipal tax help in both cities.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-grey-bruce-huron-perth.html">{fthumb("Grey–Bruce–Huron–Perth","pinloc")}<span class="grow"><b class="t">Grey–Bruce–Huron–Perth</b><p>Ontario Health atHome South West through its Owen Sound and Stratford offices, four counties' own long-term care homes, Stratford's Parallel Transit and PC Connect, and 211.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-chatham-kent-lambton.html">{fthumb("Chatham-Kent–Lambton","pinloc")}<span class="grow"><b class="t">Chatham-Kent–Lambton</b><p>Ontario Health atHome Erie St. Clair, Riverview Gardens and Chatham-Kent's seniors page, Lambton County's three homes, Chatham Specialized Transit, Sarnia's Care-A-Van and Strangway Centre, and 211.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-north-east.html">{fthumb("North East — Nipissing, Parry Sound, Cochrane & Timiskaming","pinloc")}<span class="grow"><b class="t">North East — Nipissing, Parry Sound, Cochrane & Timiskaming</b><p>atHome North East in North Bay, Parry Sound and Timmins, French-language services, district housing boards, ParaBus and Timmins' accessible transit, and the Northern Health Travel Grant.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-renfrew-lanark.html">{fthumb("Renfrew County & Lanark","pinloc")}<span class="grow"><b class="t">Renfrew County & Lanark</b><p>Pembroke, Renfrew, Arnprior, Carleton Place, Perth and Smiths Falls: the Champlain / South East atHome split named plainly, county long-term care homes and day programs, 211 Eastern, and Pembroke's handi-bus and on-demand transit.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="region-grand-erie.html">{fthumb("Grand Erie — Brant, Brantford, Haldimand & Norfolk","pinloc")}<span class="grow"><b class="t">Grand Erie — Brant, Brantford, Haldimand & Norfolk</b><p>Brantford, Paris, Simcoe, Delhi, Dunnville and Caledonia: the atHome Hamilton Niagara Haldimand Brant office in Brantford, Brantford Lift, Brant Transit, Ride Norfolk, county seniors' centres, both county long-term care homes, and Brantford's tax deferral.</p></span><span class="chev">{ic("chev")}</span></a>
 <p class="note">Every regional page links only to official government, health-system or municipal pages — or to 211 and the regional healthline, the designated directories — each with its checked date shown on the page (2026-12-21 for the first six regions, 2026-12-22 for the twelve added in V15–V17). No private providers are listed — verified listings belong to the directory, and none exists yet.</p>
</section>
<section class="ledger" style="margin-top:14px">
 <h2>The numbers behind this door</h2>
 <div class="lrow2">
  <figure><div class="fig">3.1M → 4.6M</div><figcaption>Ontarians aged 65 or older in 2025, rising by 2051 — 18.9% of the population in 2025, then 22.7%.</figcaption></figure>
  <figure><div class="fig">+84.3%</div><figcaption>Growth in the 75+ group between 2025 and 2044, from 1.37 million to 2.52 million — the ages where help at home is most often needed are the fastest-growing.</figcaption></figure>
  <figure><div class="fig">50,000+</div><figcaption>People waiting for long-term care in Ontario — which is why staying home well, for longer, matters to so many families.</figcaption></figure>
  <figure><div class="fig">48.2%</div><figcaption>Of Ontario home care clients in 2024–25 had an unpaid caregiver in distress — 67,116 of 127,557 unpaid caregivers. Needing a break is not a personal failure; it is the measured normal, which is why respite is built into this site from the first page.</figcaption></figure>
 </div>
 <div class="foot">
  <span>Sources: Ontario Ministry of Finance, <i>Ontario Population Projections, 2025–2051</i> (published summer 2026) · Canadian Institute for Health Information (CIHI), <i>Health System Context Series — Long-Term Care — Ontario</i> (November 2025) · Ontario Long Term Care Association, citing the Ontario Ministry of Long-Term Care Client Profile Database (March 2026) · CIHI, Caregiver Distress data table (created 2026-10-28). All checked 2026-12-21.</span>
  <span>Every figure on this page is published with its source and the date we checked it. A figure we could not confirm at its primary source is not published.</span>
 </div>
</section>
<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">The community part — honestly</p>
 <div class="pad" style="padding:2px 22px 18px">
 <p style="font-size:14.5px;color:#2a2a27">Today, seniors and their caregivers join through the <a href="family-join.html" style="color:var(--vio-d);font-weight:750">family door</a>. Caregiver support and peer help already live there. The guides and navigator above stay public and free whether you join or not.</p>
 <p style="font-size:14.5px;color:#2a2a27;margin-top:10px"><b>Phase 2 is now built as a preview</b> (December 21, 2026, at the owner's direction): a dedicated <a href="caregiver-community.html" style="color:var(--vio-d);font-weight:750">seniors &amp; caregivers community</a> inside the family door — peer support, ask safely, and respite planning, with moderation, reporting and anti-scam protections designed into every surface — plus a <a href="jobs.html" style="color:var(--vio-d);font-weight:750">support worker job board</a> and an <a href="housing-finder.html" style="color:var(--vio-d);font-weight:750">accessible housing &amp; respite finder</a>. All three are simulations and structures: no members, no jobs and no places exist yet, and launch, listings and any transaction still wait for validation and the standing gates. Nothing is promised or sold in advance. One honest note: the Ontario Caregiver Organization already runs free caregiver peer support today — this community's case rests on the family-and-operator combination, not on being first.</p>
 <p style="font-size:14.5px;color:#2a2a27;margin-top:10px">For organisations: the Ontario <b>Seniors Community Grant Program</b> funds local projects for older adults (grants of $1,000–$25,000 to not-for-profit groups, municipalities and Indigenous governing bodies). Its 2027–28 applications closed on December 17, 2026 — details on the <a href="https://www.ontario.ca/page/seniors-community-grant-program" rel="noopener" style="color:var(--vio-d);font-weight:750">official page</a>. It is a grant for organisations, not a benefit an individual can claim.</p>
 </div>
 <div class="pad" style="padding:0 22px 18px">{crisis_block(compact=True)}</div>
</section>''', door="public", twin="fr-aging.html"))

# ---- public entry: the door choice ----
def door_panel(kind):
    if kind=="family":
        return f'''<section class="surface ghead doorpanel">
 <div class="body" style="padding-bottom:18px">
  <p class="gmeta">{ic("lock","sm")} <b>Private door</b> · Free · Reviewed before anything appears</p>
  <h2 class="doortitle">I'm here for a loved one</h2>
  <p class="desc">Families and people supporting an adult with a developmental disability in Ontario. The go-to for information and guidance: Developmental Services Ontario (DSO), Passport funding, the Ontario Disability Support Program (ODSP), choosing a home, rights, and turning 18. Plus help for the caregiver, and peer support from people who get it.</p>
  <ul class="ticklist"><li>{ic("check")}<span>Operators can never see this door: not its spaces, posts, search or notifications</span></li>
  <li>{ic("check")}<span>Nothing sold to families, no home promoted, no vacancy board</span></li>
  <li>{ic("check")}<span>Not for selling, recruiting, researching, or representing an operator</span></li></ul>
  <div class="gacts"><a class="btn" href="families.html">Look inside the family door</a><a class="btn grey" href="family-join.html">How joining works</a></div>
 </div></section>'''
    if kind=="seniors":
        return f'''<section class="surface ghead doorpanel">
 <div class="body" style="padding-bottom:18px">
  <p class="gmeta">{ic("home","sm")} <b>Public entry point</b> · Free · New — from the 2027 roadmap</p>
  <h2 class="doortitle">I'm aging in place — or caring for a senior</h2>
  <p class="desc">For Ontarians staying in their own home as they age, and the family and friends who help them. Plain-language guides on getting help at home, equipment and home changes, respite, and the money programs underneath — plus a funding &amp; service navigator checked against official sources. Caregivers join through the family door today; the dedicated seniors &amp; caregivers room is built as a Phase 2 preview inside that door, and opens only when the launch gates clear.</p>
  <ul class="ticklist"><li>{ic("check")}<span>Guides and navigator are public and free — no account needed</span></li>
  <li>{ic("check")}<span>Every program links to its official source, with the date it was checked</span></li>
  <li>{ic("check")}<span>Not a government service, and no program here promises eligibility</span></li></ul>
  <div class="gacts"><a class="btn" href="aging.html">Open the seniors &amp; caregivers entry</a><a class="btn grey" href="navigator.html">Funding &amp; service navigator</a></div>
 </div></section>'''
    return f'''<section class="surface ghead doorpanel">
 <div class="body" style="padding-bottom:18px">
  <p class="gmeta">{ic("lock","sm")} <b>Private door</b> · Free · Screened · 1–15 homes, operating now</p>
  <h2 class="doortitle">I run homes</h2>
  <p class="desc">Operators running supported group-living or intensive-support homes in Ontario. Peer help on month-end, logs, quality assurance (QAM) and readiness, short teaching, blank tools and a monthly live working session. Systems, counts and hours only.</p>
  <ul class="ticklist"><li>{ic("check")}<span>Families can never see this door — and you can never see theirs</span></li>
  <li>{ic("check")}<span>No selling to families, in shared spaces or anywhere else here</span></li>
  <li>{ic("check")}<span>Optional paid operator help is labelled, gated, and sold on operator value only</span></li></ul>
  <div class="gacts"><a class="btn" href="operators.html">Look inside the operator door</a><a class="btn grey" href="operator-join.html">Request a seat</a></div>
 </div></section>'''

fam_stories="".join(f'''<a class="story" href="{h}"><span class="ring {"" if on else "plain"}"><span>{t[:1]}</span></span><small>{t}</small></a>'''
  for t,lab,k,h,on in [("Start here","Start","desk","guide-start-here.html",1),("Passport","Funding","clock","guide-passport.html",1),
   ("Finding a home","Home","door","guide-finding-home.html",1),("Rights","Rights","table","guide-rights.html",1),
   ("Turning 18","18","phone","guide-transition.html",0),("Caregivers","Care","binder","guide-caregiver.html",0),
   ("Checklists","Lists","clock","checklists.html",0),("Help now","Help","binder","help.html",0)])
fam_reels_data=[("DSO is the door","Written explainer · read it now","desk","guide-start-here.html","Start here"),
 ("Passport pays you back","Written explainer · read it now","clock","guide-passport.html","Funding"),
 ("Funded, or private?","Written explainer · read it now","door","guide-finding-home.html","Finding a home"),
 ("Speaking up is in the rules","Written explainer · read it now","table","guide-rights.html","Rights"),
 ("Apply at 16, not 18","Written explainer · read it now","phone","guide-transition.html","Transitions")]
def fam_reel_rail(href="family-watch.html"):
    r="".join(f'''<a class="reel" href="{g if href == 'join.html' else href}"><span class="rimg">{fam_scene(lab,k,480,300)}</span>
     <span class="rcap"><b>{t}</b><small>{s}</small></span></a>''' for t,s,k,g,lab in fam_reels_data)
    return f'''<section><div class="secthead"><h2>Lessons</h2><a href="{'guidance.html' if href == 'join.html' else href}">Open lessons</a></div>
    <div class="reels">{r}</div>
    <p style="font-size:12.5px;color:var(--mut);padding:2px 2px 0">These topics are published as written guides you can read now. No video has been filmed and none is claimed — the artwork is illustrative cover art only.</p></section>'''

write("index.html", page("Ontario families and small group-home operators, one community","feed", f'''
<nav aria-label="Explore Ontario Supported Living" style="display:flex;flex-wrap:wrap;gap:12px 24px;padding:18px 0;border-bottom:1px solid var(--line2);font-weight:650"><a href="join.html">Community</a><a href="guidance.html">Discover</a><a href="navigator.html">Funding tools</a><a href="checklists.html">Checklists</a><a href="services.html">Operator services</a><a href="jobs.html">Jobs</a></nav>
<section class="hero">
 <h1 class="display">Find support. Share knowledge. Build better care.</h1>
 <p class="stand">Find practical Ontario resources, connect with people who understand your experience, and discover tools and services for everyday care. Public guidance is free. Private family and operator spaces are separate, with one door per person and moderated discussions.</p>
 <div class="metaline"><span><b>Free</b> — guidance and community</span><span><b>In formation</b> — no members yet</span><span><b>Never</b> an emergency line</span></div>
 <div class="btnrow"><a class="btn" href="family-join.html">Explore family support</a><a class="btn grey" href="operator-join.html">Explore operator community</a></div>
 <p style="margin-top:12px;font-size:14.5px"><a href="aging.html" style="color:var(--vio-d);font-weight:750">Aging in place, or caring for a senior?</a> <span style="color:#3d3d38">Start at the new seniors &amp; caregivers entry.</span></p>
</section>
<div class="herophoto">{houses_svg()}<span class="covtag">Illustrative photograph — not a member home</span></div>
<div class="feed">
 <section class="dooridx" aria-label="The three doors">
  <div class="drow"><span class="num">1</span><span class="grow"><h3>I&rsquo;m here for a loved one</h3><p>For families and people supporting an adult with a developmental disability in Ontario. DSO, Passport funding, ODSP, choosing a home, rights, and turning 18 — plus help for the caregiver, and peer support from people who get it. Operators can never see this door.</p></span><a class="btn" href="families.html">Look inside</a></div>
  <div class="drow"><span class="num">2</span><span class="grow"><h3>I run homes</h3><p>For operators running supported group-living or intensive-support homes in Ontario. Peer help on month-end, logs, quality assurance (QAM) and readiness — plus short teaching, blank tools and a monthly live working session. Families can never see this door.</p></span><a class="btn" href="operators.html">Look inside</a></div>
  <div class="drow"><span class="num">3</span><span class="grow"><h3>I&rsquo;m aging in place — or caring for a senior</h3><p>Plain-language guides on getting help at home, equipment and home changes, respite, and the money programs underneath. Plus a funding &amp; service navigator checked against official sources, each with the date it was checked.</p></span><a class="btn" href="aging.html">Open the entry</a></div>
 </section>
 <article class="surface post">
  <div class="pinbar">{ic("pin","sm")} Pinned by the host</div>
  {phead("H","dark","Host","Public · preview wording",'<span class="tag vio">Host</span><span class="tag">Disclosed interest</span>')}
  <div class="pad"><h3>Why two doors, and why they never see each other</h3>
  <div class="txt"><p>Families will only speak plainly where operators are not reading. Operators will only compare systems honestly where families are not. So each door is private to its own people: spaces, search, notifications, member lists, all of it. And anyone with operator access is ineligible for the private family spaces. The host and named moderators are the disclosed exception.</p>
  <p class="pullq">Families will only speak plainly where operators are not reading.</p>
  <p>What crosses between the doors is deliberately small: host announcements, and occasional joint information sessions with questions submitted and screened first. No shared discussion feed, no vacancy board, no matching families to homes.</p>
  <p><b>General information only</b>, not advice for one person. Not monitored around the clock, never an emergency or reporting channel.</p></div></div>
 </article>
 {fam_reel_rail(href="join.html")}
 <section class="bare"><div class="secthead"><h2>Free family guidance</h2><span class="srcnote" style="margin-left:auto">No account needed</span></div>{guide_rows()}
  <p class="note" style="border-top:0;background:transparent;padding-left:4px">Drafts from official Ontario and Canada sources checked 2026-12-15, awaiting the host's preview and a source re-check before anything is published.</p></section>
 <section class="bare" style="border-top:2px solid var(--ink);padding-top:20px">
  <h2 style="font-family:Georgia,serif;font-size:22px">Nothing is open yet — honestly</h2>
  <p style="color:var(--ink2);font-size:15px;margin-top:8px;max-width:62ch">No members, no posts, no counts, no testimonials. The operator door waits for 25 verified founding people. The family door needs a defined small founding group, named moderator cover, and the same legal, privacy and platform gates. This preview exists so the shape can be judged first.</p>
  <p style="margin-top:16px"><a class="btn" href="join.html">Choose your door</a></p></section>
</div>''', door="public"))

# V19 community-first public homepage (preview only; launch gates unchanged).
if not LAUNCH:
    (OUT / "index.html").write_text((__import__("pathlib").Path(__file__).resolve().parent / "community-home-v19.html").read_text(encoding="utf-8"), encoding="utf-8")

write("join.html", page("Join — choose a door","join", f'''
<section class="surface sheet">{shead("Which door is yours?","Two plain doors, and one private door per person. If you are both — an operator who is also a caregiver — you choose one door in writing. Switching means losing the other door first, with host review. Posts are reviewed before they appear, and this is never an emergency or reporting channel.","Joining · step 1")}
 <div class="pad" style="padding:0 22px 18px">{crisis_block(compact=True)}</div></section>
<div class="feed">{door_panel("family")}{door_panel("operator")}{door_panel("seniors")}
<section class="surface sheet"><p class="sectlabel">What happens next, either door</p>
 {listrows(["<b>Seniors and their caregivers</b> join through the family door — caregiver support already lives there. The <a href=\"aging.html\">seniors &amp; caregivers entry</a> and the <a href=\"navigator.html\">funding navigator</a> are public and need no application at all."])}
 {listrows(["A short application on this website. Collecting less is the safety feature — families are never asked for a loved one's name, diagnosis, address or story.",
  "A human conflict check: right door, no selling or researching, no access already held at the other door.",
  "An individual email invite carrying only your door's access. No public or shareable invite links, ever.",
  "You land in your door's Start Here: house rules, crisis routes, and how review works.",
  "If review capacity is full, applications pause with a plain notice. A queue nobody reads is worse than a closed door."])}
 <a class="row" href="family-welcome.html"><span class="grow"><b class="t">Families: the path and your first week</b><p>Steps 2 and 3, and the five-step first-week checklist.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="operator-welcome.html"><span class="grow"><b class="t">Operators: the path and your first week</b><p>Steps 2 and 3, and the five-step first-week checklist.</p></span><span class="chev">{ic("chev")}</span></a>
 <p class="note"><b>Preview only:</b> every form in this preview is disabled, nothing is sent or stored, and a privacy notice must exist before any real collection.</p></section>
</div>''', door="public", rail_crisis=False))

# ---- family door ----
def fam_actions(href="family-ask.html"):
    return f'''<div class="pacts">
    <button class="pact" data-like aria-pressed="false">{ic("heart")} Like</button>
    <a class="pact" href="{href}">{ic("comment")} Comment</a>
    <button class="pact" data-like aria-pressed="false">{ic("save")} Save</button></div>'''
def fam_composer(prompt="Ask a general question…"):
    return f'''<section class="surface composer">
  <div class="in"><span class="av grey">You</span><button class="box" data-composer aria-expanded="false">{prompt}</button></div>
  <div class="acts">
   <span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("comment")} Question</span>
   <span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("poll")} Poll</span>
   <span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("book")} Guide</span>
   <span class="cact" data-composer role="button" tabindex="0" aria-expanded="false">{ic("live")} Live Q&amp;A</span>
  </div>
  <div class="composer-note" data-composer-note hidden><p><b>Posting opens at launch.</b> This community is still a preview — there are no accounts and no posts yet, so this box cannot take a post today. When this room opens, members write here, and a human reviews every post before it appears. Until then, the working parts of this door are the <a href="guidance.html" style="color:var(--vio-d);font-weight:700">guides</a> and each room's pinned rules.</p></div>
  <p style="font-size:12px;color:var(--faint);padding:2px 4px 6px">Composer is a preview. At launch: uploads off, no photos or documents, and a human reviews every post and comment before it appears.</p>
 </section>'''
FAM_TABS='<nav class="tabs"><a class="{a}" href="families.html">Feed</a><a href="family-watch.html">Lessons</a><a href="family-spaces.html">Spaces</a><a href="guidance.html">Guidance</a><a href="family-events.html">Events</a><a href="directory.html">Local</a><a href="family-services.html">Services</a></nav>'

write("families.html", page("Families & Loved Ones","feed", f'''
<section class="doorbar">
  <h1>Families &amp; Loved Ones</h1>
  <p class="gmeta">{ic("lock","sm")} <b>Private door</b> · Ontario · Adult developmental services · Operators cannot see this</p>
  <p class="desc">Your go-to for information and guidance, and people who get it. Plain-language guides with official sources, a safe place to ask general questions, caregiver support, moderated stories and live Q&amp;A. Free, nothing sold, no home promoted.</p>
  <div class="metaline"><span><b>Free</b></span><span><b>Reviewed</b> before anything appears</span><span><b>No members yet</b></span></div>
  <div class="gacts"><a class="btn" href="family-start.html">{ic("compass","sm")} Start here</a>
  <a class="btn grey" href="guidance.html">{ic("book","sm")} The guides</a>
  <a class="btn grey" href="family-search.html" aria-label="Search your spaces and guides">{ic("search","sm")} Search</a></div>
  {FAM_TABS.format(a="on")}
</section>
<div class="feed">
 {fam_composer()}
 <article class="surface post">
  <div class="pinbar">{ic("pin","sm")} Pinned by the host · read this first</div>
  {phead("H","dark","Host","Start Here · preview wording",'<span class="tag vio">Host</span>')}
  <div class="pad"><h3>Welcome. What this room is, and what it can never be</h3>
  <div class="txt"><p>General information and peer support for people in Ontario supporting an adult loved one with a developmental disability. Not advice for one person, not counselling, not a crisis service, and not monitored around the clock.</p>
  <p><b>Share your experience, not their file.</b> No names, photos, addresses, assessments or identifying stories. A human reviews everything before it appears, so a mistake gets caught kindly, before anyone sees it.</p></div>
</div>
  <a class="media" href="family-start.html">{fam_scene("Start here","desk",steps=GUIDES[0][6])}
   <span class="cap"><small>START HERE</small><b>Welcome, house rules, crisis routes — the door, in order</b></span></a>
  <p style="font-size:12px;color:var(--faint);padding:8px 16px 0">Photograph: Ozge Alpaslan via Pexels · illustrative — not a member home</p>
  {fam_actions("family-start.html")}
 </article>
 <article class="surface post">
  {phead("EX","teal","Example family member","Ask for Guidance · fictional layout example, no date",'<span class="tag ex">Example post</span>')}
  <div class="pad"><h3><a href="family-ask.html">We have the DSO meetings coming up. What should we actually bring?</a></h3>
  <div class="txt"><p>Two long meetings sounds like a lot. What did people find useful to write down beforehand — everyday examples, questions, anything you wished you had asked?</p>
  <p>General answers only, please. Nothing about our family in here.</p></div></div>
  <div class="reactline"><span class="rdots"><i style="background:#b4441a">{ic("heart")}</i><i style="background:#292524">{ic("thumb")}</i></span> Reactions and reply counts appear here once real members exist — none are invented.</div>
  {fam_actions("family-ask.html")}
  <div class="comments">
   <div class="comment"><span class="av dark sm">H</span><div><div class="bub"><b>Host <span class="tag vio">Preview wording</span></b>
   Everyday examples beat summaries: mornings, meals, money, travel, communication, hard days, and the help that already happens. Bring your questions in writing, and take notes on names, dates and next steps the same day.</div>
   <div class="cacts"><span>Like</span><span>Reply</span><span><a href="checklists.html" style="color:var(--vio-d)">DSO meetings checklist</a></span></div></div></div>
   <div class="write"><span class="av grey sm">You</span><span class="box">Write a comment… (disabled in preview)</span></div>
  </div>
 </article>
 {fam_reel_rail()}
 <article class="surface post">
  {phead("H","dark","Host","Guidance · draft, host preview &amp; source re-check pending",'<span class="tag vio">Guide</span>')}
  <div class="pad"><div class="txt"><p>If you have been calling agencies one by one and getting different answers, stop and start in one place. DSO is the door — and applying is the right first move even though nobody can promise a spot or a date.</p></div></div>
  <a class="media" href="guide-start-here.html">{fam_scene("Start here","desk",steps=GUIDES[0][6])}
   <span class="cap"><small>GUIDANCE · GUIDE 1 OF 7</small><b>Start here: finding developmental services in Ontario</b></span></a>
  {fam_actions("family-start.html")}
 </article>
 <article class="surface post">
  {phead("EX","pink","Example poll","Events &amp; Live Q&amp;A · fictional layout example",'<span class="tag ex">Example poll</span>')}
  <div class="pad"><h3>What should the first family live Q&amp;A cover?</h3>
  <div class="poll">{''.join(f'<div class="opt"><span class="dot"></span>{o}</div>' for o in ["DSO, step by step","Passport paperwork without the pile","Choosing a home: questions to ask","Turning 18, starting at 16"])}</div>
  <p style="font-size:12.5px;color:var(--mut);padding-top:10px">Voting is disabled and no percentages are shown — nobody has voted, because nobody is here yet.</p></div>
  {fam_actions("family-events.html")}
 </article>
 <article class="surface post">
  {phead("H","dark","Host","Caregiver Support · preview wording",'<span class="tag coral">Caregivers</span>')}
  <div class="pad"><h3><a href="guide-caregiver.html">Getting help before you break</a></h3>
  <div class="txt"><p>Burnout is not a character flaw and it is not measured by how much you love someone. The Ontario Caregiver Helpline is 1-833-416-2273, 24/7. Respite is a named part of the system, not a favour.</p></div></div>
  <a class="linkrow" href="guide-caregiver.html"><span class="lt">{fam_scene("Caregivers","binder",480,360)}</span>
   <span class="lb"><small>Guide 7</small><b>Caregiver support</b><p>Real doors, in order. Peer support here; treatment never.</p></span></a>
  {fam_actions("family-support.html")}
 </article>
 <section class="surface"><div class="empty"><span class="nic vio">{ic("users")}</span>
  <h3>That's the whole feed — honestly</h3>
  <p>There are no members or posts yet. The examples show how it will read, and they come out before opening. No story here is a real family's, and none ever runs without consent and a two-person check.</p>
  <p style="margin-top:16px"><a class="btn" href="family-join.html">How joining works</a></p></div></section>
</div>''', door="family"))

# family space pages
def fam_space(file,title,kind,label,desc,rules,links,empty_title,empty_text,extra="",composer=True,active="spaces"):
    linkrows="".join(f'<a class="row" href="{h}">{fthumb(lab,k)}<span class="grow"><b class="t">{t}</b><p>{d}</p></span><span class="chev">{ic("chev")}</span></a>' for h,t,d,lab,k in links)
    write(file, page(title.replace("&amp;","&"),active, f'''
<section class="surface ghead">
 <div class="body"><p class="crumb"><a href="family-spaces.html">Spaces</a> › {title}</p>
 <h1>{title}</h1>
 <p class="gmeta">{ic("lock","sm")} <b>Private · family door only</b> · Reviewed before anything appears · No identifying detail</p>
 <p class="desc">{desc}</p>
 <nav class="tabs"><a class="on" href="{file}">Discussion</a><a href="guidance.html">Guides</a><a href="checklists.html">Checklists</a><a href="family-events.html">Live Q&amp;A</a><a href="help.html">Help now</a></nav></div></section>
<div class="feed">
 {fam_composer() if composer else ""}
 <article class="surface post"><div class="pinbar">{ic("pin","sm")} Pinned by the host</div>
  {phead("H","dark","Host",title+" · preview wording",'<span class="tag vio">House rules</span>')}
  <div class="pad"><div class="txt">{''.join(f"<p>{r}</p>" for r in rules)}</div>
</div></article>
 {extra}
 <section class="surface sheet"><p class="sectlabel">Start with these</p>{linkrows}
  <div class="empty"><span class="nic vio">{ic("comment")}</span><h3>{empty_title}</h3><p>{empty_text}</p></div>
 </section>
</div>''', door="family"))

fam_space("family-start.html","Start Here","desk","Start here",
 "Welcome, house rules, crisis routes, how to ask safely, and the pinned guidance index. Land here first, every time you need the map.",
 ["<b>General information, not advice for one person.</b> Programs decide eligibility; clinicians, lawyers and caseworkers decide cases. This room helps you ask better questions, sooner.",
  "<b>Not monitored around the clock.</b> Never an emergency line, a reporting channel or an investigator. The numbers below are the real doors.",
  "<b>How to ask safely:</b> the system, the step and the general situation — never a name, town plus date, photo, document or rare detail that points at a person or home. A human reviews everything first and will help you rewrite, kindly.",
  "The host and named moderators can see both doors, and say so plainly. Nobody else can."],
 [("guide-start-here.html","Guide 1: DSO is the door","Eligibility, the three proofs, the meetings.","Start","desk"),
  ("guidance.html","All seven guides","Funding, homes, rights, transitions, caregivers.","Guides","binder"),
  ("checklists.html","First-month checklist","One folder, one calendar, one contact list.","Lists","clock"),
  ("help.html","Help & crisis routes","9-1-1, 9-8-8, complaints, Ombudsman.","Help","table"),
  ("family-welcome.html","Your first week, as a checklist","The onboarding path: five steps, in order.","Path","door")],
 "No member posts yet","Host-led by design. Nothing here is a real member, count or story.",
 composer=False)
fam_space("family-ask.html","Ask for Guidance","phone","Ask safely",
 "General questions about the system, choices and next steps — answered with official doors and lived experience, never a determination about your loved one.",
 ["<b>No identifying detail</b> about a loved one, home or worker. In a small sector, town plus date plus a rare circumstance is a name.",
  "<b>No medical, legal or benefits determination for an individual.</b> “What happened for us” is welcome; “you should sign / transfer / take” is not.",
  "Review rhythm will be stated plainly at launch and kept. Slow and safe beats fast and sorry."],
 [("guidance.html","Search the guides first","Seven guides, official sources printed in them.","Guides","desk"),
  ("checklists.html","Checklists & glossary","The words the systems use, in plain language.","Lists","clock")],
 "No real questions yet","One fictional example on the feed shows the shape. It is not a question anyone asked, and it comes out before opening.",
 extra=f'''<section class="surface sheet"><p class="sectlabel">Topics</p>
  <div class="row"><span class="av teal">EX</span><span class="grow"><b class="t">We have the DSO meetings coming up. What should we actually bring?</b>
  <p>Fictional layout example · no person, family, date or case behind it · no reply or view counts invented</p></span><span class="tag ex">Example</span></div></section>''')
fam_space("family-finding.html","Finding a Home","door","Finding a home",
 "How the process works, questions to ask, what to look for on a visit, and red flags in general terms.",
 ["<b>No listings, vacancies, recommendations of named homes, or introductions</b> at launch. The moment families suspect this door exists to feed operators, both doors die.",
  "Funded and private options carry different oversight. Know which you are looking at, and get the answer clearly, not by implication.",
  "Concerns about a specific service go through complaints routes, not threads. Moderators will point you there and protect the person."],
 [("guide-finding-home.html","Finding and choosing a group home","The options, oversight, and the visit questions.","Home","door"),
  ("guide-rights.html","Rights and complaints","What a funded agency must have in writing.","Rights","table"),
  ("directory.html","Local resources","Official doors now; verified listings only, later.","Local","clock")],
 "No homes are listed here","By design. A verified directory may come later, under written criteria — never paid placement of a vulnerable person.")
fam_space("family-funding.html","Funding &amp; Paperwork","clock","Funding",
 "Passport, ODSP and paperwork order, in plain language — because cash flow and receipts are part of the programs, not an afterthought.",
 ["<b>Blank checklists only.</b> Never upload a real form, assessment, benefit letter or financial document. Uploads are off.",
  "Amounts and rules change. Guides print what ontario.ca said on the checked date; confirm before you plan around a number.",
  "Report everything to ODSP and let the caseworker classify it. Nobody here will help anyone move or hide money."],
 [("guide-passport.html","Passport funding, in plain language","Reimbursement, amounts, the paperwork rhythm.","Passport","clock"),
  ("guide-odsp.html","ODSP basics for families","The monthly income system, separate from DSO.","ODSP","binder"),
  ("checklists.html","Passport-year checklist","Receipts weekly, claims on time.","Lists","desk")],
 "No paperwork travels through here","General order and blank tools only. Your family's documents stay with your family.")
fam_space("family-support.html","Caregiver Support","binder","Caregivers",
 "Peer support for the strain of caring and waiting — the room where “we are coping” does not have to be the record.",
 ["<b>Peer support is not counselling or crisis care.</b> Distress gets warmth and real routes, never a diagnosis and never a private DM.",
  "This space is reviewed first and with extra care. Pre-approval never relaxes here.",
  "Tell your own health care provider what caregiving actually involves. Many caregivers never do, so nobody adjusts anything."],
 [("guide-caregiver.html","Getting help before you break","Helpline, respite, Ontario Health atHome.","Care","binder"),
  ("caregiver-community.html","Seniors &amp; caregivers community — Phase 2 preview","A dedicated room set for people caring for a senior: peer support, ask safely, respite planning, anti-scam rules on every surface.","Community","users"),
  ("help.html","Help & crisis routes","9-8-8 any time. People there can stay with you.","Help","table")],
 "No members yet","No support is faked to fill a room. The helplines above are real today; this room opens only with named moderator cover.")
fam_space("family-stories.html","Stories","table","Stories",
 "Opt-in stories, edited with the author before anything appears. The loved one is a person, not content.",
 ["<b>Non-identifying, or it does not run.</b> Slowest queue in the community, two-person check, author sees the final edit. Weeks, not days.",
  "Where the person can consent, their consent matters, not only the author's. Where they cannot, the bar is higher and the story is about the caregiver's experience in general terms. No photos of loved ones at launch.",
  "Family-door only, unless the author separately consents to a shared or public version of that specific story. Consent is per item and revocable before publication."],
 [("family-support.html","Caregiver Support","Peer support, reviewed first.","Care","binder"),
  ("guide-caregiver.html","Caregiver support guide","Real doors for the person doing the caring.","Guide","desk")],
 "No stories — and no example story","An invented story in a room like this would be a lie with good lighting. This space stays empty until a real author, real consent and a two-person check exist.",
 composer=False)

# family spaces index
fam_space_rows="".join(f'''<a class="row" data-cat="family" data-row href="{h}">{fthumb(lab,k)}
 <span class="grow"><b class="t">{t}</b><p>{d}</p>
 <p style="margin-top:6px"><span class="tag">Private · family door</span> <span class="tag">Reviewed first</span></p></span>
 <span class="end"><span class="tag">Empty</span></span><span class="chev">{ic("chev")}</span></a>''' for h,t,k,lab,d in FAM_SPACES)
write("family-spaces.html", page("Spaces","spaces", sheet(
 shead("Spaces","Two shared, host-led spaces and eight private family spaces — one rulebook. There are no members or posts yet, so there are no activity counts and no seeded questions. Operator spaces are not listed here, because in the real community this door cannot see them at all."),
 filterbar([("All spaces",""),("Shared","shared"),("Family door","family"),("Later","later")]) + f'''
 <p class="sectlabel" data-cat="shared">Shared · host-led · both doors</p>
 <a class="row" data-cat="shared" data-row href="family-announcements.html">{gthumb("table")}<span class="grow"><b class="t">Announcements</b><p>House rules, what changed, session dates once they are real. Host posts only.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" data-cat="shared" data-row href="family-events.html#shared">{gthumb("table")}<span class="grow"><b class="t">Shared Events</b><p>Occasional joint information sessions. Questions pre-submitted and screened; no cases, no pitches.</p></span><span class="chev">{ic("chev")}</span></a>
 <p class="sectlabel" data-cat="family">Family door · eight · private</p>{fam_space_rows}
 <p class="sectlabel" data-cat="later" id="later">Later, only on evidence</p>
 <div class="row" data-cat="later" data-row><span class="nic teal" style="width:56px;height:56px;border-radius:13px;display:grid;place-items:center">{ic("pinloc")}</span>
  <span class="grow"><b class="t">Region rooms and other rulebooks</b><p>Children's services, retirement, long-term care and other provinces are different rulebooks. Later rooms, each with a moderation owner and a privacy test — not a default.</p></span><span class="tag">Later</span></div>
 <div class="row" data-cat="later" data-row><span class="nic grey" style="width:56px;height:56px;border-radius:13px;display:grid;place-items:center">{ic("lock")}</span>
  <span class="grow"><b class="t">No chat, no DMs, no member directory</b><p>Chat and direct messages cannot be reviewed before they appear, so they do not exist at launch. No global directory either — cross-door discovery is exactly what the walls are for.</p></span><span class="tag">By design</span></div>
 <p class="note"><b>Not monitored around the clock.</b> A forum is never an emergency line or a reporting channel. <a href="help.html" style="color:var(--vio-d);font-weight:750">Help &amp; crisis routes</a></p>'''), door="family"))

# family watch / events
FAM_WATCH_DESC={"guide-start-here.html":"Developmental Services Ontario is the single door to funded adult developmental services — who runs it, what to gather before you call, and what the call sets in motion.","guide-passport.html":"Passport funding reimburses support and participation costs. What counts, how claims work, and the mistakes that get claims refused.","guide-finding-home.html":"Funded vacancies and private homes are different markets with different protections. How each one actually works in Ontario, and the questions to ask before anyone signs."}
fvids=""
for t,s,k,g,lab in fam_reels_data[:3]:
    fvids+=f'''<article class="wrow"><a class="wth" href="{g}" aria-label="Read: {t}">{fam_scene(lab,k,640,360)}</a>
     <div class="wbd"><h3>{t}</h3><p>{FAM_WATCH_DESC[g]}</p>
     <p style="margin-top:10px"><a class="btn grey" style="padding:8px 14px" href="{g}">Read the guide</a></p></div></article>'''
write("family-watch.html", page("Lessons","watch", f'''
<div class="secthead"><h1 class="watchtitle">Lessons</h1><a href="guidance.html">All guides</a></div>
<p style="font-size:13.5px;color:var(--mut);padding:0 2px 14px">Written explainers for the questions families actually search at midnight. <b>No video has been filmed, and none is claimed.</b> Each topic below is a finished written guide — open it and read it now. Never a real person or home on screen.</p>
<div class="watchfeed">{fvids}</div>''', door="family"))

write("family-events.html", page("Events & live Q&A","events", f'''
<section class="surface ghead"><div class="cover" style="height:170px">{fam_scene("Live Q&A","table",1200,440,steps=("Questions first","Screened","Answered generally","Real doors named"))}<span class="covtag">Illustration · no real person or home</span></div>
 <div class="body"><p class="gmeta"><span class="tag coral">Family live Q&amp;A</span><span class="tag teal">Founding session</span></p>
 <h1>DSO, Step by Step</h1>
 <p class="desc" style="margin-top:7px">A family-only session: the application door, the three proofs, the assessor meetings, and what to do while you wait. The first date is set when the founding group confirms. Questions are submitted and screened beforehand — no open-mic case discussion, ever.</p>
 <div class="gacts"><a class="btn" href="family-join.html">Join the family door</a><a class="btn grey" href="event-dso.html">Full session page &amp; RSVP</a><a class="btn grey" href="guide-start-here.html">Read the guide first</a></div>
 <nav class="tabs"><a class="on" href="family-events.html">Family sessions</a><a href="family-events.html#shared">Shared events</a><a href="family-watch.html">Shorts</a><a href="guidance.html">Guides</a></nav></div></section>
<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">First session · founding group</p>
 <div class="row"><span class="nic amber" style="width:48px;height:48px;border-radius:12px;display:grid;place-items:center">{ic("cal")}</span>
  <span class="grow"><b class="t">DSO, step by step</b>
  <p>General information with official sources on screen. Recording only with clear notice and consent rules; live chat off or pre-approved.</p>
  <p style="margin-top:7px"><span class="tag teal">Date set when the founding group confirms</span> <span class="tag teal">Questions screened first</span></p></span></div>
 <div class="formpad" style="border-top:1px solid var(--line);padding-top:18px">
  <form data-preview-form="family-question" novalidate>
  <label class="f">Your general question, in advance<textarea rows="3" name="question" required></textarea>
  <small>No names, homes, dates or documents. Preview form: saves on this device only, nothing is transmitted. See the <a href="privacy.html">Privacy Policy</a>.</small></label>
  <p class="ferr" data-err role="alert" hidden></p>
  <button class="btn" type="submit">Save my question on this device</button></form>
  <div class="confirm" data-confirm hidden></div></div>
 <p class="sectlabel" id="shared">Shared Events · both doors · host-led</p>
 <div class="row"><span class="nic amber" style="width:48px;height:48px;border-radius:12px;display:grid;place-items:center">{ic("cal")}</span>
  <span class="grow"><b class="t">Occasional joint information sessions</b>
  <p>Topics safe for both doors, questions pre-submitted and screened, operators identified as operators. No case discussion, no pitches, no vacancy promotion, no selling to families. The first one is scheduled once both founding groups exist.</p></span><span class="tag teal">Format set · date follows the founding groups</span></div>
</section>''', door="family"))

write("event-dso.html", page("DSO, Step by Step — session","events", f'''
<p class="crumb" style="padding:2px 4px 10px"><a href="family-events.html">Events</a> › DSO, Step by Step</p>
<section class="surface ghead"><div class="cover" style="height:170px">{fam_scene("Live Q&A","table",1200,440,steps=("Questions first","Screened","Answered generally","Real doors named"))}<span class="covtag">Illustration · no real person or home</span></div>
 <div class="body"><p class="gmeta"><span class="tag coral">Family live Q&amp;A</span><span class="tag teal">Family door</span></p>
 <h1>DSO, Step by Step</h1>
 <p class="desc" style="margin-top:7px">A family-only session: the application door, the three proofs, the assessor meetings, and what to do while you wait. The first date is set when the founding group confirms. Questions are submitted and screened beforehand — no open-mic case discussion, ever.</p>
 <div class="gacts"><a class="btn grey" href="guide-start-here.html">Read the guide first</a><a class="btn grey" href="family-events.html">All family events</a></div></div></section>
<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">What the session covers</p>
 {''.join(f'<div class="row"><span class="nic amber" style="width:40px;height:40px;border-radius:50%;display:grid;place-items:center">{ic("check","sm")}</span><span class="grow"><b class="t">{t}</b><p>{d}</p></span></div>' for t,d in [
  ("The door itself","Who Developmental Services Ontario (DSO) is, who is eligible, and why applying is the right first move even when nobody can promise a spot or a date."),
  ("The three proofs","What assessors need to see, in general terms, and how families usually gather it without turning their home into a filing cabinet."),
  ("The meetings","What the two assessor meetings involve, what to write down beforehand, and the questions families most often wish they had asked."),
  ("While you wait","Passport, respite and the doors that are open during the wait — with official sources on screen, not folklore.")])}
 <p class="sectlabel">Questions, screened first</p>
 <div class="row"><span class="grow"><p style="font-size:14px;color:#3d3d38">There is no open microphone. Questions are submitted in advance on the <a href="family-events.html" style="color:var(--vio-d);font-weight:700">family events page</a>, screened for identifying detail, and answered generally. Recording happens only with clear notice and consent rules; live chat is off or pre-approved. Nothing in the session is advice about your family's case — programs decide eligibility.</p></span></div>
 <div class="formpad" style="border-top:1px solid var(--line);padding-top:18px">{rsvp_block("event-dso","No attendance list exists, because no session has run and no member has joined. At launch, requesting a seat sends your display name to the host only. Who else could see an attendee list is a platform-trial test item. You would be told exactly who can see it before you RSVP.")}</div>
</section>''', door="family"))

# shared announcements, rendered inside each door's walls
def announcements(file, door, events_href):
    crisis_html = '' if door == "family" else '<div style="margin-top:13px">' + crisis_block(compact=True) + '</div>' 
    write(file, page("Announcements","announce", f'''
<section class="surface sheet">{shead("Announcements","The one feed both doors read: house rules, what changed, and session dates once they are real. Host posts only, comments reviewed first or off. No member announcements, no marketing, no cases.","Shared · host-led")}
 <article class="post" style="border-top:1px solid var(--line)">
  {phead("H","dark","Host","Announcements · preview wording, no date",'<span class="tag vio">Host</span><span class="tag">Disclosed interest</span>')}
  <div class="pad"><h3>Two doors, one set of house rules</h3>
  <div class="txt"><p>Each private door stays private — spaces, search, notifications and member lists included. Aggregate learning across doors is host-written and general (“families keep asking how visits work”), never quotes, screenshots or thinly disguised cases.</p>
  <p>Everything member-written is reviewed before it appears. No chat rooms, member direct messages off, live questions screened first. Not monitored around the clock; never an emergency line or a reporting channel.</p></div>
  {crisis_html}</div>
 </article>
 <a class="row" href="{events_href}">{gthumb("table")}<span class="grow"><b class="t">Shared Events</b><p>Occasional, screened, safe for both doors. None scheduled.</p></span><span class="chev">{ic("chev")}</span></a>
 <div class="empty"><span class="nic vio">{ic("bell")}</span><h3>No real announcements yet</h3>
 <p>Nothing has launched, so nothing has changed and no date exists to announce.</p></div>
</section>''', door=door))
announcements("family-announcements.html","family","family-events.html#shared")
announcements("operator-announcements.html","operator","events.html#shared")

# operator start here (the ninth operator space, explicit in V4)
write("operator-start.html", page("Operator Start Here","spaces", f'''
<section class="surface ghead"><div class="cover" style="height:150px">{scene("door",1200,400)}<span class="covtag">Illustrative photograph</span></div>
 <div class="body"><p class="crumb"><a href="spaces.html">Spaces</a> › Operator Start Here</p>
 <h1>Operator Start Here</h1>
 <p class="gmeta">{ic("lock","sm")} <b>Private · operator door only</b> · Screened · Post approval on</p>
 <p class="desc">Screening, the no-client-information rule, and how the first month works. One rulebook: Ontario adult developmental services, 1–15 homes, operating now.</p>
 <nav class="tabs"><a class="on" href="operator-start.html">Start here</a><a href="education.html">Learn &amp; Files</a><a href="events.html">Live</a><a href="operator-join.html">Screening</a></nav></div></section>
<div class="feed">
 <article class="surface post"><div class="pinbar">{ic("pin","sm")} Pinned by the host</div>
  {phead("H","dark","Host","Operator Start Here · preview wording",'<span class="tag vio">Host</span><span class="tag">Disclosed interest</span>')}
  <div class="pad"><div class="txt">
  <p><b>Systems, counts and hours only.</b> No names, initials plus details, photos, incident narratives, medication, behaviour plans, assessments, home addresses or staff files — including “anonymous” stories that are still identifiable in a small sector.</p>
  <p><b>You cannot see the family door, and families cannot see this one.</b> No selling to families in shared spaces or anywhere else here. In shared settings you are identified as an operator.</p>
  <p>General information only: you, your funder, your lawyer and your clinicians make the determinations. Not monitored around the clock, never an emergency line or a reporting channel.</p></div></div>
  {actions()}</article>
 <section class="surface sheet"><p class="sectlabel">The first month</p>
  <a class="row" href="article-month-end.html">{gthumb("desk")}<span class="grow"><b class="t">Read: Month-end, honestly</b><p>Draft lesson · 7 min read</p></span><span class="chev">{ic("chev")}</span></a>
  <a class="row" href="resources.html">{gthumb("binder")}<span class="grow"><b class="t">Grab a blank tool</b><p>Chase list, clock map, self-check. Blank by design.</p></span><span class="chev">{ic("chev")}</span></a>
  <a class="row" href="events.html">{gthumb("table")}<span class="grow"><b class="t">Month-End Without the Chase</b><p>Working session · date set with the founding group</p></span><span class="chev">{ic("chev")}</span></a>
  <a class="row" href="operator-welcome.html">{gthumb("door")}<span class="grow"><b class="t">Your first week, as a checklist</b><p>The onboarding path: five steps, in order</p></span><span class="chev">{ic("chev")}</span></a>
  <div class="empty"><span class="nic vio">{ic("users")}</span><h3>No members yet</h3>
  <p>Fewer than 25 verified founding people committed means the operator door does not open and the clock never starts.</p></div></section>
</div>'''))

# family services / join / profile / notifications / search
write("family-services.html", page("Services","services", sheet(
 shead("Services","Free guidance is the launch product, and nothing is sold to families. This page exists so the boundary is printed where families can read it, not buried in a plan."),
 svc("book","teal","Always free","Guidance, checklists and the community",
  "Seven public guides with official sources, blank checklists, written explainers, live Q&amp;A, and the private family door. General information only.",
  ["No card, no trial clock, no useful page torn out","No home promoted and no vacancy board","Your posts are never used to source clients for anyone"],
  "Free","Opening waits for a defined founding group, moderator cover and the launch gates.",
  '<a class="btn" href="guidance.html">Read the guides</a>')
 + svc("compass","amber","Future · not promised","Navigation help, only if it can be done lawfully",
  "One-to-one navigation or referrals would need verified providers, written criteria, disclosed fees or no fees, and explicit legal advice before any payment touches the placement of a vulnerable person. None of that exists today, so none of it is offered.",
  ["Not at launch, not promised, no waitlist","No operator access to family demand, ever","211, DSO and Ontario Health atHome are the real doors today"],
  "Not for sale","Saying so plainly is the point.",
  '<a class="btn grey" href="directory.html">Official doors</a>')
 + f'''<p class="sectlabel">How this community pays for itself — disclosed</p>
 <div class="row"><span class="grow"><p style="font-size:14px;color:#3d3d38">The host's disclosed interest is paid <b>operator</b> services, sold on operator value inside the operator door and on this website — never in family or shared spaces. The documentation diagnostic is not sellable today and CareDocs is gated and can hold no client records. If families ever had reason to suspect this door exists to feed operators, both doors would deserve to die.</p></span></div>'''), door="family"))

write("family-join.html", page("Join the family door","join", f'''
 <div class="body" style="padding-bottom:18px"><h1>Join the family door</h1>
 <p class="desc" style="margin-top:7px">Light, humane screening. We ask who you are in general terms — never your loved one's name, diagnosis, address, funding status or story. Collecting less is the safety feature.</p>
 <div class="progress"><i style="width:33%"></i></div>
 <p class="gmeta"><b>Step 1 of 3</b> · Door check &nbsp;→&nbsp; House rules &nbsp;→&nbsp; Host review</p></div></section>
<section class="surface sheet" style="margin-top:14px">
 <p class="note" style="border:0"><b>Working preview form:</b> it saves on this device only — nothing is transmitted, no account is created, and applications open for real at launch. Read the <a href="privacy.html"><b>Privacy Policy</b></a> and <a href="terms.html"><b>Terms &amp; Community Rules</b></a>.</p>
 <div class="formpad"><form data-preview-form="family" novalidate>
  <label class="f">Name or chosen display name<input name="name" required autocomplete="name"><small>A first name or display name is fine here.</small></label>
  <label class="f">Email for your individual invite<input type="email" name="email" required autocomplete="email"></label>
  <label class="f">Your Ontario connection<input name="connection" required><small>Region at most. Never an address.</small></label>
  <label class="f">Relationship, in general terms<select name="relationship" required><option>Parent</option><option>Sibling</option><option>Partner or spouse</option><option>Extended family</option><option>Friend or chosen family</option><option>Person supporting themselves</option></select></label>
  <label class="f" style="display:flex;gap:11px;align-items:flex-start;font-weight:600"><input type="checkbox" name="not_selling" required style="width:24px;height:24px;flex:none"> I am not joining to sell, recruit, research or represent an operator, and I hold no operator-door access.</label>
  <label class="f" style="display:flex;gap:11px;align-items:flex-start;font-weight:600"><input type="checkbox" name="agree" required style="width:24px;height:24px;flex:none"> I agree to the no-identifying-detail rule and the general-information limits.</label>
  <p class="ferr" data-err role="alert" hidden></p>
  <button class="btn" type="submit" style="width:100%;justify-content:center;padding:14px">Save my preview application</button></form>
  <div class="confirm" data-confirm hidden></div>
 </div>
 <p class="sectlabel">After you apply</p>
 <a class="row" href="family-welcome.html"><span class="nic vio" style="width:44px;height:44px;border-radius:12px;display:grid;place-items:center">{ic("compass")}</span>
  <span class="grow"><b class="t">The whole path, on one page</b><p>Steps 2 and 3, what the invite carries, and your first week inside — read it before or after you apply.</p></span><span class="chev">{ic("chev")}</span></a>
 <p class="sectlabel">Honest waiting</p>
 {listrows(["Applications are reviewed in batches by a human. If review capacity is full, intake pauses with a plain notice.",
  "Invites are individual, by email, carrying only this door's access. No shareable invite links.",
  "Email consent is separate and unchecked by default, with a working unsubscribe. Family and operator lists are never cross-mailed.",
  "Guidance stays public and free whether you join or not."])}
</section>''', door="family"))

write("family-profile.html", page("Your profile","profile", f'''
<section class="surface sheet">
 <div class="prof">
  <div class="topr"><span class="ring"><span class="av grey">You</span></span>
   <div><h1>Your profile <span class="tag ex">Preview</span></h1>
   <p class="handle">Display name · family door · region at most</p>
   <div class="pstats"><div><b>—</b>posts</div><div><b>—</b>spaces</div><div><b>—</b>saved</div></div></div></div>
  <p class="bio">No account exists in this preview, so there are no counts to show. At launch a family profile holds the minimum: a display name, your door, region at most — never an address, never anything about your loved one. Operators cannot see it.</p>
  <div class="gacts"><span class="srcnote">Profile editing opens with real accounts at launch — there is nothing to edit in a preview.</span><a class="btn" href="family-join.html">How joining works</a></div>
  <nav class="tabs"><a class="on" href="family-profile.html">Posts</a><a href="guidance.html">Saved guides</a><a href="family-notifications.html">Notifications</a><a href="help.html">Help</a></nav>
 </div>
 <div class="empty"><span class="nic vio">{ic("img")}</span><h3>Nothing posted yet</h3>
 <p>Your questions and saved guides would live here, visible inside the family door only.</p></div>
 <p class="sectlabel">Settings that matter here</p>
 {''.join(f'<div class="row"><span class="nic {c}" style="width:40px;height:40px;border-radius:50%;display:grid;place-items:center">{ic(i)}</span><span class="grow"><b class="t">{t}</b><p>{d}</p></span><span class="tag">At launch</span></div>' for i,c,t,d in [
  ("bell","vio","Notifications","Replies to you, session reminders, one digest — each switchable, none bundled into joining."),
  ("shield","teal","Privacy","Family-door only by default. Export and deletion routes must exist before real accounts do."),
  ("lock","coral","No direct messages","Member DMs are off at launch, so nobody can sell to you privately. Report routes stay open.")])}
</section>''', door="family"))

write("family-notifications.html", page("Notifications","notifications", sheet(
 shead("Notifications","Replies, session reminders and host announcements from your door and the shared spaces only. Operator activity can never appear here."),
 filterbar([("All",""),("Replies","replies"),("Events","events"),("Host","host")]) + f'''
 <p class="sectlabel" data-cat="host events">How one will look</p>
 <div class="row" data-cat="host" data-row><span class="av dark">H</span><span class="grow"><p style="color:#3d3d38;font-size:14.5px"><b>Host</b> pinned the house rules and crisis routes in <b>Start Here</b>.</p><p>No date — fictional layout example</p></span><span class="tag ex">Example</span></div>
 <div class="row" data-cat="events" data-row><span class="nic coral" style="width:40px;height:40px;border-radius:50%;display:grid;place-items:center">{ic("live")}</span>
  <span class="grow"><p style="color:#3d3d38;font-size:14.5px">A family live Q&amp;A reminder lands here once the founding group sets the first date.</p><p>Founding group first</p></span><span class="tag ex">Example</span></div>
 {filter_empty("No replies exist in this preview, because no members or posts do.")}
 <div class="empty"><span class="nic vio">{ic("bell")}</span><h3>Nothing here yet</h3>
 <p>No members and no posts yet, so there are no notifications. When the room opens, replies and reminders land here — push and email stay opt-in per type, with a working unsubscribe.</p></div>
 <p class="sectlabel">Your switches</p>
 <div class="formpad" style="padding-top:4px">
 {''.join(f'<label class="prefrow"><span><b>{t}</b><small>{d}</small></span><input type="checkbox" data-pref="{k}" checked></label>' for k,t,d in [
  ("np-fam-replies","Replies to you","A member or the host replies to your question or comment."),
  ("np-fam-events","Session reminders","Family Q&amp;A sessions and shared sessions — one reminder each, never a drip."),
  ("np-fam-host","Host announcements","House rules, what changed, dates once they are real."),
  ("np-fam-digest","Weekly digest by email","A separate opt-in from joining, with a working unsubscribe. Never bundled.")])}
 <p style="font-size:13px;color:var(--mut);margin-top:10px">Preview: switches save on this device only, so the control can be judged. At launch they would set your real notification preferences, per type — off means off.</p></div>'''), door="family"))

fam_find=[]
for h,t,k,lab,d in FAM_SPACES: fam_find.append((t.replace("&amp;","&"),d,"Space · family door",h,lab,k))
for g in GUIDES: fam_find.append((g[2],g[3],"Guide · "+g[4],g[0],g[4],g[5]))
fam_find.append(("Free legal help and tenant rights in Ontario care homes and retirement homes","Care-home tenant rights, the Landlord and Tenant Board, the RHRA, and the free legal clinics — from the aging door, and relevant to many families here.","Guide · Rights & legal help","guide-legal-help.html","Rights","table"))
fam_find += [("Announcements","Shared, host-led. House rules and what changed.","Shared","family-announcements.html","Shared","table"),
 ("Shared Events","Occasional joint sessions, questions screened first. None scheduled.","Shared","family-events.html#shared","Shared","table"),
 ("Checklists & glossary","First month, DSO meetings, Passport year, visits, concerns.","Checklists","checklists.html","Lists","clock"),
 ("Local resources","Official doors now; verified listings only, later.","Directory","directory.html","Local","door"),
 ("Help & crisis routes","9-1-1, 9-8-8, 8-1-1, 2-1-1, complaints and the Ombudsman.","Help","help.html","Help","binder"),
 ("Services","Free guidance. Nothing sold to families; future navigation only if lawful and verified.","Services","family-services.html","Services","desk"),
 ("Join the family door","Light screening. Collecting less is the safety feature.","Join","family-join.html","Join","door"),
 ("After you apply — the whole path","Steps 2 and 3, what the invite carries, and your first week inside.","Join","family-welcome.html","Join","door"),
 ("Aging in Place & Seniors","The public entry point for seniors and their caregivers — guides, navigator, local resources.","Aging in place","aging.html","Seniors","home"),
 ("Aging in place at home: the doors, in order","Ontario Health atHome, community supports, equipment, home changes, money.","Guide · Aging in place","guide-aging-home.html","Aging","home"),
 ("Respite and breaks when you care for a senior","atHome respite, adult day programs, the Caregiver Helpline, the caregiver credit.","Guide · Caregivers","guide-respite-seniors.html","Caregivers","binder"),
 ("Making a home safer for aging in place","Falls prevention room by room, grab bars, lighting, ADP and home modification funding.","Guide · Home safety","guide-home-safety.html","Safety","home"),
 ("A caregiver's first 90 days","The assessment call, the helpline, EI caregiving benefits, powers of attorney, the first break.","Guide · Caregivers","guide-caregiver-90-days.html","Caregivers","binder"),
 ("Leaving hospital: discharge, home care, and what happens next","Discharge planning, the atHome coordinator, ALC, convalescent and short-stay options, charges and bed-offer rules.","Guide · Hospital & discharge","guide-leaving-hospital.html","Hospital","phone"),
 ("Retirement home or long-term care: how they actually differ","RHRA versus LTC licensing, who pays for what, eligibility, official finders, current LTC charges.","Guide · Choosing care","guide-retirement-vs-ltc.html","Choosing care","door"),
 ("Powers of attorney and substitute decision-makers","The two documents, when each starts working, the free kit, capacity, the ranked SDM list, the Public Guardian and Trustee.","Guide · Paperwork & decisions","guide-power-of-attorney.html","Paperwork","binder"),
 ("Driving after 80: the renewal, the medical review, and the family conversation","Two-year renewal from 80, the education video, vision test and screening exercise, mandatory medical reporting, functional assessments.","Guide · Driving & mobility","guide-driving-after-80.html","Driving","phone"),
 ("Dementia care at home: safety, wandering, and getting help","Making a home safer, planning for wandering, behaviour as communication, the Alzheimer Society of Ontario and the atHome assessment.","Guide · Dementia at home","guide-dementia-home.html","Dementia","home"),
 ("End of life and palliative care: the supports, in order","Palliative care and hospice through atHome, EI compassionate care, the official facts on medical assistance in dying, bereavement supports.","Guide · End of life","guide-end-of-life.html","End of life","phone"),
 ("Funding & service navigator","Ontario and federal programs, official links, checked 2026-12-21.","Navigator","navigator.html","Navigator","door"),
 ("Local resources by region","Eighteen regional pages — official atHome branches, 211, healthlines, seniors centres, accessible transit and municipal tax help, each with its checked date.","Local","aging.html#regions","Local","pinloc"),
 ("Seniors & caregivers community","Phase 2 preview: a dedicated room set for people caring for a senior — peer support, ask safely, breaks and respite planning. Family door only; reviewed before anything appears.","Space · family door","caregiver-community.html","Community","users"),
 ("Caregiver Start Here — seniors & caregivers","House rules, anti-scam protections, escalation routes, and what this room can never be.","Space · family door","caregiver-start.html","Community","shield"),
 ("Caregiver Peer Support","Peer support for the strain of caring for a senior. Not counselling, not crisis care.","Space · family door","caregiver-peer.html","Community","users"),
 ("Ask Safely — seniors & caregivers","General questions about senior care systems and next steps. No medical advice, ever.","Space · family door","caregiver-ask.html","Community","phone"),
 ("Breaks & Respite Planning","Planning real breaks together — adult day programs, in-home respite, short stays.","Space · family door","caregiver-respite.html","Community","binder"),
 ("Support worker jobs","Board structure for support work: roles, regions, hours. No listings yet — founding employers first.","Jobs","jobs.html","Jobs","brief"),
 ("Accessible housing & respite finder","Finder structure with a before-you-commit checklist from official sources. No listings yet.","Finder","housing-finder.html","Finder","pinloc"),
 ("Referrals policy","Only when relevant, disclosed, and with consent. Never automatic sharing of personal information.","Policy","referrals.html","Policy","shield")]
fsrows="".join(f'''<a class="row" href="{h}"{find_attr(t,d,c)}>{fthumb(lab,k)}
 <span class="grow"><b class="t">{t}</b><p>{d}</p></span><span class="tag">{c}</span></a>''' for t,d,c,h,lab,k in fam_find)
write("family-search.html", page("Discover","search", f'''
<section class="surface sheet">
 <div class="shead"><h1>Discover</h1>
 <p class="desc">Search your door, the shared spaces and the public guides. <b>Operator spaces are not in this index</b> — in the real community they are not visible, searchable or reachable from here. This search actually works, on this device.</p>
 <div style="display:flex;gap:10px;align-items:center;background:#f0efec;border-radius:99px;padding:4px 8px 4px 18px;margin-top:16px">{ic("search")}
 <input id="q" type="search" aria-label="Search" placeholder="Try “Passport”, “home”, “crisis”…" style="border:0;background:transparent;padding:11px 4px;color:var(--ink)"></div></div>
 <div class="stories" style="padding:4px 22px 12px">{fam_stories}</div>
 {fsrows}
 <div class="empty" id="nores" style="display:none"><span class="nic vio">{ic("search")}</span><h3>Nothing matches</h3><p>Try a space, a guide, or a word like DSO, Passport or respite — or start from one of these:</p>
 <p style="margin-top:14px;display:flex;gap:9px;flex-wrap:wrap;justify-content:center"><a class="btn grey" href="family-spaces.html">All spaces</a><a class="btn grey" href="guidance.html">The guides</a><a class="btn grey" href="checklists.html">Checklists</a><a class="btn grey" href="help.html">Help routes</a></p>
 <p style="margin-top:12px">Operator spaces are never in this index — that is the wall working, not a gap in the search.</p></div>
</section>''', door="family"))

# ---- moderation: separate queues, both doors (internal preview) ----
QUEUES=[("users","teal","Applications — family","Right door, no selling or researching, declarations complete. Batched, twice a week at launch."),
 ("users","vio","Applications — operator","Screened and verified: Ontario, adult services, 1–15 homes, operating now, conflicts disclosed. Batched weekly."),
 ("comment","teal","Family posts &amp; comments","Identifying detail, individual advice, named-home claims, distress signals. Caregiver Support and Ask for Guidance first."),
 ("book","pink","Stories","Author and, where possible, the person's consent; non-identifying; two-person check; author sees the final edit. Weeks, not days."),
 ("comment","vio","Operator posts &amp; comments","Client or personnel information, vendor selling, compliance claims. Systems, counts and hours only."),
 ("live","amber","Shared events &amp; Q&amp;A questions","Safe for both doors, no cases, no pitches. Closed before the event; nothing live and unscreened."),
 ("shield","coral","Reports, removals &amp; safeguarding","Same working day when seen. The safeguarding route overrides every rhythm below.")]
write("admin.html", page("Moderation","feed", sheet(
 shead("Moderation","Separate queues with separate standards, even if the platform gives one dashboard. No queue items are invented, because there is no community yet. This page exists to judge the workflow and the wording before either is needed at 2 a.m.","Internal preview · host only"),
 f'''<p class="sectlabel">Queues · not launched · everything reviewed before it appears</p>
 {''.join(f'<div class="row"><span class="nic {c}" style="width:44px;height:44px;border-radius:12px;display:grid;place-items:center">{ic(i)}</span><span class="grow"><b class="t">{t}</b><p>{d}</p></span><span class="tag">Empty</span></div>' for i,c,t,d in QUEUES)}
 <p class="sectlabel">The playbook, in short</p>
 <div class="row"><span class="grow"><b class="t">It does not publish. Then the fixed reply.</b>
 <p style="font-size:14px">Anything suggesting abuse, neglect, imminent harm or a reportable occurrence never appears — pre-approval is what makes that possible. The person gets the fixed escalate-now reply with real routes (9-1-1, 9-8-8, complaints, Ombudsman), not discussion, not questions about the case, not reassurance that the community will handle it. No public thread, no peer investigation, no contacting a named home to “check.” The host follows whatever legal duty applies personally, on advice taken before launch.</p></span></div>
 <div class="row"><span class="grow"><b class="t">Reject kindly, with a safe rewrite</b>
 <p style="font-size:14px">“Remove the town and the date and this can run.” Templates help; a human sends them. Approving posts, judging identifying detail, safeguarding, story consent and replies to distressed people are never automated.</p></span></div>
 <div class="row"><span class="grow"><b class="t">Walls are tested, not assumed</b>
 <p style="font-size:14px">Before any real invite, test accounts prove each door on every surface: sidebar, feed, search, direct URLs, notifications, digests, member lists, profiles. Any cross-door leak, uncloseable DM or chat surface, or pre-approval gap stops the launch. A setting existing in a menu is not proof; the test member's screen is.</p></span></div>
 <div class="row"><span class="grow"><b class="t">The honest hours</b>
 <p style="font-size:14px">Estimates, not measurements: 5–8 human hours a week at a quiet launch, 10–15 when both doors are active, unpredictable spikes in incident weeks. If hours crowd out EPR, family intake pauses first — decided now, not in a crisis. A simple log outside the platform records date, door, space, action and reason category. No copied post content, no client detail.</p></span></div>''')))


# ================= V11: Phase 2 (Issue #1) — built as preview at Captain's direction, Dec 21, 2026 ==========
# Captain ordered "Phase 2 now", overriding the roadmap's "after validation"
# sequencing for the BUILD only. Validation still governs launch, listings,
# transactions and billing: everything below is structure and simulation.
# No jobs, employers, places, vendors, members or posts exist. Empty states
# are the honest state. No referral mechanics, affiliate links or tracking.

CG_SCAM = '''
 <section class="surface sheet"><p class="sectlabel">Anti-scam — read before you post or reply</p>
  <div class="row"><span class="nic coral" style="width:40px;height:40px;border-radius:50%;display:grid;place-items:center">''' + ic("shield") + '''</span>
  <span class="grow"><b class="t">Money requests are the red flag</b><p>Anyone asking for gift cards, e-transfers, crypto, a fee to “release” funding, or a deposit to hold a worker, a home or a respite spot gets reported — never paid. Real Ontario programs do not collect money through community posts or private messages.</p></span></div>
  <div class="row"><span class="grow"><b class="t">Never share, with anyone you met here</b><p>Social Insurance Number (SIN), banking or card details, passwords or one-time codes, health card numbers, home addresses, or any document about the person you care for. No real helper, worker or program needs them in a chat.</p></span></div>
  <div class="row"><span class="grow"><b class="t">Too-good offers are bait</b><p>Guaranteed funding approval, an instant placement, a worker with no interview, a “senior benefits” caller asking for banking details — report it. Verify any service by calling the number on its official page (ontario.ca, canada.ca, or dial 2-1-1), never a number inside a post.</p></span></div>
  <div class="row"><span class="grow"><b class="t">Report it — the route is always here</b><p>Reports go to the host and moderators, not into the room. <a href="caregiver-report.html" style="color:var(--vio-d);font-weight:750">Report a post, person or scam</a> — in this preview the form saves on your device only.</p></span></div>
 </section>'''

CG_ESCALATION = '''
 <section class="surface sheet"><p class="sectlabel">When it is bigger than this room — escalation</p>
  <div class="row"><span class="grow"><p style="font-size:14px;color:#3d3d38">Concerns about a service itself go through the agency's own complaints process first, then the ministry or Ombudsman Ontario (1-800-263-1830) — full routes on the <a href="help.html" style="color:var(--vio-d);font-weight:750">help page</a>. This room never investigates a case, never contacts a named home to “check”, and never counsels in private messages. A moderator who sees danger acts on the fixed safeguarding reply, not on discussion.</p></span></div>
 </section>'''

def cg_report_strip():
    return '''<div class="row" style="margin-top:14px"><span class="nic coral" style="width:40px;height:40px;border-radius:50%;display:grid;place-items:center">''' + ic("shield") + '''</span>
 <span class="grow"><b class="t">Something wrong on this surface?</b><p>Report a post, a person, a money request or anything unsafe. Reports go to the host, not the room — and nothing here is monitored around the clock, so danger goes to 9-1-1 first.</p></span>
 <span style="flex:none"><a class="btn grey" href="caregiver-report.html">Report</a></span></div>'''

def cg_space(file, title, kind, label, desc, rules, links, empty_title, empty_text, extra=""):
    linkrows = "".join(f'<a class="row" href="{h}">{fthumb(lab,k)}<span class="grow"><b class="t">{t}</b><p>{d}</p></span><span class="chev">{ic("chev")}</span></a>' for h,t,d,lab,k in links)
    write(file, page(title, "caregiver", f'''
<section class="surface ghead">
 <div class="body"><p class="crumb"><a href="caregiver-community.html">Seniors &amp; caregivers community</a> › {title}</p>
 <h1>{title}</h1>
 <p class="gmeta">{ic("lock","sm")} <b>Private · family door only</b> · Phase 2 preview simulation · Reviewed before anything appears · No identifying detail</p>
 <p class="desc">{desc}</p>
 <nav class="tabs"><a class="on" href="{file}">Discussion</a><a href="caregiver-community.html">All rooms</a><a href="guide-respite-seniors.html">Respite guide</a><a href="caregiver-report.html">Report</a><a href="help.html">Help now</a></nav></div></section>
<div class="feed">
 {fam_composer("Write for this room… (reviewed before it appears)")}
 {cg_report_strip()}
 <article class="surface post"><div class="pinbar">{ic("pin","sm")} Pinned by the host</div>
  {phead("H","dark","Host",title+" · preview wording",'<span class="tag vio">House rules</span>')}
  <div class="pad"><div class="txt">{''.join(f"<p>{r}</p>" for r in rules)}</div>
</div></article>
 {extra}
 <section class="surface sheet"><p class="sectlabel">Start with these</p>{linkrows}
  <div class="empty"><span class="nic vio">{ic("comment")}</span><h3>{empty_title}</h3><p>{empty_text}</p></div>
 </section>
 {CG_SCAM}
</div>''', door="family"))

write("caregiver-community.html", page("Seniors & caregivers community", "caregiver", f'''
<section class="surface ghead">
 <div class="body"><p class="crumb"><a href="aging.html">Aging in place</a> › Community</p>
 <h1>Seniors &amp; caregivers community</h1>
 <p class="gmeta">{ic("lock","sm")} <b>Private · inside the family door</b> · Phase 2 preview simulation · Reviewed before anything appears</p>
 <p class="desc">A dedicated room set for Ontarians caring for a senior — a parent, a spouse, a friend — and for seniors supporting each other. <b>There are no members and no posts yet</b>, and the room opens only when the launch gates clear. It follows the same walls as the family door: operators can never see it, and it can never see them.</p>
 <div class="gacts"><a class="btn" href="caregiver-start.html">Start here — rules &amp; safety</a><a class="btn grey" href="family-join.html">How joining works</a></div>
 <nav class="tabs"><a class="on" href="caregiver-community.html">Rooms</a><a href="aging.html">Aging in place</a><a href="guide-respite-seniors.html">Respite guide</a><a href="navigator.html">Navigator</a><a href="help.html">Help now</a></nav></div></section>
<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">The rooms · four · private to this community</p>
 {''.join(f'<a class="row" href="{h}">{fthumb(lab,k)}<span class="grow"><b class="t">{t}</b><p>{d}</p><p style="margin-top:6px"><span class="tag">Private · family door</span> <span class="tag">Reviewed first</span> <span class="tag">Report route on the page</span></p></span><span class="end"><span class="tag">Empty</span></span><span class="chev">{ic("chev")}</span></a>' for h,t,lab,k,d in [
  ("caregiver-start.html","Start Here — Seniors &amp; Caregivers","Start","shield","House rules, how review works, anti-scam protections and escalation routes. Land here first."),
  ("caregiver-peer.html","Caregiver Peer Support","Care","users","Peer support for the strain of caring for a senior. Not counselling, not crisis care."),
  ("caregiver-ask.html","Ask Safely — Seniors &amp; Caregivers","Ask","phone","General questions about senior-care systems, choices and next steps. No medical advice, ever."),
  ("caregiver-respite.html","Breaks &amp; Respite Planning","Breaks","binder","Planning real breaks together: adult day programs, in-home respite, short stays — and asking before you break.")])}
 <p class="note"><b>How this differs from the family door's Caregiver Support room:</b> that room serves families of adults with developmental disabilities. This set serves senior caregivers specifically — different programs, different pressures, same protections. Nobody is moved; people join the room that fits, through the one family door.</p>
</section>
<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">The protections, designed in — not bolted on</p>
 {listrows([
  "<b>Everything is reviewed before it appears.</b> Posts and comments are held for a human. There is no chat and there are no member direct messages — surfaces that cannot be reviewed first do not exist here.",
  "<b>A report route on every post surface.</b> Every room carries the same Report button, going to the host — for a post, a person, a money request or anything unsafe.",
  "<b>Anti-scam rules on every room.</b> The money-request red flags and the never-share list are printed in each room, not buried in a policy page.",
  "<b>No medical advice. No diagnoses. No client records.</b> “What happened for us” is welcome; “you should take / stop / sign” is not. Nothing about the person you care for that could identify them — ever.",
  "<b>Escalation is a route, not a thread.</b> Danger goes to 9-1-1, suicidal distress to 9-8-8, service concerns to the agency, ministry and Ombudsman routes. This room never investigates.",
  "<b>Honest company:</b> the Ontario Caregiver Organization already runs free, province-funded peer support and a 24/7 helpline (1-833-416-2273). If that serves you today, use it today — it is real and this room is a preview."],
  icon="shield", cls="coral")}
 {cg_report_strip()}
</section>
{CG_ESCALATION}''', door="family"))

cg_space("caregiver-start.html","Start Here — Seniors &amp; Caregivers","binder","Start here",
 "Welcome, house rules, how review works, anti-scam protections and escalation routes — the map for this room set, in one page.",
 ["<b>General information and peer support — not advice for one person.</b> Programs decide eligibility; clinicians, lawyers and caseworkers decide cases. Nobody here gives medical advice, and nobody repeats a diagnosis story about another person.",
  "<b>Not monitored around the clock.</b> Never an emergency line, a reporting channel or an investigator. The crisis block below is the real doors.",
  "<b>How to post safely:</b> the system, the step and the general situation — never a name, town plus date, photo, document, address or rare detail that points at a person. A human reviews everything first and will help you rewrite, kindly.",
  "<b>One private door per person.</b> This room set lives inside the family door. Operators cannot see it — not the room names, posts, search results or notifications."],
 [("caregiver-peer.html","Caregiver Peer Support","Peer support for the strain of caring.","Care","users"),
  ("caregiver-ask.html","Ask Safely","General questions, answered with official doors.","Ask","phone"),
  ("guide-respite-seniors.html","Respite and breaks — the guide","Planned, regular relief is part of the care plan.","Guide","binder"),
  ("caregiver-report.html","Report a post, person or scam","The route is the same on every surface.","Report","shield")],
 "No member posts yet","Host-led by design. Nothing here is a real member, count or story.")

cg_space("caregiver-peer.html","Caregiver Peer Support","binder","Caregivers",
 "Peer support for the strain of caring for a senior — the room where “we are coping” does not have to be the record.",
 ["<b>Peer support is not counselling or crisis care — and it is never medical advice.</b> Distress gets warmth and real routes, never a diagnosis and never a private message. This room is reviewed first, with extra care, and pre-approval never relaxes here.",
  "<b>Your story is yours; theirs is protected.</b> Talk about what caring costs you. Do not post the other person's health details, routines that identify them, or photos of them.",
  "Tell your own health care provider what caregiving actually involves. Many caregivers never do, so nobody adjusts anything."],
 [("guide-respite-seniors.html","Respite and breaks — the guide","Helpline, adult day programs, Ontario Health atHome.","Guide","binder"),
  ("guide-caregiver.html","Caregiver support — the family guide","Real doors for the person doing the caring.","Care","binder"),
  ("help.html","Help & crisis routes","9-8-8 any time. People there can stay with you.","Help","table")],
 "No members yet","No support is faked to fill a room. The Ontario Caregiver Helpline (1-833-416-2273, 24/7) is real today; this room opens only with named moderator cover.")

cg_space("caregiver-ask.html","Ask Safely — Seniors &amp; Caregivers","phone","Ask safely",
 "General questions about senior-care systems, choices and next steps — answered with official doors and lived experience, never a determination about your situation.",
 ["<b>No medical advice — for anyone, about anyone.</b> Medication, treatment, capacity and diagnosis questions go to clinicians and official routes. “What happened for us” is welcome; “you should take / stop / sign” is not.",
  "<b>No identifying detail</b> about the person you care for, a home, a residence or a worker. In a small community, town plus date plus a rare circumstance is a name.",
  "<b>No individual eligibility determinations.</b> Ontario Health atHome assesses; programs decide. This room helps you ask better questions, sooner."],
 [("navigator.html","Funding &amp; service navigator","Every program, with official links and checked dates.","Navigator","door"),
  ("guide-aging-home.html","Aging in place at home: the doors, in order","Assessment first, then supports, equipment, home changes, money.","Guide","home"),
  ("housing-finder.html","Housing &amp; respite finder","Structure and the before-you-commit checklist. No listings yet.","Finder","pinloc")],
 "No real questions yet","One fictional example below shows the shape. It is not a question anyone asked, and it comes out before opening.",
 extra='''<section class="surface sheet"><p class="sectlabel">Topics</p>
  <div class="row"><span class="av teal">EX</span><span class="grow"><b class="t">The first Ontario Health atHome assessment call is booked. What do people wish they had written down?</b>
  <p>Fictional layout example · no person, family, date or case behind it · no reply or view counts invented</p></span><span class="tag ex">Example</span></div>
  <div class="row"><span class="grow"><p style="font-size:14px;color:#3d3d38">See something that breaks the rules — or a money request dressed as help? <a href="caregiver-report.html" style="color:var(--vio-d);font-weight:750">Report it here</a>.</p></span></div></section>''')

cg_space("caregiver-respite.html","Breaks &amp; Respite Planning","binder","Caregivers",
 "Planning real breaks together — adult day programs, in-home respite and short stays — before exhaustion makes the decision for you.",
 ["<b>No medical advice — for anyone, about anyone.</b> Medication, treatment and care-plan questions go to clinicians and official routes, not this room.",
  "<b>Breaks are part of the care plan, not a reward for collapsing.</b> Plan them while there is energy to choose well.",
  "<b>No listings, bookings or introductions in this room.</b> Finding actual respite goes through Ontario Health atHome, 2-1-1 and the finder — this room is for planning and peer experience, in general terms.",
  "<b>No worker recommendations by name.</b> Hiring help is done through the job board's safeguarding route or an agency — never through a thread or a private message."],
 [("guide-respite-seniors.html","Respite and breaks — the guide","atHome respite, adult day programs, the helpline, the caregiver credit.","Guide","binder"),
  ("housing-finder.html","Housing &amp; respite finder","Short-stay respite is a finder category — structure only, no listings yet.","Finder","pinloc"),
  ("navigator.html","Programs that help pay","Respite and caregiver support in the navigator, checked 2026-12-21.","Navigator","door")],
 "No plans posted yet","Nothing is booked, listed or promised here. Real respite starts with an Ontario Health atHome assessment (1-833-515-1234) or a 2-1-1 call — both real today.")

write("caregiver-report.html", page("Report a concern", "caregiver", f'''
<section class="surface sheet">
 {shead("Report a post, person or scam","Reports go to the host and moderators — never into the room, and never to the person reported. Reporting is how this community stays safe; there is no penalty for a good-faith report that turns out to be a misunderstanding.")}
 <div class="row"><span class="nic coral" style="width:44px;height:44px;border-radius:12px;display:grid;place-items:center">{ic("shield")}</span>
 <span class="grow"><b class="t">Danger first, forms second</b><p>If someone may be in immediate danger, call <b>9-1-1</b> now. If you are thinking about suicide, call or text <b>9-8-8</b>. Do not wait for this form — it is not monitored around the clock.</p></span></div>
 <div class="row"><span class="grow"><b class="t">Reporting a scam or money request?</b><p>The red flags: gift cards, e-transfers, crypto, a fee to “release” funding, or a deposit to hold a worker, a home or a respite spot. Never pay, and never share a Social Insurance Number (SIN), banking details, passwords or codes, a health card number, or documents about the person you care for. The full anti-scam rules live in <a href="caregiver-start.html" style="color:var(--vio-d);font-weight:750">Start Here</a>.</p></span></div>
 <p class="note" style="border:0"><b>Working preview form:</b> it saves on this device only — nothing is transmitted, and no report is received by anyone in this preview. At launch this form sends to the host's moderation queue. Read the <a href="privacy.html"><b>Privacy Policy</b></a>.</p>
 <div class="formpad"><form data-preview-form="caregiver-report" novalidate>
  <label class="f">What are you reporting?<select name="kind" required><option value="">Choose one</option><option>A post or comment</option><option>A person or account</option><option>A scam or money request</option><option>Identifying information about someone</option><option>Something unsafe</option><option>Other</option></select></label>
  <label class="f">Where did you see it?<select name="where" required><option value="">Choose one</option><option>Start Here — Seniors &amp; Caregivers</option><option>Caregiver Peer Support</option><option>Ask Safely — Seniors &amp; Caregivers</option><option>Breaks &amp; Respite Planning</option><option>Another family-door space</option><option>Outside the community (message, call, email)</option></select></label>
  <label class="f">What happened, in general terms<textarea rows="4" name="detail" required></textarea><small>Describe the behaviour, not the person. Do not paste private messages, documents, health details or anyone's address — moderators will ask if they need more, through the launch contact route.</small></label>
  <label class="f" style="display:flex;gap:11px;align-items:flex-start;font-weight:600"><input type="checkbox" name="agree" required style="width:24px;height:24px;flex:none"> I understand this preview saves on my device only, and that danger goes to 9-1-1 first.</label>
  <p class="ferr" data-err role="alert" hidden></p>
  <button class="btn" type="submit" style="width:100%;justify-content:center;padding:14px">Save my preview report</button></form>
  <div class="confirm" data-confirm hidden></div></div>
 <p class="sectlabel">What happens after a real report</p>
 {listrows([
  "A human reads it. Safety-related reports are handled before routine moderation, on the same working day they are seen.",
  "Content that breaks the rules is held or removed; a money request is removed and the account restricted while it is checked.",
  "Anything suggesting abuse, neglect or imminent harm gets the fixed safeguarding reply with real routes — the community does not investigate, and does not contact a named home to “check”.",
  "The moderation log records the date, room, action and reason category only — no copied post content, no client detail."],
  icon="shield", cls="coral")}
</section>''', door="family"))

# ---- public report route (listings, jobs, directory) ----
write("reports.html", page("Report a listing or concern", "directory", f'''
<section class="surface sheet">
 {shead("Report a listing, job or concern","One route for problems with anything public here: a directory listing, a job post, a housing or respite listing, or a scam using this site's name. Reports go to the host, who checks them against the source — safety-related reports first.")}
 <p class="note" style="border:0"><b>Working preview form:</b> it saves on this device only — nothing is transmitted in this preview. At launch this form sends to the host. A complaint about a service itself belongs with the agency, the ministry or Ombudsman Ontario (1-800-263-1830); this route can pause a listing, it does not adjudicate the service.</p>
 <div class="formpad"><form data-preview-form="report" novalidate>
  <label class="f">What is the problem with?<select name="kind" required><option value="">Choose one</option><option>A directory listing</option><option>A job post</option><option>A housing or respite listing</option><option>Wrong or out-of-date information</option><option>A scam or money request</option><option>Something unsafe</option><option>Other</option></select></label>
  <label class="f">Which page or listing?<input name="where" required><small>A page name or link is enough. Do not include anyone's private information.</small></label>
  <label class="f">What is wrong, in general terms<textarea rows="4" name="detail" required></textarea><small>Do not paste documents, health details or addresses.</small></label>
  <label class="f" style="display:flex;gap:11px;align-items:flex-start;font-weight:600"><input type="checkbox" name="agree" required style="width:24px;height:24px;flex:none"> I understand this preview saves on my device only, and that immediate danger goes to 9-1-1.</label>
  <p class="ferr" data-err role="alert" hidden></p>
  <button class="btn" type="submit" style="width:100%;justify-content:center;padding:14px">Save my preview report</button></form>
  <div class="confirm" data-confirm hidden></div></div>
 <div class="pad" style="padding:16px 22px 20px">{crisis_block(compact=True)}</div>
</section>''', door="public"))

# ---- support worker job board ----
JOB_LANES = [
 ("personal-support","Personal support worker (PSW)","Full-time · part-time · casual","Province-wide templates","Bathing, dressing, mobility help, meals and daily living — in a home, a residence or the community. Employers set duties and required credentials on the real post."),
 ("respite","Respite worker","Part-time · casual · weekends","Province-wide templates","Planned relief for a caregiver: companionship, supervision and routine care while the caregiver rests. Short, regular shifts are the shape of this work."),
 ("companionship","Companion / homemaker","Part-time · casual","Province-wide templates","Company, light housekeeping, meal preparation, errands and rides. No personal care unless the real post says so and the worker is qualified."),
 ("overnight","Overnight support","Nights · casual","Province-wide templates","Awake or sleep-in overnight presence so a caregiver can sleep. The real post must say which — they are different jobs."),
 ("driver","Driver / community outings","Casual · part-time","Province-wide templates","Rides to appointments and programs, and help getting in and out safely. Vehicle, insurance and licence duties belong on the real post."),
]
job_lane_rows = "".join(f'''<div class="row stack" data-jrole="{r}" data-row><span class="nic amber" style="width:44px;height:44px;border-radius:12px;display:grid;place-items:center">{ic("brief")}</span>
 <span class="grow"><b class="t">{t}</b><p>{d}</p>
 <p style="margin-top:6px"><span class="tag">{hrs}</span> <span class="tag">{reg}</span> <span class="tag ex">Role template — not an opening</span></p></span>
 <span style="flex:none"><a class="btn grey" href="job-detail.html">See an example post</a></span></div>''' for r,t,hrs,reg,d in JOB_LANES)
write("jobs.html", page("Support worker jobs", "jobs", f'''
<section class="surface sheet">
 {shead("Support worker jobs","A careful board for support work in Ontario — personal support, respite, companionship and overnight help. <b>There are no listings yet.</b> Founding employers post first, after the launch gates clear, and every post is reviewed before it appears.")}
 <div class="pad" style="padding:0 22px 4px">
  <div style="display:flex;gap:10px;align-items:center;background:#f0efec;border-radius:99px;padding:4px 8px 4px 18px">{ic("search")}
  <input id="jq" type="search" aria-label="Search job role templates" placeholder="Search roles — try “respite”, “overnight”, “driver”…" style="border:0;background:transparent;padding:11px 4px;color:var(--ink)"></div>
  <p class="sectlabel" style="padding-left:0">Role</p>
  {_chips("jrolebar",[("All roles","all"),("Personal support","personal-support"),("Respite","respite"),("Companion","companionship"),("Overnight","overnight"),("Driver","driver")])}
  <p class="note" style="border:0;background:#fff;padding-left:0">Region and hours filters switch on with real listings — a filter over an empty board would only pretend to find something. Today every search ends at the same honest place: <b>0 openings</b>.</p>
 </div>
 {job_lane_rows}
 <div class="empty" id="jores" style="display:none"><span class="nic vio">{ic("search")}</span><h3>No role template matches</h3><p>Try a shorter word — or clear the search. Openings themselves: there are none yet, under any filter.</p></div>
 <div class="row"><span class="grow"><b class="t">No openings yet — founding employers first</b><p>The board opens to a small set of founding employers whose posts can be reviewed properly. No job is invented to make the board look busy, and no employer is listed who has not posted.</p></span><span style="flex:none"><a class="btn" href="job-post.html">Post a job — employer flow</a></span></div>
 <p class="sectlabel">Safeguarding — both sides, in plain language</p>
 <div class="row"><span class="grow"><b class="t">The board does not certify workers</b>
 <p>Vetting is the employer's duty, and it stays the employer's duty. Before anyone works in a home, the employer interviews them, checks references, and runs the checks the role requires — including a police or vulnerable-sector check where the role calls for one. A post appearing here means it passed a wording and completeness review, nothing more. Employers also carry their own obligations under Ontario's Employment Standards Act, 2000 (ESA) — the official guide is linked below.</p></span></div>
 <div class="row"><span class="grow"><b class="t">Workers: the rules that protect you</b>
 <p>Never pay a fee to get a job, never send banking details, your Social Insurance Number (SIN) or ID photos to someone you met through a post, and meet a new employer in a public place or with someone who knows where you are, first. A real employer explains duties, pay and hours in writing before you start. If a post asks for money or documents up front, <a href="reports.html" style="color:var(--vio-d);font-weight:750">report it</a>.</p></span></div>
 <div class="row"><span class="grow"><b class="t">Families hiring directly</b>
 <p>Hiring a worker yourself makes you an employer, with an employer's duties — pay, hours, records and safety. Ontario Health atHome (1-833-515-1234) and agencies exist precisely because that is real work. The <a href="housing-finder.html" style="color:var(--vio-d);font-weight:750">before-you-commit checklist</a> habits apply here too: get it in writing, check the official source, and never pay in advance for care that has not happened.</p>
 <p style="margin-top:7px"><a class="btn grey" href="https://www.ontario.ca/document/your-guide-employment-standards-act-0/small-business" rel="noopener">Ontario's official ESA guide for employers</a></p></span></div>
</section>
<script>
(function(){{
 var rows=[].slice.call(document.querySelectorAll('[data-jrole]'));
 var role='all', q='';
 function apply(){{ var n=0; rows.forEach(function(r){{ var ok=(role==='all'||r.dataset.jrole===role)&&(!q||r.textContent.toLowerCase().indexOf(q)>-1); r.style.display=ok?'':'none'; if(ok)n++; }});
  var nr=document.getElementById('jores'); if(nr)nr.style.display=n?'none':''; }}
 var bar=document.getElementById('jrolebar');
 if(bar)bar.querySelectorAll('button').forEach(function(b){{ b.addEventListener('click',function(){{ bar.querySelectorAll('button').forEach(function(x){{x.classList.remove('on');x.setAttribute('aria-pressed','false');}}); b.classList.add('on'); b.setAttribute('aria-pressed','true'); role=b.dataset.nv; apply(); }}); }});
 var inp=document.getElementById('jq'); if(inp)inp.addEventListener('input',function(){{ q=inp.value.toLowerCase().trim(); apply(); }});
 apply();
}})();
</script>''', door="public"))

write("job-detail.html", page("Example job post", "jobs", f'''
<section class="surface sheet">
 {shead("Example job post","This page is a complete example of a real post, written out in full so employers and workers can judge the shape before the board opens. The employer, the home and the opening are fictional: nobody is hiring through this page, and there is no Apply button until a real, reviewed post exists.")}
 <div class="specbar">{ic("shield","sm")} Example — not a real job post</div>
 <div class="row"><span class="grow"><p class="flab">Role</p><p class="fval">Personal support worker — example post</p>
 <p class="flab" style="margin-top:10px">Region · Hours · Pay</p><p class="fval">Example region: a mid-size Ontario city, named on a real post — never a home address. Example hours: part-time, Saturday and Sunday mornings, three hours each day. Example pay line: a real post prints the employer's own range or rate here — a post without pay does not run at launch, and this example quotes no rate because the rate belongs to the real employer.</p>
 <p style="margin-top:8px"><span class="tag ex">Example — not an opening</span> <span class="tag">Reviewed before it appears</span></p></span></div>
 <p class="sectlabel">The work</p>
 <div class="row"><span class="grow"><p class="flab">Duties, as an example post would print them</p><p class="fval">Morning personal care for one adult in a small supported home: help with washing, dressing and breakfast; a short walk or time outside, weather permitting; light tidying of the person's own room; and a written note in the home's daily log before you leave. You would report to the home's supervisor, named on a real post. A real post lists the actual tasks and nothing beyond them — if a duty is not printed, it is not part of the job.</p></span></div>
 <p class="sectlabel">What the employer requires</p>
 <div class="row"><span class="grow"><p class="flab">Requirements, as an example post would print them</p><p class="fval">A personal support worker certificate or equivalent experience, a current vulnerable-sector check, and up-to-date first aid — each one verified by the employer before the first shift, never by this board. A real post asks only for what its role genuinely requires, and says who checks it and when.</p></span></div>
 <p class="sectlabel">Before you apply — read this</p>
 {listrows([
  "<b>The board does not certify workers, and a post is not a reference.</b> The employer interviews, checks references and runs the checks the role requires.",
  "<b>Never pay to apply, and never send banking details, your Social Insurance Number (SIN) or ID photos through a post.</b> A real employer asks for those only after a real offer, through their own process.",
  "<b>Meet safely first:</b> a public place, or tell someone where you are going. Duties, pay and hours belong in writing before the first shift."],
  icon="shield", cls="coral")}
 <p class="sectlabel">Something wrong with a post?</p>
 <div class="row"><span class="grow"><p style="font-size:14.5px;color:#2a2a27">Wrong details, a fee request, or anything unsafe: <a href="reports.html" style="color:var(--vio-d);font-weight:750">report it here</a>. Safety-related reports are handled first, and a reported post can be paused pending review.</p></span></div>
 <p style="padding:4px 22px 20px"><a class="btn grey" href="jobs.html">Back to the board</a></p>
</section>''', door="public"))

write("job-post.html", page("Post a job — employers", "jobs", f'''
<section class="surface sheet">
 {shead("Post a job — the employer flow","Employers post; a human reviews; then — at launch — the post appears. Nothing posts itself, nothing is charged in this preview, and job-post pricing from the roadmap is an untested hypothesis, not a fee: no price is quoted here because none has been validated or approved.")}
 <p class="note" style="border:0"><b>Working preview form:</b> it saves on this device only — nothing is transmitted, no post is created, and the board is not open. At launch this form enters the review queue described below.</p>
 <div class="formpad"><form data-preview-form="job-post" novalidate>
  <label class="f">Organisation or employer name<input name="org" required autocomplete="organization"></label>
  <label class="f">Work email<input type="email" name="email" required autocomplete="email"><small>Applications and review questions go here at launch — never a personal inbox you cannot secure.</small></label>
  <label class="f">Role<select name="role" required><option value="">Choose one</option><option>Personal support worker (PSW)</option><option>Respite worker</option><option>Companion / homemaker</option><option>Overnight support</option><option>Driver / community outings</option><option>Other support role</option></select></label>
  <label class="f">Region<input name="region" required><small>City or area only. Never a home address — the worker learns the exact location from you, after your own checks.</small></label>
  <label class="f">Hours<select name="hours" required><option value="">Choose one</option><option>Full-time</option><option>Part-time</option><option>Casual / on-call</option><option>Weekends</option><option>Nights</option></select></label>
  <label class="f">Pay — range or rate<input name="pay" required><small>Printed on the post. A post without pay does not run at launch.</small></label>
  <label class="f">Duties, in plain language<textarea rows="4" name="duties" required></textarea><small>The actual tasks and setting. No resident or client information, ever — describe the work, not the person.</small></label>
  <label class="f">What you require<textarea rows="3" name="requires"></textarea><small>Credentials and experience the role genuinely requires. You verify them; the board does not.</small></label>
  <label class="f" style="display:flex;gap:11px;align-items:flex-start;font-weight:600"><input type="checkbox" name="vetting" required style="width:24px;height:24px;flex:none"> I understand vetting is my duty as the employer — interviews, references, and the checks the role requires — and that this board does not certify workers.</label>
  <label class="f" style="display:flex;gap:11px;align-items:flex-start;font-weight:600"><input type="checkbox" name="agree" required style="width:24px;height:24px;flex:none"> I understand this preview saves on my device only, the board is not open, and no fee is charged or quoted today.</label>
  <p class="ferr" data-err role="alert" hidden></p>
  <button class="btn" type="submit" style="width:100%;justify-content:center;padding:14px">Save my preview post</button></form>
  <div class="confirm" data-confirm hidden></div></div>
 <p class="sectlabel">What review checks</p>
 {listrows([
  "Completeness: role, region, hours and pay are all present, in plain language.",
  "Safety: no client information, no home address, no request that workers pay or send documents up front.",
  "Honesty: duties match the title, and requirements match the role. Anything else is sent back with a specific reason, not a form letter."])}
</section>''', door="public"))

# ---- accessible housing + respite finder ----
FINDER_CHECKLIST = [
 ("Get the care picture first","If care is part of the move, start with Ontario Health atHome. It assesses needs, decides eligibility for funded home care and builds the care plan — before you fall in love with a building. Call 1-833-515-1234.","https://www.ontario.ca/page/home-community-care","ontario.ca — Home and community care"),
 ("Know which kind of place it is","Long-term care homes, retirement homes and supportive housing are different products with different care, costs and oversight. Ontario's own comparison lays them side by side — read it before comparing prices.","https://www.ontario.ca/page/supportive-housing-options","ontario.ca — Supportive housing options"),
 ("For a rental, get the standard lease","Most private residential tenancies in Ontario must use the standard form of lease, and a lease cannot take away rights under the Residential Tenancies Act. (Care homes and most social and supportive housing are exceptions — another reason to know which kind of place it is.)","http://www.ontario.ca/page/guide-ontarios-standard-lease","ontario.ca — Guide to Ontario's standard lease"),
 ("Check fire safety like it matters — it does","For rental homes, the Ontario Fire Code puts working smoke alarms on every storey and outside all sleeping areas, and carbon monoxide alarms where the home has a fuel-burning appliance, fireplace or attached garage. Ask who tests them, and when they were last tested.","http://www.ontario.ca/document/fire-safety-guidebook/rental-home-fire-safety","ontario.ca — Rental home fire safety"),
 ("Walk the route the person will actually live","Step-free entry is a claim; the lived route is the test: door widths, bathroom access, the roll-in shower or tub transfer, elevator reliability, lighting, and the distance to meals, laundry and outdoors — at the person's pace, with their equipment.","",""),
 ("Get every cost and every exit term in writing","Rent or fees, what care is included, what costs extra, what happens as needs grow, and what it takes to leave. If a term cannot be written down, it does not exist.","",""),
 ("Cross-check locally with 2-1-1","211 Ontario is the live, local register of community services — if a place or program is real and local, 211 usually knows it, free and in 150+ languages.","https://on.211.ca","on.211.ca"),
]
finder_check_rows = "".join(f'''<div class="row"><span class="nic teal" style="width:40px;height:40px;border-radius:50%;display:grid;place-items:center">{ic("check","sm")}</span>
 <span class="grow"><b class="t">{t}</b><p>{d}</p>{f'<p style="margin-top:5px"><a href="{u}" rel="noopener" style="color:var(--vio-d);font-weight:700">Official source: {src}</a></p>' if u else ''}</span></div>''' for t,d,u,src in FINDER_CHECKLIST)
write("housing-finder.html", page("Housing & respite finder", "finder", f'''
<section class="surface sheet">
 {shead("Accessible housing &amp; respite finder","One finder for two searches families actually make: an accessible place to live, and a short respite stay that gives a caregiver a real break. Search by region, type and accessibility features below. <b>There are no listings yet.</b> Places appear only after verification — and the checklist under the search is the part worth using today.")}
 <p class="sectlabel">Before you commit — the checklist</p>
 <p class="note" style="border:0;background:#fff">Drawn from official Ontario sources only, checked 2026-12-21. It works for a listing found anywhere — here, through 211, or on a fridge-door recommendation.</p>
 {finder_check_rows}
 <p class="note">If an official page ever disagrees with this checklist, the official page is right. Found a problem with this page itself? <a href="reports.html" style="color:var(--vio-d);font-weight:700">Report it here</a>.</p>
 <div class="pad" style="padding:0 22px 4px">
  <p class="sectlabel" style="padding-left:0">Type</p>
  {_chips("ftypebar",[("Accessible housing","housing"),("Respite stay","respite")])}
  <p class="sectlabel" style="padding-left:0">Region</p>
  {_chips("fregbar",[("All Ontario","all"),("Toronto &amp; GTA","gta"),("Ottawa &amp; East","east"),("Hamilton &amp; Niagara","hamilton"),("Southwest","southwest"),("Central","central"),("North","north")])}
  <p class="sectlabel" style="padding-left:0">Accessibility &amp; stay features</p>
  {_chips("ffeatbar",[("Any features","all"),("Step-free entry","stepfree"),("Roll-in shower","rollin"),("Elevator access","elevator"),("24-hour support","support"),("Meals included","meals"),("Short stay / trial","shortstay")])}
  <p id="fcount" class="note" style="border:0;background:#fff;padding-left:0" role="status"></p>
 </div>
 <p class="sectlabel">The search — ready when verified places exist</p>
 <div class="empty"><span class="nic teal">{ic("pinloc")}</span><h3>No places listed yet — under every filter</h3>
 <p>That is the honest result today, whichever combination you choose above. Founding supply comes first: verified operators and providers, checked the directory way — confirmed directly, dated, re-verified on a schedule, hidden when expired. No place is invented to make the finder look useful.</p>
 <p style="margin-top:14px;display:flex;gap:9px;flex-wrap:wrap;justify-content:center"><a class="btn grey" href="directory.html">The directory — official doors today</a><a class="btn grey" href="housing-detail.html">See an example listing</a></p></div>
</section>
<script>
(function(){{
 var type='Accessible housing', reg='All Ontario', feat='Any features';
 function apply(){{ var cnt=document.getElementById('fcount'); if(cnt)cnt.textContent='0 places match — Type: '+type+' · Region: '+reg+' · Features: '+feat+'. No places are listed yet, under any combination of these filters: a place appears here only after it has been verified. The checklist above is the working part of this page today.'; }}
 function wire(id,set){{ var bar=document.getElementById(id); if(!bar)return;
  bar.querySelectorAll('button').forEach(function(b){{ b.addEventListener('click',function(){{ bar.querySelectorAll('button').forEach(function(x){{x.classList.remove('on');x.setAttribute('aria-pressed','false');}}); b.classList.add('on'); b.setAttribute('aria-pressed','true'); set(b.textContent.trim()); apply(); }}); }}); }}
 wire('ftypebar',function(v){{type=v;}}); wire('fregbar',function(v){{reg=v;}}); wire('ffeatbar',function(v){{feat=v;}});
 apply();
}})();
</script>''', door="public"))

write("housing-detail.html", page("Example housing listing", "finder", f'''
<section class="surface sheet">
 {shead("Example housing listing","This page is a complete example of a real listing, written out in full so families and providers can judge the shape before the finder opens. The place is fictional: nothing here is for rent, no stay can be booked, and no provider stands behind this page.")}
 <div class="specbar">{ic("shield","sm")} Example — not a real place</div>
 <div class="row"><span class="grow"><p class="flab">Place, as a real listing would print it</p><p class="fval">An example accessible flat in a small Ontario apartment building — a real listing prints the place's real name here, and only after verification, never before.</p>
 <p class="flab" style="margin-top:10px">Type · Region · How it was checked</p><p class="fval">Example: accessible housing, long-term · a mid-size Ontario city, area only — never a street address in the public listing. A real listing carries one of these labels, with its date: <span class="tag teal">Verified — date and method printed on the listing</span> or <span class="tag">Self-reported — not independently confirmed</span>. Sponsored listings, if ever offered, carry the label on the listing itself.</p>
 <p style="margin-top:8px"><span class="tag ex">Example — not a place</span></p></span></div>
 <p class="sectlabel">The lived route</p>
 <div class="row"><span class="grow"><p class="flab">Access, as a real listing would print it</p><p class="fval">Example: step-free entry from the parking area; an elevator to every floor; a bathroom with a roll-in shower and grab bars; wide doorways throughout; laundry on the same floor. A real listing prints the specifics it has measured or reports them as reported, labelled which — the word “accessible” never appears without the specifics underneath it.</p></span></div>
 <p class="sectlabel">Care, cost and leaving</p>
 <div class="row"><span class="grow"><p class="flab">Care, cost and leaving, as a real listing would print them</p><p class="fval">Example: this is housing, not care — no care is included, and a resident arranges their own supports, for example through Ontario Health atHome. A real listing prints the full monthly cost, what costs extra, what happens as needs grow, and the exit terms, in writing. If any of those four things is missing, the listing does not run.</p></span></div>
 <p class="sectlabel">Before you commit</p>
 <div class="row"><span class="grow"><p style="font-size:14.5px;color:#2a2a27">Run the finder's <a href="housing-finder.html" style="color:var(--vio-d);font-weight:750">before-you-commit checklist</a> against any real place — assessment first, kind of place, standard lease, fire safety, the lived route, everything in writing, and a 2-1-1 cross-check.</p></span></div>
 <p class="sectlabel">Something wrong with a listing?</p>
 <div class="row"><span class="grow"><p style="font-size:14.5px;color:#2a2a27"><a href="reports.html" style="color:var(--vio-d);font-weight:750">Report it here</a> — corrections are checked against the source, safety reports go first, and a verified serious concern can pause a listing pending review.</p></span></div>
 <p style="padding:4px 22px 20px"><a class="btn grey" href="housing-finder.html">Back to the finder</a></p>
</section>''', door="public"))

# ---- referrals policy ----
write("referrals.html", page("Referrals policy", "referrals", f'''
<section class="surface sheet">
 {shead("Referrals policy","How a referral would ever happen here — written down before any referral exists, so the rule is older than the temptation. Today there are no referral mechanics on this site: no affiliate links, no referral codes, no tracking, and no sharing of anyone's information with any provider.")}
 <div class="prose">
 <h2>The rule, in one paragraph</h2>
 <p>A referral is made only when it is genuinely relevant to the person asking, the relationship behind it is disclosed in plain language at the moment of the referral, and the person consents first. Personal information is never shared automatically, never sold, and never sent anywhere because a form was filled in for another purpose.</p>
 <h2>What that means in practice</h2>
 <p><b>Relevant, or not at all.</b> A referral answers the need in front of us — a program, a service, a next step. It is never a slot to fill or a partner to feed.</p>
 <p><b>Disclosed, every time.</b> If this community could ever receive money, credit or any other benefit from a referral, that fact is stated on the referral itself, before anyone acts on it. An undisclosed benefit makes the referral a breach of this policy, full stop.</p>
 <p><b>Consent first, per referral.</b> Passing someone's name, contact details or situation to a provider needs that person's explicit consent for that specific referral. Consent to join the community is not consent to be referred. Consent given once is not consent forever, and it can be withdrawn.</p>
 <p><b>No automatic sharing.</b> Nothing a member posts, asks or saves is used to source clients for anyone. Private family-door and caregiver content is never mined for referrals — the moment families suspect a door exists to feed providers, both doors die.</p>
 <p><b>Safety outranks placement.</b> Paid placement never changes the order of unpaid results, never buys a “verified” label, and never appears in crisis routes. No payment of any kind touches the placement of a vulnerable person without explicit legal advice first.</p>
 <p><b>Providers are verified the directory way.</b> Confirmed against an official source or directly with the provider, dated, re-verified on a schedule, and labelled verified, self-reported or sponsored — the same labels as the <a href="directory.html">directory</a>.</p>
 <h2>What exists today</h2>
 <p>Links to official programs (the <a href="navigator.html">navigator</a>) and official doors (the <a href="directory.html">directory</a>) are information, not referrals: nobody pays for them, nobody is tracked through them, and no personal information travels with them. If a true referral service is ever proposed, it needs its own owner review, legal advice, and a change to this page — published before the service starts, not after.</p>
 <h2>Questions or a problem?</h2>
 <p>If you believe a referral broke this policy, <a href="reports.html">report it here</a>. The policy itself is part of the community's <a href="terms.html">Terms &amp; Community Rules</a> at launch.</p>
 </div>
</section>''', door="public"))

# ---- operator resources & integrations ----
write("operator-resources.html", page("Resources & integrations", "opres", f'''
<section class="surface sheet">
 {shead("Resources &amp; integrations","What an operator actually has here today, what is honestly planned, and what is not coming. Nothing on this page is for sale, and nothing here touches a client record.")}
 <p class="sectlabel">Exists today</p>
 {''.join(f'<a class="row" href="{h}"><span class="nic {c}" style="width:44px;height:44px;border-radius:12px;display:grid;place-items:center">{ic(i)}</span><span class="grow"><b class="t">{t}</b><p>{d}</p></span><span class="chev">{ic("chev")}</span></a>' for i,c,t,d,h in [
  ("book","pink","Lessons, with sources and limits printed in them","Month-end, QAM and the daily log, Serious Occurrence clocks — written from the paperwork as it actually works.","education.html"),
  ("folder","blue","Blank tools that download","Chase list, clock map, training-expiry tracker, inspection checklist, documentation self-check. Blank by design.","resources.html"),
  ("users","vio","The screened operator room — the design","Spaces for systems, counts and hours, reviewed before anything appears — a labelled simulation today. The real room opens only when 25 verified founding operators are committed.","spaces.html"),
  ("brief","dark","Services, stated plainly","The triage call is capped and free; the diagnostic is not on sale yet.","services.html"),
  ("brief","amber","The job board — as an employer","Founding employers first. Vetting stays the employer's duty; the board does not certify workers.","jobs.html")])}
 <p class="sectlabel">CareDocs — the honest position</p>
 <div class="row"><span class="nic coral" style="width:44px;height:44px;border-radius:12px;display:grid;place-items:center">{ic("shield")}</span>
 <span class="grow"><b class="t">CareDocs cannot hold client records today</b>
 <p>Its data flow, PIN-only sign-in and unproven hosting, backups and retention were reviewed and found short of that use. So: no pilot deposit is invited, no records pilot is sold, and the community never becomes a workaround for client data. A records pilot would need functionality, hosting, access controls, backups and an independent security review verified for that use — plus contract, privacy, insurance and funder gates. That hardening is its own scoped project, never hidden inside a pilot price.</p></span><span class="tag ex">Gated</span></div>
 <p class="sectlabel">Planned — ideas under evaluation, none built, none promised</p>
 {listrows([
  "<b>Calendar exports of your own deadlines</b> — the clock map's dates, out to the calendar your team already uses. Your dates, your file; no client information involved.",
  "<b>Spreadsheet round-trips for the blank tools</b> — fill the chase list or expiry tracker in the tool you have, bring it back without retyping. Blank-structure only.",
  "<b>A digest of your own door's activity</b> — replies and session reminders, per-type opt-in, never bundled with screening.",
  "Each of these ships only if it survives the same gates as everything else: useful to a real operator, safe by design, and honest about what it does not do."])}
 <p class="sectlabel">Not coming</p>
 {listrows([
  "No client records in the community, the tools or any integration — not now, not as a “temporary” upload.",
  "No software that files, signs or decides anything for an operator. Determinations stay with operators, funders, clinicians and lawyers.",
  "No selling to families, and no access to family-door content, demand or posts — in any integration, ever."],
  icon="shield", cls="coral")}
</section>'''))
print("V11 pages added")

# ================= V12: regional resource pages =================
# Every link below was verified live at its official source on 2026-12-21 and is
# recorded in content/00-source-register.md (V12 section). No private providers.
REGION_PHOTOS={
 "region-toronto.html": ("snow-walk.jpg","A person in a yellow jacket walking a snowy Toronto sidewalk in winter"),
 "region-ottawa.html": ("ottawa-street.jpg","A busy downtown Ottawa street with pedestrians crossing"),
 "region-hamilton-niagara.html": ("hamilton-street.jpg","A residential street in Hamilton, Ontario"),
 "region-waterloo-wellington.html": ("winter-couple.jpg","An older couple walking together on a wet Toronto sidewalk"),
 "region-london-middlesex.html": ("main-street.jpg","Storefronts along King Street in London, Ontario"),
 "region-york-durham-peel.html": ("snow-shovel.jpg","A man clearing snow with a snowblower outside a Toronto-area home at dusk"),
}
def region_page(fname, rname, intro, groups, photo=None, checked="2026-12-21", twin=None):
    photo = photo or REGION_PHOTOS.get(fname)
    def _slug(s): return re.sub(r'[^a-z0-9]+','-', s.lower().replace("&amp;","and")).strip('-')
    toc="".join(f'<a class="fchip" href="#{_slug(g[0])}">{g[0]}</a>' for g in groups)
    secs=f'<nav class="filterbar" aria-label="On this page" style="flex-wrap:wrap">{toc}</nav>'
    for gtitle, rows in groups:
        secs+=f'<section class="surface sheet" style="margin-top:14px" id="{_slug(gtitle)}">\n <p class="sectlabel">{gtitle}</p>\n'
        for row in rows:
            label, desc, url, src = row[:4]
            rchk = row[4] if len(row)>4 else checked
            secs+=f' <div class="row"><span class="grow"><b class="t">{label}</b><p>{desc}</p><p class="note" style="margin-top:4px">Checked {rchk} · {src}</p></span><span style="flex:none"><a class="btn grey" href="{url}" rel="noopener">Official page</a></span></div>\n'
        secs+='</section>\n'
    body=(shead(rname+" — local doors for seniors &amp; caregivers", intro,
                '<a href="aging.html">Aging in place</a> › <a href="aging.html#regions">Local doors, by region</a>')
      + ''
      + secs
      + f'''<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">What this page is — and is not</p>
 <div class="pad" style="padding:2px 22px 18px"><p style="font-size:14.5px;color:#2a2a27">Every link on this page goes to an official government, health-system or municipal page — or to 211 and the regional healthline, the designated community-service directories — each checked on {checked}. This page lists no private providers and takes no referrals. For one-to-one help finding local services, call <b>211</b> — free, confidential, 24 hours a day. Money and benefits live in the <a href="navigator.html" style="color:var(--vio-d);font-weight:750">funding &amp; service navigator</a>; verified local listings, when they exist, will live in the <a href="directory.html" style="color:var(--vio-d);font-weight:750">directory</a>.</p></div>
 <div class="pad" style="padding:0 22px 18px">{crisis_block(compact=True)}</div>
</section>''')
    write(fname, page(rname, "aging", body, door="public", twin=twin))

SALC_ROW=("Find a Seniors Active Living Centre near you",
 "Ontario's official locator for Seniors Active Living Centres — more than 300 centres across the province, running 400+ social, wellness, learning and recreation programs for older adults, many free or low-cost.",
 "https://www.ontario.ca/SeniorsCentre","Ontario · Ministry for Seniors and Accessibility")

region_page("region-toronto.html","Toronto",
 "Toronto's seniors and caregivers use the same provincial doors as everyone in Ontario — but the local branches, helpline and transit have Toronto names and numbers. Here they are, each on its official page.",
 [("Care and help at home",[
   ("Ontario Health atHome — Toronto Central",
    "The single door for home and community care assessment in Toronto: nursing and personal support at home, respite, and placement coordination. Toronto's local branch is Toronto Central. Call 310-2222 (no area code) or 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/toronto-central/","Ontario Health atHome"),
   ("Toronto Seniors Helpline — 416-217-2077",
    "Toronto's own phone line for seniors: information and referral, community support services, and crisis help for seniors who are isolated or at risk. Run by WoodGreen Community Services and funded by the City of Toronto. The City's Seniors Services hub — health and home care, housing, recreation, caregiver supports, elder abuse — is the page to start from.",
    "https://www.toronto.ca/community-people/children-parenting/seniors-services/","City of Toronto"),
   ("211 Central — Toronto's regional 211",
    "Search or call 2-1-1 for community, social, health and government services across Toronto — free, confidential, 24 hours a day, in 150+ languages. Toronto's regional 211 is 211 Central, run by Findhelp Information Services; it also serves Peel, York and Durham.",
    "https://211central.ca/","211 Central"),
   ("thehealthline.ca — Toronto",
    "The Toronto healthline: a searchable directory of health and community services — clinics, support groups, home care, mental health and more — maintained for this region.",
    "https://www.torontohealthline.ca/","thehealthline.ca"),
   SALC_ROW]),
  ("Getting around",[
   ("TTC Wheel-Trans",
    "Toronto's door-to-door accessible transit for people whose disability prevents them from using conventional transit for all or part of a trip. Apply on the TTC's Wheel-Trans pages; booking line 416-393-4222.",
    "https://www.ttc.ca/wheel-trans","Toronto Transit Commission")]),
  ("Housing",[
   ("Toronto Seniors Housing Corporation (TSHC)",
    "The City of Toronto's own seniors' landlord — a City-owned corporation, not a care service: it provides subsidized rental housing in a state of good repair for approximately 14,000 low- and moderate-income senior households in 83 senior-designated buildings, and supports ageing in place through an integrated service model. The City of Toronto is its sole shareholder; operations are funded in part through the City's Housing Secretariat as Service Manager under the Housing Services Act, 2011.",
    "https://www.toronto.ca/city-government/accountability-operations-customer-service/city-administration/city-managers-office/agencies-corporations/corporations/toronto-seniors-housing-corporation/","City of Toronto","2026-12-22")]),
  ("Money, locally",[
   ("Toronto property tax, water &amp; solid waste relief",
    "The City of Toronto's relief programs for low-income seniors and people with disabilities — property tax increase cancellation or deferral, and water and solid waste rebates — are listed with the other municipal programs in the navigator.",
    "navigator.html","This site · funding &amp; service navigator")])], twin="fr-region-toronto.html")

region_page("region-ottawa.html","Ottawa",
 "Ottawa's care system runs through the Champlain branch of Ontario Health atHome, and the City runs one of the province's fuller older-adult programs — including real property tax deferrals. Ottawa's city services are offered in English and French.",
 [("Care and help at home",[
   ("Ontario Health atHome — Champlain (Ottawa)",
    "The single door for home and community care assessment in Ottawa: nursing and personal support at home, respite, and placement coordination. Ottawa's local branch is Champlain. Call 310-2222 (no area code) or 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/champlain/","Ontario Health atHome"),
   ("City of Ottawa — Older adults",
    "The City's hub for older adults: seniors centres and programming, community supports — and the City's property tax deferral programs for low-income seniors and people with disabilities (a full deferral and a partial deferral, each with its own rules).",
    "https://ottawa.ca/en/family-and-social-services/older-adults","City of Ottawa"),
   ("City of Ottawa — its four long-term care homes",
    "The City itself operates four long-term care homes, all accredited by Accreditation Canada: Carleton Lodge (161 licensed beds), Centre d'accueil Champlain (160) — the City's francophone home — Garry J. Armstrong (180) and Peter D. Clark (216). Every home has registered nurses, registered practical nurses and personal support workers on duty 24 hours a day, with meals including special diets, laundry and housekeeping, social work, recreation, physiotherapy and palliative and end-of-life care; hairdressing, audiology, optometry, foot care and dental care cost extra. Carleton Lodge and Centre d'accueil Champlain also run Adult Day Programs for seniors with dementia or other barriers — a break for caregivers as well. Admission to any long-term care home runs through Ontario Health atHome (1-833-515-1234).",
    "https://ottawa.ca/en/family-and-social-services/housing-and-homelessness/long-term-care/care-and-services","City of Ottawa","2026-12-22"),
   ("211 — Ottawa is served by 211 Ontario",
    "Call 2-1-1 or search 211 Ontario for community, social, health and government services in Ottawa — free, confidential, 24 hours a day, in 150+ languages. Ottawa is one of the regions 211 Ontario serves directly.",
    "https://on.211.ca/","211 Ontario"),
   ("thehealthline.ca — Champlain",
    "The Champlain healthline: a searchable directory of health and community services for Ottawa and the Champlain region — clinics, support groups, home care, mental health and more.",
    "https://www.champlainhealthline.ca/","thehealthline.ca"),
   SALC_ROW]),
  ("Getting around",[
   ("OC Transpo Para Transpo",
    "Ottawa's door-to-door accessible transit for people whose disability prevents them from using conventional transit. Para Transpo also runs a rural service for Ottawa's rural areas. Apply and book through OC Transpo; 613-560-5000.",
    "https://www.octranspo.com/en/para-transpo","OC Transpo")]),
  ("Money, locally",[
   ("Ottawa property tax deferrals — in the navigator",
    "Ottawa's full and partial property tax deferral programs for low-income seniors and people with disabilities are listed, with the City's other municipal relief, in the navigator.",
    "navigator.html","This site · funding &amp; service navigator")])], twin="fr-region-ottawa.html")

region_page("region-hamilton-niagara.html","Hamilton–Niagara",
 "Hamilton and Niagara share one Ontario Health atHome branch — Hamilton Niagara Haldimand Brant — but their city services, transit and seniors programs are separate. Both halves are here, labelled.",
 [("Care and help at home",[
   ("Ontario Health atHome — Hamilton Niagara Haldimand Brant",
    "The single door for home and community care assessment across Hamilton, Niagara, Haldimand and Brant: nursing and personal support at home, respite, and placement coordination. Call 310-2222 (no area code) or 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/hamilton-niagara-haldimand-brant/","Ontario Health atHome"),
   ("City of Hamilton — Adults 55+ services",
    "Hamilton's seniors hub: health and well-being, housing, getting around, safety (including the Snow Angels volunteer snow-clearing program for low-income seniors) and financial supports — plus the Red Book, Hamilton's directory of community services.",
    "https://www.hamilton.ca/people-programs/adults-55-services","City of Hamilton"),
   ("Niagara Region — Seniors and long-term care",
    "Niagara Region's seniors pages: adult day programs, community outreach, exercise and wellness programs, and the Respite Companion Program — plus the Region's long-term care homes and assisted living.",
    "https://www.niagararegion.ca/health-and-family/seniors-and-long-term-care/","Niagara Region"),
   ("City of St. Catharines — Accessibility",
    "St. Catharines' accessibility hub, including how to reach Niagara's specialized transit services and the assistance programs available to residents with disabilities.",
    "https://www.stcatharines.ca/Accessibility","City of St. Catharines"),
   ("211 Ontario — Hamilton &amp; Niagara partners",
    "Call 2-1-1 or search 211 Ontario — in Hamilton the regional partner is Information Hamilton; in Niagara, Community Services of Niagara West. Free, confidential, 24 hours a day.",
    "https://on.211.ca/","211 Ontario"),
   ("thehealthline.ca — Hamilton Niagara Haldimand Brant",
    "The HNHB healthline: a searchable directory of health and community services across Hamilton, Niagara, Haldimand and Brant.",
    "https://www.hnhbhealthline.ca/","thehealthline.ca"),
   SALC_ROW]),
  ("Getting around",[
   ("DARTS — Hamilton",
    "Hamilton's door-to-door accessible transit for residents with disabilities, run through HSR's Accessible Transportation Services. ATS line 905-529-1212; bookings and the late-vehicle line 905-529-1717.",
    "https://www.hamilton.ca/home-neighbourhood/hsr/accessible-transit/darts","City of Hamilton"),
   ("Niagara Transit — Specialized Transit application",
    "Niagara's regional door-to-door specialized transit, run by Niagara Transit, for people whose disability prevents them from using conventional transit. Eligibility is decided case by case on functional ability; Part 2 of the application is completed by a health care provider. Help line 1-833-678-5463.",
    "https://forms.nrtransit.ca/Specialized-Transit-Application","Niagara Region Transit")]),
  ("Money, locally",[
   ("Hamilton Tax Assistance Program — in the navigator",
    "Hamilton's property tax rebate, utility rebate and interest-free increase deferral for low-income seniors and people with disabilities are listed, with the other municipal programs, in the navigator.",
    "navigator.html","This site · funding &amp; service navigator"),
   ("Niagara Region tax increase deferral — in the navigator",
    "Niagara Region's deferral of annual property tax increases for low-income seniors receiving GIS and people with disabilities receiving ODSP is listed in the navigator too — applications go through your local city or town tax office.",
    "navigator.html","This site · funding &amp; service navigator")])])
print("V12 regional pages part 1 added")

region_page("region-waterloo-wellington.html","Waterloo–Wellington",
 "Waterloo Region and Wellington County (including Guelph) share one Ontario Health atHome branch — but their transit systems and city tax programs are separate, and one honest difference matters: Kitchener and Guelph each run a tax deferral, of different shapes. Both are stated plainly below.",
 [("Care and help at home",[
   ("Ontario Health atHome — Waterloo Wellington",
    "The single door for home and community care assessment across Waterloo Region, Guelph and Wellington County: nursing and personal support at home, respite, and placement coordination. Call 310-2222 (no area code) or 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/waterloo-wellington/","Ontario Health atHome"),
   ("211 Ontario — Waterloo–Wellington partner",
    "Call 2-1-1 or search 211 Ontario for community, social, health and government services in Waterloo Region and Wellington County — the regional partner is CMHA Waterloo Wellington. Free, confidential, 24 hours a day.",
    "https://on.211.ca/","211 Ontario"),
   ("thehealthline.ca — Waterloo Wellington",
    "The WW healthline: a searchable directory of health and community services across Waterloo Region, Guelph and Wellington County.",
    "https://www.wwhealthline.ca/","thehealthline.ca"),
   SALC_ROW,
   ("Sunnyside Home Long Term Care — Region of Waterloo",
    "The Region of Waterloo's own long-term care home: fully accredited, owned and operated by the Region, with 263 residents on a campus of services for older adults at 247 Franklin St North in Kitchener's Stanley Park area. Nursing and personal care, medical services, recreation, physio and occupational therapy, dietetics, laundry, social work and housekeeping are included; haircuts, phone/cable/internet, foot care, massage therapy and outings cost extra. Tours: call 519-893-8494, ext. 6360. Admission to any long-term care home runs through Ontario Health atHome (1-833-515-1234), and room rates are set by the province.",
    "https://www.regionofwaterloo.ca/sunnysidehome","Region of Waterloo","2026-12-22"),
   ("Community Alzheimer Program — day programs and overnight stays",
    "The Region's dementia day programs in Kitchener (247 Franklin St. N.), Cambridge (150 Main St.) and Waterloo (420 Kingscourt Dr.) cost $21.00 per day, with subsidies for those who qualify; the Overnight Stay Program at the Kitchener site costs $46.60 per night. Apply through Ontario Health atHome at 519-748-2222 — figures confirmed on the Region's own dementia programs page on 2026-12-22.",
    "https://www.regionofwaterloo.ca/programs-and-services/seniors-and-long-term-care/community-programs-for-older-adults/dementia-programs-and-services/","Region of Waterloo","2026-12-22")]),
  ("Getting around",[
   ("GRT MobilityPLUS — Waterloo Region",
    "Grand River Transit's door-to-door specialized transit for people whose disability prevents them from using conventional transit, across Cambridge, Kitchener and Waterloo, with township services beyond. Registered riders book in advance at 519-744-2241.",
    "https://www.grt.ca/mobilityplus/","Grand River Transit"),
   ("Guelph Transit — Mobility Services",
    "Guelph's door-to-door accessible transit for people who cannot use conventional transit for all or part of a trip. Eligibility can be unconditional, conditional or temporary, and a health care professional certifies part of the application. 519-822-1811 ext. 2801.",
    "https://guelph.ca/living/getting-around/bus/mobility-service/eligibility-and-application/","City of Guelph")]),
  ("Money, locally",[
   ("City of Kitchener — tax adjustments, rebates and deferrals",
    "Kitchener's page covers the seniors and disability property tax deferral — for residents receiving the Guaranteed Income Supplement, or disability support through ODSP, under the Region of Waterloo policy. Apply by November 1 each year. The same page covers the Ontario Senior Homeowners' Property Tax Grant.",
    "https://www.kitchener.ca/taxes-utilities-and-finance/property-taxes/tax-adjustments-rebates-and-deferrals","City of Kitchener"),
   ("City of Guelph — deferral of taxes (application form)",
    "Guelph's deferral is the Municipal Act program: it defers an assessment-driven tax increase of $200 or more for homeowners who are 65 or older on GIS or GAINS, or receiving ODSP — a lien forms, and you apply every year by December 31. It is an increase deferral, not a full deferral; the provincial grant and Trillium credit in the navigator are the other Guelph routes.",
    "https://guelph.ca/wp-content/uploads/tax-deferral_low-income_application.pdf","City of Guelph")])])

region_page("region-london-middlesex.html","London–Middlesex",
 "London and Middlesex County sit in Ontario Health atHome's South West branch. London also runs its own seniors' institutions — including the Dearness Home — and its property-tax rules are narrower than Ottawa's or Hamilton's; this page says so plainly rather than dressing them up.",
 [("Care and help at home",[
   ("Ontario Health atHome — South West",
    "The single door for home and community care assessment in London and Middlesex County: nursing and personal support at home, respite, and placement coordination. Call 310-2222 (no area code) or 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/south-west/","Ontario Health atHome"),
   ("City of London — Older adults and seniors",
    "The City's older-adult services, including the Dearness Home — the City's own 243-bed long-term care home with an Adult Day Program and Wellness Centre, and a Homemaking Program for low-income older adults — and the Seniors' Satellites across the city.",
    "https://www.london.ca/residents/Seniors/Pages/default.aspx","City of London"),
   ("Kiwanis Seniors' Community Centre",
    "The City's seniors' community centre at 78 Riverside Drive — programs, activities and a gathering place for Londoners 55+, with a sister centre on Hamilton Road.",
    "https://london.ca/living-london/parks-facilities/community-centres/kiwanis-seniors-community-centre","City of London"),
   ("211 Ontario — London &amp; Middlesex partner",
    "Call 2-1-1 or search 211 Ontario — the regional partner is United Way Elgin Middlesex. 211 also holds Middlesex County's local services, including Strathroy-Caradoc's accessible transit (519-245-1105 ext. 290). Free, confidential, 24 hours a day.",
    "https://on.211.ca/","211 Ontario"),
   ("thehealthline.ca — South West",
    "The Southwest healthline: a searchable directory of health and community services across London, Middlesex and the South West region.",
    "https://www.southwesthealthline.ca/","thehealthline.ca"),
   SALC_ROW]),
  ("Getting around",[
   ("London Transit — Specialized Transit",
    "London's shared-ride, door-to-door transit for people whose disability regularly prevents them from using conventional transit. Part of the application is completed by a health professional. Bookings 519-453-3444; customer service 519-451-1347.",
    "https://www.londontransit.ca/our-services/specialized-transit/","London Transit Commission")]),
  ("Money, locally",[
   ("City of London — Property taxes",
    "London's honest position: the City administers the Municipal Act deferral — low-income seniors on GIS or GAINS, and low-income people with disabilities on ODSP, can defer a tax increase of $200 or more — and Council decided in 2025 not to add a broader deferral program. There is no London full deferral; the provincial grant and Trillium credit in the navigator are the other routes.",
    "https://www.london.ca/city-hall/payments-taxes/property-taxes","City of London")])])

region_page("region-york-durham-peel.html","York–Durham–Peel",
 "Three regional municipalities, three transit systems — and, honestly, four Ontario Health atHome branches, because Mississauga answers to a different branch than Brampton does. This page names the split instead of pretending there is one door.",
 [("Care and help at home",[
   ("Ontario Health atHome — find your branch",
    "Home and community care assessment here splits four ways: Central (York Region), Central East (Durham), Central West (Brampton and Caledon) and Mississauga Halton (Mississauga). The official local-office finder routes you by postal code. Call 310-2222 (no area code) or 1-833-515-1234.",
    "https://ontariohealthathome.ca/find-my-local-office/","Ontario Health atHome"),
   ("211 Central — Peel, York &amp; Durham",
    "Search or call 2-1-1 — 211 Central, run by Findhelp Information Services, serves Peel, York and Durham as well as Toronto. Free, confidential, 24 hours a day, in 150+ languages.",
    "https://211central.ca/","211 Central"),
   ("York Region — Seniors services",
    "York Region's seniors services: adult day programs, the Ontario Seniors Dental Care Program route, healthy aging and fall prevention, and the Region's two long-term care homes.",
    "https://www.york.ca/health/seniors-services","York Region"),
   ("Durham Region — Long-term care and adult day programs",
    "Durham's four regional long-term care homes and three adult day programs (in Oshawa, Beaverton and Port Perry) — the adult day programs charge a daily fee of $23 including lunch, and applications run through Ontario Health atHome.",
    "https://www.durham.ca/living-here/long-term-care-and-adult-day-programs/","Region of Durham"),
   ("Region of Peel — Seniors",
    "Peel's seniors services: five regional long-term care centres, adult day services, and the Seniors Health and Wellness Village at Peel Manor, which adds an 8-bed overnight respite stay — a real break for caregivers.",
    "https://peelregion.ca/health/seniors","Region of Peel"),
   ("thehealthline.ca — Central (York &amp; Peel)",
    "The Central healthline: a searchable directory of health and community services for York Region and Peel.",
    "https://www.centralhealthline.ca/","thehealthline.ca"),
   ("thehealthline.ca — Central East (Durham)",
    "The Central East healthline: a searchable directory of health and community services for Durham Region (and Scarborough).",
    "https://www.centraleasthealthline.ca/","thehealthline.ca"),
   SALC_ROW]),
  ("Getting around",[
   ("YRT Mobility On-Request Paratransit — York",
    "York Region's door-to-door, shared-ride accessible transit for people with disabilities, including a Family of Services model that combines paratransit with conventional accessible transit where that works. Bookings 1-888-762-2950.",
    "https://www.yrt.ca/en/schedules-and-maps/mobility-on-request.aspx","York Region Transit"),
   ("DRT Specialized Services — Durham",
    "Durham Region Transit's specialized service, integrated with its On Demand service, for customers whose disability prevents them from using scheduled transit for all or part of a trip. Eligibility application required; bookings 1-866-247-0055 (press 1 for Specialized).",
    "https://www.durhamregiontransit.com/en/routes-and-schedules/on-demand-specialized.aspx","Durham Region Transit"),
   ("TransHelp — Peel",
    "Peel's door-to-door shared-ride accessible transit for people with disabilities in Brampton, Caledon and Mississauga. Eligibility rests on how a disability affects using conventional transit — not on its type, income or age. Apply online at no fee; 905-791-1015.",
    "https://www.peelregion.ca/transhelp","Region of Peel")]),
  ("Seniors centres &amp; city programs",[
   ("Whitby 55+ Recreation Centre",
    "Whitby's 55+ centre at 801 Brock Street South — nearly 3,000 members, drop-ins, classes and leagues. Membership is $22.86 plus HST a year and free at 90+. 905-668-1424.",
    "https://www.whitby.ca/community-and-people/55plus-programs-and-services/where-to-find-us/","Town of Whitby"),
   ("City of Brampton — Seniors",
    "Brampton's seniors hub — home to the free 65+ Annual Recreation Membership (fitness, swimming, skating and most programs at no cost to Brampton residents 65+), the City's Age Friendly Strategy, and its seniors supports.",
    "https://www.brampton.ca/seniors","City of Brampton")]),
  ("Money, locally",[
   ("Municipal tax relief across York, Durham &amp; Peel — in the navigator",
    "Five municipal programs are listed in the navigator, each with its official page: Mississauga's $601 rebate; Vaughan's $406 credit and its deferral; Brampton's $590 rebate; Markham's assistance and deferral programs; and Durham Region's reassessment deferral.",
    "navigator.html","This site · funding &amp; service navigator")])])
print("V12 regional pages part 2 added")

# ================= V15: regional round 2 =================
# Every link below was verified live at its official source on 2026-12-22 and
# is recorded in content/00-source-register.md (V15 regional section). No
# private providers. Exclusions are named in the register: no separate "211
# Northwest" (211 North, run by the Lakehead Social Planning Council, covers
# all of Northern Ontario); no United Way Thunder Bay 211 claim; no NHTG
# phone (none published on the program page); no Thunder Bay 55 Plus phone
# (none published on the city page read).
region_page("region-northern-ontario.html","Northern Ontario — Sudbury & Algoma",
 "Distance is the first fact of care in the North. Sudbury to Sault Ste. Marie is a long drive, and many communities are hours from the nearest specialist. Three of the doors below exist precisely because of that: a travel grant for medical trips, a single northern 211, and home-care offices spread across the region. Every service here is an official one. Where a route is by phone or by appointment only, the page says so.",
 [("Care and help at home",[
   ("Ontario Health atHome — North East",
    "The single door for home and community care assessment across the North East — Sudbury, Algoma, North Bay, Timmins and Parry Sound: nursing and personal support at home, respite, and long-term care placement coordination. Offices include Sudbury (40 Elm St, Suite 41-C) and Sault Ste. Marie; Parry Sound is by appointment only. Information and referral: 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/north-east/","Ontario Health atHome"),
   ("North East healthline",
    "The North East healthline: a searchable directory of health and community services across the North East — the same network the atHome page links to. Individual Ontario Health atHome locations across Sudbury, Sault Ste. Marie, Timmins, North Bay and smaller communities are listed there with their own numbers.",
    "https://www.northeasthealthline.ca/listservices.aspx?id=10121","North East healthline"),
   ("211 North — one number for the whole North",
    "Dial 2-1-1 anywhere in Northern Ontario: free, confidential, answered by real people 24/7, in 150+ languages. The North's 211 is 211 North, operated by the Lakehead Social Planning Council in Thunder Bay as the Northern Region partner — one service for Algoma, Sudbury, Manitoulin, Cochrane, Nipissing, Kenora and Rainy River alike. Northern Region office: 1-866-624-1729.",
    "https://www.211north.ca","211 Ontario North · Lakehead Social Planning Council"),
   ("Services in French — North East",
    "French is a working language of care in the North East, not an afterthought: the North East healthline's French-language services listing shows every Ontario Health atHome North East location — including Sudbury, Sault Ste. Marie, Timmins, Hearst and Kapuskasing — designated for the provision of French language services.",
    "https://www.northeasthealthline.ca/listFrenchServices.aspx?id=10121","North East healthline"),
   SALC_ROW]),
  ("Getting around",[
   ("GOVA Plus — Greater Sudbury",
    "Greater Sudbury's specialized transit for registered users, running every day of the year between 7 a.m. and midnight. Book by the GOVA Plus app, by email to booking@govaplus.ca, or by phone at 705-670-2300 (7 a.m.–9 p.m. for bookings). For outlying areas beyond conventional bus routes, GOVA Zone (formerly TransCab) connects riders to a local mobility hub — book at 705-805-1300.",
    "https://www.greatersudbury.ca/live/transit/gova-plus-specialized-transit/riding-gova-plus/booking-your-trip/","City of Greater Sudbury"),
   ("Parabus — Sault Ste. Marie",
    "Sault Ste. Marie's specialized, curb-to-curb transit for persons with physical disabilities and vision loss — including people who use a mobility device, receive hemodialysis, or cannot walk 175 metres. A health professional completes the application; processing takes about 5–10 days. Bookings up to two weeks ahead: 705-942-1404. Cash fare $3.50 each way, exact cash.",
    "https://saultstemarie.ca/live/transit/parabus-transit/","City of Sault Ste. Marie")]),
  ("Travel for care",[
   ("Northern Health Travel Grant",
    "Ontario's grant for northern residents who must travel long distances for specialized medical care that is not available locally. You must have travelled at least 100 km one-way to the nearest specialist or ministry-funded facility (in Ontario or Manitoba). Grants are paid at 41 cents per kilometre on the round-trip distance, plus an accommodation allowance for medically necessary nights — for service dates on or after December 1, 2024, from $175 for one night to $1,150 for eight or more. It partially covers costs — not meals or taxis — and you apply within 12 months of treatment. Algoma and Sudbury districts are both eligible.",
    "https://www.ontario.ca/page/northern-health-travel-grant-program","Ontario · Ministry of Health")]),
  ("City & community",[
   ("City of Greater Sudbury — Older Adult Services",
    "Sudbury's hub for older adults: staying active, community and social services (including community paramedicine, housing and transportation), long-term care and Pioneer Manor, accessibility, and how to get involved. City services are reached through 311.",
    "https://www.greatersudbury.ca/live/older-adult-services/","City of Greater Sudbury")])], photo=None, checked="2026-12-22", twin="fr-region-nord.html")

region_page("region-thunder-bay-northwest.html","Thunder Bay & the Northwest",
 "The Northwest is the most spread-out part of Ontario: one city, and communities scattered across a region larger than many provinces. Ontario Health atHome's North West offices outside Thunder Bay are by appointment only, and the travel grant below exists because specialist care often means a flight or a very long drive. What is here is what official sources actually offer — including help that works by phone, from anywhere.",
 [("Care and help at home",[
   ("Ontario Health atHome — North West",
    "The single door for home and community care assessment across the Northwest: nursing and personal support at home, respite, and long-term care placement coordination. The Thunder Bay office is at 961 Alloy Drive; Kenora, Dryden and Fort Frances are by appointment only. Information and referral: 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/north-west/","Ontario Health atHome"),
   ("North West healthline",
    "The North West healthline: a searchable directory of health and community services across Thunder Bay and the Northwest — the same network the atHome page links to.",
    "https://www.northwesthealthline.ca/listservices.aspx?id=10366","North West healthline"),
   ("211 North — the Northwest's 211 too",
    "There is no separate northwestern 211: the City of Thunder Bay's own services page states that the Lakehead Social Planning Council in Thunder Bay operates 211 North as one of Ontario's regional partners. Dial 2-1-1 — free, confidential, 24/7, in over 150 languages — or use 211north.ca, email or online chat. Northern Region toll-free: 1-866-624-1729.",
    "https://www.211north.ca","211 Ontario North · Lakehead Social Planning Council"),
   SALC_ROW]),
  ("Getting around",[
   ("Lift+ — Thunder Bay",
    "Thunder Bay's door-to-door paratransit for residents and visitors who, due to a disability, cannot use Thunder Bay Transit for all or part of a trip. You apply and are approved at one of three levels — unconditional, conditional, or temporary. Service runs Monday–Saturday 6 a.m.–midnight and Sundays and holidays 8 a.m.–10:30 p.m., booked up to seven days ahead — and the City stresses you do not need a smartphone or email address to book. Booking line: 807-345-0777; transit customer service 807-684-3744.",
    "https://www.thunderbay.ca/city-services/transit/liftplus-specialized-transit/","City of Thunder Bay")]),
  ("Travel for care",[
   ("Northern Health Travel Grant",
    "Thunder Bay district is one of the ten eligible districts for Ontario's travel grant for northern residents travelling long distances to specialized medical care not available locally: at least 100 km one-way to the nearest specialist or ministry-funded facility, paid at 41 cents per kilometre on the round-trip distance, plus an accommodation allowance for medically necessary nights ($175 for one night to $1,150 for eight or more, for service dates on or after December 1, 2024). It partially covers costs — not meals or taxis — and you apply within 12 months of treatment.",
    "https://www.ontario.ca/page/northern-health-travel-grant-program","Ontario · Ministry of Health")]),
  ("City & community",[
   ("Pioneer Ridge — City of Thunder Bay's long-term care home",
    "The City of Thunder Bay's own long-term care and senior services home: 150 long-term care beds, operated by the City with support from the Ministry of Health and Long Term Care, including Monarch Manor, a home area designed for residents with cognitive challenges, Alzheimer's disease and other dementias. Tours by appointment, Monday to Friday 8:30 a.m. to 4:30 p.m. — call (807) 684-3085; business office (807) 684-3910. Admission to any long-term care home runs through Ontario Health atHome (1-833-515-1234); care concerns go to the Long-Term Care Family Support and Action Line, 1-866-434-0144.",
    "https://www.thunderbay.ca/city-services/older-adults/pioneer-ridge-long-term-care-and-senior-services/","City of Thunder Bay","2026-12-22"),
   ("Thunder Bay 55 Plus Centre",
    "The City's centre for adults 55 and older: recreational programs, activities and services, with no membership fee required — everyone 55 plus is welcome. Open Monday–Thursday 8:30 a.m.–9 p.m., Friday to 4:30 p.m., Saturday 9 a.m.–3 p.m. and Sunday noon–5 p.m. (No phone number is published on the City page for the centre; reach the City through its main services pages.)",
    "https://www.thunderbay.ca/city-services/older-adults/thunder-bay-55-plus-centre/","City of Thunder Bay")])], photo=None, checked="2026-12-22")

region_page("region-eastern-ontario.html","Eastern Ontario — Kingston & Leeds–Grenville",
 "Kingston is the care hub of the South East — the hospital city for a wide rural catchment — with Brockville and the Leeds–Grenville towns down the St. Lawrence. Ontario Health atHome's South East branch covers all of it from offices in Kingston and Brockville, and a long-established seniors association runs hundreds of programs from The Seniors Centre in Kingston. Every link here is official, and each service is labelled for what it actually is.",
 [("Care and help at home",[
   ("Ontario Health atHome — South East",
    "The single door for home and community care assessment across Kingston, Frontenac, Lennox & Addington and Leeds–Grenville: nursing and personal support at home, respite, and long-term care placement coordination. Offices include Kingston (200-1471 John Counter Blvd.) and Brockville (555 California Ave., Unit 1). Information and referral: 1-833-515-1234; South East offices toll-free: 1-800-869-8828.",
    "https://ontariohealthathome.ca/region/south-east/","Ontario Health atHome"),
   ("South East healthline",
    "The South East healthline: a searchable directory of health and community services across Kingston, Brockville and the South East — hospitals, clinics, support groups, home care and more.",
    "https://www.southeasthealthline.ca/listservices.aspx?id=10078&region=SouthEast","South East healthline"),
   ("211 — Eastern Region",
    "Dial or text 2-1-1 for community, social, health and government services across the region — free, confidential, 24/7, in 150+ languages. The City of Kingston's own older adult services page points residents to 211 the same way. Eastern Region office: 613-761-9076, toll-free 1-877-761-9076.",
    "https://on.211.ca/about-us/regional-service-partners","211 Ontario"),
   ("City of Kingston — Older Adult Services",
    "Kingston's hub for older adults — in a city where about 21 per cent of residents are 65 or older: the Senior Property Tax Credit ($100 for older adults receiving the Guaranteed Income Supplement), a tax deferral program (defer up to $1,000), home help, the Snow Angels program, recreation, and community supports. City Hall: 613-546-0000.",
    "https://www.cityofkingston.ca/community-supports/older-adult-services/","City of Kingston"),
   ("Seniors Association Kingston Region",
    "A not-for-profit, charitable, volunteer-run organisation — not a city service — dedicated to keeping seniors active, involved, connected and supported, with more than 250 programs at The Seniors Centre, 56 Francis St, Kingston, for adults 50 and older. The City collaborates with the Association and lists its home-maintenance, shopping and cleaning help at 613-548-7810.",
    "https://www.southeasthealthline.ca/mobile/displayService.aspx?id=73949","Seniors Association Kingston Region · via South East healthline"),
   SALC_ROW]),
  ("Getting around",[
   ("Kingston Access Bus",
    "Kingston's specialized transit for persons whose disabilities impair their use of Kingston Transit — over 80,000 trips a year for more than 4,000 registered passengers. It is run by Kingston Access Bus Services, a charitable non-profit organisation funded by the City of Kingston — not operated by the City or by Kingston Transit. You qualify if you live in, or are visiting, Kingston and have a disability that prevents using conventional transit. 613-542-2512.",
    "https://www.kingstonaccessbus.net/","Kingston Access Bus Services"),
   ("Brockville Para Transit",
    "Brockville Transit's accessible para transit for eligible residents unable to use conventional transit due to a mobility or cognitive disability — across Brockville, and to St. Lawrence Lodge and Sherwood Park Manor. Registered passengers only (support persons and companions may ride along). Monday–Friday 7 a.m.–9 p.m., Saturday 9 a.m.–6 p.m.; no Sunday or holiday service. Part of the application is completed by a physician or medical professional, processed within 14 days. Applications: 613-341-2279.",
    "https://brockville.com/city-services/transit/","City of Brockville")])], photo=None, checked="2026-12-22")
print("V15 regional pages added")


# ================= V16: regional round 3 =================
# Every link below was verified live at its official source on 2026-12-22 and
# is recorded in content/00-source-register.md (V16 regional section).
# Exclusions are named in the register: no Windsor paratransit booking line
# (the City's special-services page publishes none); no 211 partner
# organisation names for the Southwest, Halton or Central East (211's own
# partners page publishes regional phone numbers without naming an operator
# for these areas); no Halton region-wide paratransit (four municipal
# services instead, each verified on its own page); no Barrie Specialized
# Transit booking line (not published on the page opened); no Haliburton
# paratransit (none verified); snippet-only items (Orillia OWLS, Haliburton
# SALC detail, Barrie deferral figures) are NOT published.
region_page("region-windsor-essex.html","Windsor–Essex",
 "Ontario's southwest corner. Home and community care here runs through Ontario Health atHome's Erie St. Clair branch — shared with Chatham-Kent and Sarnia-Lambton — while Essex County runs its own long-term care home and seniors programs, and the City of Windsor runs recreation and the tax programs. Each door is labelled for whose it actually is.",
 [("Care and help at home",[
   ("Ontario Health atHome — Erie St. Clair",
    "The single door for home and community care assessment in Windsor–Essex: nursing and personal support at home, respite, and long-term care placement coordination. The Windsor office is at 5415 Tecumseh Road East; the branch also lists offices in Chatham and Sarnia. Information and referral: 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/erie-st-clair/","Ontario Health atHome"),
   ("Erie St. Clair healthline",
    "The Erie St. Clair healthline: a searchable directory of health and community services across Windsor–Essex, Chatham-Kent and Sarnia-Lambton — the same network the atHome page links to.",
    "https://eriestclairhealthline.ca","Erie St. Clair healthline"),
   ("211 — the community services line",
    "Dial 2-1-1 anywhere in Windsor–Essex for community, social, health and government services — free, confidential, answered by real people 24 hours a day, in 150+ languages.",
    "https://on.211.ca/","211 Ontario"),
   ("County of Essex — health care and seniors",
    "The County's health care services page: the County operates Sun Parlor Home, its long-term care home in Leamington, and runs a Residential Services Homes Program that subsidizes low-income seniors in retirement and rest homes — plus seniors-at-risk and seniors' resources. The same page gives 310-2222 (no area code) as the home and community care route. County contact: 519-776-6441.",
    "https://www.countyofessex.ca/resident-services/health-care-services/","County of Essex"),
   ("City of Windsor — 60 Plus",
    "The City's recreation offer for older adults — fitness and aquatics memberships, culture and events — under its 60 Plus program. It is recreation, not a care service, and it is labelled that way here. Centralized Registration and Booking Centre: 519-255-1161.",
    "https://www.citywindsor.ca/residents/recreation/recreation-and-culture-facilities/60-plus","City of Windsor"),
   ("Huron Lodge — City of Windsor's long-term care home",
    "The City of Windsor's own long-term care home, at 1881 Cabana Road West: established in 1961, a 224-bed home with basic, semi-private and private accommodation, providing 24-hour nursing and personal care. General information: call 311, or (519) 253-6060. To live at Huron Lodge or any other long-term care home, you must first be assessed by Ontario Health atHome (1-833-515-1234), which authorizes all admissions.",
    "https://www.citywindsor.ca/city-hall/city-departments/human-and-health-services/long-term-care","City of Windsor","2026-12-22"),
   SALC_ROW]),
  ("Getting around",[
   ("Transit Windsor — specialized transit",
    "Transit Windsor's own page states that its specialized transit service encompasses a range of service delivery options for citizens of Windsor — and publishes no separate booking line or eligibility page on the page we checked. For detailed Transit Windsor inquiries, the City publishes 519-944-4111. We print what the City publishes, not a booking number from anywhere else.",
    "https://www.citywindsor.ca/residents/transit-windsor/special-services","City of Windsor · Transit Windsor")]),
  ("Money, locally",[
   ("Windsor tax deferral — in the navigator",
    "Windsor's deferral of the annual tax increase for low-income seniors on GIS and people with disabilities on ODSP is listed, with the other municipal programs, in the navigator.",
    "navigator.html","This site · funding &amp; service navigator")])], photo=None, checked="2026-12-22")

region_page("region-halton.html","Halton",
 "Halton is two care geographies wearing one name, and this page says so up front: Milton, Oakville and Halton Hills belong to Ontario Health atHome's Mississauga Halton branch, while Burlington belongs to Hamilton Niagara Haldimand Brant. The Region itself runs the older-adult programs and a genuinely full tax deferral — and there is no region-wide paratransit, only four municipal services, each listed under its own town.",
 [("Care and help at home",[
   ("Ontario Health atHome — Mississauga Halton (Milton, Oakville, Halton Hills)",
    "The single door for home and community care assessment in Milton, Oakville and Halton Hills: nursing and personal support at home, respite, and long-term care placement coordination. The Milton office is at 611 Holly Avenue, Unit 203; the branch also lists Mississauga and Etobicoke offices. Information and referral: 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/mississauga-halton/","Ontario Health atHome"),
   ("Ontario Health atHome — Hamilton Niagara Haldimand Brant (Burlington)",
    "Burlington's branch is HNHB, not Mississauga Halton: home and community care assessment, respite, and long-term care placement coordination. The Burlington office is at 440 Elizabeth Street, 4th floor. Information and referral: 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/hamilton-niagara-haldimand-brant/","Ontario Health atHome"),
   ("Mississauga Halton healthline",
    "The Mississauga Halton healthline: a searchable directory of health and community services for Milton, Oakville and Halton Hills.",
    "https://mississaugahaltonhealthline.ca","Mississauga Halton healthline"),
   ("Hamilton Niagara Haldimand Brant healthline (Burlington)",
    "The Hamilton Niagara Haldimand Brant healthline: the searchable directory Burlington's atHome branch points to.",
    "https://www.hnhbhealthline.ca","HNHB healthline"),
   ("211 — the community services line",
    "Dial 2-1-1 anywhere in Halton for community, social, health and government services — free, confidential, answered by real people 24 hours a day, in 150+ languages.",
    "https://on.211.ca/","211 Ontario"),
   ("Halton Region — Older Adults",
    "The Region's hub: assisted living and supports for daily living, community programs, fall prevention, Meals on Wheels, its three long-term care homes, the older-adults property tax deferral, and a directory of resources. Reach the Region at 311, 905-825-6000 or 1-866-442-5866.",
    "https://www.halton.ca/for-residents/older-adults","Halton Region"),
   ("Halton Region — adult day programs",
    "Three accredited regional adult day programs for people with physical disabilities, frail health, Alzheimer's disease or related dementias — personal care help, lunch and refreshments included. Silver Creek Place, 235 Guelph St., Georgetown: Monday–Friday 8 a.m.–4:30 p.m., Saturday 9 a.m.–3:30 p.m. Milton Place and Friends Landing, 185 Ontario St., Milton: Monday–Friday 8 a.m.–4:30 p.m. The daily fee is $25.04 from February 1, 2026. Apply through the Central Registry at 905-281-4443 — and note the Region is plain that getting there is the participant's or caregiver's responsibility, though coordinators help link to transportation.",
    "https://www.halton.ca/For-Residents/Older-Adults/Community-Programs-Older-Adults","Halton Region"),
   ("Halton Region — long-term care homes",
    "The Region runs three accredited non-profit homes. Allendale in Milton has 200 beds, including a respite bed. Creek Way Village in Burlington has 144 beds, and Post Inn Village in Oakville has 228. All three provide 24-hour nursing and medical care, meals, and social and therapeutic programs. Admission runs through Ontario Health atHome (1-833-515-1234), as everywhere in Ontario.",
    "https://www.halton.ca/for-residents/older-adults/long-term-care-homes","Halton Region"),
   SALC_ROW]),
  ("Getting around — four municipal services, no regional one",[
   ("Burlington Specialized Transit",
    "Burlington Transit's book-in-advance, door-to-door service for customers who cannot use a conventional bus — to any location in Burlington, with connections to Oakville's care-A-van and Hamilton's DARTS. Book up to two weeks ahead: dispatch 905-639-5158 (Monday–Friday 8 a.m.–5 p.m.), after-hours 905-330-8695. Eligibility is unconditional, conditional or temporary, decided on an application a health professional helps complete — the same application serves Burlington, Milton and Oakville.",
    "https://www.burlington.ca/transit/specialized-transit/","City of Burlington · Burlington Transit"),
   ("Milton access+",
    "Milton's door-to-door shared-ride accessible transit for persons with disabilities, serving urban Milton, with connections to Halton Hills ActiVan and Peel TransHelp. Service runs Monday–Friday from 5:18 a.m., Saturday from 7 a.m. and Sunday from 7:30 a.m. Reservations: 905-875-5417 (Monday–Friday 8 a.m.–9 p.m., Saturday 8 a.m.–5:30 p.m.). One wrinkle, stated rather than smoothed over: the Town's page lists Sunday service hours and also says bookings are not taken on Sundays — confirm before counting on a Sunday trip. Eligibility rests on your ability to consistently use conventional transit, on the shared Burlington–Milton–Oakville application.",
    "https://www.milton.ca/parking-transportation/transit/schedules/milton-accessplus","Town of Milton"),
   ("Oakville care-A-van",
    "Oakville Transit's door-to-door shared-ride service for registered customers who cannot use conventional transit — attendants travel free, and trips are booked in advance under the service's published rules. Eligibility is decided on the shared Burlington–Milton–Oakville application, part of which a medical professional completes; applications are processed through Oakville Transit. Oakville's page publishes the service's rules rather than a booking line — start there.",
    "https://www.oakvilletransit.ca/accessibility/care-a-van/","Oakville Transit"),
   ("Halton Hills ActiVan",
    "The Town of Halton Hills' special transportation for seniors age 65 and older and persons with disabilities living in Halton Hills. Passengers must be registered. ActiVan connects with Milton access+ at the FirstOntario Arts Centre Milton. Information and registration: 905-702-6435.",
    "https://www.haltonhills.ca/live/transportation/transit/activan","Town of Halton Hills")]),
  ("Money, locally",[
   ("Halton full property tax deferral — in the navigator",
    "Halton Region's interest-free deferral of the whole annual tax bill for homeowners 65+ under its income line is listed, with the other municipal programs, in the navigator.",
    "navigator.html","This site · funding &amp; service navigator")])], photo=None, checked="2026-12-22")

region_page("region-simcoe-muskoka.html","Simcoe–Muskoka",
 "One Ontario Health atHome office in Barrie serves all of Simcoe County and Muskoka — that distance is the first fact of care here. The County of Simcoe runs a real seniors system of its own, Barrie runs 55+ centres and its own specialized transit, and Muskoka's transit offer is, honestly, a one-vehicle pilot around Gravenhurst. What is thin is labelled thin.",
 [("Care and help at home",[
   ("Ontario Health atHome — North Simcoe Muskoka",
    "The single door for home and community care assessment across Simcoe County and Muskoka: nursing and personal support at home, respite, and long-term care placement coordination. The only office the branch publishes is Barrie — 15 Sperling Drive, Suite 100. Information and referral: 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/north-simcoe-muskoka/","Ontario Health atHome"),
   ("North Simcoe Muskoka healthline",
    "The NSM healthline: a searchable directory of health and community services across Simcoe and Muskoka — the same network the atHome page links to.",
    "https://www.nsmhealthline.ca/","North Simcoe Muskoka healthline"),
   ("211 — the regional contact, as published",
    "Dial 2-1-1 anywhere in Simcoe–Muskoka — free, confidential, answered by real people 24 hours a day, in 150+ languages. Ontario 211's own partners page lists one regional contact for this area — Tel: 705-445-0641, toll-free 1-866-743-7818 — and does not publish a partner organisation's name for it. We print the numbers exactly as 211 publishes them.",
    "https://on.211.ca/about-us/regional-service-partners","211 Ontario"),
   ("County of Simcoe — Seniors Services",
    "The County's own seniors system: Adult Day Programs offering daytime respite, support and education for families and caregivers; four County long-term care homes — in Beeton, Collingwood, Orillia and Penetanguishene, 541 residents in all; and its seniors communities, Georgian Village in Penetanguishene, Simcoe Village in Beeton and Sunset Village in Collingwood. County contact: 705-735-6901 or 1-800-263-3199.",
    "https://simcoe.ca/residents/seniors/","County of Simcoe"),
   ("City of Barrie — 55+ centres",
    "Barrie's two 55+ centres — Allandale and Parkview — run recreation, education, fitness, events and workshops, Monday to Friday 9 a.m. to 4 p.m., with some weekend and evening programs. Membership runs from a $2.85 day pass to $53.80 plus HST a year. Seniors Centre Without Walls brings free virtual programs to any Barrie senior: 705-739-4220 ext. 5685. And the City states it plainly on the same page: seniors 65+ ride Barrie Transit free on Tuesdays and Thursdays.",
    "https://www.barrie.ca/community-recreation-environment/recreation-programs/seniors-55","City of Barrie"),
   ("District of Muskoka — long-term care",
    "The District owns and operates Muskoka's two long-term care homes: Fairvern in Huntsville and The Pines in Bracebridge — nursing and personal care, help with daily activities, meals, laundry and social programs. Admission runs through Ontario Health atHome (1-833-515-1234).",
    "https://www.muskoka.on.ca/seniors-long-term-care/long-term-care-page","District Municipality of Muskoka"),
   SALC_ROW]),
  ("Getting around",[
   ("Barrie Specialized Transit",
    "Barrie Transit's door-to-door, shared-ride accessible service for persons unable to use the conventional accessible system due to a disability — for medical appointments, school, shopping, visiting and social outings within Barrie city limits. Eligibility is unconditional, temporary or conditional; expect up to 60 minutes on the vehicle, with a 30-minute scheduling window. The City's page routes contact through Service Barrie: 705-726-4242.",
    "https://www.barrie.ca/services-payments/transportation-parking/barrie-transit/specialized-transit","City of Barrie · Barrie Transit"),
   ("Muskoka Demand-Responsive Transit — a pilot, labelled as one",
    "The District's demand-responsive transit is a Phase 1 test: one vehicle, curb-to-curb, covering the urban centre of Gravenhurst and a stretch of Highway 11 — it is not a Muskoka-wide service. Riders meeting the AODA definition of disability are eligible for its specialized service, and a support person rides free. Book 30 minutes to 30 days ahead: 705-645-2100 ext. 4419. No service on statutory holidays.",
    "https://www.muskoka.on.ca/DRT","District Municipality of Muskoka")]),
  ("Money, locally",[
   ("Barrie property tax rebate or deferral — the City's own short version",
    "Barrie's property taxes page states, in full, that property owners aged 65 or older, and anyone receiving ODSP benefits, may be eligible for a property tax rebate or deferral. The page we checked publishes no amounts, thresholds or deadlines — so this page doesn't invent any. The City page is the door; Service Barrie (705-726-4242) is the number on it.",
    "https://www.barrie.ca/services-payments/property-taxes","City of Barrie"),
   ("Muskoka tax relief — through your area municipality",
    "The District of Muskoka's property tax page says relief and rebate programs exist for property owners in special circumstances — its examples are low-income seniors, low-income people with disabilities and registered charities — and that the programs run through the area municipalities (Bracebridge, Georgian Bay, Gravenhurst, Huntsville, Lake of Bays, Muskoka Lakes), which is where bill questions go. No District-wide amount is published, and none is claimed here. District Finance: 705-645-2100 ext. 4228.",
    "https://www.muskoka.on.ca/council-administration/budgets-fees-taxes/property-taxes","District Municipality of Muskoka")])], photo=None, checked="2026-12-22")

region_page("region-peterborough-kawarthas.html","Peterborough–Kawarthas–Haliburton",
 "Three counties, one Ontario Health atHome branch — Central East — which, unusually, publishes small rural offices in Haliburton and Campbellford alongside Peterborough and Lindsay. Peterborough runs an age-friendly network and its own accessible van; Lindsay has LIMO; and past those two cities, no municipal paratransit was verified — this page says so rather than implying coverage that isn't there.",
 [("Care and help at home",[
   ("Ontario Health atHome — Central East",
    "The single door for home and community care assessment across Peterborough, Kawartha Lakes, Haliburton and Northumberland: nursing and personal support at home, respite, and long-term care placement coordination. Published offices include Peterborough (700 Clonsilla Avenue, Suite 202), Lindsay (370 Kent Street West, Unit 11), Haliburton (73 Victoria Street) and Campbellford, alongside Whitby and Scarborough. Information and referral: 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/central-east/","Ontario Health atHome"),
   ("Central East healthline",
    "The Central East healthline: a searchable directory of health and community services from Scarborough north to Algonquin Park — including Peterborough, Kawartha Lakes, Haliburton and Northumberland.",
    "https://www.centraleasthealthline.ca/aboutourregion.aspx","Central East healthline"),
   ("211 — the regional contact, as published",
    "Dial 2-1-1 anywhere in the region — free, confidential, answered by real people 24 hours a day, in 150+ languages. Ontario 211's own partners page lists one Central East regional contact — Tel: 705-445-0641, toll-free 1-866-743-7818 — and does not publish a partner organisation's name for it. We print the numbers exactly as 211 publishes them.",
    "https://on.211.ca/about-us/regional-service-partners","211 Ontario"),
   ("Age-friendly Peterborough",
    "Peterborough's seniors hub: Age-friendly Peterborough, a City-led network of people, organizations and local businesses working to make the community a great place to grow older — advising both City and County councils. Its focus areas are basic needs, staying mobile, building relationships, and learning and contributing. City Hall: 705-742-7777 or 1-855-738-3755; the Age-friendly Coordinator is at 705-748-8830 ext. 3836.",
    "https://www.peterborough.ca/aging","City of Peterborough"),
   ("Peterborough — basic needs for seniors",
    "The City's basic-needs page for seniors: the Interactive Senior Services Directory and the printed Seniors Information Guide, housing options, food routes including Meals on Wheels, and the numbers that matter — the Connect Clinic for residents without a doctor (705-761-4866, by intake appointment) and the Housing Resource Centre (705-743-2272).",
    "https://www.peterborough.ca/recreation-culture-social-services/seniors-services/basic-needs/","City of Peterborough"),
   ("City of Kawartha Lakes — Seniors",
    "The City's seniors hub: recreation programs, events and volunteering for seniors, Health Care Connect steps, and Victoria Manor, the City's own long-term care home in Lindsay. Registration for programs is online only — a real barrier worth knowing before you go. City contact: 705-324-9411 or 1-888-822-2225.",
    "https://www.kawarthalakes.ca/seniors/","City of Kawartha Lakes"),
   SALC_ROW]),
  ("Getting around",[
   ("Peterborough Accessible Van Service",
    "Peterborough Transit's door-to-door service for people who cannot take the regular buses due to a mobility impairment — City of Peterborough only, at regular transit fares. You must be registered and approved first, on an application signed by you and your health care professional. Bookings and applications: 705-745-5801. Reservation lines run Monday–Friday 9 a.m.–8:15 p.m., Saturday 9 a.m.–4 p.m., Sunday and holidays 9 a.m.–4 p.m.; service itself runs from early morning to late evening. Trips can be booked up to two weeks ahead.",
    "https://www.peterborough.ca/living-in-peterborough/transit/accessible-van-service","City of Peterborough · Peterborough Transit"),
   ("LIMO Specialized Transit — Lindsay",
    "The City of Kawartha Lakes' shared, door-to-door service for people with physical or functional disabilities who cannot use conventional transit — in Lindsay only. Approval comes first, on a two-part application (yours, and your health care professional's). Hours: Monday–Saturday 7 a.m.–10 p.m., Sunday 9 a.m.–4 p.m., no statutory holidays. A senior's single ride is $3.00; a senior monthly pass is $65.00. Transit contact: 705-324-3331.",
    "https://www.kawarthalakes.ca/property-environment/transportation-and-transit/accessible-and-specialized-transit","City of Kawartha Lakes"),
   ("Everywhere else in this region — stated plainly",
    "No municipal paratransit was verified for Haliburton County, Minden, Bobcaygeon or Fenelon Falls on the official pages checked for this page. That is a gap in the region, not a gap in this list: for rides in those communities, 2-1-1 is the route to whatever community transportation exists locally.",
    "https://on.211.ca/","211 Ontario")]),
  ("Money, locally",[
   ("Peterborough and Kawartha Lakes tax help — in the navigator",
    "Peterborough's $424 property tax assistance credit and Kawartha Lakes' rebate of up to $300 for low-income seniors and people with disabilities are listed, with the other municipal programs, in the navigator.",
    "navigator.html","This site · funding &amp; service navigator")])], photo=None, checked="2026-12-22")
print("V16 regional pages added")
# ================= V17: regional completion (5 regions) =================
region_page("region-grey-bruce-huron-perth.html","Grey–Bruce–Huron–Perth",
 "Four rural counties, and home care here runs through a branch of Ontario Health atHome that is headquartered in London. The local offices that matter for this region are in Owen Sound and Stratford, and the Stratford office is the one the branch itself names for Grey, Bruce, Huron and Perth. Each county runs its own long-term care homes, transit is a patchwork of small services that do not join up, and no municipal tax relief program was verified on an official page for this page, so there is no money section here.",
 [("Care and help at home",[
   ("Ontario Health atHome — South West",
    "The single door for home and community care assessment across Grey, Bruce, Huron and Perth: nursing and personal support at home, respite, and long-term care placement coordination. The branch lists an Owen Sound office at 1415 1st Avenue West, Suite 3009, and a Stratford office at 65 Lorne Avenue East, and its own referral form routes patients living in Grey, Bruce, Huron and Perth through Stratford. Information and referral: 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/south-west/","Ontario Health atHome"),
   ("South West healthline",
    "The South West healthline: a searchable directory of health and community services across the southwest, including Grey, Bruce, Huron and Perth. It is the directory the atHome South West page itself links to.",
    "https://www.southwesthealthline.ca","South West healthline"),
   ("211 — the community services line",
    "Dial 2-1-1 anywhere in Grey, Bruce, Huron or Perth for community, social, health and government services. The service is free and confidential, answered by real people 24 hours a day, in more than 150 languages. Ontario 211's own partners page does not publish a regional partner organisation or a separate regional number for the southwest, so none is named here.",
    "https://on.211.ca/","211 Ontario"),
   ("Grey County — long-term care",
    "Grey County operates three long-term care homes: Grey Gables in Markdale, Lee Manor in Owen Sound and Rockwood Terrace in Durham. The County's page describes 24-hour nursing and personal care, meals, and social and recreational programs, and the homes are accredited with exemplary standing through Accreditation Canada. Admission runs through Ontario Health atHome (1-833-515-1234), as everywhere in Ontario. Home contacts on the County page: Grey Gables 519-986-3010, Lee Manor 519-376-4420, Rockwood Terrace 519-369-6035.",
    "https://www.grey.ca/LTC","Grey County"),
   ("Bruce County — Senior Services and long-term care",
    "Bruce County's Senior Services page is a short hub. It links the County's long-term care, the Ontario Seniors Dental Care Program and 211, and it describes the County's Age-Friendly Community Initiative, which works with local stakeholders on quality of life for older adults. The County operates two long-term care homes, and they are listed in the next row.",
    "https://www.brucecounty.on.ca/senior-services","Bruce County"),
   ("Bruce County — its two long-term care homes",
    "Bruce County operates two municipal, not-for-profit long-term care homes. Brucelea Haven in Walkerton is a home for 144 residents, and Gateway Haven in Wiarton is home to 100 residents. Both were built in 2003, replacing older Homes for the Aged, and both provide nursing, recreation and leisure, dietary, housekeeping and laundry services. Admission runs through Ontario Health atHome (1-833-515-1234).",
    "https://www.brucecounty.on.ca/services/health-services/long-term-care","Bruce County"),
   ("Huronview Home for the Aged, Clinton — Huron County's home, on the provincial finder",
    "Huronview is a 120-bed long-term care home in Clinton, and the province's long-term care home finder lists its licensee as the Corporation of the County of Huron. The County's own homes-for-the-aged pages could not be opened in this check, so this row rests on the provincial finder and says so. Admission runs through Ontario Health atHome for the South West area (1-833-515-1234).",
    "https://www.ontario.ca/locations/longtermcare/homes/M541-huronview-home-for-the-aged/","Ontario · Long-Term Care Home Finder"),
   ("Spruce Lodge, Stratford — Perth County's municipal home",
    "Spruce Lodge is a municipal non-profit long-term care home in Stratford, owned in partnership by the County of Perth, the City of Stratford and the Town of St. Marys, whose councils appoint its board. Its own site says it serves upwards of 126 residents in seven smaller living areas of 16 to 21 people, with registered nursing staff on site 24 hours a day. Admission is assessed through Ontario Health atHome (1-833-515-1234).",
    "https://www.sprucelodge.on.ca/long-term-care","Spruce Lodge"),
   ("City of Stratford — Adult Recreation 55+",
    "Stratford's 55+ recreation runs through the Stratford Lakeside Active Adults Association at the Stratford Agriplex, 357 McCarthy Road. Activities are open to paid members aged 55 and older, and to people under 55 who are fully retired. The City's page puts the annual membership at $50 for the year running September 1, 2026 to August 31, 2027, with some activities carrying small extra fees. This is recreation, not a care service, and it is labelled that way here. Agriplex office: 519-271-4310.",
    "https://www.stratford.ca/play-here/recreation-programs/adult-recreation-55plus/","City of Stratford"),
   SALC_ROW]),
  ("Getting around",[
   ("Owen Sound Transit — mobility transit, as the City publishes it",
    "Owen Sound's city bus page covers its four conventional routes and states plainly that passes and trip tickets are valid on both conventional and mobility transit services, so a mobility service exists inside the City's system. The page publishes no separate mobility booking line or eligibility rules, and this page does not invent any. There is no conventional or mobility service on Sundays or statutory holidays. Transit Terminal, 1020 3rd Avenue East: 519-376-9139.",
    "https://www.owensound.ca/living-here/public-transit/city-bus-service/","City of Owen Sound"),
   ("Grey Transit Route — Grey County",
    "Grey County's own intercommunity bus service is smaller than it was. The County's page now lists two routes: Route 2 between Dundalk and Orangeville, and Route 5 between Owen Sound and Wiarton, at $5.00 for adults and $4.50 for seniors and students, with children five and under free. Seats are reserved in advance, online or by phone, and accessible rides are booked the same way at least two days ahead. Bookings and information, Monday to Friday 9 a.m. to 4 p.m.: 226-910-1001.",
    "https://www.grey.ca/GTR","Grey County"),
   ("Stratford Parallel Transit",
    "Stratford's shared-ride service for people who cannot use regular Stratford Transit buses because of a disability or mobility need. The lift-equipped vehicles pick up and drop off at accessible entrances inside the service area. Eligibility is at all times, temporary or conditional, decided on an application with a form completed by your health care professional, and there is no fee to apply. A support person rides free. The 2026 senior fare is $2.75 for a one-way trip. Parallel Transit office, 60 Corcoran Street: 519-271-4000.",
    "https://www.stratford.ca/live-here/transportation/parallel-transit","City of Stratford"),
   ("PC Connect — Perth County",
    "Perth County's intercommunity bus service, run with Stratford, St. Marys and North Perth. It provides transportation to Stratford, St. Marys, Kitchener-Waterloo and London, runs on weekdays and Saturdays, and connects with GO Transit. The County's page describes the service as affordable and accessible. Questions go to the operator's toll-free customer service line: 1-888-465-0783.",
    "https://www.perthcounty.ca/pcconnect","County of Perth"),
   ("Huron Shores Area Transit",
    "An intercommunity bus service launched in December 2020 and funded by its municipal and First Nation partners, including the Municipality of Bluewater and the Municipality of South Huron in Huron County. It serves Lambton Shores, South Huron, Bluewater, Plympton-Wyoming and Kettle and Stony Point First Nation, and links them with Sarnia, London and Goderich. The buses are fully accessible, support persons ride free, and the fares its own site lists are $6 for a local trip and $12 for a long-distance trip.",
    "https://huronshoresareatransit.ca/contact-us/about/","Huron Shores Area Transit"),
   ("Everywhere else in these four counties — stated plainly",
    "No municipal specialized transit was verified on an official page for Hanover, Walkerton, Goderich, Listowel or the smaller towns of these four counties. That is a gap in the region, not a gap in this list. For rides in those communities, 2-1-1 is the route to whatever community transportation exists locally.",
    "https://on.211.ca/","211 Ontario")])], photo=None, checked="2026-12-22")
region_page("region-chatham-kent-lambton.html","Chatham-Kent–Lambton",
 "Two communities that share one Ontario Health atHome branch, Erie St. Clair, with Windsor–Essex. Chatham-Kent runs its own 320-resident long-term care home and a seniors services division, the County of Lambton runs three homes of its own, and each city runs its own specialized transit under a different name. Sarnia's tax rebate page, checked for this page, publishes no seniors rebate at all, and the money section below says exactly that.",
 [("Care and help at home",[
   ("Ontario Health atHome — Erie St. Clair",
    "The single door for home and community care assessment in Chatham-Kent and Lambton County: nursing and personal support at home, respite, and long-term care placement coordination. The Chatham office is at 180 Riverview Drive, and the Sarnia office is at 1150 Pontiac Drive. Information and referral: 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/erie-st-clair/","Ontario Health atHome"),
   ("Erie St. Clair healthline",
    "The Erie St. Clair healthline: a searchable directory of health and community services across Chatham-Kent, Lambton County and Windsor–Essex. It is the directory the atHome Erie St. Clair page itself links to.",
    "https://eriestclairhealthline.ca","Erie St. Clair healthline"),
   ("211 — the community services line",
    "Dial 2-1-1 anywhere in Chatham-Kent or Lambton County for community, social, health and government services. The service is free and confidential, answered by real people 24 hours a day, in more than 150 languages. Ontario 211's own partners page does not publish a regional partner organisation or a separate regional number for the southwest, so none is named here.",
    "https://on.211.ca/","211 Ontario"),
   ("Riverview Gardens — Chatham-Kent's own long-term care home",
    "The Municipality of Chatham-Kent's non-profit long-term care home, at 519 King Street West in Chatham, beside the Thames River. The Municipality's page describes it as a home to 320 residents, and the same page names the Director of Seniors Services as the home's administrator, which is how Chatham-Kent runs seniors services and the home together. Home phone: 519-352-4823. Admission runs through Ontario Health atHome (1-833-515-1234), as everywhere in Ontario.",
    "https://www.chatham-kent.ca/community/rvg/Pages/Experience-Riverview-Gardens.aspx","Municipality of Chatham-Kent"),
   ("Chatham-Kent — Seniors",
    "The Municipality's seniors page. It describes Chatham-Kent as an age-friendly community, counts 11 adult activity centres across the municipality, and lists day-to-day supports for seniors, including transportation, home help and meals routes. The same page points to Riverview Gardens as the Municipality's own long-term care home and to the Erie St. Clair healthline for the full list of homes. Municipal contact on the page: 519-360-1998.",
    "https://www.chatham-kent.ca/livingck/livinginck/dailylife/Pages/Seniors.aspx","Municipality of Chatham-Kent"),
   ("County of Lambton — its three long-term care homes",
    "The County of Lambton runs three long-term care homes, each with its own site under the County's Lambton Cares pages: Lambton Meadowview Villa in Petrolia, Marshall Gowland Manor in Sarnia and North Lambton Lodge in Forest. The County's pages describe North Lambton Lodge as a non-profit, municipally owned and operated home, and Marshall Gowland Manor as providing long-term care to 126 people in Sarnia. Admission to all three runs through Ontario Health atHome (1-833-515-1234).",
    "https://www.lambtoncares.ca/long-term-care-homes/","County of Lambton · Lambton Cares"),
   ("Lambton Meadowview Villa, Petrolia",
    "The County of Lambton's long-term care home in Petrolia. Its own page says the Villa has provided long-term care services to the elders of Lambton County for over 60 years, in the town of Petrolia. The County's budget documents describe it as a County-operated home of 125 residents that also runs an adult day program on site. Admission runs through Ontario Health atHome (1-833-515-1234).",
    "https://www.lambtoncares.ca/long-term-care-homes/lambton-meadowview/","County of Lambton · Lambton Cares"),
   ("City of Sarnia — Strangway Community Centre",
    "Sarnia's older-adult centre, at 260 East Street North by Germain Park, open Monday to Friday 8:30 a.m. to 4:30 p.m. The City now opens its programs to adults aged 20 and older; a Strangway membership is sold to adults aged 50 and older, is not required to take part, and takes 15 to 50 per cent off program prices. Programs include exercise classes, art, music and language courses, day trips and daily drop-in activities. This is recreation, not a care service, and it is labelled that way here. Strangway Centre: 519-332-0656.",
    "https://www.sarnia.ca/play/the-strangway-centre/","City of Sarnia"),
   SALC_ROW]),
  ("Getting around",[
   ("Chatham Specialized Transit",
    "Chatham-Kent's specialized transit, for approved riders whose disability cannot be accommodated by the accessibility features on conventional transit. It provides curb-to-curb shared-ride trips, booked in advance, inside the Chatham urban limits only. Hours are Monday to Saturday 6:15 a.m. to 7:15 p.m. and Sunday 9 a.m. to 5 p.m. The application must be signed by the applicant and by a health care professional. Transit contact on the Municipality's page: 519-436-3233.",
    "https://www.chatham-kent.ca/transit/specialized/Pages/Chatham-Accessible.aspx","Municipality of Chatham-Kent"),
   ("Sarnia Care-A-Van",
    "Sarnia Transit's specialized service for Sarnia and Point Edward. It provides accessible door-to-door transportation in lift-equipped vehicles for people who are unable to use regular Sarnia Transit service because of a physical disability, and riders must be registered with Care-A-Van first. Booking requests can be made online through the passenger portal or by telephone. City contact: 519-332-0330.",
    "https://www.sarnia.ca/living-here/getting-around/sarnia-transit/care-a-van-3/","City of Sarnia · Sarnia Transit"),
   ("Sarnia Community Bus",
    "A single-loop Sarnia Transit route that connects popular destinations without transfers. The City's page says the route is available to everyone and is designed to accommodate seniors and people with mobility constraints. It runs Monday to Friday, every 60 minutes from 9:15 a.m. to 5:15 p.m., from designated Community Bus stops. City contact: 519-332-0330.",
    "https://www.sarnia.ca/living-here/getting-around/sarnia-transit/community-bus/","City of Sarnia · Sarnia Transit"),
   ("Huron Shores Area Transit",
    "An intercommunity bus service launched in December 2020 and funded by its municipal and First Nation partners, including the Town of Plympton-Wyoming in Lambton County. It serves Lambton Shores, South Huron, Bluewater, Plympton-Wyoming and Kettle and Stony Point First Nation, and links them with Sarnia, London and Goderich. The buses are fully accessible, support persons ride free, and the fares its own site lists are $6 for a local trip and $12 for a long-distance trip.",
    "https://huronshoresareatransit.ca/contact-us/about/","Huron Shores Area Transit"),
   ("Everywhere else in Chatham-Kent and Lambton — stated plainly",
    "Chatham's specialized service stops at the Chatham urban limits, and no municipal specialized transit was verified on an official page for Wallaceburg, Dresden, Petrolia or the smaller towns of either community. That is a gap in the region, not a gap in this list. For rides in those communities, 2-1-1 is the route to whatever community transportation exists locally.",
    "https://on.211.ca/","211 Ontario")]),
  ("Money, locally",[
   ("Sarnia tax rebates — what the City's page does and does not offer",
    "The City of Sarnia's Rebate Programs page, checked for this page, publishes two programs: a rebate for eligible charities and similar organizations, and a heritage property tax rebate. It publishes no rebate, deferral or cancellation program for low-income seniors or people with disabilities, so none is listed for Sarnia here. If that changes, this page will change with it. City contact: 519-332-0330.",
    "https://www.sarnia.ca/living-here/my-taxes/rebate-programs/","City of Sarnia")])], photo=None, checked="2026-12-22")
region_page("region-north-east.html","North East — Nipissing, Parry Sound, Cochrane & Timiskaming",
 "The North East health region is split across two pages on this site. Sudbury and Algoma have their own page; this one covers the rest — Nipissing, Parry Sound, Cochrane and Timiskaming, from North Bay and Parry Sound to Timmins, Kapuskasing and Cochrane. Every service here is an official one: provincial, district or municipal. Several of these districts have large francophone populations, and Ontario Health atHome's North East locations are designated for French-language services. These are also some of the longest distances to care in Ontario, which is why the provincial travel grant gets its own section here.",
 [("Care and help at home",[
   ("Ontario Health atHome — North East",
    "The provincial home and community care branch for this part of the North East. Its offices include North Bay (1164 Devonshire Avenue), Parry Sound (6 Albert Street, by appointment only) and Timmins (330 Second Avenue, Suite 101), with local teams in smaller towns listed on the North East healthline. Information and Referral: 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/north-east/","Ontario Health atHome"),
   ("North East healthline — local offices & services",
    "The North East's health services directory, run with Ontario Health atHome. Its atHome listing gives the local office and phone number town by town — including Cochrane (705-272-2626), Haileybury (705-672-2222), Kapuskasing, Hearst and Iroquois Falls, not just the three big offices.",
    "https://www.northeasthealthline.ca/listservices.aspx?id=10121","thehealthline.ca"),
   ("French-language services — North East",
    "Every Ontario Health atHome location in the North East — Cochrane, Haileybury, Hearst, Iroquois Falls, Kapuskasing, Timmins, North Bay and Parry Sound among them — is designated for the provision of French language services. The North East healthline keeps a directory of the region's services offered in French.",
    "https://www.northeasthealthline.ca/listFrenchServices.aspx?id=10121","thehealthline.ca"),
   ("211 North",
    "The free, confidential community-services line for Northern Ontario, operated by the Lakehead Social Planning Council: call or text 2-1-1 any time, or search the directory at 211north.ca. Northern Region line: 1-866-624-1729. Help in more than 150 languages.",
    "https://211north.ca/","211 North · Lakehead Social Planning Council"),
   SALC_ROW,
  ]),
  ("Getting around",[
   ("North Bay Transit — ParaBus",
    "North Bay's specialized transit: a curb-to-curb service for residents who cannot board a regular city bus because of a disability. Riders register first — applications are at the Transit Terminal, 190 Wyld Street, and the City decides within 14 days. Book up to 30 days ahead and no later than noon two days before the trip; the fare is $3.25 cash, one way. Dispatch: 705-476-5530.",
    "https://northbay.ca/city-services/north-bay-transit/accessibility","City of North Bay"),
   ("Timmins Handy Transit — now Timmins Transit On-Demand",
    "Timmins' door-to-door transit for people with physical disabilities; the City has renamed the service Timmins Transit On-Demand, and the North East healthline record still carries its older Handy Transit name. The bus is wheelchair accessible, riders apply to register, and one eligibility test is being unable to walk 175 metres. 54 Spruce Street South; 705-360-2600 ext. 3504.",
    "https://www.northeasthealthline.ca/displayservice.aspx?id=132082&region=NorthEast","thehealthline.ca · City of Timmins"),
  ]),
  ("Travel for care",[
   ("Northern Health Travel Grant",
    "Provincial help with travel costs when the nearest specialist or hospital service is at least 100 km away — all four districts on this page (Cochrane, Nipissing, Parry Sound and Timiskaming) are on the program's eligible list. It pays 41 cents a kilometre for the round trip, plus an accommodation allowance on longer trips. It is partial help only, not the full cost of a trip, and you apply after travelling, within 12 months.",
    "https://www.ontario.ca/page/northern-health-travel-grant-program","Ontario · Health"),
  ]),
  ("City & community",[
   ("Housing Access Nipissing — District of Nipissing",
    "The District of Nipissing Social Services Administration Board runs the centralized waiting list for community housing across the district: one application covers rent-geared-to-income and market units, and many buildings are designated for seniors, with senior eligibility at age 65. 200 McIntyre Street East, North Bay; 705-474-2151 ext. 45589.",
    "https://dnssab.ca/housing-services/community-housing/","District of Nipissing Social Services Administration Board"),
   ("Community housing — Cochrane District",
    "The Cochrane District Services Board is the housing Service Manager for the whole district: it oversees more than 2,400 community housing units and directly operates over 1,200, including seniors' and supportive living units, all through one centralized waiting list. Head office: 500 Algonquin Boulevard East, Timmins; 705-268-7722.",
    "https://cdsb.care/housing/","Cochrane District Services Board"),
   ("Seniors' services — District of Parry Sound",
    "The District of Parry Sound Social Services Administration Board's seniors page points to the district's community support services: Friendly Visiting, Meals on Wheels, Diners Club and transportation in West Parry Sound (705-746-5602), Meals on Wheels and seniors' luncheons in East Parry Sound (705-724-6028), and a seniors' homemaking program (705-746-5102). DSSAB office: 1 Beechwood Drive, Parry Sound; 705-746-7777.",
    "https://www.psdssab.org/housing-and-homelessness/community-housing/seniors-housing/","District of Parry Sound Social Services Administration Board"),
   ("City of North Bay — free programs for adults 55+",
    "The City runs free recreation programs for adults 55+ each season — the winter list includes chair aerobics and seniors' fitness classes. They fill up: when this page was checked, the winter classes were full, so register early in the season. Senior programs contact: 705-474-0400 ext. 2337.",
    "https://northbay.ca/register","City of North Bay"),
   ("Golden Manor — City of Timmins long-term care",
    "Timmins' municipal long-term care home: 177 beds at 481 Melrose Boulevard, including one short-stay respite bed. Rates follow provincial guidelines, and applications are processed through Ontario Health atHome — North East. 705-360-2644.",
    "https://www.timmins.ca/our_services/golden_manor","City of Timmins"),
  ])], photo=None, checked="2026-12-22")
region_page("region-renfrew-lanark.html","Renfrew County & Lanark",
 "Two counties that sit between two care systems. Renfrew County belongs to the Champlain branch of Ontario Health atHome; Lanark County is split — Carleton Place, Mississippi Mills and the north of the county are Champlain, while Perth, Smiths Falls and the south are South East. Both branches are listed below, labelled by town, so nobody has to guess which one to call. Every service here is an official one: provincial, county or municipal. One gap to name plainly: no municipal specialized transit service for Perth, Smiths Falls or Carleton Place could be verified on an official page when this was checked.",
 [("Care and help at home",[
   ("Ontario Health atHome — Champlain (Renfrew County & North Lanark)",
    "The branch for all of Renfrew County and the north of Lanark County — Carleton Place, Mississippi Mills (Almonte) and Lanark Highlands. Local offices include Pembroke (1100 Pembroke Street East) and Renfrew (850 O'Brien Road, Unit 8). Care requests: 1-800-538-0520; Information and Referral: 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/champlain/","Ontario Health atHome"),
   ("Ontario Health atHome — South East (Perth, Smiths Falls & South Lanark)",
    "The branch for the southern half of Lanark County, including Perth and Smiths Falls, where it keeps a local office. Information and Referral: 1-833-515-1234; South East offices toll-free: 1-800-869-8828.",
    "https://ontariohealthathome.ca/region/south-east/","Ontario Health atHome"),
   ("Champlain healthline",
    "The Champlain region's directory of health and community services — home care, community support services and seniors programs across Renfrew County and North Lanark.",
    "https://www.champlainhealthline.ca/","thehealthline.ca"),
   ("South East healthline — Lanark services",
    "The South East directory's listing of Ontario Health atHome services in Lanark County — the door for Perth, Smiths Falls and the southern townships.",
    "https://www.southeasthealthline.ca/listservices.aspx?id=10078&region=SouthEast","thehealthline.ca"),
   ("211 — Eastern Region",
    "The free, confidential community-services line covering both counties: call or text 2-1-1 any time, in more than 150 languages, or search the directory at on.211.ca. Eastern Region office: 613-761-9076, toll-free 1-877-761-9076.",
    "https://on.211.ca/","211 Ontario"),
   SALC_ROW,
  ]),
  ("City & community",[
   ("County of Renfrew long-term care — Bonnechere Manor & Miramichi Lodge",
    "The County runs two long-term care homes: Bonnechere Manor in Renfrew (180 beds) and Miramichi Lodge in Pembroke (166 beds). Admission is arranged through Ontario Health atHome, and accommodation rates are set each year by the provincial Ministry of Long-Term Care. Tours: Bonnechere Manor 613-432-4873 ext. 0; Miramichi Lodge 613-735-0175 ext. 0.",
    "https://www.countyofrenfrew.on.ca/community-services/long-term-care/","County of Renfrew"),
   ("Day program & respite — County of Renfrew",
    "Bonnechere Manor's Senior/Adult Day Program, called Day Away, runs Monday to Friday in Renfrew and Cobden — supervised social and recreational programming, with admission through Ontario Health atHome. Bonnechere Manor and Miramichi Lodge also keep two short-stay beds each for respite and short-stay crisis care, with 24-hour nursing.",
    "https://www.countyofrenfrew.on.ca/community-services/long-term-care/programs-and-services/","County of Renfrew"),
   ("Lanark Lodge — County of Lanark",
    "The County's municipal, not-for-profit long-term care home in Perth: 163 beds in four neighbourhoods — 162 long-stay beds and one respite bed. Admission is arranged through Ontario Health atHome. Tours: 613-267-4225 ext. 7502; County office 613-267-4200.",
    "https://www.lanarkcounty.ca/living/lanark-lodge/seeking-care/","County of Lanark"),
   ("The Station — Carleton Place Active Living Centre",
    "The Town of Carleton Place provides this Seniors Active Living Centre in the town's former train station, 132 Coleman Street; programming is sponsored by Carebridge Community Support and the Carleton Place & District Civitan Club. Open set hours four days a week. Membership is $26.50 a year for Carleton Place residents and $42.75 for non-residents, bought at the Carleton Place Arena. 613-257-1690.",
    "https://carletonplace.ca/live/station-active-living-centre","Town of Carleton Place"),
  ]),
  ("Getting around",[
   ("Pembroke–Laurentian Valley Handi-Bus",
    "A fully accessible, door-to-door transit service for persons with disabilities in the City of Pembroke and the Township of Laurentian Valley, supported by the Township through provincial gas tax funding. The Township also provides grants to the Friends of the Disabled toward operating the Pembroke handi-bus. The operator is a community non-profit; the Township's accessibility page is the official record of the service.",
    "https://www.lvtownship.ca/lv-government-services/accessibility/","Township of Laurentian Valley"),
   ("Ottawa River Transit — Pembroke",
    "Pembroke's own transit, launched in August 2025 as a pilot: an on-demand service within city limits — book a ride and the bus comes to you. Rides are first come, first served while the pilot runs.",
    "https://engagepembroke.ca/ottawa-river-transit","City of Pembroke"),
  ])], photo=None, checked="2026-12-22")
region_page("region-grand-erie.html","Grand Erie — Brant, Brantford, Haldimand & Norfolk",
 "Brantford, Brant County, Haldimand and Norfolk share one Ontario Health atHome branch with Hamilton and Niagara — the Hamilton–Niagara page covers that branch and the two cities. This page goes deeper locally: the branch's Brantford office, Brantford's own 55+ programs and specialized transit, the county services in Brant, Norfolk and Haldimand, and the two county-run long-term care homes. Two things to name plainly: Haldimand County has no municipal transit service — the only bus that ran there was a private service, suspended in December 2024 — and the Grand River Council on Aging is a local non-profit, not a government service, so it is not listed below.",
 [("Care and help at home",[
   ("Ontario Health atHome — Hamilton Niagara Haldimand Brant (Brantford office)",
    "The same provincial branch the Hamilton–Niagara page names — here is its local door. One office serves Haldimand, Norfolk and Brant together: 195 Henry Street, Unit 4, Building 4, Brantford. Information and Referral: 1-833-515-1234.",
    "https://ontariohealthathome.ca/region/hamilton-niagara-haldimand-brant/","Ontario Health atHome"),
   ("HNHB healthline",
    "The searchable services directory for Hamilton Niagara Haldimand Brant, with a dedicated seniors section — home care, community supports and local programs across Brantford, Brant, Haldimand and Norfolk.",
    "https://www.hnhbhealthline.ca/","thehealthline.ca"),
   ("211 Ontario",
    "The free, confidential community-services line: call or text 2-1-1 any time, in more than 150 languages, or search the directory at on.211.ca for local programs across Brant, Haldimand and Norfolk.",
    "https://on.211.ca/","211 Ontario"),
   SALC_ROW,
  ]),
  ("City & community",[
   ("City of Brantford — 55+ programs & Beckett Recreation Centre",
    "The City's programs for adults 55+: drop-in activities at the Doug Snooks Eagle Place Community Centre, the Wayne Gretzky Sports Centre and Woodman Park Community Centre — free for 55+ recreation members, $5.35 a visit for non-members — and programming for adults 50+ at the Beckett Recreation Centre, 219 Colborne Street. 519-759-4150.",
    "https://www.brantford.ca/55Plus","City of Brantford"),
   ("County of Brant — senior resources",
    "The County's own seniors page: its Access Ability guide to local services, the County-owned Russell Heights housing in St. George (rent-geared-to-income applications go through the City of Brantford's housing department), and the County library's programs for adults 55+. One caution: the page was last updated in May 2024, so confirm details before relying on them.",
    "https://www.brant.ca/community-and-support/senior-services/senior-resources/","County of Brant"),
   ("Norfolk County seniors' centres — Simcoe & Delhi",
    "Norfolk County runs Seniors Active Living Centres in Simcoe (at the Simcoe Recreation Centre, 182 South Drive) and Delhi (the Delhi Friendship Centre), with weekly fitness, crafts, games and social programs for adults 50+. Simcoe membership is $60 a year, and the County also runs a free phone-based Seniors Centre Without Walls program for people who cannot get out.",
    "https://www.norfolkcounty.ca/recreation-culture-and-events/seniors/simcoe-seniors-centre/","Norfolk County"),
   ("Norview Lodge — Norfolk County",
    "Norfolk County's own long-term care home in Simcoe: 179 beds at 44 Rob Blake Way. Ontario Health atHome decides eligibility, prioritizes admission and manages the waiting list. Reception: 519-426-0902.",
    "https://www.norfolkcounty.ca/living/health-and-social-services/norview-lodge/","Norfolk County"),
   ("Grandview Lodge — Haldimand County",
    "Haldimand County's long-term care home in Dunnville: 128 beds at 657 Lock Street West, with 24-hour care and a secure dementia unit. Applications go through Ontario Health atHome. 905-774-7547.",
    "https://www.haldimandcounty.ca/grandview-lodge/","Haldimand County"),
  ]),
  ("Getting around",[
   ("Brantford Lift — specialized transit",
    "Brantford's door-to-door, shared-ride service for registered riders who cannot use the regular bus because of an accessibility issue; operators help with boarding and securing mobility aids. Eligibility is based on your ability to use the accessible fixed-route buses, a health-care provider completes part of the application, and the City answers within 14 days. Dispatch: 519-752-4444.",
    "https://www.brantford.ca/transportation/brantford-transit/accessible-transit","City of Brantford"),
   ("Brant Transit — County of Brant",
    "The County's pre-booked, shared-ride transit for Paris, St. George, Burford and the rest of Brant: $6 a ride, $4 for riders 55+, support persons ride free, and wheelchair-accessible rides can be requested when booking. Book by app, online or phone, 226-773-9347. One limit, in the County's own words: Brant Transit is not a specialized or paratransit service, and drivers cannot help with mobility or payment — travel with a support person if you need that help.",
    "http://www.brant.ca/transit","County of Brant"),
   ("Ride Norfolk — Norfolk County",
    "Norfolk County's on-demand transit: book by app, online or by phone (1-888-465-0783) and ride stop-to-stop between listed stops in Simcoe, Delhi, Port Dover, Port Rowan, Waterford and smaller communities; a support person rides free. The Brantford run stays a fixed-route service, twice a day between Simcoe and the Brantford bus terminal.",
    "https://www.norfolkcounty.ca/home-property-and-neighbourhood/public-transit-ride-norfolk/on-demand-booking-stops-and-routes/","Norfolk County"),
  ]),
  ("Money, locally",[
   ("City of Brantford — property tax deferral for low-income seniors",
    "Brantford lets low-income senior homeowners (65 or older and receiving GAINS) and people receiving ODSP defer a property tax increase — but only the increase over the previous year's taxes, only in a general reassessment year, and only when the increase is more than $100. Apply to the City Treasurer by September 30 of the tax year. Deferred taxes are a lien on the property and are repaid when the title changes; it is a deferral, not a cancellation.",
    "https://www.brantford.ca/en/living-here/resources/Documents/Taxes/Application-for-Deferral-of-Taxes.pdf","City of Brantford"),
  ])], photo=None, checked="2026-12-22")
print("V17 regional pages added")


# ================= V15: French layer, phase 1 =================
# Per the V12 readiness note's order: safety/crisis copy first, then the
# aging hub. Two pages only — fr-help.html and fr-aging.html. Program names,
# eligibility lines and service descriptions follow the OFFICIAL French
# wording of the source programs, read on their own French pages on
# 2026-12-22 (register, V15 section). Site-written connective copy is
# translated by Muse and is PENDING BILINGUAL HUMAN REVIEW — that review
# is a named launch gate; these pages are not launch-final French.
# Untranslated pages carry no FR link and no machine-translated placeholder.
FR_REGION_ROWS=[
 ("fr-region-toronto.html","Toronto","Santé à domicile Ontario — Centre-Toronto, Lignesanté Centre-Toronto, 211 Central, et — en anglais, faute de page française — la Toronto Seniors Helpline et Wheel-Trans. (Page en français.)"),
 ("fr-region-ottawa.html","Ottawa","Santé à domicile Ontario — Champlain, le carrefour Personnes âgées de la Ville et ses programmes de report des taxes foncières, Para Transpo, 211 et Lignesanté Champlain. (Page en français.)"),
 ("region-hamilton-niagara.html","Hamilton–Niagara","Santé à domicile Ontario (Hamilton Niagara Haldimand Brant), les services 55 ans et plus de Hamilton, DARTS, les services aux aînés de Niagara. (Page en anglais.)"),
 ("region-waterloo-wellington.html","Waterloo–Wellington","Santé à domicile Ontario (Waterloo Wellington), MobilityPLUS, le report d'impôt de Kitchener, les transports de Guelph et Wellington. (Page en anglais.)"),
 ("region-london-middlesex.html","London–Middlesex","Santé à domicile Ontario (Sud-Ouest), les services municipaux aux aînés et la maison Dearness, le transport spécialisé, les règles d'impôt foncier de London dites clairement. (Page en anglais.)"),
 ("region-york-durham-peel.html","York–Durham–Peel","Trois directions de Santé à domicile Ontario, York Region Transit paratransit, Durham Region Transit specialized services, TransHelp, le centre 55 ans et plus de Whitby. (Page en anglais.)"),
 ("fr-region-nord.html","Nord de l'Ontario — Sudbury et Algoma","Santé à domicile Ontario — Nord-Est, Lignesanté Nord-Est, 211 Nord, GOVA Plus à Sudbury, la Subvention pour frais de déplacement dans le Nord. (Page en français.)"),
 ("region-thunder-bay-northwest.html","Thunder Bay et le Nord-Ouest","Santé à domicile Ontario (Nord-Ouest), 211 Nord, Lift+ et le centre 55 Plus de Thunder Bay. (Page en anglais.)"),
 ("region-eastern-ontario.html","Est de l'Ontario — Kingston et Leeds–Grenville","Santé à domicile Ontario (Sud-Est), 211, Kingston Access Bus et les services aux aînés de Kingston. (Page en anglais.)"),
 ("region-windsor-essex.html","Windsor–Essex","Santé à domicile Ontario (Erie St. Clair), la maison Sun Parlor du comté d'Essex, le programme 60 Plus de Windsor, le report d'impôt et le transport spécialisé de Transit Windsor. (Page en anglais.)"),
 ("region-halton.html","Halton","Deux directions de Santé à domicile Ontario — la distinction dite clairement — les programmes aux aînés et le report complet des taxes de la Région de Halton, quatre services municipaux de transport spécialisé. (Page en anglais.)"),
 ("region-simcoe-muskoka.html","Simcoe–Muskoka","Santé à domicile Ontario (Nord Simcoe Muskoka), les services aux aînés du comté de Simcoe, les centres 55 ans et plus et le transport spécialisé de Barrie, les foyers de Muskoka et son projet pilote de transport. (Page en anglais.)"),
 ("region-peterborough-kawarthas.html","Peterborough–Kawarthas–Haliburton","Santé à domicile Ontario (Centre-Est), Peterborough favorable aux aînés, le service de fourgonnette accessible, LIMO à Lindsay et l'aide fiscale municipale des deux villes. (Page en anglais.)")]
FR_REGION_HTML=''.join(f'<a class="row" href="{h}">{fthumb("Local","pinloc")}<span class="grow"><b class="t">{t}</b><p>{d}</p></span><span class="chev">{ic("chev")}</span></a>' for h,t,d in FR_REGION_ROWS)
write("fr-aging.html", page("Vieillir chez soi, aînés et aidants naturels","aging", f'''
<div class="photoband" style="margin-top:0">{_typo("Rester chez soi, plus longtemps","Vieillir chez soi en Ontario — les guides, les programmes et les portes locales, vérifiés auprès des sources officielles",1200,560)}</div>
<section class="bare" style="padding-top:18px">
 <p class="gmeta">{ic("home","sm")} <b>Porte d'entrée publique</b> · Gratuit · Aucun compte nécessaire pour les guides et le navigateur</p>
 <h1 style="font-family:Georgia,serif;font-size:34px;line-height:1.15;margin-top:8px">Vieillir chez soi, aînés et aidants naturels</h1>
</section>
<section class="bare" style="padding-top:16px">
 <p class="desc" style="font-size:15.5px;color:var(--mut);max-width:720px">Pour les Ontariennes et Ontariens qui veulent rester chez eux en vieillissant, et pour les membres de la famille et les amis qui les aident à y arriver. Des explications en langage simple et un navigateur des programmes et du financement, vérifiés auprès des sources officielles. Derrière la porte des familles, un soutien par les pairs de personnes qui font le même travail. Ceci est un projet communautaire, pas un service gouvernemental, et il n'est affilié à aucun des programmes vers lesquels il mène.</p>
 <div class="gacts" style="margin-top:12px"><a class="btn" href="fr-navigator.html">Ouvrir le navigateur des programmes — en français</a><a class="btn grey" href="guide-aging-home.html">Commencer par les guides (en anglais)</a></div>
</section>
<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">Commencez là où vous êtes</p>
 <a class="row" href="guide-aging-home.html">{fthumb("Aging","home")}<span class="grow"><b class="t">Je suis une personne aînée et je prévois rester chez moi</b><p>Les portes, dans l'ordre : évaluation, aide à domicile, équipement, modifications à la maison, rester en contact. (Guide en anglais.)</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="guide-respite-seniors.html">{fthumb("Caregivers","binder")}<span class="grow"><b class="t">J'aide un parent, un conjoint ou un ami</b><p>Répit et programmes de jour pour adultes, la ligne d'aide aux personnes aidantes, le soutien par les pairs — et le crédit d'impôt qui reconnaît ce travail. (Guide en anglais.)</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="fr-navigator.html">{fthumb("Navigator","door")}<span class="grow"><b class="t">Je veux savoir quelle aide et quel argent existent</b><p>Le navigateur des programmes et du financement : programmes ontariens et fédéraux, admissibilité en langage simple, liens officiels, filtres par région. (Page en français.)</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="directory.html">{fthumb("Local","door")}<span class="grow"><b class="t">Je cherche des services près de chez moi</b><p>Le répertoire des ressources locales. Les inscriptions n'apparaissent qu'après vérification; il n'y en a encore aucune. (En anglais.)</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="operator-join.html">{fthumb("Operators","desk")}<span class="grow"><b class="t">J'offre des services aux aînés ou des soins à domicile</b><p>Les exploitants passent par la porte des exploitants — filtrée, privée, et sans aucun accès à la porte des familles. (En anglais.)</p></span><span class="chev">{ic("chev")}</span></a>
</section>
<section class="bare">
 <div class="secthead"><h2>Douze guides pour cette porte (en anglais pour l'instant)</h2><span class="srcnote" style="margin-left:auto">Gratuits · vérifiés les 2026-12-21 et 2026-12-22</span></div>
 {aging_guide_rows()}
</section>
<section class="surface sheet" id="regions" style="margin-top:14px">
 <p class="sectlabel">Les portes locales, par région · liens officiels seulement · chaque page indique sa date de vérification</p>
 {FR_REGION_HTML}
 <p class="note">Chaque page régionale ne mène qu'à des pages officielles du gouvernement, du système de santé ou des municipalités. Aucun fournisseur privé n'y figure — les inscriptions vérifiées appartiennent au répertoire, et il n'y en a encore aucune.</p>
</section>
<section class="ledger" style="margin-top:14px">
 <h2>Les chiffres derrière cette porte</h2>
 <div class="lrow2">
  <figure><div class="fig" style="white-space:nowrap;font-size:clamp(21px,5.6vw,40px)">3,1&nbsp;M&nbsp;→&nbsp;4,6&nbsp;M</div><figcaption>Ontariennes et Ontariens de 65 ans et plus en 2025, en hausse jusqu'en 2051 — 18,9 % de la population en 2025, puis 22,7 %.</figcaption></figure>
  <figure><div class="fig">+84,3 %</div><figcaption>Croissance du groupe des 75 ans et plus entre 2025 et 2044, de 1,37 million à 2,52 millions. Ce sont les âges où l'aide à domicile devient le plus souvent nécessaire — et ceux qui croissent le plus vite.</figcaption></figure>
  <figure><div class="fig">50 000+</div><figcaption>Personnes en attente d'une place en soins de longue durée en Ontario — voilà pourquoi rester chez soi, bien, plus longtemps, compte pour tant de familles.</figcaption></figure>
  <figure><div class="fig">48,2 %</div><figcaption>Des clients des soins à domicile en Ontario, en 2024–2025, avaient un aidant naturel non rémunéré en détresse — 67 116 aidants sur 127 557. Avoir besoin d'un répit n'est pas un échec personnel; c'est la norme mesurée, et c'est pourquoi le répit fait partie de ce site dès la première page.</figcaption></figure>
 </div>
 <div class="foot">
  <span>Sources : ministère des Finances de l'Ontario, <i>Projections démographiques pour l'Ontario, 2025–2051</i> (publié à l'été 2026) · Institut canadien d'information sur la santé (ICIS), <i>Série sur le contexte du système de santé — Soins de longue durée — Ontario</i> (novembre 2025) · Ontario Long Term Care Association, citant la base de données des profils des clients du ministère des Soins de longue durée de l'Ontario (mars 2026) · ICIS, tableau de données sur la détresse des aidants naturels (créé le 2026-10-28). Le tout vérifié le 2026-12-21.</span>
  <span>Chaque chiffre sur cette page est publié avec sa source et la date de vérification. Un chiffre que nous ne pouvons pas confirmer à sa source première n'est pas publié.</span>
 </div>
</section>
<section class="surface sheet" style="margin-top:14px">
 <p class="sectlabel">Le français sur ce site — première étape</p>
 <div class="pad" style="padding:2px 22px 18px">
 <p style="font-size:14.5px;color:#2a2a27">Cette page, la page <a href="fr-help.html" style="color:var(--vio-d);font-weight:750">Aide et ressources d'urgence</a>, le <a href="fr-navigator.html" style="color:var(--vio-d);font-weight:750">navigateur des programmes et du financement</a>, la <a href="fr-region-ottawa.html" style="color:var(--vio-d);font-weight:750">page régionale d'Ottawa</a>, la <a href="fr-region-toronto.html" style="color:var(--vio-d);font-weight:750">page régionale de Toronto</a> et le <a href="fr-guide-hopital.html" style="color:var(--vio-d);font-weight:750">guide Quitter l'hôpital en Ontario</a>, le <a href="fr-guide-procuration.html" style="color:var(--vio-d);font-weight:750">guide Procurations et mandataires spéciaux</a> et la <a href="fr-region-nord.html" style="color:var(--vio-d);font-weight:750">page régionale du Nord de l'Ontario</a> sont les huit pages en français du site. Les noms des programmes et les descriptions des services suivent le libellé français officiel de chaque programme; le reste du texte a été traduit par Muse et <b>attend une révision par une personne bilingue avant le lancement</b> — cette révision est une condition du lancement, pas une formalité. Le reste du site est en anglais pour l'instant, et les liens ci-dessus le disent chaque fois.</p>
 <p style="font-size:14.5px;color:#2a2a27;margin-top:10px">Les services officiels, eux, servent déjà en français : Santé à domicile Ontario, Santé811 et le 211 offrent leurs services en français, et la ligne d'aide aux personnes aidantes de l'Ontario répond en français et en anglais.</p>
 </div>
 <div class="pad" style="padding:0 22px 18px">{crisis_block_fr(compact=True)}</div>
</section>''', door="public", lang="fr", twin="aging.html",
 desc="Pour les Ontariennes et Ontariens qui restent chez eux en vieillissant, et les personnes qui les aident : guides en langage simple, répit, et un navigateur des programmes vérifié auprès des sources officielles."))

write("fr-help.html", page("Aide et ressources d'urgence","help", sheet(
 shead("Aide et ressources d'urgence","Cette communauté n'est ni un service de crise, ni un service clinique, ni un service d'urgence. Elle n'est pas surveillée jour et nuit et ne peut envoyer d'aide. Les personnes ci-dessous le peuvent. Numéros vérifiés le 2026-12-22 sur les pages officielles françaises."),
 f'''<div class="pad" style="padding:2px 22px 18px">{crisis_block_fr()}</div>
 <p style="font-size:14.5px;color:#2a2a27;padding:2px 22px 6px">Cette page, la page <a href="fr-aging.html" style="color:var(--vio-d);font-weight:750">Vieillir chez soi, aînés et aidants naturels</a>, le <a href="fr-navigator.html" style="color:var(--vio-d);font-weight:750">navigateur des programmes et du financement</a>, la <a href="fr-region-ottawa.html" style="color:var(--vio-d);font-weight:750">page régionale d'Ottawa</a>, la <a href="fr-region-toronto.html" style="color:var(--vio-d);font-weight:750">page régionale de Toronto</a> et le <a href="fr-guide-hopital.html" style="color:var(--vio-d);font-weight:750">guide Quitter l'hôpital en Ontario</a>, le <a href="fr-guide-procuration.html" style="color:var(--vio-d);font-weight:750">guide Procurations et mandataires spéciaux</a> et la <a href="fr-region-nord.html" style="color:var(--vio-d);font-weight:750">page régionale du Nord de l'Ontario</a> sont les huit pages en français du site. Les noms des programmes et les descriptions des services suivent le libellé français officiel de chaque programme; le reste du texte a été traduit par Muse et <b>attend une révision par une personne bilingue avant le lancement</b> — cette révision est une condition du lancement, pas une formalité.</p>
 <p class="sectlabel">Mauvais traitements, négligence ou inquiétude pour la sécurité d'un service</p>
 <div class="row"><span class="grow"><p style="font-size:14.5px;color:#2a2a27">Si une personne peut être en danger immédiat ou si un crime peut avoir été commis, composez le <b>9-1-1</b> ou appelez votre police locale. Pour signaler des cas soupçonnés ou constatés de mauvais traitements d'adultes ayant une déficience intellectuelle, <b>Stop aux abus</b> (ReportON) est la ligne téléphonique et le service de courriel de l'Ontario, accessibles 24 heures sur 24, 7 jours sur 7 : <b>1-800-575-2222</b>. Le service Stop aux abus n'est pas un service d'intervention d'urgence — en cas d'urgence, composez le 9-1-1.</p>
 <p style="font-size:14.5px;color:#2a2a27;margin-top:10px">Vous pouvez aussi passer par le processus de plaintes de l'organisme — les organismes financés doivent en avoir un, doivent vous remettre leur politique écrite sur demande, et ne peuvent pas mettre vos services en péril parce que vous avez porté plainte. Si cela ne règle rien, le bureau régional du ministère peut travailler avec l'organisme. L'<b>Ombudsman de l'Ontario</b> (<b>1-800-263-1830</b> en Ontario) peut aider avec certaines plaintes liées aux services sociaux, gratuitement et en toute confidentialité, et vous dira qui peut aider s'il ne le peut pas.</p>
 <p style="font-size:14.5px;color:#2a2a27;margin-top:10px">Ne publiez jamais, dans la communauté, de noms, de photos, d'adresses ou de documents qui identifient une personne recevant des services — les modérateurs les retireront pour protéger la personne et vous dirigeront vers les routes ci-dessus. <a href="guide-rights.html" style="color:var(--vio-d);font-weight:750">Lire le guide sur les droits et les plaintes (en anglais)</a></p></span></div>
 <p class="sectlabel">Jeunesse, J'écoute · Ligne d'écoute d'espoir pour le mieux-être</p>
 <div class="row"><span class="grow"><p style="font-size:14.5px;color:#2a2a27"><b>Jeunesse, J'écoute :</b> 1-800-668-6868 — gratuit, 24 heures sur 24, 7 jours sur 7, confidentiel et anonyme, en français ou en anglais. <b>Ligne d'écoute d'espoir pour le mieux-être</b> (pour tous les peuples autochtones au Canada) : 1-855-242-3310. Les inquiétudes concernant un enfant qui pourrait avoir besoin de protection appartiennent à la société d'aide à l'enfance locale ou à l'organisme autochtone de bien-être de l'enfance et de la famille et, en cas de danger immédiat, au 9-1-1 — jamais à un fil de discussion communautaire.</p></span></div>
 <p class="sectlabel">Comment la communauté elle-même se protège</p>
 {listrows([
  "<b>Protégez la personne que vous soutenez.</b> Aucun nom complet, aucune photo, aucune adresse, aucun nom d'école ou de domicile, aucun dossier de santé, aucune évaluation, aucune lettre de prestations, aucune histoire qui identifie une autre personne. Racontez votre expérience, pas son dossier.",
  "<b>Tout ce que les membres écrivent est relu avant de paraître</b> au lancement — publications et commentaires, aux deux portes. Aucun salon de clavardage, les messages privés entre membres sont fermés, les questions en direct sont soumises et filtrées d'abord.",
  "<b>Aucun conseil médical, clinique, juridique ou financier.</b> « Ce qui s'est passé pour nous » est bienvenu; « vous devriez prendre / signer / transférer » ne l'est pas.",
  "<b>Aucun soutien de crise par les membres.</b> Répondez avec gentillesse et avec les numéros épinglés; prévenez un modérateur.",
  "<b>Aucune vente dans la porte des familles.</b> Ni domiciles, ni travailleurs, ni produits, ni offres du type « écrivez-moi en privé ». Un répertoire vérifié seulement, quand il existera.",
  "<b>Aucun harcèlement, aucune discrimination, aucune divulgation.</b> Dans les espaces partagés, animés par l'hôte, les deux portes se rencontrent comme des personnes; les différends au sujet d'un organisme précis passent par les routes de plaintes, pas par les attaques en groupe.",
  "<b>Privé veut dire à accès contrôlé, pas à l'épreuve des fuites.</b> Les captures d'écran ne peuvent pas être empêchées techniquement; les règles de la maison interdisent de partager le contenu d'une porte privée à l'extérieur, et un manquement entraîne le retrait.",
  "Les modérateurs peuvent retirer du contenu, suspendre des fils et restreindre des comptes pour protéger les personnes, et diront pourquoi en termes généraux. Personne ici n'enquête sur un cas."],
  icon="shield", cls="coral")}
 <p class="note">Sources, consultées le 2026-12-22 : 988.ca (page française) · ontario.ca/fr (soins à domicile et en milieu communautaire; Stop aux abus) · Santé811 · aidantsontario.ca (ligne d'aide) · jeunessejecoute.ca · Services aux Autochtones Canada (ligne d'écoute). Aucun numéro ne part au lancement sans être rouvert à la source par une personne qui n'a pas écrit cette page. Version anglaise complète : <a href="help.html">Help &amp; crisis routes</a>.</p>'''), door="public", lang="fr", twin="help.html",
 desc="Besoin d'aide dès maintenant : 9-1-1, 9-8-8, 8-1-1, 2-1-1, Stop aux abus et les ressources pour aidants naturels en Ontario. Cette communauté n'est pas surveillée jour et nuit et ne peut envoyer d'aide."))
print("V15 French phase 1 added")


# ================= V16: French layer, phase 2 =================
# fr-navigator.html mirrors navigator.html; fr-region-ottawa.html mirrors
# region-ottawa.html. Official French programme names and French official
# URLs were verified on 2026-12-22 (register, V16 French section); entries
# whose official page was not verified in French link the English page and
# say so in the source line. Facts are careful translations of the verified
# English entries — no figure changes. BOTH pages carry the on-page
# pending-bilingual-review disclosure, use lang="fr", are NOT in SEO (so
# they stay out of the launch sitemap), and remain gated by LAUNCH-FLIP
# gate 8 (bilingual human review) before launch.
FR_NAV_PROGRAMS=[
 ("Santé à domicile Ontario — soins à domicile et en milieu communautaire","homecare","varies","Toute la province · les services varient localement",
  "Pour les personnes de tout âge en Ontario qui ont besoin de soins à domicile, à l'école ou dans la communauté — aînés, personnes atteintes de maladies chroniques ou en situation de handicap, et personnes en convalescence après un séjour à l'hôpital. Les coordonnateurs de soins évaluent les besoins, décident de l'admissibilité et établissent le plan de soins.",
  "Appelez le 1 833 515-1234. Si vous êtes admissible, le gouvernement de l'Ontario paie les soins à domicile; les services de soutien communautaire peuvent comporter une quote-part pour le client. Aucune recommandation d'un médecin n'est nécessaire pour demander une évaluation.",
  "https://www.ontario.ca/fr/page/soins-domicile-en-milieu-communautaire","ontario.ca"),
 ("Services de soutien communautaire, répit et programmes de jour pour adultes","respite","varies","Toute la province · disponibilité et frais locaux",
  "Pour les aînés et les autres adultes qui ont besoin de soutien pour vivre chez eux, et pour leurs aidants naturels. L'accès passe par Santé à domicile Ontario (1 833 515-1234), qui évalue et oriente; chaque programme local fixe ses propres critères.",
  "Les services comprennent les repas, le transport, le soutien aux aidants et le répit, les programmes de jour pour adultes, les visites amicales, les vérifications de sécurité, les soins des pieds et l'entretien du domicile. La page officielle avertit que certains services comportent des frais et que certains ne sont offerts que dans les plus grandes communautés.",
  "https://www.ontario.ca/fr/page/soins-domicile-en-milieu-communautaire","ontario.ca"),
 ("Prestations pour proches aidants de l'assurance-emploi — s'absenter du travail","respite","province","Fédéral · partout au Canada",
  "Pour un membre de la famille — ou une personne considérée comme de la famille — qui s'absente du travail pour fournir des soins ou du soutien à un adulte gravement malade ou blessé, ou à une personne qui a besoin de soins de fin de vie. La personne soignée n'a pas à vivre avec vous ni à être un parent par le sang; un médecin ou un infirmier praticien doit attester l'état de santé. Service Canada décide.",
  "Les prestations pour proches aidants d'adultes paient jusqu'à 15 semaines pour prendre soin d'une personne de 18 ans ou plus gravement malade ou blessée. Les prestations de compassion paient jusqu'à 26 semaines pour prendre soin d'une personne qui présente un risque important de décès au cours des 26 semaines suivantes. Les semaines peuvent être partagées entre aidants admissibles.",
  "https://www.canada.ca/en/services/benefits/ei/caregiving.html","canada.ca (page en anglais)"),
 ("Santé811","homecare","province","Toute la province",
  "Pour toute personne en Ontario qui a besoin de conseils de santé non urgents ou d'aide pour trouver des services de santé locaux. Aucun numéro de carte Santé n'est requis.",
  "Appelez le 8-1-1 ou clavardez en ligne, gratuitement et en toute confidentialité, 24 heures sur 24 : une infirmière autorisée, en français et en anglais, avec interprétation dans de nombreuses langues. Santé811 ne pose pas de diagnostic et ne remplace jamais le 9-1-1 en cas d'urgence.",
  "https://health811.ontario.ca","health811.ontario.ca"),
 ("211 Ontario","homecare","province","Toute la province · les orientations sont locales",
  "Pour toute personne qui cherche des services communautaires, sociaux, de santé ou gouvernementaux — le point de départ gratuit d'information et d'orientation, y compris pour les programmes aux aînés.",
  "Composez le 2-1-1 : gratuit, confidentiel, répondu en direct par des navigateurs communautaires 24 heures sur 24, 7 jours sur 7, en français et en anglais et dans plus de 150 langues par interprète. Aussi par texto, clavardage, courriel et recherche en ligne.",
  "https://211ontario.ca/fr/accueil/","211ontario.ca"),
 ("Programme des centres de vie active pour personnes âgées","homecare","varies","Toute la province · chaque centre est local",
  "Pour les personnes âgées qui veulent des programmes sociaux, d'apprentissage, de loisirs et de mieux-être dans leur communauté, en personne ou en ligne.",
  "Plus de 300 centres offrent plus de 400 programmes partout en Ontario. Trouvez le vôtre à la page officielle du programme, par l'entremise de votre municipalité, ou en composant le 2-1-1.",
  "https://www.ontario.ca/fr/page/trouvez-un-programme-dun-centre-de-vie-active-pour-personnes-agees-pres-de-chez-vous","ontario.ca"),
 ("Programme pour l'autonomie des anciens combattants (PAAC)","homecare","province","Fédéral · partout au Canada",
  "Pour les anciens combattants admissibles — et, pour l'entretien ménager et l'entretien du terrain, certains survivants et aidants principaux — qui ont besoin d'aide pour rester autonomes à domicile. Anciens Combattants Canada décide.",
  "Un financement annuel non imposable pour l'entretien du terrain, l'entretien ménager, la préparation des repas, les soins personnels, les services professionnels de santé et de soutien, le transport et les adaptations du domicile. Il ne remplace pas les autres programmes fédéraux, provinciaux ou municipaux.",
  "https://www.veterans.gc.ca/en/housing-and-home-life/help-home/veterans-independence-program","veterans.gc.ca (page en anglais)"),
 ("Programme d'appareils et accessoires fonctionnels (PAAF)","access","province","Toute la province",
  "Pour les résidents de l'Ontario qui ont une carte Santé valide et un handicap physique de longue durée et qui ont besoin d'équipement adapté (comme un fauteuil roulant ou des prothèses auditives) ou de fournitures spécialisées. L'équipement doit être nécessaire pendant six mois ou plus; le programme décide, y compris selon des critères propres à chaque appareil.",
  "Le PAAF paie 75 % du prix approuvé, sans tenir compte de votre revenu. Si vous recevez Ontario au travail, le Programme ontarien de soutien aux personnes handicapées (POSPH) ou l'Aide à l'égard d'enfants qui ont un handicap grave, il peut payer 100 %. Il ne couvre pas les réparations, les barres d'appui, les monte-escaliers, les aides pour le bain, les rampes ni les lits d'hôpital. Contact : adp@ontario.ca, 1 800 268-6021.",
  "https://www.ontario.ca/fr/page/programme-dappareils-accessoires-fonctionnels","ontario.ca"),
 ("Programme d'adaptation des habitations et des véhicules","access","province","Toute la province",
  "Pour les résidents permanents de l'Ontario — enfants et adultes, y compris les aînés — dont le handicap nuit à la mobilité et limite considérablement la vie quotidienne, selon les règles de revenu du ménage du programme. Un coordonnateur de services décide de l'admissibilité. Financé par le ministère des Services aux aînés et de l'Accessibilité de l'Ontario; administré par Disability Can (anciennement la Marche des dix sous du Canada).",
  "Jusqu'à un maximum à vie de 15 000 $ pour les adaptations du domicile et jusqu'à 15 000 $ pour les adaptations d'un véhicule, tous les 10 ans. Vous devez d'abord utiliser les autres fonds auxquels vous avez droit, et les travaux commencés avant l'approbation ne sont pas remboursés — présentez votre demande avant le début des travaux.",
  "https://www.ontario.ca/fr/page/programme-dadaptation-des-habitations-et-des-vehicules","ontario.ca"),
 ("Permis de stationnement accessible","access","varies","Permis provincial · les règles de stationnement sont municipales",
  "Pour les personnes dont la mobilité est limitée par un handicap permanent ou temporaire. Un professionnel de la santé réglementé doit attester un état figurant sur la liste; ServiceOntario décide.",
  "Le permis est gratuit — obtention, renouvellement et remplacement. Un permis permanent dure cinq ans et se renouvelle sans nouvelle attestation. Le permis appartient à la personne, pas au véhicule — et ce sont les règlements de chaque municipalité qui fixent les privilèges de stationnement réels.",
  "https://www.ontario.ca/page/get-accessible-parking-permit","ontario.ca (page en anglais)"),
 ("Crédit d'impôt de l'Ontario pour les aînés usagers du transport en commun","access","province","Ontario seulement",
  "Pour les personnes qui avaient 65 ans ou plus le dernier jour de l'année d'imposition précédente et qui vivent en Ontario à la fin de l'année d'imposition. Un crédit d'impôt remboursable pour les coûts du transport en commun — il se demande dans la déclaration de revenus, alors conservez vos reçus de tarifs.",
  "Demandez jusqu'à 3 000 $ par année de tarifs admissibles et recevez jusqu'à 450 $. Admissibles : le transport en commun ontarien et municipal, y compris Metrolinx, et les services de transport en commun spécialisés pour les personnes handicapées. Non admissibles : les services interurbains et privés comme VIA Rail et le covoiturage commercial.",
  "https://www.ontario.ca/page/ontario-seniors-public-transit-tax-credit","ontario.ca (page en anglais)"),
 ("Subvention pour frais de déplacement dans le Nord à des fins médicales","homecare","regional","Districts du Nord de l'Ontario seulement",
  "Pour les résidents des districts d'Algoma, de Cochrane, de Kenora, de Manitoulin, de Nipissing, de Parry Sound, de Rainy River, de Sudbury, de Thunder Bay et de Timiskaming qui sont assurés par le Régime d'assurance-santé de l'Ontario (RASO) et dirigés vers des services spécialisés ou des interventions financées par le ministère qui ne sont pas offerts localement. Le ministère décide.",
  "Vous devez parcourir au moins 100 km aller simple jusqu'au spécialiste ou à l'établissement le plus proche, et présenter votre demande dans les 12 mois suivant le traitement. La subvention paie 41 cents par kilomètre de distance aller-retour; les repas et les taxis ne sont pas couverts.",
  "https://www.ontario.ca/page/northern-health-travel-grant-program","ontario.ca (page en anglais)"),
 ("Programme de médicaments de l'Ontario (PMO) et Programme de participation aux coûts pour les personnes âgées","money","province","Toute la province",
  "Le PMO s'adresse aux résidents de l'Ontario assurés par le RASO qui ont 65 ans et plus — vous y êtes inscrit automatiquement le premier jour du mois suivant votre 65e anniversaire. Le Programme de participation aux coûts pour les personnes âgées est une réduction supplémentaire pour les aînés du PMO à revenu plus faible; cette partie-là se demande.",
  "Coût habituel pour un aîné : les premiers 100 $ de médicaments sur ordonnance chaque année du programme (du 1er août au 31 juillet), puis jusqu'à 6,11 $ par ordonnance, pour plus de 5 900 médicaments couverts remplis en Ontario. Les membres du Programme de participation aux coûts ne paient aucune franchise et paient jusqu'à 2 $ par ordonnance; ses seuils de revenu sont passés à 25 480 $ (personne seule) et 42 290 $ (couple) le 1er août 2026 et sont maintenant ajustés chaque année selon l'inflation.",
  "https://www.ontario.ca/fr/page/obtenez-une-prise-en-charge-pour-vos-medicaments-dordonnance","ontario.ca"),
 ("Programme de médicaments Trillium (PMT)","money","province","Toute la province",
  "Pour les résidents de l'Ontario qui ont une carte Santé valide, dont les coûts de médicaments sur ordonnance sont élevés par rapport au revenu du ménage, qui ne sont pas déjà admissibles au PMO et qui n'ont pas d'assurance payant 100 % des médicaments. Tout âge — il compte surtout avant 65 ans.",
  "La règle approximative officielle : présentez une demande si vous consacrez environ 4 % ou plus de votre revenu familial après impôt aux médicaments sur ordonnance. La franchise est habituellement d'environ 4 % du revenu familial après impôt, répartie par trimestre; après la franchise, jusqu'à 2 $ par médicament. Présentez votre demande avant le 30 septembre pour être remboursé pour l'année de programme précédente.",
  "https://www.ontario.ca/fr/page/obtenez-une-aide-pour-les-couts-eleves-des-medicaments-dordonnance","ontario.ca"),
 ("SRAG — Système de revenu annuel garanti","money","province","Ontario seulement",
  "Pour les aînés ontariens à faible revenu qui reçoivent déjà la pension de la Sécurité de la vieillesse fédérale et le Supplément de revenu garanti. L'Ontario décide à partir des renseignements fédéraux et fiscaux.",
  "Un complément mensuel non imposable — jusqu'à 92 $ par mois pour l'année de prestations de juillet 2026 à juin 2027. Aucune demande si vous recevez la SV et le SRG, mais vous devez produire votre déclaration de revenus chaque année avant le 30 avril. Versé vers le 25 de chaque mois.",
  "https://www.ontario.ca/fr/page/paiements-du-regime-de-revenu-annuel-garanti-pour-les-personnes-agees","ontario.ca"),
 ("Prestation Trillium de l'Ontario — crédits pour l'énergie et l'impôt foncier","money","province","Ontario seulement",
  "Pour les résidents de l'Ontario qui paient des taxes foncières ou un loyer pour leur résidence principale, qui vivent dans une réserve et paient des coûts d'énergie à domicile, ou qui vivent dans un foyer de soins de longue durée public et paient leur hébergement. Le crédit ontarien pour les coûts d'énergie et les impôts fonciers est l'un des trois crédits que la Prestation Trillium verse ensemble. L'ARC décide à partir de votre déclaration de revenus.",
  "Pour l'année de prestations de juillet 2026 à juin 2027, le crédit pour les coûts d'énergie et les impôts fonciers paie jusqu'à 1 488 $ si vous avez 65 ans ou plus (1 307 $ de 18 à 64 ans). Vous en faites la demande en produisant votre déclaration de revenus et le formulaire ON-BEN chaque année — produisez-la même sans revenu.",
  "https://www.ontario.ca/fr/page/prestation-trillium-de-lontario","ontario.ca"),
 ("Pension de la Sécurité de la vieillesse (SV)","money","province","Fédéral · partout au Canada",
  "Une pension fédérale mensuelle pour les personnes de 65 ans et plus, fondée surtout sur l'âge et les années vécues au Canada après 18 ans — pas sur les antécédents de travail. Quarante ans au Canada après 18 ans donnent une pension complète; dix ans, si vous vivez au Canada, donnent une pension partielle. Service Canada décide.",
  "Paiement mensuel maximal pour octobre à décembre 2026 : 762,50 $ de 65 à 74 ans et 838,75 $ à 75 ans et plus — la pension augmente automatiquement de 10 % le mois suivant votre 75e anniversaire. Les montants sont indexés quatre fois par année.",
  "https://www.canada.ca/en/services/benefits/publicpensions/old-age-security/benefit-amount.html","canada.ca (page en anglais)"),
 ("Supplément de revenu garanti (SRG)","money","province","Fédéral · partout au Canada",
  "Un complément mensuel non imposable versé en plus de la SV aux pensionnés de la SV à faible revenu. Vous devez d'abord être admissible à la SV; le montant dépend de votre revenu et de votre situation conjugale et est recalculé chaque juillet à partir de votre déclaration de revenus — produire ses impôts est essentiel.",
  "Pour octobre à décembre 2026, un pensionné seul, veuf ou divorcé dont le revenu est inférieur à 23 112 $ peut recevoir jusqu'à 1 138,90 $ par mois. La page officielle le dit sans détour : les montants maximaux ne sont pas garantis — votre montant réel dépend de votre revenu.",
  "https://www.canada.ca/en/services/benefits/publicpensions/old-age-security/guaranteed-income-supplement/benefit-amount.html","canada.ca (page en anglais)"),
 ("Allocation et Allocation au survivant","money","province","Fédéral · partout au Canada",
  "Les deux prestations du programme de la SV pour les personnes de 60 à 64 ans — trop jeunes pour la SV. L'Allocation s'adresse au conjoint ou partenaire d'une personne qui reçoit la SV et qui est admissible au SRG. L'Allocation au survivant s'adresse à une personne veuve de 60 à 64 ans qui ne s'est pas remariée et n'a pas entrepris une nouvelle union de fait. Les deux sont fondées sur le revenu et cessent à 65 ans.",
  "Maximums pour octobre à décembre 2026 : jusqu'à 1 448,06 $ par mois pour l'Allocation (revenu combiné inférieur à 42 768 $) et jusqu'à 1 726,18 $ pour l'Allocation au survivant (revenu inférieur à 31 152 $). Depuis le 1er octobre 2025, les personnes visées par un engagement de parrainage ne peuvent pas recevoir ces prestations pendant le parrainage.",
  "https://www.canada.ca/en/services/benefits/publicpensions/old-age-security/guaranteed-income-supplement/allowance-survivor/eligibility.html","canada.ca (page en anglais)"),
 ("Pension de retraite du Régime de pensions du Canada (RPC)","money","province","Fédéral · partout au Canada",
  "Une pension de retraite mensuelle imposable fondée sur vos cotisations, vos gains et l'âge auquel vous la commencez — elle peut commencer de 60 à 70 ans, 65 ans étant l'âge normal. Service Canada décide; elle est distincte de la SV.",
  "Maximum à 65 ans : 1 507,65 $ par mois (janvier 2026). La moyenne officielle pour les nouveaux bénéficiaires à 65 ans était de 858,34 $ (juillet 2026) — la plupart des gens reçoivent moins que le maximum.",
  "https://www.canada.ca/en/services/benefits/publicpensions/cpp/payment-amounts.html","canada.ca (page en anglais)"),
 ("Régime canadien de soins dentaires (RCSD)","money","province","Fédéral · partout au Canada",
  "Une aide fédérale pour les coûts de santé buccodentaire destinée aux résidents du Canada de tout âge qui n'ont pas accès à une assurance dentaire privée et dont le revenu familial est plus faible. Les aînés ont été le premier groupe inscrit, mais le régime n'est pas réservé aux aînés. Le régime décide.",
  "Les quatre conditions doivent tenir : aucun accès à une assurance ou à une couverture dentaire privée, une déclaration de revenus produite au Canada par vous (et votre conjoint ou partenaire), un revenu familial net rajusté inférieur à 90 000 $, et la résidence au Canada aux fins de l'impôt. La couverture court par périodes annuelles se terminant le 30 juin, avec renouvellement requis.",
  "https://www.canada.ca/en/services/benefits/dental/dental-care-plan/qualify.html","canada.ca (page en anglais)"),
 ("Crédit d'impôt pour personnes handicapées (CIPH)","money","province","Fédéral · partout au Canada",
  "Un crédit d'impôt fédéral non remboursable pour une personne qui a une déficience grave et prolongée des fonctions physiques ou mentales — ou un membre de la famille qui la soutient et dont elle dépend. L'approbation ouvre aussi la porte au régime enregistré d'épargne-invalidité et à la Prestation canadienne pour les personnes handicapées. C'est l'ARC, et non le professionnel de la santé, qui décide.",
  "Faites la demande avec le formulaire T2201 : la partie A par vous, la partie B par un professionnel de la santé. L'approbation repose sur la façon dont la déficience affecte la vie quotidienne — des limitations marquées dans des activités comme marcher, entendre, s'habiller, se nourrir ou les fonctions mentales — et non sur le seul nom d'un diagnostic.",
  "https://www.canada.ca/en/revenue-agency/services/forms-publications/publications/rc4064/disability-related-information.html","canada.ca (page en anglais)"),
 ("Prestation canadienne pour les personnes handicapées","money","province","Fédéral · partout au Canada",
  "Pour les personnes handicapées de 18 à 64 ans qui ont été approuvées pour le crédit d'impôt pour personnes handicapées, qui sont des résidentes du Canada aux fins de l'impôt et qui ont produit leur déclaration de revenus fédérale — le conjoint ou partenaire doit aussi l'avoir produite, le cas échéant. Service Canada décide.",
  "Les paiements ont commencé en juillet 2025. Pour juillet 2026 à juin 2027, le maximum est de 204,20 $ par mois, fondé sur la déclaration de 2025; le montant est fondé sur le revenu, réévalué chaque année et ajusté selon l'inflation. L'approbation du CIPH est la porte d'entrée — voir cette entrée.",
  "https://www.canada.ca/en/services/benefits/disability/canada-disability-benefit.html","canada.ca (page en anglais)"),
 ("Crédit canadien pour aidant naturel","money","province","Fédéral · partout au Canada",
  "Un crédit d'impôt fédéral non remboursable si vous soutenez un conjoint, un partenaire ou une personne à charge qui a une déficience mentale ou physique et qui compte régulièrement sur vous pour la nourriture, le logement et l'habillement. Le critère est différent et moins élevé que celui du crédit d'impôt pour personnes handicapées, et aucun T2201 n'est exigé automatiquement.",
  "Montants sur la page de l'ARC au moment de la vérification le 2026-12-21 : 2 687 $ sur les principales lignes pour personnes à charge et jusqu'à 8 601 $ pour un conjoint ou une personne à charge admissible. Demandé dans la déclaration de revenus (annexe 5); l'ARC peut demander une déclaration signée d'un professionnel de la santé.",
  "https://www.canada.ca/en/revenue-agency/services/tax/individuals/topics/about-your-tax-return/tax-return/completing-a-tax-return/deductions-credits-expenses/canada-caregiver-amount.html","canada.ca (page en anglais)"),
 ("Cliniques d'impôts gratuites — Programme communautaire des bénévoles en matière d'impôt (PCBMI)","money","province","Fédéral · partout au Canada",
  "Pour les personnes qui ont un revenu modeste et une situation fiscale simple — les revenus de pension, de prestations et d'emploi conviennent; le travail autonome, les revenus de location et les gains en capital ne conviennent pas. Les organismes communautaires accueillent les cliniques et fixent leurs propres seuils autour des niveaux suggérés par le programme (environ 40 000 $ pour une personne seule).",
  "Des bénévoles de cliniques gratuites remplissent et produisent votre déclaration avec vous — en personne, par dépôt, ou par téléphone ou vidéo. Produire sa déclaration, c'est ce qui garde en vie le SRG, le SRAG, la Prestation Trillium et le crédit pour aidant naturel — cette aide gratuite protège donc de l'argent réel.",
  "https://www.canada.ca/en/revenue-agency/services/tax/individuals/community-volunteer-income-tax-program.html","canada.ca (page en anglais)"),
 ("Programme ontarien d'aide relative aux frais d'électricité (POAFE)","money","province","Toute la province",
  "Un crédit mensuel sur la facture d'électricité pour les ménages dont la taille et le revenu après impôt se situent dans les niveaux du programme. Il n'est pas réservé aux aînés — les aînés y sont admissibles selon le même critère de revenu. Vous devez présenter une demande; le programme décide.",
  "Les crédits habituels vont de 35 $ à 75 $ par mois, avec des crédits plus élevés (de 52 $ à 113 $) pour les ménages autochtones, les utilisateurs de chauffage électrique et les personnes qui utilisent certains appareils médicaux à forte consommation d'électricité. Les crédits durent deux ans avant une nouvelle demande — ou cinq ans si vous avez 65 ans ou plus.",
  "https://www.oeb.ca/fr/consommateurs/programmes-daide-denergie/programme-ontarien-daide-relative-aux-frais-delectricite","oeb.ca"),
 ("Programme d'aide aux impayés d'énergie (AIE)","money","province","Ontario seulement",
  "Pour les personnes en retard sur leur facture d'électricité ou de gaz naturel qui risquent une interruption et qui respectent les niveaux de revenu du programme pour la taille de leur ménage. C'est une aide d'urgence pour une facture en souffrance, pas un soutien continu.",
  "Jusqu'à 650 $ pour une facture d'électricité ou de gaz naturel — 780 $ pour l'électricité si votre domicile est chauffé à l'électricité — et jamais plus que ce que vous devez. La subvention est versée directement à votre service public, pas à vous. Vous présentez votre demande par l'entremise d'un organisme d'accueil figurant sur la liste; dès qu'il avise votre service public, l'interruption est suspendue pendant l'étude de la demande.",
  "https://www.ontario.ca/fr/page/la-gestion-des-couts-denergie-de-la-maison","ontario.ca"),
 ("Crédits d'impôt fédéraux pour la rénovation domiciliaire (CIAD et CIRHM)","housing","province","Fédéral · partout au Canada",
  "Deux crédits différents pour une personne admissible de 65 ans ou plus, ou admissible au crédit d'impôt pour personnes handicapées. Le crédit d'impôt pour l'accessibilité domiciliaire (CIAD) aide à payer des rénovations permanentes qui rendent un domicile existant plus sûr ou plus accessible. Le crédit d'impôt pour la rénovation d'habitations multigénérationnelles (CIRHM) sert à créer un logement secondaire autonome pour que cette personne puisse vivre avec sa famille. L'ARC décide des deux.",
  "CIAD : demandez jusqu'à 20 000 $ par année de dépenses admissibles, comme crédit non remboursable. CIRHM : remboursable, 14,5 % de jusqu'à 50 000 $ de coûts admissibles (maximum de 7 250 $), une fois par personne admissible au cours de sa vie. À compter de l'année d'imposition 2026, la même dépense ne peut plus être demandée à la fois comme dépense d'accessibilité domiciliaire et comme frais médical.",
  "https://www.canada.ca/en/revenue-agency/services/tax/individuals/topics/about-your-tax-return/tax-return/completing-a-tax-return/deductions-credits-expenses/line-31285-home-accessibility-expenses.html","canada.ca (page en anglais)"),
 ("Toronto — annulation et report de l'augmentation des taxes foncières","housing","regional","Ville de Toronto seulement",
  "Pour les propriétaires de Toronto qui possèdent et occupent leur résidence principale et qui sont des aînés à faible revenu (65 ans et plus, ou de 60 à 64 ans recevant le SRG ou l'Allocation; le report et les remboursements comprennent aussi les personnes de 50 ans et plus qui touchent une pension enregistrée) ou des personnes qui reçoivent des prestations d'invalidité. La Ville décide. Les autres municipalités ont leurs propres programmes, ou aucun — il n'existe pas de report unique à l'échelle de l'Ontario.",
  "Le revenu combiné du ménage ne doit pas dépasser 62 000 $, et vous devez présenter une nouvelle demande chaque année. L'annulation supprime l'augmentation de taxes de l'année; le report la repousse. La Ville n'accepte pas les demandes pour 2026 — elle commencera à accepter les demandes pour ces programmes au printemps 2027.",
  "https://www.toronto.ca/services-payments/property-taxes-utilities/property-tax/property-tax-water-solid-waste-relief-and-rebate-programs/property-tax-and-utility-relief-program/","toronto.ca (page en anglais)"),
 ("Subvention ontarienne aux personnes âgées propriétaires pour l'impôt foncier","housing","province","Ontario seulement",
  "Pour les aînés à revenu faible ou modéré qui ont payé des taxes foncières ontariennes sur un domicile qu'ils possédaient et occupaient comme résidence principale, qui avaient 64 ans ou plus au 31 décembre précédent et qui résidaient en Ontario. Limites de revenu : moins de 50 000 $ pour un aîné seul, moins de 60 000 $ combinés pour un couple.",
  "Jusqu'à 500 $ par année, selon le revenu familial net rajusté — les 500 $ complets à 35 000 $ ou moins (personne seule) ou à 45 000 $ ou moins (couple). Demandez-la dans votre déclaration de revenus avec le formulaire ON-BEN, en déclarant les taxes foncières payées à la ligne 61120.",
  "http://www.ontario.ca/page/senior-homeowners-property-tax-grant","ontario.ca (page en anglais)"),
 ("Programme d'abordabilité énergétique (PAE) — améliorations énergétiques gratuites du domicile","housing","province","Ontario seulement",
  "Pour les Ontariens admissibles selon le revenu qui possèdent, louent ou louent à bail leur domicile et qui détiennent le compte du service public — y compris les résidents de logements sociaux admissibles et tout membre d'une communauté située dans une réserve. Les limites de revenu augmentent avec la taille du ménage; pour le volet de soutien complet, une personne seule signifie 49 233 $ avant impôt ou moins. Économisez l'énergie décide.",
  "Tout est gratuit : une évaluation énergétique à domicile et, selon le domicile, de l'isolation, du calfeutrage, un thermostat intelligent, des appareils efficaces, de l'éclairage et plus encore. Enbridge Gas offre un programme partenaire, le programme d'isolation hivernale des maisons, offert conjointement avec celui-ci. Téléphone : 1 844 770-3148.",
  "https://www.saveonenergy.ca/For-Your-Home/Energy-Affordability-Program","saveonenergy.ca (page en anglais)"),
 ("Ville d'Ottawa — programmes de report des taxes foncières","housing","regional","Ville d'Ottawa seulement",
  "Pour les personnes âgées à faible revenu et les personnes handicapées à faible revenu qui possèdent leur domicile à Ottawa. La Ville offre deux programmes de report — total et partiel — et vous devez présenter une demande chaque année pour établir ou confirmer votre admissibilité. La Ville décide.",
  "Un report repousse les taxes foncières au lieu de les annuler. Ottawa offre aussi un report correspondant pour les frais des services d'eau pour les mêmes groupes. Contact du programme : taxdeferralprogram@ottawa.ca, 613-580-2444.",
  "https://ottawa.ca/fr/famille-et-services-sociaux/personnes-ainees/services-et-soutiens/soutien-financier-pour-les-personnes-ainees","ottawa.ca"),
 ("Ville de Hamilton — programmes d'aide fiscale","housing","regional","Ville de Hamilton seulement",
  "Pour les propriétaires de Hamilton qui occupent leur domicile comme résidence principale et le possèdent depuis au moins un an. Le cycle 2026 utilise les évaluations fiscales de 2025 : le remboursement et les deux reports utilisent une limite de revenu combiné du propriétaire et du conjoint de 44 568 $.",
  "Trois programmes sur une seule page de la Ville : un remboursement de taxes pour les aînés (65 ans et plus) de 241 $ (valeur évaluée d'au plus 505 694 $), plus un remboursement de services publics pour aînés de 175 $ avec un compte d'eau à compteur; un report de la seule augmentation de taxes, sans intérêt; et un report complet des taxes à 4,45 % d'intérêt pour 2026 (frais de demande de 200 $ plus TVH; renouvellement annuel de 100 $ plus TVH). Présentez votre demande par la poste ou en personne — les demandes par courriel ne sont plus acceptées.",
  "https://www.hamilton.ca/home-neighbourhood/property-taxes/property-tax-billing/tax-assistance-programs","hamilton.ca (page en anglais)"),
 ("Ville de Mississauga — remboursement de taxes pour les résidents à faible revenu","housing","regional","Ville de Mississauga seulement",
  "Pour les résidents de Mississauga qui possèdent et habitent leur domicile, qui ont 65 ans ou plus ou un handicap, qui ont un faible revenu et qui reçoivent une prestation fondée sur le revenu comme le Supplément de revenu garanti ou le POSPH. Les copropriétaires qui ne sont pas des conjoints doivent tous recevoir le SRG ou le POSPH.",
  "Un remboursement annuel de taxes foncières — le guide d'aide financière aux personnes âgées de la Ville indique 601 $ au taux de 2026. Présentez une demande chaque année avant le 31 décembre; les années passées ne peuvent pas être demandées. L'admissibilité donne aussi droit à la subvention de la Ville pour les frais d'eaux pluviales. C'est un remboursement, pas un report.",
  "https://mississauga.ca/services-and-programs/property-taxes/apply-for-a-tax-rebate/tax-rebate-for-residents-with-low-income/","mississauga.ca (page en anglais)"),
 ("Ville de Vaughan — aide fiscale aux propriétaires aînés","housing","regional","Ville de Vaughan seulement",
  "Pour les résidents de Vaughan de 65 ans ou plus qui reçoivent le Supplément de revenu garanti et qui possèdent et occupent leur domicile de Vaughan depuis plus d'un an. La Ville décide.",
  "Un crédit d'impôt de 406 $ pour l'année d'imposition 2027 — une subvention pure et simple, sans remboursement. Les demandes pour l'année d'imposition 2027 sont dues au plus tard le 31 mars 2027 et se font chaque année. Vaughan offre aussi un report distinct des taxes foncières pour les aînés et les personnes handicapées, demandé chaque année avant le 30 septembre.",
  "https://www.vaughan.ca/residential/property-tax-assessment/tax-payments-and-assistance","vaughan.ca (page en anglais)"),
 ("Région de Niagara — report des augmentations de taxes foncières","housing","regional","Région de Niagara seulement",
  "Pour les propriétaires de Niagara qui ont 65 ans ou plus et reçoivent le Supplément de revenu garanti, ou qui ont un handicap et reçoivent le POSPH — et qui possèdent et occupent leur résidence principale à Niagara depuis au moins un an, avec les taxes foncières payées en entier. La Région décide.",
  "Le programme reporte l'augmentation annuelle de taxes — pas la facture entière — jusqu'à ce qu'elle devienne payable selon les règles du programme. Présentez votre demande avant le 28 février de l'année suivante par l'entremise du bureau des taxes de votre ville.",
  "https://www.niagararegion.ca/government-and-council/budget-and-finance/property-taxes","niagararegion.ca (page en anglais)"),
 ("Ville de Brampton — programme d'aide pour les taxes foncières","housing","regional","Ville de Brampton seulement",
  "Pour les propriétaires de Brampton qui ont 65 ans ou plus et reçoivent le Supplément de revenu garanti, ou qui reçoivent le POSPH — qui possèdent leur domicile depuis au moins un an et l'occupent comme résidence principale dans la catégorie résidentielle/agricole. La Ville décide.",
  "Un remboursement de taxes foncières de 590 $ pour 2026, indexé selon l'inflation. Présentez une demande chaque année avant le 31 décembre. C'est un remboursement, pas un report.",
  "https://www.brampton.ca/EN/residents/Taxes-Assessment/taxation/Pages/tax-adjustments-rebates.aspx","brampton.ca (page en anglais)"),
 ("Ville de Markham — aide fiscale et report pour les aînés","housing","regional","Ville de Markham seulement",
  "Pour les propriétaires de Markham de 65 ans ou plus qui reçoivent le Supplément de revenu garanti; le report couvre aussi les personnes handicapées à faible revenu. Résidence principale seulement. La Ville décide.",
  "Deux programmes sur une seule page de la Ville : un programme d'aide pour les taxes foncières des aînés à faible revenu (frais de retard sur les arriérés annulés, plus un plan de remboursement sans intérêt) et un programme de report d'impôt pour les aînés et les personnes à faible revenu qui reporte l'augmentation annuelle de taxes — les montants reportés et impayés totaux sont plafonnés à 75 % de la valeur évaluée, et la demande se fait avant le 30 septembre.",
  "https://www.markham.ca/permits-licences-taxes/property-taxes/tax-relief-and-rebates","markham.ca (page en anglais)"),
 ("Région de Durham — report lié à la réévaluation pour les aînés à faible revenu","housing","regional","Région de Durham seulement",
  "Pour les propriétaires de Durham de 65 ans ou plus qui reçoivent le Supplément de revenu garanti, ou qui sont admissibles au POSPH, pour une résidence principale dans la région de Durham. La Région établit le programme; votre municipalité locale l'administre.",
  "Le programme reporte les augmentations de taxes foncières liées à la réévaluation qui dépassent 5 % ou 100 $. Présentez votre demande par l'entremise du bureau des taxes de votre ville — la page des taxes foncières de la Région explique le programme et mène plus loin.",
  "https://www.durham.ca/regional-government/property-taxes/","durham.ca (page en anglais)"),
 ("Ville de Windsor — report d'impôt pour les aînés à faible revenu et les personnes handicapées","housing","regional","Ville de Windsor seulement",
  "Pour les propriétaires d'une maison unifamiliale à Windsor qui en font leur résidence principale, lorsque le propriétaire ou le conjoint est un aîné à faible revenu de 65 ans ou plus recevant le Supplément de revenu garanti (ou Ontario au travail), ou une personne handicapée à faible revenu recevant le POSPH. La Ville décide.",
  "Le programme reporte la seule augmentation annuelle de taxes — pas la facture entière. Les montants approuvés ne sont pas dus et ne portent ni pénalité ni intérêt pendant le report; le montant reporté devient payable lorsque la propriété est vendue ou passe à quelqu'un d'autre que la personne admissible ou son conjoint. Les demandes sont dues au plus tard le dernier jour de février pour l'augmentation de l'année précédente (pour 2026, au plus tard le 28 février 2027). Contact : 311 ou 519-255-2489.",
  "https://www.citywindsor.ca/city-hall/taxes-and-assessment/tax-rebates-and-relief","citywindsor.ca (page en anglais)"),
 ("Région de Halton — report complet des taxes foncières pour les personnes âgées","housing","regional","Région de Halton seulement",
  "Pour les propriétaires de Halton qui ont au moins 65 ans, qui vivent dans le domicile comme résidence principale depuis quatre ans, dont le revenu brut avant impôt combiné (le demandeur et les propriétaires inscrits de la propriété) est inférieur à 69 500 $, dont les taxes des années précédentes sont payées en entier, qui ne possèdent aucune autre propriété à Halton et qui ne participent à aucun autre programme de report ou de remboursement. Chaque propriétaire inscrit doit être admissible. La Région décide.",
  "La facture de taxes annuelle entière peut être reportée, sans intérêt, en vertu du règlement 20-16 : des frais d'administration uniques de 200 $ s'ajoutent au report; la demande initiale est gratuite et le renouvellement chaque année avant le 30 septembre est gratuit. La période de demande pour 2026 est terminée; un nouveau formulaire est attendu au printemps 2027. Présentez votre demande par l'entremise de l'hôtel de ville de votre ville.",
  "https://www.halton.ca/the-region/finance-and-transparency/property-taxes/older-adults-property-tax-deferral-program","halton.ca (page en anglais)"),
 ("Ville de Peterborough — crédit d'aide pour les taxes foncières","housing","regional","Ville de Peterborough seulement",
  "Pour les propriétaires de Peterborough qui ont possédé et occupé leur domicile du 1er janvier au 31 décembre de l'année précédente et qui répondent à l'un des critères suivants : un aîné à faible revenu de 65 ans ou plus recevant le SRG ou le SRAG; un aîné à faible revenu de 55 à 64 ans dont le revenu imposable combiné est inférieur à 30 000 $ par année; ou une personne handicapée à faible revenu recevant le POSPH. Règlement 24-083. La Ville décide.",
  "Un crédit d'impôt de 424 $. La date limite sur la page de la Ville est le vendredi 5 février 2027. Questions : 705-742-7777, poste 1865, ou tax@peterborough.ca. C'est le programme de la Ville — aucun programme distinct du comté de Peterborough n'a été vérifié.",
  "https://www.peterborough.ca/TaxAssistance","peterborough.ca (page en anglais)"),
 ("Ville de Kawartha Lakes — remboursement de taxes pour les aînés à faible revenu et les personnes handicapées","housing","regional","Ville de Kawartha Lakes seulement",
  "Pour les aînés à faible revenu et les propriétaires handicapés admissibles de la Ville de Kawartha Lakes. La Ville décide.",
  "Un remboursement pouvant atteindre 300 $, appliqué comme crédit aux versements de taxes futurs (aucun remboursement en argent) — avec un plan mensuel préautorisé, il s'applique au paiement de rapprochement; avec un plan par versements, au versement de septembre. La page de la Ville montre encore le cycle 2026 (date limite du 30 juin 2026, maintenant passée) — vérifiez la page pour le cycle en cours avant de vous fier à une date. Téléphone de la Ville : 705-324-9411 ou 1-888-822-2225.",
  "https://www.kawarthalakes.ca/property-environment/property-taxes/tax-rebates","kawarthalakes.ca (page en anglais)"),
]

FR_NAV_CATS=[("all","Tous"),("homecare","Soins et aide à domicile"),("respite","Répit et aidants"),("access","Accès et équipement"),("money","Argent et prestations"),("housing","Logement et taxes")]
FR_NAV_SCOPES=[("all","Partout"),("province","Toute la province"),("varies","Varie localement"),("regional","Une région ou une ville")]
FR_NAV_CHECKED="2026-12-22"
def _fr_nav_rows():
    out=[]
    for i,(name,cat,scope,region,who,fact,url,src) in enumerate(FR_NAV_PROGRAMS):
        out.append(f'''<div class="nrow" data-ncat="{cat}" data-nreg="{scope}"><span class="idxn sm">{i+1:02d}</span><span class="grow"><b class="t"><a href="{url}" style="color:var(--ink)">{name}</a></b><p><b>Qui :</b> {who}</p><p><b>Les faits :</b> {fact}</p><p class="nsrc">Région : {region} · Source : <a href="{url}">{src}</a> · vérifié le {FR_NAV_CHECKED}</p></span></div>''')
    out.append('''<div class="nrow" data-ncat="housing" data-nreg="province"><span class="idxn sm">44</span><span class="grow"><b class="t">Crédit d'impôt aux aînés pour la sécurité à domicile — terminé</b><p><b>Qui :</b> pour les dépenses admissibles de 2021 et 2022 seulement.</p><p><b>Les faits :</b> ce crédit est terminé — il figure ici pour que personne ne perde son temps à le chercher. Les programmes terminés restent sur cette page, étiquetés comme tels.</p><p class="nsrc">Région : Ontario seulement · Source : <a href="https://www.ontario.ca/page/seniors-finances">ontario.ca (page en anglais)</a> · vérifié le 2026-12-22</p></span></div>''')
    out.append('''<div class="nrow" data-ncat="housing" data-nreg="province"><span class="idxn sm">45</span><span class="grow"><b class="t">Prêt canadien pour des maisons plus vertes — fermé</b><p><b>Qui :</b> fermé aux nouvelles demandes le 1er octobre 2025.</p><p><b>Les faits :</b> les participants existants continuent selon leurs ententes signées. Un deuxième programme terminé, gardé visible pour la même raison.</p><p class="nsrc">Région : Fédéral · partout au Canada · Source : <a href="https://natural-resources.canada.ca/energy-efficiency/homes/canada-greener-homes-initiative/canada-greener-homes-loan">canada.ca (page en anglais)</a> · vérifié le 2026-12-22</p></span></div>''')
    return "\n".join(out)
FR_NAV_CATBAR="".join(f'<button type="button" data-nv="{v}" aria-pressed="{"true" if v=="all" else "false"}" class="{"on" if v=="all" else ""}">{l}</button>' for v,l in FR_NAV_CATS)
FR_NAV_REGBAR="".join(f'<button type="button" data-nv="{v}" aria-pressed="{"true" if v=="all" else "false"}" class="{"on" if v=="all" else ""}">{l}</button>' for v,l in FR_NAV_SCOPES)
write("fr-navigator.html", page("Navigateur des programmes et du financement","navigator", f'''
<section class="bare" style="padding-top:6px">
 <p class="crumb">Porte publique · en français</p>
 <h1 class="ptitle">Navigateur des programmes et du financement</h1>
 <p class="desc" style="font-size:15.5px;color:var(--mut);max-width:720px">Quarante-trois programmes — ontariens, fédéraux et municipaux — qui aident les aînés, les personnes handicapées et les aidants naturels de l'Ontario à payer les soins, l'équipement, le logement, les médicaments et les taxes. Chacun est vérifié auprès de sa source officielle — la date de vérification est imprimée sur l'entrée — avec le lien officiel à côté. Deux programmes terminés restent affichés, étiquetés, pour que personne ne perde son temps à les chercher.</p>
 <p class="note" style="margin-top:10px"><b>Version française en attente de révision :</b> les noms des programmes et les liens suivent le libellé français officiel de chaque programme, là où il est publié; le reste du texte a été traduit par Muse et <b>attend une révision par une personne bilingue avant le lancement</b> — cette révision est une condition du lancement (condition 8 du plan de lancement), pas une formalité. Là où aucune page officielle française n'a été vérifiée, l'entrée mène à la page anglaise et le dit dans sa ligne de source.</p>
</section>
<div class="stickybar" role="search">
 <div class="srow"><input id="nq" type="search" placeholder="Rechercher un programme — par exemple médicaments, taxes, répit…" aria-label="Rechercher dans les programmes"></div>
 <div class="chipbar" id="ncatbar" role="group" aria-label="Filtrer par sujet">{FR_NAV_CATBAR}</div>
 <div class="chipbar" id="nregbar" role="group" aria-label="Filtrer par portée">{FR_NAV_REGBAR}</div>
 <p class="note" id="ncount" role="status" style="margin-top:8px"></p>
</div>
<section class="surface sheet" style="margin-top:14px">
 <div class="secthead"><h2>Tous les programmes, dans l'ordre</h2><span class="srcnote" style="margin-left:auto">Vérifiés en décembre 2026</span></div>
 <div id="nlist">
{_fr_nav_rows()}
 </div>
 <p class="note" id="nempty" hidden>Aucun programme ne correspond à cette recherche et à ces filtres. Essayez un mot plus court, ou composez le <b>2-1-1</b> — gratuit, confidentiel, 24 heures sur 24 — et un navigateur communautaire cherchera avec vous.</p>
 <p class="note"><b>Comment cette page reste honnête :</b> chaque entrée a été vérifiée auprès de sa source officielle en décembre 2026, et chaque entrée imprime sa propre date de vérification. Les montants changent — le SRG chaque juillet, la SV et le RPC chaque trimestre — alors le lien officiel à côté de chaque entrée est la source qui fait foi, pas cette page. Un programme que nous ne pouvons pas confirmer à sa source officielle n'est pas publié. Version anglaise : <a href="navigator.html">Funding &amp; service navigator</a>.</p>
</section>
<script>
(function(){{
 var cat='all', reg='all', q='';
 var rows=[].slice.call(document.querySelectorAll('#nlist .nrow'));
 var empty=document.getElementById('nempty');
 function apply(){{
  var n=0;
  rows.forEach(function(r){{
   var ok=(cat==='all'||r.dataset.ncat===cat)&&(reg==='all'||r.dataset.nreg===reg)&&(!q||r.textContent.toLowerCase().indexOf(q)>-1);
   r.style.display=ok?'':'none'; if(ok)n++;
  }});
  if(empty)empty.hidden=n>0;
  var cnt=document.getElementById('ncount'); if(cnt)cnt.textContent=n+' programmes affichés sur '+rows.length;
 }}
 function wire(id,set){{ var bar=document.getElementById(id); if(!bar)return;
  bar.querySelectorAll('button').forEach(function(b){{ b.addEventListener('click',function(){{ bar.querySelectorAll('button').forEach(function(x){{x.classList.remove('on');x.setAttribute('aria-pressed','false');}}); b.classList.add('on'); b.setAttribute('aria-pressed','true'); set(b.dataset.nv); apply(); }}); }}); }}
 wire('ncatbar',function(v){{cat=v;}}); wire('nregbar',function(v){{reg=v;}});
 var inp=document.getElementById('nq'); if(inp)inp.addEventListener('input',function(){{ q=inp.value.toLowerCase().trim(); apply(); }});
 apply();
}})();
</script>''', door="public", lang="fr", twin="navigator.html",
 desc="Quarante-trois programmes ontariens, fédéraux et municipaux pour les aînés, les personnes handicapées et les aidants naturels — admissibilité en langage simple, montants vérifiés, liens officiels. Version française en attente d'une révision bilingue avant le lancement."))


# ================= V17: French phase 3 — guide 16 (leaving hospital) in French =================
_fr_mtitle, _fr_body = md_to_html((CONTENT/"16-leaving-hospital-fr.md").read_text())
assert _fr_mtitle
_fr_others = (f'<a class="row" href="guide-retirement-vs-ltc.html">{fthumb("Choosing care","door")}<span class="grow"><b class="t">Prochain guide : Retirement home or long-term care</b><p>Maisons de retraite ou soins de longue durée : comment ils diffèrent vraiment. (Guide en anglais.)</p></span><span class="chev">{ic("chev")}</span></a>'
 f'<a class="row" href="fr-navigator.html">{fthumb("Navigator","door")}<span class="grow"><b class="t">Navigateur des programmes et du financement</b><p>Chaque programme nommé dans ces guides, dans une seule liste — liens officiels, admissibilité en langage simple, dates de vérification.</p></span><span class="chev">{ic("chev")}</span></a>'
 f'<a class="row" href="fr-aging.html">{fthumb("Seniors","home")}<span class="grow"><b class="t">Vieillir chez soi, aînés et aidants naturels</b><p>La porte d\'entrée : les routes pour les aînés, les familles et les aidants naturels.</p></span><span class="chev">{ic("chev")}</span></a>')
write("fr-guide-hopital.html", page("Quitter l'hôpital en Ontario","aging", f'''
<article class="surface sheet">
  <div class="media" style="margin:0">{guide_cover("guide-leaving-hospital.html","Quitter l'hôpital","phone",steps=("Plan par écrit","Chez soi avant tout","Les courts séjours existent","Connaissez les frais"))}<span class="covtag" style="position:absolute;right:12px;bottom:12px;background:rgba(10,8,18,.72);color:#fff;font-size:11px;font-weight:700;padding:5px 10px;border-radius:7px">Couverture illustrative · aucune personne, maison ou dossier réels</span></div>
 <div class="shead"><p class="crumb"><a href="fr-aging.html">Vieillir chez soi</a> › Hôpital et congé · Guide 5 de 12 · version française du guide anglais</p>
 <h1>{_fr_mtitle}</h1><p class="desc">La planification du congé, le coordonnateur de soins de Santé à domicile Ontario à l'hôpital, ce que veut dire un autre niveau de soins (ANS), les options de soins de convalescence et de séjour de courte durée, et ce que les sources officielles disent des frais et du refus d'une offre de lit.</p>
 <div class="phead" style="margin-top:16px"><span class="av dark">H</span>
 <span><span class="who">Hôte <span class="tag teal">Vérifié le 2026-12-22</span></span>
 <span class="meta">Ontario · Vieillir chez soi et aidants naturels · Renseignements généraux · Sources officielles revérifiées le 2026-12-22, imprimées dans le guide</span></span></div></div>
 <div class="pad" style="padding:0 22px"><p class="note"><b>Version française en attente de révision :</b> les noms des programmes et les liens suivent le libellé français officiel de chaque programme, là où il est publié; le reste du texte a été traduit par Muse et <b>attend une révision par une personne bilingue avant le lancement</b> — cette révision est une condition du lancement (condition 8 du plan de lancement), pas une formalité. Là où aucune page officielle française n'a été vérifiée, l'entrée mène à la page anglaise et le dit dans sa ligne de source.</p></div>
 <div class="prose">{_fr_body}</div>
 <div class="pad" style="padding:0 22px 18px">{crisis_block_fr(compact=True)}</div>
</article>
<section class="surface sheet" style="margin-top:14px"><p class="sectlabel">Continuer</p>{_fr_others}</section>''', door="public", lang="fr", twin="guide-leaving-hospital.html",
 desc="Quitter l'hôpital en Ontario : la planification du congé, le coordonnateur de Santé à domicile Ontario, ce que veut dire un autre niveau de soins (ANS), les séjours de courte durée, les frais et le refus d'une offre de lit. Version française en attente d'une révision bilingue avant le lancement."))
print("V17 French phase 3: hospital guide added")

# ================= V18: French phase 4 — guide 18 (powers of attorney) in French =================
_fr18_mtitle, _fr18_body = md_to_html((CONTENT/"18-power-of-attorney-fr.md").read_text())
assert _fr18_mtitle
_fr18_others = (f'<a class="row" href="fr-guide-hopital.html">{fthumb("Hospital","phone")}<span class="grow"><b class="t">Le guide compagnon : Quitter l\'hôpital en Ontario</b><p>La planification du congé, les courts séjours, les frais et le refus d\'une offre de lit. (Guide en français.)</p></span><span class="chev">{ic("chev")}</span></a>'
 f'<a class="row" href="guide-driving-after-80.html">{fthumb("Driving","phone")}<span class="grow"><b class="t">Prochain guide : Driving after 80</b><p>Conduire après 80 ans : le renouvellement, l\'examen médical et la conversation familiale. (Guide en anglais.)</p></span><span class="chev">{ic("chev")}</span></a>'
 f'<a class="row" href="fr-navigator.html">{fthumb("Navigator","door")}<span class="grow"><b class="t">Navigateur des programmes et du financement</b><p>Chaque programme nommé dans ces guides, dans une seule liste — liens officiels, admissibilité en langage simple, dates de vérification.</p></span><span class="chev">{ic("chev")}</span></a>'
 f'<a class="row" href="fr-aging.html">{fthumb("Seniors","home")}<span class="grow"><b class="t">Vieillir chez soi, aînés et aidants naturels</b><p>La porte d\'entrée : les routes pour les aînés, les familles et les aidants naturels.</p></span><span class="chev">{ic("chev")}</span></a>')
write("fr-guide-procuration.html", page("Procurations et mandataires spéciaux en Ontario","aging", f'''
<article class="surface sheet">
  <div class="media" style="margin:0">{guide_cover("guide-power-of-attorney.html","Procurations et mandataires spéciaux","binder",steps=("Deux documents","La trousse gratuite existe","Une liste hiérarchique","Un filet de sécurité nommé"))}<span class="covtag" style="position:absolute;right:12px;bottom:12px;background:rgba(10,8,18,.72);color:#fff;font-size:11px;font-weight:700;padding:5px 10px;border-radius:7px">Couverture illustrative · aucune personne, maison ou dossier réels</span></div>
 <div class="shead"><p class="crumb"><a href="fr-aging.html">Vieillir chez soi</a> › Documents et décisions · Guide 8 de 12 · version française du guide anglais</p>
 <h1>{_fr18_mtitle}</h1><p class="desc">Les deux documents — perpétuelle pour les biens, et pour le soin de la personne — et quand chacun commence à fonctionner. En plus de la trousse officielle gratuite, de ce que « capable » veut dire, de la liste hiérarchique que la loi utilise quand il n'y a pas de document, et du Bureau du tuteur et curateur public comme filet de sécurité.</p>
 <div class="phead" style="margin-top:16px"><span class="av dark">H</span>
 <span><span class="who">Hôte <span class="tag teal">Vérifié le 2026-12-22</span></span>
 <span class="meta">Ontario · Vieillir chez soi et aidants naturels · Renseignements généraux · Sources officielles revérifiées le 2026-12-22, imprimées dans le guide</span></span></div></div>
 <div class="pad" style="padding:0 22px"><p class="note"><b>Version française en attente de révision :</b> les noms des programmes et les liens suivent le libellé français officiel de chaque programme, là où il est publié; le reste du texte a été traduit par Muse et <b>attend une révision par une personne bilingue avant le lancement</b> — cette révision est une condition du lancement (condition 8 du plan de lancement), pas une formalité. Là où aucune page officielle française n'a été vérifiée, l'entrée mène à la page anglaise et le dit dans sa ligne de source.</p></div>
 <div class="prose">{_fr18_body}</div>
 <div class="pad" style="padding:0 22px 18px">{crisis_block_fr(compact=True)}</div>
</article>
<section class="surface sheet" style="margin-top:14px"><p class="sectlabel">Continuer</p>{_fr18_others}</section>''', door="public", lang="fr", twin="guide-power-of-attorney.html",
 desc="Procurations et mandataires spéciaux en Ontario : les deux documents, la trousse gratuite, la liste hiérarchique des mandataires spéciaux et le Bureau du tuteur et curateur public. Version française en attente d'une révision bilingue avant le lancement."))
print("V18 French phase 4: POA guide added")

def fr_region_page(fname, rname, intro, groups, checked="2026-12-22", twin_en="region-ottawa.html", en_label="Ottawa — local resources", desc="Les portes officielles d'Ottawa pour les aînés et les aidants naturels, en français : Santé à domicile Ontario — Champlain, le carrefour Personnes âgées de la Ville et ses programmes de report des taxes foncières, Para Transpo, 211 et Lignesanté Champlain. Version française en attente d'une révision bilingue avant le lancement."):
    gs=""
    for gname, rows in groups:
        gs += f'<div class="secthead"><h2>{gname}</h2></div>'
        for label, desc, url, src in rows:
            gs += (f'<a class="row" href="{url}">{fthumb(label,"pinloc")}<span class="grow"><b class="t">{label}</b>'
                   f'<p>{desc}</p><p class="nsrc">Source : {src}</p></span><span class="chev">{ic("chev")}</span></a>')
    body = f'''
<section class="bare" style="padding-top:6px">
 <p class="crumb"><a href="fr-aging.html" style="color:var(--vio-d);font-weight:700">Vieillir chez soi, aînés et aidants naturels</a> · Ressources locales</p>
 <h1 class="ptitle">{rname} — ressources locales pour les aînés et les aidants naturels</h1>
 <p class="desc" style="font-size:15.5px;color:var(--mut);max-width:720px">{intro}</p>
 <p class="note" style="margin-top:10px"><b>Version française en attente de révision :</b> les noms des programmes et des services suivent le libellé français officiel de chaque source, là où il est publié; le reste du texte a été traduit par Muse et <b>attend une révision par une personne bilingue avant le lancement</b> — cette révision est une condition du lancement (condition 8 du plan de lancement), pas une formalité.</p>
 {crisis_block_fr()}
</section>
<section class="surface sheet" style="margin-top:14px">
{gs}
 <div class="pad" style="padding:2px 22px 18px"><p style="font-size:14.5px;color:#2a2a27">Chaque lien sur cette page mène à une page officielle d'un gouvernement, du système de santé ou d'une municipalité — ou à 211 et à la ligne santé régionale, les répertoires désignés des services communautaires — chacun vérifié le {checked}. Cette page ne publie aucun fournisseur privé et ne prend aucune orientation. Pour une aide personnalisée afin de trouver des services locaux, composez le <b>211</b> — gratuit, confidentiel, 24 heures sur 24. L'argent et les prestations se trouvent dans le <a href="fr-navigator.html" style="color:var(--vio-d);font-weight:750">navigateur des programmes et du financement</a>; les inscriptions locales vérifiées, quand il y en aura, se trouveront dans le répertoire. Version anglaise : <a href="{twin_en}">{en_label}</a>.</p></div>
</section>'''
    write(fname, page(rname, "aging", body, door="public", lang="fr", twin=twin_en,
     desc=desc))

SALC_ROW_FR=("Programme des centres de vie active pour personnes âgées — trouvez le vôtre",
 "Plus de 300 centres offrent plus de 400 programmes partout en Ontario — activités sociales, apprentissage, loisirs et mieux-être pour les personnes âgées, en personne et en ligne. Le localisateur officiel les cherche par code postal ou par ville.",
 "https://www.ontario.ca/fr/page/trouvez-un-programme-dun-centre-de-vie-active-pour-personnes-agees-pres-de-chez-vous","ontario.ca")
fr_region_page("fr-region-ottawa.html","Ottawa",
 "Le système de soins d'Ottawa passe par la direction Champlain de Santé à domicile Ontario, et la Ville offre l'un des programmes aux aînés les plus complets de la province — y compris de vrais reports de taxes foncières. Les services municipaux d'Ottawa sont offerts en français et en anglais; cette page suit le libellé français officiel de chaque source.",
 [("Soins et aide à domicile",[
   ("Santé à domicile Ontario — Champlain (Ottawa)",
    "La porte unique pour l'évaluation des soins à domicile et en milieu communautaire à Ottawa : soins infirmiers et soutien personnel à domicile, répit et coordination des placements. La direction locale d'Ottawa est Champlain; le bureau d'Ottawa est au 4200, rue Labelle, bureau 100. Pour demander des soins ou une évaluation : 1 800 538-0520 ou 613-745-5525; renseignements généraux : 1 833 515-1234.",
    "https://ontariosanteadomicile.ca/champlain/","Santé à domicile Ontario"),
   ("Ville d'Ottawa — Personnes âgées",
    "Le carrefour de la Ville pour les personnes âgées : centres et programmes pour aînés, soutiens communautaires — et les programmes de report des taxes foncières de la Ville pour les aînés et les personnes handicapées à faible revenu (un report total et un report partiel, chacun avec ses propres règles). Le Guide des services et programmes pour les personnes âgées de la Ville est la publication qui accompagne ce carrefour. Ligne des taxes : 613-580-2740.",
    "https://ottawa.ca/fr/famille-et-services-sociaux/personnes-ainees","Ville d'Ottawa"),
   ("211 — Ottawa est desservie par 211 Ontario",
    "Composez le 2-1-1 ou cherchez dans 211 Ontario les services communautaires, sociaux, de santé et gouvernementaux à Ottawa — gratuit, confidentiel, 24 heures sur 24, dans plus de 150 langues. Le service régional de l'Est de 211 Ontario : 613-761-9076 ou 1-877-761-9076; courriel : besoindaide@on.211.ca.",
    "https://211ontario.ca/fr/accueil/","211 Ontario"),
   ("Lignesanté Champlain",
    "Lignesanté Champlain : un répertoire consultable des services de santé et des services communautaires pour Ottawa et la région de Champlain — cliniques, groupes de soutien, soins à domicile, santé mentale et plus encore.",
    "https://www.lignesantechamplain.ca/","Lignesanté Champlain"),
   SALC_ROW_FR]),
  ("Se déplacer",[
   ("OC Transpo — Para Transpo",
    "Le service de transport en commun partagé, accessible sur réservation d'Ottawa, pour les personnes dont le handicap les empêche d'utiliser le transport en commun ordinaire. Para Transpo offre aussi un service rural pour les secteurs ruraux d'Ottawa. Réservations par Mon Para Transpo ou au 613-560-5000, tous les jours de 7 h à 17 h; le service ATS passe par le service de relais Bell au 7-1-1.",
    "https://www.octranspo.com/fr/para-transpo-fr/","OC Transpo")]),
  ("Argent, localement",[
   ("Reports de taxes foncières d'Ottawa — dans le navigateur",
    "Les programmes de report total et partiel des taxes foncières d'Ottawa pour les aînés et les personnes handicapées à faible revenu figurent, avec les autres programmes municipaux d'allègement, dans le navigateur.",
    "fr-navigator.html","Ce site · navigateur des programmes et du financement")])])
fr_region_page("fr-region-toronto.html","Toronto",
 "Les aînés et les aidants naturels de Toronto utilisent les mêmes portes provinciales que tout le monde en Ontario — mais les directions locales, la ligne d'aide et le transport ont des noms et des numéros de Toronto. Les voici, chacune sur sa page officielle. Toronto offre des services en français plus limités qu'Ottawa : là où une source ne publie pas de page en français, la ligne le dit et mène à la page anglaise.",
 [("Soins et aide à domicile",[
   ("Santé à domicile Ontario — Centre-Toronto",
    "La porte unique pour l'évaluation des soins à domicile et en milieu communautaire à Toronto : soins infirmiers et soutien personnel à domicile, répit et coordination des placements. La direction locale de Toronto est Centre-Toronto; son bureau est au 250, rue Dundas Ouest, bureau 305. Pour demander des soins ou une évaluation : 310-2222 (sans indicatif régional) ou 1 833 515-1234.",
    "https://ontariosanteadomicile.ca/centre-toronto/","Santé à domicile Ontario"),
   ("Toronto Seniors Helpline — 416-217-2077",
    "La ligne téléphonique propre à Toronto pour les aînés : information et orientation, services de soutien communautaire, et aide en cas de crise pour les aînés isolés ou à risque. Exploitée par WoodGreen Community Services et financée par la Ville de Toronto. Le carrefour Services aux aînés de la Ville — santé et soins à domicile, logement, loisirs, soutien aux aidants, mauvais traitements envers les aînés — est la page de départ. La Ville ne publie pas ce carrefour en français : son propre répertoire des services aux aînés dirige les lecteurs francophones vers le 211 ou le 311, et la ligne d'aide offre un service d'interprétation dans plus de 100 langues.",
    "https://www.toronto.ca/community-people/children-parenting/seniors-services/","Ville de Toronto (page en anglais)"),
   ("211 Central — le 211 régional de Toronto",
    "Cherchez ou composez le 2-1-1 pour les services communautaires, sociaux, de santé et gouvernementaux partout à Toronto — gratuit, confidentiel, 24 heures sur 24, dans plus de 150 langues. Le 211 régional de Toronto est 211 Central, exploité par Findhelp Information Services; il sert aussi Peel, York et Durham. Son service téléphonique répond en français 24 heures sur 24; son site Web est en anglais.",
    "https://211central.ca/","211 Central (page en anglais)"),
   ("Lignesanté Centre-Toronto",
    "Lignesanté Centre-Toronto : la version en français de TorontoCentralhealthline.ca — un répertoire consultable des services de santé et des services communautaires pour Toronto : cliniques, groupes de soutien, soins à domicile, santé mentale et plus encore, tenu pour cette région.",
    "https://www.lignesantecentre-toronto.ca/","Lignesanté Centre-Toronto"),
   SALC_ROW_FR]),
  ("Se déplacer",[
   ("TTC Wheel-Trans",
    "Le service de transport accessible porte à porte de Toronto pour les personnes dont le handicap les empêche d'utiliser le transport en commun ordinaire pour tout ou partie d'un trajet. Faites votre demande sur les pages Wheel-Trans de la TTC; ligne de réservation : 416-393-4222. La TTC ne publie pas ces pages en français — son site est en anglais seulement.",
    "https://www.ttc.ca/wheel-trans","Toronto Transit Commission (page en anglais)")]),
  ("Argent, localement",[
   ("Allègements de taxes foncières, d'eau et de déchets solides de Toronto — dans le navigateur",
    "Les programmes d'allègement de la Ville de Toronto pour les aînés à faible revenu et les personnes handicapées — annulation ou report de l'augmentation des taxes foncières, et remboursements pour l'eau et les déchets solides — figurent, avec les autres programmes municipaux, dans le navigateur.",
    "fr-navigator.html","Ce site · navigateur des programmes et du financement")])], twin_en="region-toronto.html", en_label="Toronto — local resources", desc="Les portes officielles de Toronto pour les aînés et les aidants naturels, en français là où les sources le publient : Santé à domicile Ontario — Centre-Toronto, Lignesanté Centre-Toronto, 211, et — en anglais, faute de page française — la Toronto Seniors Helpline et Wheel-Trans. Version française en attente d'une révision bilingue avant le lancement.")
fr_region_page("fr-region-nord.html","Nord de l'Ontario — Sudbury et Algoma",
 "La distance est le premier fait des soins dans le Nord, et le Nord-Est est une région désignée pour les services en français : chaque emplacement de Santé à domicile Ontario dans le Nord-Est est désigné pour la prestation de services en français. Voici les portes du Nord-Est — Sudbury, Algoma et au-delà — en français là où les sources le publient, et en anglais, dit clairement, là où elles ne le font pas.",
 [("Soins et aide à domicile",[
   ("Santé à domicile Ontario — Nord-Est",
    "La porte unique pour l'évaluation des soins à domicile et en milieu communautaire dans tout le Nord-Est — Sudbury, Algoma, North Bay, Timmins et Parry Sound : soins infirmiers et soutien personnel à domicile, répit et coordination des placements en foyer de soins de longue durée. Bureaux : North Bay (1164, avenue Devonshire), Parry Sound (6, rue Albert — sur rendez-vous seulement), Sault Ste. Marie (390, rue Bay, 2e étage), Sudbury (40, rue Elm, bureau 41-C) et Timmins (330, avenue Second, bureau 101). Renseignements concernant les patients et renvois : 1 833 515-1234. Relations avec les patients : NE.PatientRelations@ontariohealthathome.ca, 1-888-533-2222 poste 5959. La page le dit elle-même : la plupart des formulaires sont disponibles en anglais seulement.",
    "https://ontariosanteadomicile.ca/nord-est/","Santé à domicile Ontario"),
   ("Lignesanté Nord-Est",
    "Lignesanté Nord-Est : un répertoire consultable des services de santé et des services communautaires pour tout le Nord-Est — cliniques, groupes de soutien, soins à domicile, santé mentale et plus encore. Ses fiches individuelles indiquent lesquelles sont désignées pour la prestation de services en français.",
    "https://www.lignesantenord-est.ca/","Lignesanté Nord-Est"),
   ("211 Nord — un seul numéro pour tout le Nord",
    "Composez le 2-1-1 partout dans le Nord de l'Ontario : gratuit, confidentiel, répondu par de vraies personnes 24 heures sur 24, dans plus de 150 langues. Le 211 du Nord est 211 Nord, exploité par le Lakehead Social Planning Council à Thunder Bay. Son site Web est en anglais; son service téléphonique répond en français.",
    "https://www.211north.ca","211 Ontario Nord · Lakehead Social Planning Council (page en anglais)"),
   SALC_ROW_FR]),
  ("Se déplacer",[
   ("GOVA Plus — Grand Sudbury",
    "Le transport spécialisé de Grand Sudbury pour les usagers inscrits, tous les jours de l'année entre 7 h et minuit. Réservations par l'application GOVA Plus, par courriel à booking@govaplus.ca, ou au 705-670-2300 (7 h à 21 h pour les réservations). Pour les secteurs éloignés au-delà des trajets d'autobus ordinaires, GOVA Zone relie les usagers à un carrefour de mobilité local — réservations au 705-805-1300. La Ville ne publie pas ces pages en français : la ligne mène à la page anglaise.",
    "https://www.greatersudbury.ca/live/transit/gova-plus-specialized-transit/riding-gova-plus/booking-your-trip/","Ville de Grand Sudbury (page en anglais)"),
   ("Parabus — Sault Ste. Marie",
    "Le transport spécialisé, de trottoir à trottoir, de Sault Ste. Marie pour les personnes ayant un handicap physique ou une perte de vision. Un professionnel de la santé remplit une partie de la demande; le traitement prend environ 5 à 10 jours. Réservations jusqu'à deux semaines à l'avance : 705-942-1404. La Ville ne publie pas cette page en français : la ligne mène à la page anglaise.",
    "https://saultstemarie.ca/live/transit/parabus-transit/","Ville de Sault Ste. Marie (page en anglais)")]),
  ("Déplacements pour les soins",[
   ("Subvention pour frais de déplacement dans le Nord",
    "La subvention de l'Ontario pour les résidents du Nord qui doivent parcourir de longues distances pour des soins spécialisés qui ne sont pas offerts localement : au moins 100 km aller simple, 41 cents le kilomètre sur la distance aller-retour, plus une indemnité d'hébergement pour les nuits médicalement nécessaires. Elle couvre une partie des coûts — pas les repas ni les taxis — et la demande se fait dans les 12 mois suivant le traitement. Les districts d'Algoma et de Sudbury sont admissibles. Aucune page française officielle n'a été vérifiée pour ce programme : la ligne mène à la page anglaise.",
    "https://www.ontario.ca/page/northern-health-travel-grant-program","Ontario · ministère de la Santé (page en anglais)")]),
  ("Ville et communauté",[
   ("Ville de Grand Sudbury — Services aux personnes âgées",
    "Le carrefour de Sudbury pour les personnes âgées : rester actif, services communautaires et sociaux (y compris la paramédecine communautaire, le logement et le transport), soins de longue durée et le Manoir Pioneer, accessibilité, et comment s'impliquer. Les services de la Ville se joignent par le 311. La Ville ne publie pas cette page en français : la ligne mène à la page anglaise.",
    "https://www.greatersudbury.ca/live/older-adult-services/","Ville de Grand Sudbury (page en anglais)")])], twin_en="region-northern-ontario.html", en_label="Northern Ontario — local resources", desc="Les portes officielles du Nord-Est de l'Ontario pour les aînés et les aidants naturels, en français là où les sources le publient : Santé à domicile Ontario — Nord-Est, Lignesanté Nord-Est, 211 Nord, et — en anglais, faute de page française — GOVA Plus, Parabus et les services aux personnes âgées de Grand Sudbury. Version française en attente d'une révision bilingue avant le lancement.")
print("V18 French phase 4: Northern region page added")
print("V17 French phase 3: Toronto region page added")
print("V16 French phase 2 added")

# ================= V14: 404 — in-system error page (both builds) =================
write("404.html", page("Page not found","", f'''
<section class="libhead">
 <p class="eyebrow">404 · Not here</p>
 <h1>This page isn't here</h1>
 <p class="stand">The link may be old, the address may have a typo, or the page may have moved while the site was being rebuilt. Nothing is broken on your end. The doors that do exist:</p>
</section>
<section class="bare" style="margin-top:6px">
 <a class="row" href="index.html"><span class="grow"><b class="t">Home</b><p>The front page — the three doors and what this community is.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="guidance.html"><span class="grow"><b class="t">Family guidance</b><p>Seven plain-language guides for Ontario families, with official sources.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="aging.html"><span class="grow"><b class="t">Aging in place &amp; seniors</b><p>The seniors &amp; caregivers entry point, and the funding &amp; service navigator.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="join.html"><span class="grow"><b class="t">Join — choose a door</b><p>Families, or operators. One private door per person.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="navigator.html"><span class="grow"><b class="t">Funding &amp; service navigator</b><p>Ontario and federal programs for seniors, people with disabilities and caregivers — official links, checked dates.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="directory.html"><span class="grow"><b class="t">Local resources</b><p>The official doors that exist today: DSO, 211, Ontario Health atHome, the Caregiver Helpline, the Ombudsman.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="help.html"><span class="grow"><b class="t">Help &amp; crisis routes</b><p>If you came here looking for help: 9-1-1 for danger, 9-8-8 for suicide crisis, and every real door in one place.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="aging.html#regions"><span class="grow"><b class="t">Local resources by region</b><p>Eighteen Ontario regions, each with its official doors — home care, transit, city services.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="guide-paying-home-care.html"><span class="grow"><b class="t">Paying for home care</b><p>What the province pays for, what it doesn't, and what private care really involves.</p></span><span class="chev">{ic("chev")}</span></a>
 <a class="row" href="guide-legal-help.html"><span class="grow"><b class="t">Free legal help &amp; tenant rights</b><p>Care-home and retirement-home tenant rights, and the free legal clinics.</p></span><span class="chev">{ic("chev")}</span></a>
</section>''', door="public"))

# ================= V5: Privacy Policy + Terms / Community Rules (public pages) =================
def _legal(title, tagline, body):
    return page(title, "home", sheet(shead(title, tagline), f'<div class="prose">{body}</div>'),
                door="public")

write("privacy.html", _legal("Privacy Policy",
 "What this community collects, why, and what it never collects. Plain language, written for the preview.",
 """<h2>Preview status</h2>
<p>This policy is written in plain language for the preview and <b>still requires legal review before launch</b>. Until launch, nothing on this site collects a real application: the join and interest forms on this preview save only in your own browser (localStorage), transmit nothing, and create no account. This page describes what will be collected when applications open for real, so you can judge it before you ever apply.</p>
<h2>What would be collected — and only this</h2>
<p>If you apply, the application fields on the join pages are the whole list: your name (a first name or chosen display name is fine for families), your organization and role (operators), your work or invite email, your Ontario region at most, and the screening answers shown on the form. Nothing else. No health information, no documents, no payment details, and <b>never any client or resident information</b> — names, records, incidents, photos or details about the people anyone supports. Sending client information is a removal offence under the community rules, and it is not stored here by design.</p>
<h2>Why</h2>
<p>Application answers are used for one purpose: deciding whether an applicant fits the door they applied to (family or operator), and sending that one decision. Digest opt-ins are separate, unchecked by default, and never a condition of applying.</p>
<h2>Where it would live</h2>
<p>At launch, applications would be held by the community's chosen member platform and its email provider, named on this page before accounts open, with data residency stated. This preview site itself is static pages; it has no server and receives nothing.</p>
<h2>How long it is kept</h2>
<p>Draft rule, to be confirmed at legal review: an application that is not approved is deleted within 90 days of the decision. An approved member's application record is kept only while the membership is active. You can ask what is held about you at any time.</p>
<h2>Your choices: export and deletion</h2>
<p>Any applicant or member can request a copy of everything held about them, or full deletion, through the contact route named on this page at launch. Deletion requests are honoured except where a short moderation log entry (date, door, action, reason category — never post content or client detail) must be retained for safety.</p>
<h2>If something goes wrong</h2>
<p>If personal information is ever exposed, affected people are told directly, what was exposed is stated plainly, and the federal Privacy Commissioner of Canada's guidance is followed. This community is designed around Canada's PIPEDA principles: accountability, identified purposes, consent, limited collection, limited use and retention, accuracy, safeguards, openness, individual access, and a way to challenge compliance.</p>
<h2>Not monitored, not an emergency channel</h2>
<p>This community is <b>not monitored around the clock and is never an emergency channel</b>. In an emergency call <b>9-1-1</b>. Crisis routes are listed on the <a href="help.html">Help page</a> and work whether or not you are a member.</p>"""))

write("terms.html", _legal("Terms &amp; Community Rules",
 "The rules every member accepts: two doors, no client information, general information only.",
 """<h2>Preview status</h2>
<p>These terms are written in plain language for the preview and <b>still require legal review before launch</b>. The community is not launched, no accounts exist, and nothing here creates a contract today. This page states the rules the launch will run on, so nobody is surprised later.</p>
<h2>Two doors, kept separate</h2>
<p>There are two private doors — families and loved ones, and screened operators. Membership in one door never grants access to the other. One account, one door. Anyone found holding access to both doors, or sharing an account, is removed.</p>
<h2>The no-client-information rule</h2>
<p>Never post client or resident information: no names, photos, records, incidents, addresses, dates of birth, or details that could identify a person receiving support — yours or anyone else's. Blank templates and clearly fictional examples only. A first breach is removed and warned; a deliberate or repeated breach ends the membership.</p>
<h2>General information only</h2>
<p>Everything here is general information and peer experience — not legal, clinical, financial or compliance advice, and not a substitute for your own obligations under Ontario law, your funder, or your organization's policies. Verify anything that matters against the official source; the guides link to theirs.</p>
<h2>Not monitored, not an emergency channel</h2>
<p>The community is moderated by humans on a best-effort basis. It is <b>not monitored around the clock and is never an emergency channel</b>. In an emergency call <b>9-1-1</b>; crisis routes are on the <a href="help.html">Help page</a>.</p>
<h2>Pre-approval and moderation</h2>
<p>First posts and comments are held for approval until a member is established. Moderators may remove content or members to protect the doors, the no-client-information rule, or other members, and will say which rule was applied. Vendors may not pitch, recruit or sell inside either door; labelled offers live only where the rules say they do.</p>
<h2>Respect</h2>
<p>Disagree with systems, not people. No harassment, no screenshots leaving the community, no forwarding another member's words outside it. What is shared inside a door stays inside that door.</p>
<h2>Changes</h2>
<p>If these rules change after launch, members are told in the community before the change takes effect, in plain language, with the reason.</p>"""))
print("legal pages added")

print("done")

# ================= V6 launch finalisation (V14: sitemap/robots generated) =================
if LAUNCH:
    import shutil as _sh
    for _a in ["style.css", "manifest.webmanifest", "sw.js", "icon-192.png", "icon-512.png"]:
        _sh.copy2(SITE/_a, OUT/_a)
    for _d in ["downloads", "img", "fonts"]:
        _sh.copytree(SITE/_d, OUT/_d, dirs_exist_ok=True)
    (OUT/"_headers").write_text("/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: no-referrer\n")
    # V14: the form endpoint worker ships with the launch build (inert without secrets).
    _sh.copy2(BASE/"launch-assets"/"_worker.js", OUT/"_worker.js")
    # V14: the moderation preview (admin.html) is a preview-judging tool that
    # renders in operator chrome and names both doors' queues. It must never
    # be publicly reachable in production — remove it from the launch output.
    if (OUT/"admin.html").exists(): (OUT/"admin.html").unlink()
    # V14: sitemap generated from the SEO table itself, so it can never drift
    # from the set of pages that actually received production meta. (Before V14
    # it was copied from a draft in an external pack folder outside the repo.)
    _urls = [CANON_BASE + ("/" if n == "index.html" else "/" + n[:-5]) for n in SEO]
    _sm = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<!-- Ontario Supported Living — LAUNCH sitemap, generated by build.py from the SEO table.',
           '     Only indexable public pages. No member-door URL belongs in this file.',
           '     Host is CANON_BASE in build.py — swap that one constant to the custom domain at launch. -->',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    _sm += [f"  <url><loc>{u}</loc></url>" for u in _urls]
    _sm.append("</urlset>")
    (OUT/"sitemap.xml").write_text("\n".join(_sm) + "\n")
    # V14: robots generated from the built file set: every non-public HTML page
    # (member-door shells, templates, admin, 404) is disallowed; the public
    # layer is crawlable. Same source of truth as the sitemap, opposite sign.
    _priv = sorted(p.name[:-5] for p in OUT.glob("*.html") if p.name not in PUBLIC_PAGES)
    _rb = ["# Ontario Supported Living — LAUNCH robots.txt, generated by build.py.",
           "# Public layer is crawlable. Member-door shells are disallowed here AND",
           "# carry noindex in the build; in production they redirect to Circle / join.",
           "User-agent: *", "Allow: /"]
    _rb += [f"Disallow: /{n}" for n in _priv]
    _rb += ["", f"Sitemap: {CANON_BASE}/sitemap.xml"]
    (OUT/"robots.txt").write_text("\n".join(_rb) + "\n")
    print(f"launch finalisation: assets + _worker.js copied, sitemap ({len(_urls)} URLs) + robots ({len(_priv)} disallowed) generated")
