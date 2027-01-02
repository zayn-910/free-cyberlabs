# Nimbus Health — Clinician Console (Training Lab)

## Scenario
Nimbus Health gives clinicians a console. They sign in with an email and access code,
and patients can look up their own record by reference number on a public page. A
separate admin console page is protected by a token.

## Objective
Reach the protected practice note shown on the admin console. The note contains the
value you must submit to `./verify.sh`. You will need more than one step to get there.

## Scope
- One web application, published only on `127.0.0.1:8083`.
- A normal clinician sign-in and a public record lookup are provided so the app feels real.
- Everything you need lives inside this folder; no other lab is required.

## Difficulty
Hard — a chain of steps with partial defenses in the way, and little hand-holding.

## Estimated time
2+ hours.

## Requirements
- Docker Engine 24+ and Docker Compose v2.
- A Linux, macOS, or Windows (WSL2) machine with internet access for the first build.
- A scripting language (Python works well) to automate the slower steps.

## Prerequisites
- Solid SQL: `SELECT`, `WHERE`, subqueries, and how comments are written.
- Familiarity with string functions such as `SUBSTR` and how a true/false result can be read from a page.
- A scripting language (Python works well) to automate many similar requests.
- Completion of the EASY and MEDIUM labs, or equivalent experience with web SQL injection.

## Learning goals
- Use a blind injection point where the easy techniques are filtered out.
- Evade a recurring keyword/comment filter without UNION, OR, or timing.
- Chain a data leak to a token-gated page to reach a protected value.

## A note on the source
The source code of this lab is public on purpose. You can read it and spot the weak
spot in minutes, but you will learn almost nothing that way. Real attackers and
defenders do not get the source. Try the lab as a black box first, open the hints
only when stuck, and read the code last — to understand the fix, not to cheat.

## Author
Author: zayn-910 (https://github.com/zayn-910) | License: MIT
