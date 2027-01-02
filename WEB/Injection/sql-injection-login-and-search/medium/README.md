# PageTurn Books — Catalog Search (Training Lab)

## Scenario
PageTurn Books gives its staff a small catalog search. Typing a keyword returns the
matching book titles. Some internal notes are kept in a separate, staff-only store
that the search box is not supposed to reach.

## Objective
Use the catalog search to read a hidden note that is not part of the public catalog.
The note contains the value you must submit to `./verify.sh`.

## Scope
- One web application, published only on `127.0.0.1:8082`.
- A normal search flow is provided so the app feels real.
- Everything you need lives inside this folder; no other lab is required.

## Difficulty
Medium — the search is the entry point, but a basic filter that strips comment markers
stands between you and the data you want.

## Estimated time
45–90 minutes.

## Requirements
- Docker Engine 24+ and Docker Compose v2.
- A Linux, macOS, or Windows (WSL2) machine with internet access for the first build.

## Prerequisites
- Basic SQL: what `SELECT`, `FROM`, and `WHERE` do, and what a comment is in SQL code.
- Basic use of a web browser's developer tools (or any simple HTTP client).
- Comfort with the idea that a UNION combines the results of two queries with the same number of columns.

## Learning goals
- Recognize a query built by string concatenation in a search box.
- Understand why a naive keyword blocklist fails.
- Use SQL comment markers to slip a keyword past a filter.

## A note on the source
The source code of this lab is public on purpose. You can read it and spot the weak
spot in minutes, but you will learn almost nothing that way. Real attackers and
defenders do not get the source. Try the lab as a black box first, open the hints
only when stuck, and read the code last — to understand the fix, not to cheat.

## Author
Author: zayn-910 (https://github.com/zayn-910) | License: MIT
