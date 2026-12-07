# Gnome Tavern submission copy

Project: RealmQuality

Short description:
Score a gno.land realm from repository evidence, record the review on chain, and read a gas-free leaderboard. Live on Onyx testnet.

Description:

RealmQuality is a review tool and an on-chain registry for gno.land realms.
A reviewer runs `python scripts/rq.py inspect <repo>` to count what is actually
in a repository: test files and test functions, whether CI runs `gno test`,
README sections and runnable blocks, a public git remote, and declared
pkgpaths. The client prints each proposed dimension next to its evidence and
emits the exact `gnokey maketx call` command. The reviewer reads the code,
adjusts the numbers, and submits.

The registry realm stores the four scores, the reviewer address, and a SHA-256
fingerprint of the assessment. Total is computed with integer arithmetic
(tests 30 / docs 15 / reproducibility 25 / deployment 30), so every node gets
the same result. Fingerprint input is a length-prefixed canonical encoding;
the same review by the same reviewer always produces the same hash, which
makes a stored assessment checkable. One reviewer can assess a subject once.
`Render` serves a Markdown leaderboard that gnoweb displays without gas.

The scoring math is a pure package with no realm imports. The client
reproduces its fingerprint byte for byte; both implementations compute
`7823c165dd4e34895b3573c3fca2f5dcadd25b28f6ec2644151ffe3a7471d534` for the
assessment recorded on chain.

Live on Onyx (`onyx-1`):

- scoring package `gno.land/p/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/score`, height 1682522
- registry realm `gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry`, height 1682531
- gnoweb <https://latest.testnets.gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry>
- source <https://github.com/xiaohada/realmlens>
- demo <https://raw.githubusercontent.com/xiaohada/realmlens/main/docs/realmquality-demo.mp4>

An assessment was submitted at height 1682660 (score 87). A repeat submission
returned `error: reviewer already assessed this subject`, so the duplicate
guard is verified on chain.

Verification: 17 Gno tests and 7 client tests pass; `gno lint` and GitHub
Actions CI are clean. `python scripts/rq.py query` reads the live leaderboard.

The client scores signals, not meaning. It cannot tell whether a test asserts
the right thing or whether a README is accurate. The chain cannot verify
repository contents. Both limits are stated in the README rather than hidden.

Tags: Developer Tools, Infrastructure, Analytics, Gno.land, Reputation
