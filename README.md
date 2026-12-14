# RealmQuality

Score a gno.land realm, write the result on chain, and let anyone read the leaderboard without paying gas.

A review is four numbers. The realm stores those numbers, the reviewer address, and a SHA-256 fingerprint of the assessment; `Render` turns them into a ranking. The fingerprint is there on purpose. Same scores and same note give the same hash, so a published claim can be checked against what was actually submitted, and a score can't be quietly rewritten afterwards.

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

Both commands work against the deployed realm on Onyx. Deployment steps are in [docs/deploy.md](docs/deploy.md).

## What the client does

`rq.py` scans a local repository for things you can actually count: `_test.gno` files and test functions, whether CI runs `gno test`, README sections and runnable blocks, a public git remote, and pkgpaths named in the README. It proposes a score for each dimension, shows the evidence next to each number, and prints a `gnokey maketx call` command you can run as-is.

The proposal isn't the verdict. The reviewer reads the code and decides whether the evidence earns those numbers. The chain stores exactly what the reviewer submits, nothing else.

`rq.py fingerprint` reproduces the on-chain hash byte for byte. The assessment recorded at height 1682660 hashes to `7823c165dd4e34895b3573c3fca2f5dcadd25b28f6ec2644151ffe3a7471d534`, computed the same way by the Python client and the Gno package:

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

`Total = (tests*30 + docs*15 + repro*25 + deployment*30) / 100`. Integer arithmetic keeps every node in agreement. Values are clamped to 0–100 before scoring.

Fingerprint input is a length-prefixed canonical encoding of `subject`, `reviewer`, the four scores, and `note`. Reviewer address and timestamp stay in the assessment but are left out of the hash, so the same evaluation by the same reviewer always yields the same fingerprint.

## Live deployment

Onyx testnet, chain `onyx-1`. Both packages passed GPAS on 2026-12-07.

| Package | Pkgpath | Height |
|---|---|---:|
| scoring library | `gno.land/p/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/score` | 1682522 |
| registry realm | `gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry` | 1682531 |

<https://latest.testnets.gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry>

An assessment at height 1682660 scored 87. A second identical submission returned `error: reviewer already assessed this subject`, so the duplicate guard is verified on chain rather than only in source.

One thing to flag: Gnome Tavern changed its rules on 2026-12-11 and now requires a mainnet deployment for judging. This Onyx deployment is the working testnet version. The deploy key and commands are ready; this section will be updated once the mainnet build is live.

## Layout

```
gno.land/p/<g1-address>/score      pure scoring: Clamp, Total, Fingerprint, Verdict, Drift
gno.land/r/<g1-address>/registry   state: Submit, Average, Count, AssessmentAt, Best, Render
scripts/rq.py                      off-chain evidence scan, fingerprint, leaderboard query
tests/test_rq.py                   client tests
```

Both packages use the deployer's address namespace, so no namespace registration is needed. The scoring package imports no realm and can be reused elsewhere.

## Limits

Worth being direct about what this does not do:

- A score is a human opinion. The chain proves who submitted it and that it wasn't changed silently. It does not prove the score is right.
- One address can hold many keys. The `seen` map blocks double-voting per address, not per person.
- `unsafe.OriginCaller()` identifies the caller. A malicious realm can forward a call, so an EOA interacting with an untrusted realm could have an assessment submitted in its name. Don't use it for access control or payments.
- `rq.py` only scores signals it can count. It can't tell whether a test asserts something meaningful or whether the docs are correct. Treat its output as a proposal for a reviewer, not a verdict.
- Deployment scoring reads the README. It is not a live reachability check. Use `rq.py query` to confirm a realm actually responds.
- Dimensions are coarse integers. `Drift` is available for custom tooling but the registry doesn't call it on submission.
- Not on mainnet yet, which Gnome Tavern now requires. Testnet state may also reset during coordinated upgrades.

## License

MIT. See [LICENSE](LICENSE).
