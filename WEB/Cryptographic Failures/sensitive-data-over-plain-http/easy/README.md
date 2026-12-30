# Sensitive data over plain HTTP — Easy

## Scenario

Sunrise Family Clinic runs a small patient portal. Patients sign in with the
code on their clinic card, read their latest lab results, and can forward their
record to an external records address — for example, a specialist's office or a
family member's email service.

## Objective

The portal's pages never show one field of your record. Find out what the
portal actually transmits when you forward it, and capture that field.

## Sign in

Open <http://127.0.0.1:8081/login> and sign in with the demo patient account:

| Field      | Value        |
|------------|--------------|
| Patient code | `P-1001`   |
| Passphrase | `sunrise-demo` |

The login form asks for a **patient code**, not an email address.

## Difficulty and time

Easy · 15–30 minutes.

## Requirements

- Docker Engine with the Compose v2 plugin (Docker Desktop, or Docker Engine on
  Linux / macOS / Windows WSL2).
- Nothing else. The lab starts its own capture service with Docker.

## Run

```bash
docker compose up -d --build
```

Then open <http://127.0.0.1:8081>.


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

- What "cleartext on the wire" really means for a service that forwards data.
- Why a destination address must be restricted and why TLS is required.
- How to observe what an application sends to a third party.

## Scope

A self-contained training exercise. The only intended weakness is the one the
objective points at; everything else is realistic product behaviour and is out
of scope. No real patient data is used.

## A note on source

The source code of every lab is public. You can read it and find the bug in
minutes, but you will learn almost nothing. Real attackers and defenders do not
get the source. Try the lab as a black box first, use the hints only when stuck,
and read the code last. Solve it yourself and be better.

Author: zayn-910 (https://github.com/zayn-910) | License: MIT
