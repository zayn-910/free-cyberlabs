# Sensitive data over plain HTTP — Medium

## Scenario

Northstar Health Plans runs a claims console for its staff. Staff work the
claims queue and export a batch of claims to a partner clearinghouse. The
console only accepts a destination on the approved partner domain
`northstar-partners.example`.

## Objective

The exported batch contains a claim that the claims queue never lists. Get the
export to reach your own computer and read the internal referral code on that
claim.

## Sign in

Open <http://127.0.0.1:8082/login> and sign in with the demo staff account:

| Field      | Value         |
|------------|---------------|
| Username   | `jstaff`      |
| Passphrase | `claims-demo` |

## Difficulty and time

Medium · 45–90 minutes.

## Requirements

- Docker Engine with the Compose v2 plugin (Docker Desktop, or Docker Engine on
  Linux / macOS / Windows WSL2).
- Nothing else. The lab starts its own capture service with Docker.

## Run

```bash
docker compose up -d --build
```

Then open <http://127.0.0.1:8082>.


## Verify

```bash
./verify.sh "<value-you-captured>"
```

Replace `<value-you-captured>` with the value you captured. `verify.sh` compares only a
SHA-256 digest, so the value is never stored or compared in plain text.

## Reset

```bash
./reset.sh
```

This removes the lab's volumes and starts it again with a new random value and
fresh data.

## Capture service

The lab includes a `capture` service on its own internal Docker network. It is
not published to your computer and only the portal can reach it. To see what
it receives, run:

```bash
docker compose logs -f capture
```

## If nothing appears in the capture logs

- Run `docker compose ps`. The `capture` service should show as running.
- Run `docker compose logs capture`. The first line should say the service is listening.
- The portal and the capture service are separate containers. In an address, `localhost` means the portal container itself, not the capture service.
- Check the portal page after you submit. It shows an error if the address could not be reached.

## Learning goals

- How a destination allowlist can be satisfied without actually going to the
  allowed host.
- Why an address must be parsed and its host checked, not searched as text.
- Why a partner integration must use TLS even when the address looks trusted.

## Scope

A self-contained training exercise. The only intended weakness is the one the
objective points at; everything else is realistic product behaviour and is out
of scope. No real member data is used.

## A note on source

The source code of every lab is public. You can read it and find the bug in
minutes, but you will learn almost nothing. Real attackers and defenders do not
get the source. Try the lab as a black box first, use the hints only when stuck,
and read the code last. Solve it yourself and be better.

Author: zayn-910 (https://github.com/zayn-910) | License: MIT
