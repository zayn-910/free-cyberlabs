# CarePoint Clinic — Weak Password Hashing (Medium)

## Scenario

CarePoint is a busy family clinic. Patients book visits online, and staff
manage the diary and patient records through the same portal. The clinic
recently added a feature so patients can download their own records.

You are a security tester checking the portal before launch. The portal is
running locally for this exercise only.

## Objective

Find the clinic administrator account password, sign in as the administrator,
and retrieve the flag shown on the administrator page.

## Scope

- Only the local lab at `http://127.0.0.1:8082` is in scope.
- Do not attack any other system or network.
- All data in this lab is fake test data.

## Difficulty and time

- Difficulty: Medium
- Estimated time: 45–90 minutes

## Requirements

- Docker with Compose v2 (free, no account needed)
- A web browser with developer tools (to inspect requests)
- `curl` for trying requests from the terminal
- `hashcat` or `john` plus a common password list such as `rockyou.txt`
  (both free and open source) for cracking password hashes

## Learning goals

- Understand what a password hash is and why it must be stored safely.
- See how a fast, unsalted hash can be cracked with a wordlist.
- Practise finding data exports in an application and testing access checks.
- Learn how to fix weak password storage with a slow, salted hash.

## Run the lab

From this folder:

```sh
docker compose up -d --build
```

Open `http://127.0.0.1:8082` in your browser.

Check the flag:

```sh
./verify.sh FLAG{...}
```

Reset the lab (new flag and fresh data):

```sh
./reset.sh
```

Stop the lab:

```sh
docker compose down -v
```

## A note on the source code

The source code of every lab is public. You can read it and find the bug in
minutes, but you will learn almost nothing. Real attackers and defenders do
not get the source. Try the lab as a black box first, use the hints only when
stuck, and read the code last. Solve it yourself and be better. Reading the
code afterwards, to understand the fix, is a good habit.

Author: zayn-910 (https://github.com/zayn-910) | License: MIT
