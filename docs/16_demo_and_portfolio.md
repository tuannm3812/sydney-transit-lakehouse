# 16. Demo video script and portfolio card

*2026-12-14. Draft for Mike's review, for launch item 6 in [docs/15_phase4.md](15_phase4.md). Mike records the video and owns the portfolio site; this file holds the script, the shot list and the card text.*

Every number here is a committed figure from the final report, R4-01 ([docs/reports/final-report-20261212.md](reports/final-report-20261212.md)), for service days 30 Nov to 10 Dec 2026 (Sydney), after the D-094 rebuild. **The ghost figures (400 of 490,857 judged trips) land on main with PR 106; record only after it merges.** If a later R4-01 edition changes a figure, change it here in the same pull request.

## Part 1. Demo video

**Length:** about 3 minutes (3:05 as written). The checklist asks for 2 to 3 minutes; shots 6 and 8 can be cut to bring it to 2:30, and the extras at the end take it to about 4.

**Story:** Sydney's vehicles report where they are every few seconds; a small, cheap lakehouse listens to all of it and answers two rider questions: did my bus turn up, and why did three come at once?

### Before recording

- **Screen:** 1920 × 1080, browser at 110% zoom, light mode, bookmarks bar and extensions hidden, notifications off. A clean browser profile, so no other tabs or sign-ins show.
- **Terminal:** a large font (18 pt or more), a short prompt (`$`), and the public extract already on disk. Set the Claude API credential before recording; never run a command that prints it, and never show `.env`, the ntfy topic, the AWS console or any host address.
- **The dashboard's window is not R4-01's.** The live site shows its own edition (29 Nov onwards, and growing daily), so its totals will be larger than the narrated ones. The narration names its window ("30 November to 10 December"), and each figure gets a caption that cites R4-01. Do not zoom in on the site's headline totals while narrating R4-01 numbers.
- **Analyst take:** record the question once or twice ahead of time (about USD 0.02 a question) and cut the thinking wait. Use a take only if its answer matches the report: route 333, 2,100 bunching events.
- **Map replay:** pick a weekday at 5 pm (the bus bunching peak) in the replay picker and check it has larger "bunch" dots before you start.

### Shot list

Timings are cumulative. Voice-over is about 150 words a minute.

| # | Time | Screen | Voice-over | Caption |
|---|---|---|---|---|
| 1 | 0:00–0:12 | Home page, "Did the bus turn up?", slow scroll from the top | "Every bus, train, metro, ferry and light rail in Sydney reports where it is every few seconds. Since the seventeenth of November, I've been listening to all of it." | Sydney Transit Lakehouse · live on TfNSW realtime feeds |
| 2 | 0:12–0:40 | README architecture figure (`docs/img/architecture.png`), full screen; slow zoom along the flow | "A Python collector polls twelve Transport for NSW feeds, logs every attempt, and archives each hour to S3. A small always-on worker turns them into Apache Iceberg tables every thirty seconds, and dbt on DuckDB builds the gold tables each night. I also ran Redpanda and Spark on the same feeds for a day: they built identical tables, with lower latency, but about six times the memory. So the light worker stays." | Collector → S3 → Iceberg (light worker) → dbt + DuckDB → dashboard · Spark benchmark: 672 of 672 table-hours identical |
| 3 | 0:40–1:15 | Ghost trips page: the mode table, then "Routes with the most flagged trips", then open one flagged trip in "Every flagged trip" | "The first product is a timetable honesty tracker. Over eleven clean days, the thirtieth of November to the tenth of December, it judged 490,857 trips and flagged 400 that were scheduled but never seen, or that left the feed with stops to go. That's 0.08 percent. 'Not seen' isn't proof a bus didn't run: the top routes are school and charter runs, which can run without tracking. And hand-checking against the raw feed took the first count from 541 down to 400." | 400 of 490,857 judged trips (0.08%), 30 Nov–10 Dec · R4-01 |
| 4 | 1:15–1:45 | Bunching radar: "When it happens" chart with Days set to weekdays, then "Routes that bunch most" | "The second product is a bunching radar: two buses of the same route arriving less than a third of the timetabled gap apart, at three stops or more. There were 27,076 bus bunching events. It's an afternoon problem: on weekdays 4.9 percent of bus gaps are bunched at four and five pm, against 2.8 percent at seven in the morning. One route, the 333, has 2,100 of them, more than twice the next." | 27,076 bus bunching events · weekday 4–5 pm: 4.9% vs 7 am: 2.8% · route 333: 2,100 |
| 5 | 1:45–2:05 | Map replay: weekday 5 pm hour, press Play; hover one larger dot to show its route | "Every day can be replayed on the map from recorded positions. The larger dots are vehicles caught in a bunch." | Map replay · recorded positions, every 30 s |
| 6 | 2:05–2:25 | Quality page: "Realtime trips that match the timetable", then "Every check in the last build" | "None of this is trusted on faith. Four phase gates had to pass on live data: capture above 99 percent on every feed for a week, a replayed day matching the live tables exactly, seven days of green quality checks, and a hand-check of twenty flagged trips, all twenty holding up." | Lowest feed capture 99.84% · 672/672 table-hours · 20 of 20 hand-checked |
| 7 | 2:25–2:50 | Terminal: `python -m transit_lakehouse.analyst --data <public extract> ask "Which bus route had the most bunching events from 30 November to 10 December 2026?" --show-sql`; the SQL, then the answer | "The third product is 'ask the network': Claude writes SQL against the same public data the dashboard reads, in a locked, read-only database, and shows the query behind every answer. On a thirty-question eval it scored 18, then 28, then 30 out of 30 as I fixed what each run showed, so the next honest test is a fresh set of questions." | Eval: 18 → 28 → 30 of 30 · questions tuned against · CLI only |
| 8 | 2:50–3:05 | About page, then the GitHub repo front page | "It has cost about 38 US dollars on AWS so far, all of it from credits. The code, the decisions log, every incident and the final report are in the repo. The dashboard updates every day." | sydney-transit-lakehouse.pages.dev · github.com/tuannm3812/sydney-transit-lakehouse |

### Extras for a longer cut (about 4 minutes)

- **Daily brief, +20 s.** The `/brief` page for the newest day: "Each day the site writes up the newest service day from fixed templates, with an archive of every day." (D-091)
- **What broke, +30 s.** `docs/10_incidents.md`, scrolled: "Every outage got a row and a fix. When the metro feed went empty on 11 December, the gate turned red and the pipeline learned to leave those trips unjudged instead of calling them ghosts." (I-45, D-092)

### Wording rules

- Say "not seen in the feed" or "flagged", never "the bus didn't come".
- Quote the eval as 18, 28 and 30 of 30, and say the questions were tuned against.
- Say "about six times the memory" for Spark, not a bigger multiple.
- Name the window whenever a figure is spoken.

## Part 2. Portfolio card (tuannm3812.github.io)

Mike's site repo is separate; this is the text to paste. Links marked *(to add)* exist only after launch.

**Title:** Sydney Transit Lakehouse

**One-line pitch:** A live lakehouse on every Sydney bus, train, metro, ferry and light rail feed that asks whether the timetable told the truth, and why buses come in threes.

**Card text (about 45 words):**

> Polls 12 Transport for NSW realtime feeds around the clock, builds Apache Iceberg tables every 30 seconds with a light Python worker, and models them in dbt on DuckDB. The public dashboard tracks ghost trips and bus bunching; a Claude text-to-SQL analyst answers questions with its query shown.

**Three results (30 Nov to 10 Dec 2026):**

1. **400 of 490,857 judged trips flagged as ghosts (0.08%)**, each hand-checkable against the raw feed; checking took the first count from 541 to 400.
2. **27,076 bus bunching events**, peaking at 4.9% of weekday bus gaps at 4 and 5 pm against 2.8% at 7 am.
3. **Four phase gates passed on live data**: capture at 99.84% or better on every feed, a replay matching the live tables on 672 of 672 table-hours, and 20 of 20 hand-checked ghost trips holding up.

**Tags:** Python · GTFS-realtime · Apache Iceberg · dbt · DuckDB · AWS · Evidence · Claude API · Spark (benchmark)

**Links:**

- Live dashboard: https://sydney-transit-lakehouse.pages.dev
- Code: https://github.com/tuannm3812/sydney-transit-lakehouse
- Final report: https://github.com/tuannm3812/sydney-transit-lakehouse/blob/main/docs/reports/final-report-20261212.md (swap for the PDF once R4-01 is Final)
- Demo video: *(to add)*

**Optional line, for Mike to confirm before it goes public:** "UTS capstone, in partnership with Transport for NSW."

### Card checklist

- [ ] Figures match R4-01 on main after PR 106.
- [ ] Video link added after upload; report link pointed at the PDF once R4-01 is Final.
- [ ] Partnership line confirmed or dropped.
- [ ] Screenshot for the card: the home page or the bunching chart from the live site, light mode, 1200 × 630.
