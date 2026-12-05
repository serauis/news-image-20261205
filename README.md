# The World in One Day — Saturday 5 December 2026

A 1024×1024 front page summarising world news first reported on
Saturday 5 December 2026: one lead story (Bitcoin breaks below
$50,000) plus 37 numbered stories across 7 regions
(Americas, Africa, Middle East, Europe, East & SE Asia-Pacific,
South Asia, and Science · Sport · Culture) — 38 stories in total.

- `entry.png` — the finished front page (1024×1024, under 1 MiB).
- `main.py` — stdlib-only entrypoint; copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR` (or `/output`) as `entry.png`.
- `compose.py` — Pillow script that draws `entry.png` from scratch
  (masthead, lead chart, region grid, UTC timeline). It also renders
  the ladder variants via `--stories/--lead/--layout`.
- `SOURCES.md` — where each story came from.
- `LADDER.md` — the 16-candidate local ladder and why the winner won.

Design notes: date-check strip under the masthead, numbered stories
grouped by region with short labels, a generic one-UTC-day timeline
(no invented event times), and two emotional highlights inside the
dense front-page format — winter rain flooding Gaza refugee tents
and four cheetah cubs born at Kuno.
