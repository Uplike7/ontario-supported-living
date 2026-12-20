# Preview deployment — 2026-12-15

Live preview for viewing only: https://ontario-supported-living-preview.pages.dev/

Cloudflare Pages project `ontario-supported-living-preview`, static `site/` only.
No functions, bindings, environment variables, analytics, accounts or forms.

This is not a launch. The working name is not cleared, the community is not
open, examples are labelled, and posting/joining/buying do not work.
Every page carries noindex/nofollow/noarchive, `robots.txt` disallows all,
and `_headers` repeats the noindex directive.

Deploy-safety edits from the local V4 copy:
- Preview strip says "Preview" instead of "Local preview".
- Public home Watch links go to the public join/door page, not into the
  private family Watch space. The labelled preview switcher still reaches
  both doors for viewing.
- Draft template downloads are not hosted: the source links pointed to local
  pack files, the templates are not approved for public download, and the
  printable bundle contains a held worksheet. Resource rows remain visible
  and marked not hosted.
- Moderation/admin preview contains no real data and is labelled internal
  host-only preview; it must never be operator-reachable at launch.

Warning: `build.py` is the original V4 builder and can reintroduce local
template links and the public Watch link. Reapply these deploy-safety edits
before any redeploy. It also references earlier local V2 material, so this
folder alone may not rebuild cleanly.
