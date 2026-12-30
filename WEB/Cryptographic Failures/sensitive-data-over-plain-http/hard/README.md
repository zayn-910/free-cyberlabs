# Sensitive data over plain HTTP — Hard

## Scenario

Meridian Diagnostics runs a patient portal and a staff console. Patients read
their own reports. Staff work the patient report list and deliver reports to
the branch's approved delivery endpoint. Branch settings, including the
approved endpoint, are meant to be admin-only.

## Objective

A report exists that the patient report list never shows. Find it, get its
delivery to reach your own computer, and read its accession code.

## Sign in

Open <http://127.0.0.1:8083/login>. Two demo accounts exist:

| Role    | Username | Passphrase     |
|---------|----------|----------------|
| patient | `priya`  | `patient-demo` |
| staff   | `rstaff` | `staff-demo`   |

Start with the patient account to see the normal user flow, then try the staff account.

## Difficulty and time

Hard · 2 hours or more.

## Requirements

- Docker Engine with the Compose v2 plugin (Docker Desktop, or Docker Engine on
  Linux / macOS / Windows WSL2).
- Nothing else. The lab starts its own capture service with Docker.

## Run

```bash
docker compose up -d --build
```

Then open <http://127.0.0.1:8083/login> and follow **Sign in** above.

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

- How several small weaknesses combine into a real exposure.
- Why role checks and data filters must be enforced on the server.
- How to trace a sensitive field from a data store to the network.
- How to review what a system sends out, not only what it shows.

## Scope

A self-contained training exercise. The only intended weaknesses are the ones
the objective points at; everything else is realistic product behaviour and is
out of scope. No real patient data is used.

## A note on source

The source code of every lab is public. You can read it and find the bug in
minutes, but you will learn almost nothing. Real attackers and defenders do not
get the source. Try the lab as a black box first, use the hints only when stuck,
and read the code last. Solve it yourself and be better.

Author: zayn-910 (https://github.com/zayn-910) | License: MIT
