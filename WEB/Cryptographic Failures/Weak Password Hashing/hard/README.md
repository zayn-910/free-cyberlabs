# MediCare Hospital Portal — Weak Password Hashing (Hard)

## Scenario

MediCare is a regional hospital. Its portal handles appointments, test
reports and staff directories for patients and employees. The IT team keeps
old system files for migration purposes.

You are a security tester checking the portal before launch. The portal is
running locally for this exercise only.

## Objective

Find the hospital administrator account password, sign in as the administrator,
and retrieve the flag shown on the administrator page.

## Scope

- Only the local lab at `http://127.0.0.1:8083` is in scope.
- Do not attack any other system or network.
- All data in this lab is fake test data.

## Difficulty and time

- Difficulty: Hard
- Estimated time: 2 hours or more

## Requirements

- Docker with Compose v2 (free, no account needed)
- A web browser
- `curl` for trying requests from the terminal
- `hashcat` or `john` plus a common password list such as `rockyou.txt`
  and hashcat rules (both free and open source) for cracking password hashes

## Learning goals

- Understand what a password hash is and why it must be stored safely.
- See how a fast, unsalted hash can be cracked with a wordlist and rules.
- Practise discovering old files and testing access checks on them.
- Learn how to fix weak password storage with a slow, salted hash.

## Run the lab

From this folder:

```sh
docker compose up -d --build
```

Open `http://127.0.0.1:8083` in your browser.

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
