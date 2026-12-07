# RealmQuality

Review a gno.land realm, record the result on chain, and let anyone read the
leaderboard without paying gas.

A reviewer scores four dimensions. An on-chain realm stores the scores, a
SHA-256 fingerprint of the assessment, and the reviewer address, then serves an
aggregate ranking through `Render`. The fingerprint is deterministic: the same
rating with the same note produces the same hash, so a claim can be checked
against the original submission.

## Run it

```sh
gno test ./gno.land/...          # 17 tests
gno lint ./gno.land/...          # clean
python -m unittest discover -s tests -v   # client: 7 tests
```

Score a repository on your machine and get the exact submit command:

```sh
python scripts/rq.py inspect . \
  --subject gno.land/r/demo/counter \
  --reviewer g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq
```

Read the live leaderboard:

```sh
python scripts/rq.py query
```

Both commands work with the deployed realm on Onyx. Deployment steps are in
[docs/deploy.md](docs/deploy.md).

## What the client does

`rq.py` counts evidence in a local repository: test files and test functions,
CI test invocation, README sections and runnable blocks, a public git remote,
and pkgpaths mentioned in the README. It proposes a score for each dimension.
It prints the evidence beside each number and emits a ready-to-run `gnokey
maketx call` command. The reviewer decides whether the evidence deserves the
proposed score; the chain only stores what the reviewer submits.

`rq.py fingerprint` reproduces the on-chain hash exactly. The value recorded at
height 1682660 is `7823c165dd4e34895b3573c3fca2f5dcadd25b28f6ec2644151ffe3a7471d534`,
which the Python client and the Gno package both compute from the same fields:

```sh
python scripts/rq.py fingerprint gno.land/r/demo/counter \
  g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq 80 70 90 100 "solid docs and tests"
```

## Scoring

| Dimension | Weight | Meaning |
|---|---:|---|
| Tests | 30 | `_test.gno` files and meaningful assertions |
| Docs | 15 | README clarity and inline comments |
| Reproducibility | 25 | Public repo plus a one-command way to run it |
| Deployment | 30 | Live on testnet or mainnet at a known pkgpath |

`Total = (tests*30 + docs*15 + repro*25 + deployment*30) / 100`. Integer
arithmetic keeps every node in agreement. Values are clamped to 0–100 before
scoring.

Fingerprint input is a length-prefixed canonical encoding of `subject`,
`reviewer`, the four scores, and `note`. Reviewer address and timestamp are
part of the assessment but excluded from the hash, so the same evaluation by
the same reviewer always yields the same fingerprint.

## Live deployment

Onyx testnet, chain `onyx-1`.

| Package | Pkgpath | Height |
|---|---|---:|
| scoring library | `gno.land/p/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/score` | 1682522 |
| registry realm | `gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry` | 1682531 |

<https://latest.testnets.gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry>

An assessment was submitted at height 1682660 (score 87). A second identical
submission returned `error: reviewer already assessed this subject`, verifying
the duplicate guard on chain.

## Layout

```
gno.land/p/<g1-address>/score      pure scoring: Clamp, Total, Fingerprint, Verdict, Drift
gno.land/r/<g1-address>/registry   state: Submit, Average, Count, AssessmentAt, Best, Render
scripts/rq.py                      off-chain evidence scan, fingerprint, leaderboard query
tests/test_rq.py                   client tests
```

Both packages use the deployer's address namespace, so no namespace
registration is needed. The scoring package imports no realm and can be reused
elsewhere.

## Limits

- Scores are human opinions. The chain proves who submitted a score and that it
  cannot be changed silently; it does not prove the score is accurate.
- One address can create many keys. The `seen` map blocks double-voting per
  address, not per person.
- `unsafe.OriginCaller()` identifies the caller. A malicious realm can forward
  a call, so an EOA interacting with an untrusted realm could have an assessment
  submitted in its name. Not suitable for access control or payments.
- `rq.py` scores countable signals only. It cannot judge whether tests assert
  anything meaningful or whether documentation is correct. Its output is a
  proposal for a reviewer.
- Deployment scoring from the README is one signal, not a live reachability
  check. Use `rq.py query` to confirm a realm is actually responding.
- Dimensions are coarse integers. `Drift` is available for custom tooling but
  the registry does not call it on submission.
- No mainnet deployment. Testnet state may reset during coordinated upgrades.

## License

MIT. See [LICENSE](LICENSE).
