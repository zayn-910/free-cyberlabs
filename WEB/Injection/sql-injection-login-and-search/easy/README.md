# PageTurn Books — Member Sign-in (Training Lab)

## Scenario
PageTurn Books runs a small lending library. Members sign in with a Member ID and a
four-digit PIN to view their account. A staff memo is visible only to admin accounts.

## Objective
Sign in to an account that can see the internal staff memo. The memo contains the
value you must submit to `./verify.sh` to prove you completed the lab.

## Scope
- One web application, published only on `127.0.0.1:8081`.
- A normal member flow (sign in, view account) is provided so the app feels real.
- Everything you need lives inside this folder; no other lab is required.

## Difficulty
Easy — one clear entry point, no filters in your way.

## Estimated time
15–30 minutes.

## Requirements
- Docker Engine 24+ and Docker Compose v2.
- A Linux, macOS, or Windows (WSL2) machine with internet access for the first build.

## Prerequisites
- Basic SQL: what `SELECT` and `WHERE` do, and what a comment is in SQL code.
- Basic use of a web browser's developer tools (or any simple HTTP client).

## Learning goals
- Understand how user input can change the meaning of a database query.
- Perform a classic authentication bypass.
- Learn why query parameters prevent this class of problem.

## A note on the source
The source code of this lab is public on purpose. You can read it and spot the weak
spot in minutes, but you will learn almost nothing that way. Real attackers and
defenders do not get the source. Try the lab as a black box first, open the hints
only when stuck, and read the code last — to understand the fix, not to cheat.

## Author
Author: zayn-910 (https://github.com/zayn-910) | License: MIT
