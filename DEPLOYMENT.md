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
