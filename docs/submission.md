# Gnome Tavern submission copy

Project name: RealmQuality

Short description (one line):
On-chain quality signals for gno.land realms: structured reviews, content fingerprints, and a gas-free leaderboard, live on Onyx testnet.

Description (paste into the long-form field):
RealmQuality is a gno.land realm where reviewers publish structured quality
assessments of other realms. gno.land makes every realm's source public, but
there is no standard signal for whether a realm is worth using — a new user
still has to read the code and run the tests themselves. RealmQuality makes
that judgement explicit, attributable to a reviewer address, and readable
from the chain with a gas-free query.

A reviewer calls Submit with four integer dimensions (0-100) and a note:
tests (30%), docs (15%), reproducibility (25%), deployment (30%). Total is
computed with integer arithmetic so every node gets the same result. Values
are clamped before scoring. Each assessment is stored with a SHA-256 content
fingerprint over a length-prefixed canonical encoding of the scored fields
plus the note, excluding reviewer and time, so the same evaluation always
produces the same fingerprint. The realm prevents one reviewer from assessing
the same subject twice, aggregates average scores, and exposes a Markdown
leaderboard through Render for gnoweb.

The scoring math is a separate pure package (no realm imports), so other
realms can reuse it without touching registry state. It includes verdict
bands and a drift helper for reviewers building their own tooling.

Live on Onyx (onyx-1):
- scoring package: gno.land/p/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/score (height 1682522)
- registry realm: gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry (height 1682531)
- gnoweb: https://latest.testnets.gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry
- source: https://github.com/xiaohada/realmlens
- demo video: docs/realmquality-demo.mp4 (43s)

A live assessment was submitted at height 1682660 (score 87, fingerprint
7823c165dd4e34895b3573c3fca2f5dcadd25b28f6ec2644151ffe3a7471d534). A repeat
submission returned "error: reviewer already assessed this subject", so the
duplicate guard is verified on chain, not just in unit tests.

Verification: 17 gno tests pass, gno lint clean, GitHub Actions CI runs both
on every push. The fingerprint was cross-checked between the Gno
implementation and an independent Python hashlib implementation.

Why it fits Gnome Tavern: it is developer tooling for the Gno ecosystem,
written in Gno, deployed on a Gno testnet, and useful to anyone evaluating
realms. Source, tests, docs and demo are public. MIT licensed.

Tags: Developer Tools, Infrastructure, Analytics, Gno.land, Reputation
