"""Write the results block of the results website from committed reports.

``website/index.html`` follows the UTS deck kit's guide for results
websites: no number in a chart is typed by hand. This module reads the
final report (R4-01), the 28 Dec content check, the Strathfield case
study and the route 309 stop times, and writes them into the page
between two marks.

    python -m transit_lakehouse.website          # rewrite the block
    python -m transit_lakehouse.website --check  # exit 1 if it is stale
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "website" / "index.html"
REPORT = ROOT / "docs" / "reports" / "final-report-20261214.md"
CHECK = ROOT / "docs" / "reports" / "content-check-20261228.md"
NIGHT = ROOT / "dashboard" / "pages" / "stories" / "strathfield-15-dec.md"
ROUTE = (
    ROOT
    / "decks"
    / "lakehouse"
    / "scripts"
    / "data"
    / "bunching_route309_dir1_20261123.csv"
)
START = "/* results:start */"
END = "/* results:end */"

# The two buses timetabled 20 minutes apart (claims register, slide 9).
PAIR = ("2335764", "2335879")
# The route chart shows buses at their last stop between these times.
WINDOW = (16 * 60 + 15, 17 * 60 + 15)
LAST_STOP = 43


def number(cell: str) -> float:
    """Return the number in a table cell, without bold, commas or a %."""
    value = float(re.sub(r"[*,%]", "", cell).strip())
    return int(value) if value.is_integer() else value


def table(text: str, header: str) -> list[list[str]]:
    """Return the rows of the one Markdown table with this header row."""
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith(header)]
    if len(starts) != 1:
        raise ValueError(f"expected one table starting {header!r}")
    rows = []
    for line in lines[starts[0] + 2 :]:
        if not line.startswith("|"):
            break
        rows.append([c.strip(" *") for c in line.strip("|").split("|")])
    return rows


def find(text: str, pattern: str) -> int:
    """Return the one number a sentence of a report states."""
    found = re.findall(pattern, text)
    if len(found) != 1:
        raise ValueError(f"expected one match of {pattern!r}")
    return int(found[0].replace(",", ""))


def totals(report: str) -> dict:
    rows = dict(table(report, "| Measure | Value |"))
    return {
        "scheduled": number(rows["Trips scheduled"]),
        "judged": number(rows["Trips judged"]),
        "ran": number(rows["Trips ran"]),
        "cancelled": number(rows["Trips cancelled in the feed"]),
        "missing": number(rows["Ghost trips, missing"]),
        "vanished": number(rows["Ghost trips, vanished"]),
        "bunches": number(rows["Bus bunching events"]),
        # The first count, and the two feed habits that were taken out.
        "first": find(report, r"The first count, before D-094, was (\d+)"),
        "capped": find(report, r"found (\d+) bus trips timetabled for over"),
        "untracked": find(report, r"and (\d+) four-stop Bathurst"),
    }


def modes(report: str, check: str) -> list[dict]:
    """Return one row per mode: counts, and the share of gaps bunched."""
    ghosts = {
        r[0]: number(r[2]) for r in table(report, "| Mode | Trips judged |")
    }
    bunched = {
        r[0]: number(r[2]) for r in table(report, "| Mode | Headways |")
    }
    return [
        {
            "mode": row[0],
            "judged": number(row[1]),
            "cancelled": number(row[2]),
            "ghosts": ghosts[row[0]],
            "bunched": bunched.get(row[0]),
        }
        for row in table(check, "| Mode | Judged |")
    ]


def hours(report: str) -> list[list]:
    """Return the weekday bus share bunched for each hour of the day."""
    lines = report.splitlines()
    header = next(x for x in lines if x.startswith("| Hour (Sydney) |"))
    names = [c.strip() for c in header.strip("|").split("|")][1:]
    shares = table(report, "| Hour (Sydney) |")[0][1:]
    return [[n, number(s)] for n, s in zip(names, shares, strict=True)]


def night(story: str) -> dict:
    """Return the trains by line, and each train from 10:45 pm."""
    lines = table(story, "| Line | Platform |")
    trains = table(story, "| Due | Line |")
    return {
        "lines": [
            [r[0], r[1], *(number(c) for c in r[2:])]
            for r in lines
            if r[0] != "All"
        ],
        "trains": [[r[0], r[1], r[3], r[4]] for r in trains],
    }


def route(path: Path) -> list[dict]:
    """Return route 309 buses as [minute of the day, stop] points."""
    trips: dict[str, list[list]] = {}
    with path.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            h, m, s = (int(x) for x in row["arrival_local"].split(":"))
            trips.setdefault(row["trip_id"], []).append(
                [round(h * 60 + m + s / 60, 2), int(row["stop_sequence"])]
            )
    # A frozen prediction repeats one time over a run of stops (D-054):
    # those points say nothing about where the bus was.
    for trip, points in trips.items():
        same = Counter(minute for minute, _ in points)
        trips[trip] = [p for p in points if same[p[0]] <= 3]
    buses = [
        {"pair": trip in PAIR, "at": sorted(points, key=lambda p: p[1])}
        for trip, points in trips.items()
    ]
    ends = [b for b in buses if b["at"][-1][1] == LAST_STOP]
    low, high = WINDOW
    return sorted(
        (b for b in ends if low <= b["at"][-1][0] <= high),
        key=lambda b: b["at"][-1][0],
    )


def collect() -> dict:
    report = REPORT.read_text(encoding="utf-8")
    return {
        "totals": totals(report),
        "modes": modes(report, CHECK.read_text(encoding="utf-8")),
        "hours": hours(report),
        "route": route(ROUTE),
        "night": night(NIGHT.read_text(encoding="utf-8")),
    }


def fill(page: str, results: dict) -> str:
    """Return the page with its results block replaced."""
    if page.count(START) != 1 or page.count(END) != 1:
        raise ValueError("the page needs one start mark and one end mark")
    before, rest = page.split(START)
    after = rest.split(END)[1]
    data = ",\n".join(
        f" {json.dumps(key)}: {json.dumps(value, separators=(',', ':'))}"
        for key, value in results.items()
    )
    return f"{before}{START}\nconst R = {{\n{data}\n}};\n{END}{after}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    page = PAGE.read_text(encoding="utf-8")
    filled = fill(page, collect())
    if args.check:
        if filled != page:
            print("website/index.html is stale", file=sys.stderr)
        return int(filled != page)
    PAGE.write_text(filled, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
