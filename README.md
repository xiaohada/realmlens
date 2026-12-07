# RealmQuality — on-chain quality signals for gno.land realms

RealmQuality is a gno.land realm where reviewers publish structured quality
assessments of other realms. Each assessment is scored on-chain, stamped with a
SHA-256 fingerprint, and aggregated into a leaderboard that anyone can read
with a gas-free query.

The problem it solves: gno.land has no standard signal for "is this realm worth
using". Source code is public, but a new user still has to read the code and
run the tests themselves to judge quality. RealmQuality makes that judgement
explicit, attributable to a reviewer, and queryable from the chain.

## Install and run

The two packages live under `gno.land/`. From this directory:

```sh
gno test ./gno.land/...     # 17 tests, both packages
gno lint ./gno.land/...     # clean
```

To deploy the scoring package and the registry yourself, see
[docs/deploy.md](docs/deploy.md).

## Live deployment (Onyx testnet, `onyx-1`)

Both packages are deployed and enabled:

| Package | Pkgpath | Deploy height |
|---|---|---:|
| scoring library | `gno.land/p/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/score` | 1682522 |
| registry realm | `gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry` | 1682531 |

Browser view:
<https://latest.testnets.gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry>

A live assessment was submitted at height 1682660 (score 87, fingerprint
`7823c165dd4e34895b3573c3fca2f5dcadd25b28f6ec2644151ffe3a7471d534`) and is
visible in the rendered leaderboard. A second identical submission returned
`error: reviewer already assessed this subject`, confirming the duplicate guard
on chain.

## What it does

A reviewer calls `Submit` with four integer dimensions (0–100) and a note:

| Dimension | Weight | What it measures |
|---|---:|---|
| Tests | 30 | Presence of `_test.gno` files and meaningful assertions |
| Docs | 15 | README clarity and inline comments |
| Reproducibility | 25 | Public repo plus a one-command way to run it |
| Deployment | 30 | Live on testnet or mainnet at a known pkgpath |

`Total = (tests*30 + docs*15 + repro*25 + deployment*30) / 100`, using integer
arithmetic so every node computes the same result. Values are clamped to 0–100
before scoring.

Each assessment is stored with a content fingerprint: SHA-256 over a
length-prefixed canonical encoding of the scored fields plus the note. The
reviewer address and the assessment time are excluded, so the same evaluation
always produces the same fingerprint. A reviewer can submit at most one
assessment per subject realm.

`Render` returns a Markdown leaderboard (average score, review count) and the
last ten assessments, suitable for direct display by gnoweb.

## Package layout

```
gno.land/p/<g1-address>/score     pure scoring library: Clamp, Total,
                                  Fingerprint, Verdict, Drift
gno.land/r/<g1-address>/registry  stateful realm: Submit, Average, Count,
                                  AssessmentAt, Best, Render
```

Both use the deployer's address-based namespace, so no namespace registration
is required. Replace `<g1-address>` with the address of your own key.

The scoring library is a pure package with no realm imports. It can be reused
by other realms without touching the registry's state.

## Verification

```sh
# run all tests
gno test ./gno.land/...

# exercise the deployed realm (after deploy)
gnokey query vm/qrender \
  -data "gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry:" \
  -remote https://rpc.onyx.testnets.gno.land:443
```

Submitting an assessment: note that `-args` is repeated once per argument,
not comma-separated.

```sh
gnokey maketx call \
  -pkgpath "gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry" \
  -func Submit \
  -args "gno.land/r/demo/counter" -args 80 -args 70 -args 90 -args 100 \
  -args "solid docs and tests" \
  -gas-fee 20000ugnot -gas-wanted 15000000 \
  -chainid onyx-1 -remote https://rpc.onyx.testnets.gno.land:443 \
  <key-name>
```

Test coverage by package: score 9 tests (weights, clamp, fingerprint
stability and sensitivity, verdict bands, drift), registry 8 tests (submit and
readback, duplicate rejection, multi-reviewer aggregation, empty-subject
rejection, reviewer tracking, audit readback, render, best-subject selection).

## Limits

- Scores are submitted by humans. The chain guarantees that a score was
  submitted by a given address and cannot be silently changed; it does not
  guarantee that the score is accurate. Treat the leaderboard as a set of
  opinions, not an audit.
- One address can register many keys, so a determined sybil can still cast
  multiple assessments. The `seen` map prevents double-voting per address only.
- `unsafe.OriginCaller()` is used to identify the reviewer. A malicious realm
  can forward a user's call, so an EOA interacting with an untrusted realm
  could have an assessment submitted in its name. For a non-financial
  reputation signal this is acceptable, but it is not suitable for access
  control or payments.
- Dimensions are coarse integers. There is no partial credit within a point
  and no automatic source-code analysis; a reviewer must read the code.
- `Drift` is provided in the scoring library for reviewers building their own
  tooling. The registry does not currently call it on submission.
- No mainnet deployment is included. Testnet state may be reset between
  coordinated upgrades.

## License

MIT. See [LICENSE](LICENSE).
