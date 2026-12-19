# 16. Portfolio card

*2026-12-19. Ready to paste, updated after the live gate passed (12 to 18 Dec). Written for launch item 6 in [docs/15_phase4.md](15_phase4.md). The launch has no demo video (Mike, 14 Dec, D-096).*

Every number here is a committed figure from the final report, R4-01 ([docs/reports/final-report-20261214.md](reports/final-report-20261214.md), Final), for service days 30 Nov to 10 Dec 2026 (Sydney), after the D-094 rebuild. The live-gate line comes from STATUS (19 Dec). If a later R4-01 edition changes a figure, change it here in the same pull request.

Mike's site repo is separate; this is the text to paste. 

**Title:** Sydney Transit Lakehouse

**One-line pitch:** A live lakehouse on every Sydney bus, train, metro, ferry and light rail feed that asks whether the timetable told the truth, and why buses come in threes.

**Card text (about 45 words):**

> Polls 12 Transport for NSW realtime feeds around the clock, builds Apache Iceberg tables every 30 seconds with a light Python worker, and models them in dbt on DuckDB. The public dashboard tracks ghost trips and bus bunching; a Claude text-to-SQL analyst answers questions with its query shown.

**Three results (30 Nov to 10 Dec 2026):**

1. **400 of 490,857 judged trips flagged as ghosts (0.08%)**, each hand-checkable against the raw feed; checking took the first count from 541 to 400.
2. **27,076 bus bunching events**, peaking at 4.9% of weekday bus gaps at 4 and 5 pm against 2.8% at 7 am.
3. **Four phase gates passed on live data, then 7 green days in a row on the live quality gate (12 to 18 Dec)**: capture at 99.84% or better on every feed, a replay matching the live tables on 672 of 672 table-hours, and 20 of 20 hand-checked ghost trips holding up.

**Tags:** Python · GTFS-realtime · Apache Iceberg · dbt · DuckDB · AWS · Evidence · Claude API · Spark (benchmark)

**Links:**

- Live dashboard: https://sydney-transit-lakehouse.pages.dev
- Code: https://github.com/tuannm3812/sydney-transit-lakehouse
- Final report: https://github.com/tuannm3812/sydney-transit-lakehouse/blob/main/docs/reports/final-report-20261214.md (or host the PDF on your site: it is not in the repo)

### Card checklist

- [x] Figures match R4-01 on main (PR 106, merged 14 Dec).
- [x] Report link points at the Final R4-01 (the old 12 Dec link was dead after the rename).
- [x] Live gate pass added to result 3 (STATUS, 19 Dec).
- [ ] Screenshot for the card: the home page or the bunching chart from the live site, light mode, 1200 × 630.
