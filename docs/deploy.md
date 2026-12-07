# Deploy

Both packages use the deployer's address-based namespace. The address below
is illustrative; replace it with the address of the key you deploy from.

```text
score:    gno.land/p/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/score
registry: gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry
```

Address namespaces need no registration. Named namespaces
(`gno.land/r/<name>/…`) require on-chain registration and are not used here.

## Prerequisites

- `gno`, `gnokey` on PATH (`gno version`, `gnokey version`)
- a key with testnet funds: `gnokey list`
- test tokens from <https://faucet.gno.land> (Onyx, chain id `onyx-1`)

The current testnet is Onyx (`onyx-1`), RPC
`https://rpc.onyx.testnets.gno.land:443`. The `latest` endpoint
`https://rpc.latest.testnets.gno.land:443` always points at the current
testnet and is safe to use instead.

## 1. Test locally

```sh
gno test ./gno.land/...
gno lint ./gno.land/...
```

## 2. Fund the deployer

```sh
gnokey query bank/balances/<g1-address> \
  -remote https://rpc.onyx.testnets.gno.land:443
```

Deploy costs a flat gas fee plus a storage deposit of 100 ugnot per byte of
code and state. Budget roughly 300,000–500,000 ugnot for the registry.

## 3. Deploy the scoring package first

The registry imports the score package, so score must be on chain first.

```sh
gnokey maketx addpkg \
  -pkgpath "gno.land/p/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/score" \
  -pkgdir ./gno.land/p/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/score \
  -gas-fee 20000ugnot -gas-wanted 15000000 \
  -chainid onyx-1 \
  -remote https://rpc.onyx.testnets.gno.land:443 \
  -max-deposit 5000000ugnot \
  <key-name>
```

## 4. Deploy the registry

```sh
gnokey maketx addpkg \
  -pkgpath "gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry" \
  -pkgdir ./gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry \
  -gas-fee 20000ugnot -gas-wanted 15000000 \
  -chainid onyx-1 \
  -remote https://rpc.onyx.testnets.gno.land:443 \
  -max-deposit 5000000ugnot \
  <key-name>
```

If the package is not enabled a few seconds after the transaction, check
`https://gpas.latest.testnets.gno.land` for the exact pkgpath.

## 5. Verify

```sh
# read the rendered leaderboard (gas-free)
gnokey query vm/qrender \
  -data "gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry:" \
  -remote https://rpc.onyx.testnets.gno.land:443

# submit an assessment
gnokey maketx call \
  -pkgpath "gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry" \
  -func Submit \
  -args "gno.land/r/demo/counter" -args 80 -args 70 -args 90 -args 100 -args "solid docs and tests" \
  -gas-fee 20000ugnot -gas-wanted 15000000 \
  -chainid onyx-1 \
  -remote https://rpc.onyx.testnets.gno.land:443 \
  <key-name>
```

The browser view is `https://latest.testnets.gno.land/r/g1zm3e7pglvypkyy87uma4zckmalrqzuuuhdzwtq/registry`.
