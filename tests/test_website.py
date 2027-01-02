"""The results website shows the committed results, in charts and words.

``website/index.html`` is written by hand around one block of data. The
block must match the reports, and so must every sentence with a number.
Fix a stale block with ``python -m transit_lakehouse.website``.
"""

from __future__ import annotations

import html
import re
from html.parser import HTMLParser

import pytest

from transit_lakehouse import website

REPORT = website.REPORT.read_text(encoding="utf-8")
DATA = website.collect()
TOTALS = DATA["totals"]
GHOSTS = TOTALS["missing"] + TOTALS["vanished"]


class Ids(HTMLParser):
    """Collect the ids on the page and the links within it."""

    def __init__(self, page: str) -> None:
        super().__init__()
        self.ids: list[str] = []
        self.links: list[str] = []
        self.feed(page)

    def handle_starttag(self, tag: str, attrs: list) -> None:
        found = dict(attrs)
        if "id" in found:
            self.ids.append(found["id"])
        if tag == "a" and (found.get("href") or "").startswith("#"):
            self.links.append(found["href"][1:])


def raw() -> str:
    return website.PAGE.read_text(encoding="utf-8")


def words() -> str:
    """Return the page as plain text with single spaces."""
    page = re.sub(r"<style>.*?</style>", "", raw(), flags=re.S)
    page = re.sub(r"</?(?:a|b|mark)\b[^>]*>", "", page)
    page = html.unescape(re.sub(r"<[^>]+>", " ", page))
    return re.sub(r"\s+", " ", page)


def test_charts_show_the_committed_results() -> None:
    assert website.fill(raw(), website.collect()) == raw()


def test_fill_replaces_only_the_data() -> None:
    page = f"before {website.START}\nold\n{website.END} after"
    once = website.fill(page, {"a": 1})
    assert once.startswith("before ") and once.endswith(" after")
    assert "old" not in once and website.fill(once, {"a": 1}) == once
    with pytest.raises(ValueError, match="one start mark"):
        website.fill("no marks", {})


def test_a_changed_report_is_refused() -> None:
    with pytest.raises(ValueError, match="expected one table"):
        website.totals("no tables here")


def test_modes_add_up_to_the_totals() -> None:
    for key, total in (
        ("judged", TOTALS["judged"]),
        ("cancelled", TOTALS["cancelled"]),
        ("ghosts", GHOSTS),
    ):
        assert sum(mode[key] for mode in DATA["modes"]) == total
    assert TOTALS["ran"] + TOTALS["cancelled"] + GHOSTS == TOTALS["judged"]


def test_sentences_match_the_totals() -> None:
    page, judged = words(), TOTALS["judged"]
    shares = {
        "ran": f"{TOTALS['ran'] / judged:.1%}",
        "cancelled": f"{TOTALS['cancelled'] / judged:.1%}",
        "ghosts": f"{GHOSTS / judged:.2%}",
        "checked": f"{judged / TOTALS['scheduled']:.0%}",
        "left out": f"{1 - judged / TOTALS['scheduled']:.0%}",
    }
    assert shares["ran"] == "98.9%"
    assert f"{shares['ran']} of the {judged:,} timetabled trips" in page
    assert f"only {shares['checked']} of the timetable" in page
    for share, name, count in (
        (shares["ran"], "Ran", TOTALS["ran"]),
        (shares["cancelled"], "Cancelled", TOTALS["cancelled"]),
        (shares["ghosts"], "Ghost trip", GHOSTS),
    ):
        assert re.search(rf"{share} {name} .*? {count:,} trips", page)
    left = TOTALS["scheduled"] - judged
    assert f"{shares['left out']} Not checked" in page
    assert f"{left:,} of {TOTALS['scheduled']:,} timetabled trips" in page
    per = [
        round(1000 * n / judged)
        for n in (TOTALS["ran"], TOTALS["cancelled"], GHOSTS)
    ]
    assert per == [989, 10, 1]
    assert "Of every 1,000 trips checked, 989 ran" in page


def test_sentences_match_the_modes() -> None:
    page = words()
    share = {
        m["mode"]: 100 * m["cancelled"] / m["judged"] for m in DATA["modes"]
    }
    assert f"Light rail lost {share['Light rail']:.1f}% of its" in page
    assert all(0.85 < share[m] < 1.05 for m in ("Trains", "Bus", "Metro"))
    bus = next(m for m in DATA["modes"] if m["mode"] == "Bus")
    assert f"{bus['ghosts']} of {GHOSTS}" in page
    assert bus["ghosts"] / bus["judged"] < 1 / 1000
    assert f"{bus['bunched']:.1f}% of bus gaps were bunched" in page


def test_sentences_match_the_hours() -> None:
    page, shares = words(), dict(DATA["hours"])
    afternoon = ("3 pm", "4 pm", "5 pm", "6 pm")
    others = [s for hour, s in shares.items() if hour not in afternoon]
    assert min(shares[hour] for hour in afternoon) > max(others)
    assert "Buses bunch most from 3 to 7 pm" in page
    assert min(shares, key=shares.get) == "6 am"
    top = max(shares.values())
    assert shares["4 pm"] == shares["5 pm"] == top
    assert round(100 / top) == 20
    assert "1 bus gap in 20 closes up at 4 and 5 pm" in page


def test_sentences_match_the_ghost_check() -> None:
    page = words()
    removed = TOTALS["capped"] + TOTALS["untracked"]
    assert TOTALS["first"] - removed == GHOSTS
    assert 0.24 < removed / TOTALS["first"] < 0.27
    for text in (
        f"My first count was {TOTALS['first']} ghost trips",
        f"{removed} were habits of the feed",
        f"Left the feed early: {TOTALS['vanished']}",
        f"Never seen: {TOTALS['missing']}",
        f"{TOTALS['capped']} long bus trips",
        f"{TOTALS['untracked']} trains, Bathurst to Lithgow",
        "98 of the 400 left the feed before their planned start",
    ):
        assert text in page
    assert "the 98 bus ghosts that left the feed before" in REPORT
    top = website.table(REPORT, "| Route | Operator |")
    school = sum(
        website.number(r[2]) for r in top if r[0].endswith(("T1", "F3"))
    )
    assert round(5 * school / GHOSTS, 1) == 1.0


def test_sentences_match_route_309() -> None:
    page = words()
    pair = [bus["at"] for bus in DATA["route"] if bus["pair"]]
    assert len(pair) == 2
    assert abs(pair[0][0][0] - pair[1][0][0]) == pytest.approx(3, abs=0.1)
    stops = [dict((stop, at) for at, stop in bus) for bus in pair]
    gaps = [abs(stops[0][s] - stops[1][s]) for s in stops[0]]
    assert len(gaps) == website.LAST_STOP and max(gaps) < 3.1
    ends = [bus["at"][-1][0] for bus in DATA["route"]]
    # The pair ends a run of five buses, after a long wait.
    last = max(i for i, bus in enumerate(DATA["route"]) if bus["pair"])
    first = last - 4
    assert round(ends[last] - ends[first]) == 9
    assert round(ends[first] - ends[first - 1]) == 12
    assert "12 minutes with no 309 at Redfern, then five buses in 9" in page
    check = website.CHECK.read_text(encoding="utf-8")
    assert "**1,753** bus bunching events, fourth of all bus routes" in check
    assert "1,753 times this route bunched" in page


def test_sentences_match_the_night() -> None:
    page = words()
    lost = [r for r in DATA["night"]["lines"] if r[0][:2] in ("T1", "T9")]
    rest = [r for r in DATA["night"]["lines"] if r not in lost]
    due, ran, cancelled, never = (sum(r[i] for r in lost) for i in range(2, 6))
    assert (due, ran, cancelled, never) == (18, 0, 15, 3)
    assert sum(r[2] for r in rest) == sum(r[3] for r in rest) == 22
    assert "18 of 18 trains on two lines" in page
    assert "15 were cancelled and 3 never appeared" in page
    assert "All 22 trains on the other lines ran" in page
    story = website.NIGHT.read_text(encoding="utf-8")
    assert "98.8% of checked trips ran" in story


@pytest.mark.parametrize(
    ("shown", "source"),
    [
        ("99.84% of planned requests", "lowest feed 99.84%"),
        ("34.9 s at most", "at most **34.9 s to the committed row**"),
        ("672 of 672 hourly tables", "672 of 672 table-hours identical"),
        ("20 of 20 ghost trips", "**20 of 20**, 0 pipeline misses"),
        ("had 8% of all bus bunches", "accounts for 8% of all bus bunching"),
        ("more than twice the next route", "more than twice the next route"),
        ("18 of 30 test questions", "it scored 18 of 30"),
        ("about six times the memory", "about six times the memory"),
        ("no public or school holidays", "no school holidays"),
    ],
)
def test_other_numbers_are_in_the_final_report(
    shown: str, source: str
) -> None:
    assert shown in words() and source in REPORT


def test_links_within_the_page_work_and_ids_are_unique() -> None:
    found = Ids(raw())
    assert set(found.links) <= set(found.ids)
    assert len(found.ids) == len(set(found.ids))


def test_page_is_safe_to_publish() -> None:
    """No email and no supervisor on a public page (Mike, 30 Dec)."""
    assert not re.search(r"[\w.]+@[\w.]+\.\w+|supervis", raw(), re.I)
