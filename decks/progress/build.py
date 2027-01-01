"""Build the lakehouse progress deck.

    python build.py --repo /path/to/sydney-transit-lakehouse [--pdf]

Reads data/progress.json (progress, gate days, decisions, PRs, evidence)
and the repo's docs/10_incidents.md (problem log), then writes
output/progress-deck.html and, with --pdf, output/progress-deck.pdf.
Every slide is generated from those two sources: edit them, not this file.
"""
import argparse
import base64
import html
import json
import os
import re
import shutil
import subprocess
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = HERE / "assets"

# UTS palette A (deck-kit.json) and the lakehouse deck's status colours
C = {
    "ink": "#1B2430", "body": "#5A6370", "rule": "#89949D",
    "hair": "#D8DEE3", "card": "#F4F5F6", "pale": "#EDF0F3",
    "done": "#2E6B66", "done_f": "#E8F2F0",
    "pend": "#896521", "pend_f": "#F6F1E5",
    "risk": "#B23A2E", "risk_f": "#F8EAE8",
    "cur": "#32658A", "cur_f": "#EAF0F6",
    "plum": "#825578", "plum_f": "#F3EDF3",
    "slate": "#526174", "slate_f": "#EDF0F3",
    "grey": "#9AA3AC", "grey_f": "#F1F3F5",
}
CHAPTER = {
    "Overview": ("slate", "slate_f"),
    "Gates": ("pend", "pend_f"),
    "Incidents": ("plum", "plum_f"),
    "Build": ("done", "done_f"),
    "Record": ("cur", "cur_f"),
    "Appendix": ("grey", "grey_f"),
}
STATUS = {  # chip label -> (ink, fill)
    "fixed": ("done", "done_f"), "handled": ("cur", "cur_f"),
    "open": ("risk", "risk_f"), "active": ("done", "done_f"),
    "amended": ("pend", "pend_f"), "confirmed": ("done", "done_f"),
    "updated": ("pend", "pend_f"), "superseded": ("grey", "grey_f"),
    "closed": ("grey", "grey_f"), "running": ("cur", "cur_f"),
    "built": ("done", "done_f"), "later": ("grey", "grey_f"),
    "groundwork": ("cur", "cur_f"), "proposed": ("cur", "cur_f"),
    "pass": ("done", "done_f"), "counted": ("done", "done_f"),
    "fail": ("risk", "risk_f"), "merged": ("done", "done_f"),
    "pending": ("pend", "pend_f"), "passed": ("done", "done_f"),
    "ready": ("done", "done_f"),
}
KIND = {"done": "done", "problem": "risk", "decision": "cur"}


BLANK = ("data:image/gif;base64,"
         "R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7")


# In the repo, fonts and TfNSW/UTS marks come from the presentation
# deck's assets (decks/lakehouse/assets), so they are not stored twice.
KIT = HERE.parent / "lakehouse" / "assets"
SHARED = {"GoogleSans-Regular.ttf": "fonts", "GoogleSans-Bold.ttf": "fonts",
          "GoogleSansCode-Regular.ttf": "fonts",
          "uts-logo.svg": "brand", "tfnsw-logo.png": "project/tfnsw"}


def b64(path, mime):
    path = Path(path)
    if not path.exists():
        sub = SHARED.get(path.name) or (
            "project/tfnsw" if path.name.startswith("mode-") else None)
        if sub and (KIT / sub / path.name).exists():
            path = KIT / sub / path.name
    # Fall back to the system sans and a blank image when still missing.
    if not path.exists():
        return "" if mime.startswith("font/") else BLANK
    data = base64.b64encode(Path(path).read_bytes()).decode()
    return f"data:{mime};base64,{data}"


def e(s):
    return html.escape(str(s), quote=True)


def md_inline(s):
    """Escape, then keep `code` and **bold** from the repo's markdown."""
    s = e(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    return s


def chip(label, key=None):
    ink, fill = STATUS.get(key or label.lower(), ("slate", "slate_f"))
    return (f'<span class="chip" style="color:{C[ink]};'
            f'background:{C[fill]}">{e(label)}</span>')


def d_short(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b')}"


def chrome_bin():
    """CHROME_BIN, else Chrome on a Mac, else a chromium on PATH."""
    for c in [os.environ.get("CHROME_BIN"),
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/opt/pw-browsers/chromium", shutil.which("chromium"),
              shutil.which("google-chrome")]:
        if c and Path(c).exists():
            return c
    raise SystemExit("Set CHROME_BIN to a Chrome or Chromium binary")


# ---------------------------------------------------------------- sources
def parse_tables(md_text):
    """Return {section heading: [row dicts]} for every pipe table."""
    out, head, cols = {}, None, None
    for line in md_text.splitlines():
        if line.startswith("## "):
            head, cols = line[3:].strip(), None
            continue
        if not line.startswith("|"):
            cols = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cols is None:
            cols = [c.lower() for c in cells]
            out.setdefault(head, [])
        elif set(line.replace("|", "").strip()) <= set("-: "):
            continue
        else:
            out[head].append(dict(zip(cols, cells)))
    return out


def parse_playbook(md_text):
    m = re.search(r"## How we respond[^\n]*\n(.*?)(\n## |\Z)", md_text, re.S)
    if not m:
        return []
    return [re.sub(r"^\d+\.\s*", "", ln).strip()
            for ln in m.group(1).splitlines() if re.match(r"^\d+\.", ln)]


# ---------------------------------------------------------------- frame
TICK = ('<svg class="tick" viewBox="0 0 12 12"><path d="M2 6.4l2.8 2.8L10 '
        '3.4" fill="none" stroke="currentColor" stroke-width="2.2"/></svg>')
CLOCK = ('<svg class="tick" viewBox="0 0 12 12"><circle cx="6" cy="6" r="4.6" '
         'fill="none" stroke="currentColor" stroke-width="1.6"/><path '
         'd="M6 3.4V6l1.8 1.2" fill="none" stroke="currentColor" '
         'stroke-width="1.6" stroke-linecap="round"/></svg>')


def digit(n):
    """A number centred by its ink: the flag on a 1 pulls it left."""
    return f'<span class="dg{" one" if str(n) == "1" else ""}">{n}</span>'


def tracker(chapter):
    """Numbered section cells as in the main deck: a rule above each
    number; the current one is thicker, on a pale fill."""
    out = []
    for i, ch in enumerate([c for c in CHAPTER if c != "Appendix"], 1):
        ink, fill = CHAPTER[ch]
        on = ch == chapter
        st = (f' style="background:{C[fill]};color:{C[ink]};'
              f'--bar:{C[ink]}"' if on else "")
        out.append(f'<span class="ctk{" on" if on else ""}" title="{e(ch)}"'
                   f'{st}>{digit(i)}</span>')
    return '<div class="trk">' + "".join(out) + "</div>"


def slide(chapter, title, sub, body, n, total, meta, cls="", section=""):
    ink, fill = CHAPTER[chapter]
    crumb = (f'<span class="crumb">{e(section)}</span>' if section
             and section != title else "")
    return f"""
<section class="slide {cls}">
  <header class="hd">
    <div>
      <div class="eyebrow" style="color:{C[ink]}"><span class="dot"
        style="background:{C[ink]}"></span>{e(chapter)}{crumb}</div>
      <h2>{e(title)}</h2>
      <p class="sub">{e(sub)}</p>
    </div>
    <div class="hdr">{tracker(chapter)}<div class="logos"><img
      src="{LOGO_TF}" alt="Transport for NSW" class="tf"><img
      src="{LOGO_UTS}" alt="UTS" class="uts"></div></div>
  </header>
  <div class="bd">{body}</div>
  <footer class="ft"><b>{e(meta['project'])}</b>
    <span>Progress log {e(meta['version'])} · as of {e(d_short(meta['as_of']))}
    {e(meta['as_of'][:4])}</span><span>{n} / {total}</span></footer>
</section>"""


# ---------------------------------------------------------------- slides
MODE_INK = [("bus", "#00B5EF"), ("train", "#F6891F"), ("metro", "#168388"),
            ("lightrail", "#EE343F"), ("ferry", "#5AB031")]
PHASE_SHORT = {"0": "Collect", "1": "Lakehouse", "2": "Reliability",
               "3": "Ghosts and bunching", "4": "Analyst"}


def cover_motif():
    """Five mode-coloured lines running in parallel, schematic-map style,
    each ending in its mode symbol. Drawn here, not taken from a map."""
    out = ['<svg class="motif" viewBox="0 0 520 300" aria-hidden="true">']
    for i, (k, ink) in enumerate(MODE_INK):
        y0, y1 = 30 + i * 30, 140 + i * 30   # before and after the bend
        xb = 140 + i * 12                    # where the line turns
        xe = xb + (y1 - y0)                  # end of the 45 degree run
        out.append(f'<path d="M-10 {y0} H{xb} L{xe} {y1} H432" '
                   f'fill="none" stroke="{ink}" stroke-width="7" '
                   f'stroke-linecap="round" stroke-linejoin="round"/>')
        for sx, sy in ((46 + i * 8, y0), (112 + i * 6, y0),
                       (xe + 40, y1), (xe + 110 - i * 8, y1)):
            out.append(f'<circle cx="{sx}" cy="{sy}" r="5.5" '
                       f'fill="#1B2430" stroke="#fff" stroke-width="2.5"/>')
        out.append(f'<image href="{MODES[k]}" x="436" y="{y1 - 13}" '
                   f'width="26" height="26"/>')
    out.append("</svg>")
    return "".join(out)


def phase_track(p):
    cells = []
    for x in p["phases"]:
        st = x["state"]
        ink, fill = STATUS.get(st, ("grey", "grey_f"))
        word = {"passed": "Gate passed", "ready": "Launch-ready",
                "running": "Running",
                "groundwork": "In progress", "built": "Built",
                "later": "Later"}.get(st, st)
        cells.append(
            f'<div class="pt" style="border-color:{C[ink]}">'
            f'<div class="ptn" style="color:{C[ink]}">Phase {e(x["id"])}'
            f'</div><div class="ptt">{e(PHASE_SHORT.get(x["id"], x["name"]))}'
            f'</div><div class="pts" style="background:{C[fill]};'
            f'color:{C[ink]}">{e(word)}</div></div>')
    return '<div class="ptrack">' + "".join(cells) + "</div>"


def s_cover(p, inc):
    m = p["meta"]
    photo = b64(KIT / "project" / "close-druitt.jpg", "image/jpeg")
    return f"""
<section class="slide cover">
  <div class="cv-left">
    <div class="logos big"><img src="{LOGO_UTS}" alt="UTS" class="uts">
      <img src="{LOGO_TF}" alt="Transport for NSW" class="tf"></div>
    <div class="cv-title">
      <div class="eyebrow" style="color:{C['slate']}">{e(m['subject'])}
        · Progress log {e(m['version'])}</div>
      <h1>{e(m['project'])}</h1>
      <div class="h1b">Every milestone, problem and fix</div>
      <p class="lede">A living record of the project: phases and gates,
      every incident with its response, and every decision.</p>
    </div>
    <div class="who"><b>{e(m['author'])}</b><br>{e(m['org'])}<br>
      Status {e(d_short(m['as_of']))} {e(m['as_of'][:4])}</div>
  </div>
  <div class="cv-right"><img src="{photo}" alt="Sydney buses in a
    line on Druitt Street in the city centre"></div>
</section>"""


AGENDA_NOTE = {
    "Overview": "Status, what changed and the plan",
    "Gates": "How each phase proved itself",
    "Incidents": "Each problem paired with its fix",
    "Build": "What each phase built and measured",
    "Record": "The daily log, decisions, pull requests and evidence",
    "Appendix": "Every incident in full",
}
AGENDA_LABEL = {
    "s_summary": "The project on one page",
    "s_changes": "What changed this week", "s_results": "Results so far",
    "s_daily": "How a normal day runs",
    "s_glance": "Where the project stands", "s_roadmap": "The revised plan",
    "s_timeline": "Day by day", "s_gate": "Phase 0: capture",
    "s_gate1": "Phase 1: replay and latency",
    "s_gate2": "Phase 2: gold quality", "s_gate3": "Phase 3: ghost hand-check",
    "s_gate_days": "Phase 0 gate days, in full",
    "s_outage": "Day 3 outage", "s_incmap": "Incident map",
    "s_incidents": "Every incident, in full",
    "s_open": "Open problems and the outage playbook",
    "s_volume": "Quota and storage",
    "s_phase1": "Phase 1: the lakehouse", "s_phase2": "Phase 2: gold marts",
    "s_phase3": "Phase 3: products",
    "s_examples": "Two real examples", "s_dictionary": "Data dictionary",
    "s_decisions": "Decisions", "s_prs": "Pull requests",
    "s_evidence": "Evidence", "s_open_items": "Open items",
}


def s_agenda(groups, total, facts):
    chap = {}
    groups = [g for g in groups if g[0] != "Appendix"]
    for ch, items in groups:
        for _lab, a, z in items:
            for k in range(a, z + 1):
                chap[k] = ch
    strip = "".join(
        f'<a href="#s{k}" class="sq" title="{k}" style="background:'
        f'{C[CHAPTER[chap[k]][0]] if k in chap else C["slate"]}"></a>'
        for k in range(1, total + 1) if k in chap or k < 3)
    cards = []
    for n, (ch, items) in enumerate(groups, 1):
        ink, fill = CHAPTER[ch]
        rows = "".join(
            f'<li><a href="#s{a}"><span>{e(lab)}</span><i></i>'
            f'<b>{a if a == z else f"{a}–{z}"}</b></a></li>'
            for lab, a, z in items)
        cards.append(
            f'<div class="ag" style="border-color:{C[ink]}">'
            f'<div class="agn" style="color:{C[ink]}">{n:02d}</div>'
            f'<div class="agt">{e(ch)}</div>'
            f'<div class="agd">{e(AGENDA_NOTE.get(ch, ""))}</div>'
            f'<ul>{rows}</ul><div class="agf"><b style="color:{C[ink]}">'
            f'{e(facts[ch][0])}</b>{e(facts[ch][1])}</div></div>')
    return (f'<div class="agenda" style="grid-template-columns:repeat('
            f'{len(groups)},minmax(0,1fr))">{"".join(cards)}</div>'
            f'<div class="agstrip">{strip}</div>')


# Summary figures: each colour says something (Mike, 11 Dec). Teal stays
# the status colour, so it appears only on the Gate passed chip.
FIG = {"blue": "#33638D", "violet": "#482677",   # Viridis, data
       "bronze": "#9C6430", "silver": "#7A858F", # lakehouse layers
       "gold": "#A27C10", "gold_f": "#E9CF7A",
       "amber": "#D98E04", "red": "#B23A2E"}      # lowest day; limit
CARD_COL = {"gate": "blue", "grid": "bronze", "streak": "gold",
            "checks": "violet"}


def ghost(x, y, fill, stroke, eye):
    """A 22 by 24 ghost with its top left corner at x, y."""
    return (f'<g transform="translate({x:.1f} {y:.1f})"><path d="M1 23V11a10 '
            f'10 0 0 1 20 0v12l-3.4-3-3.3 3-3.3-3-3.3 3-3.3-3z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.4" '
            f'stroke-linejoin="round"/><circle cx="7.6" cy="10.5" r="2" '
            f'fill="{eye}"/><circle cx="14.4" cy="10.5" r="2" '
            f'fill="{eye}"/></g>')


def mini_viz(kind, p):
    """Small figure for a summary card, 264 by 190 px at deck size."""
    W, H = 264, 190
    lab = 'font-size="11" fill="#5A6370"'

    def svg(body):
        return f'<svg viewBox="0 0 {W} {H}">{body}</svg>'

    if kind == "gate":
        # a transit line: one stop per gate day, against the 99% limit
        days = [d for d in p["gate"]["days"] if d["result"] == "pass"][-7:]
        low = min(days, key=lambda d: d["lowest"])
        top, base = 40, 142
        xs = [20 + i * (W - 40) / (len(days) - 1) for i in range(len(days))]
        ys = [base - (base - top) * (d["lowest"] - 99) for d in days]
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
        out = (f'<line x1="0" x2="{W}" y1="{base}" y2="{base}" stroke="'
               f'{FIG["red"]}" stroke-width="1.5" stroke-dasharray="5 3"/>'
               f'<text x="0" y="{base-6}" font-size="11" font-weight="700" '
               f'fill="{FIG["red"]}">99% limit</text>'
               f'<polyline points="{pts}" fill="none" stroke="{FIG["blue"]}" '
               f'stroke-width="5" stroke-linejoin="round"/>')
        for d, x, y in zip(days, xs, ys):
            worst = d is low
            col = FIG["amber"] if worst else FIG["blue"]
            below = worst or d is days[-1]  # clear of the falling line
            ty = y + 21 if below else y - 12
            out += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="'
                    f'{col if worst else "#fff"}" stroke="{col}" '
                    f'stroke-width="3"/><text x="{x:.1f}" y="{ty:.1f}" '
                    f'font-size="11" text-anchor="middle" font-weight="'
                    f'{700 if worst else 400}" fill="#1B2430">'
                    f'{d["lowest"]:g}</text><text x="{x:.1f}" y="162" {lab} '
                    f'text-anchor="middle">'
                    f'{e(d_short(d["date"]).split()[0])}</text>')
        return svg(out + f'<text x="0" y="{H-4}" {lab}>lowest feed each day, '
                   f'%, November</text>')
    if kind == "grid":
        # 28 tables by 24 hours: 11 bronze (one per feed), 17 silver
        x0, cw, rh = 74, 7.9, 5.1
        out, y = "", 2
        for name, rows, col in (("Bronze", 11, "bronze"),
                                ("Silver", 17, "silver")):
            mid = y + rows * rh / 2
            out += (f'<text x="0" y="{mid:.1f}" font-size="13" '
                    f'font-weight="700" fill="{FIG[col]}">{name}</text>'
                    f'<text x="0" y="{mid+15:.1f}" {lab}>{rows} × 24 h'
                    f'</text>')
            out += "".join(
                f'<rect x="{x0+c*cw:.1f}" y="{y+r*rh:.1f}" width="6.7" '
                f'height="4" fill="{FIG[col]}"/>'
                for r in range(rows) for c in range(24))
            y += rows * rh + 8
        return svg(out + f'<text x="{x0}" y="{y+8:.1f}" {lab}>00</text>'
                   f'<text x="{W}" y="{y+8:.1f}" {lab} text-anchor="end">'
                   f'24 h</text><text x="0" y="{H-4}" {lab}>one square per '
                   f'table-hour, 28 tables</text>')
    if kind == "streak":
        # one gold coin for each green day so far: the streak as it grew
        days = ["30", "1", "2", "3", "4", "5", "6"]
        step, base = W / len(days), 138
        out = ""
        for i, d in enumerate(days):
            x = step * (i + .5)
            for k in range(i + 1):
                cy = base - 8 - k * 15
                out += (f'<path d="M{x-15:.1f} {cy}v7a15 5 0 0 0 30 0v-7" '
                        f'fill="{FIG["gold"]}"/><ellipse cx="{x:.1f}" '
                        f'cy="{cy}" rx="15" ry="5" fill="{FIG["gold_f"]}" '
                        f'stroke="{FIG["gold"]}"/>')
            out += (f'<text x="{x:.1f}" y="{cy-10}" font-size="12" '
                    f'font-weight="700" fill="#765718" text-anchor="middle">'
                    f'{i+1}</text><text x="{x:.1f}" y="162" {lab} '
                    f'text-anchor="middle">{d}{" Nov" if not i else ""}'
                    f'{" Dec" if i == 1 else ""}</text>')
        return svg(out + f'<text x="0" y="{H-4}" {lab}>one coin per green day '
                   f'in a row</text>')
    if kind == "checks":
        # report handcheck-20261127-28.md: 17 vanished, 3 never appeared
        v = FIG["violet"]
        out = ""
        for k in range(20):
            x, y = (k % 5) * 54, 2 + (k // 5) * 35
            gone = k >= 17
            out += ghost(x, y, "#fff" if gone else v, v, v if gone else "#fff")
            out += (f'<path d="M{x+27} {y+13}l4 4 7-8" fill="none" stroke="'
                    f'{FIG["gold"]}" stroke-width="2.4"/>')
        out += (f'<rect x="0" y="154" width="10" height="10" fill="{v}"/>'
                f'<text x="15" y="163" {lab}>17 vanished mid-trip</text>'
                f'<rect x="142.5" y="154.5" width="9" height="9" fill="#fff" '
                f'stroke="{v}"/><text x="157" y="163" {lab}>3 never appeared'
                f'</text>')
        return svg(out + f'<text x="0" y="{H-4}" {lab}>one ghost per trip '
                   f'checked by hand</text>')
    return ""


def s_summary(p, inc):
    s = p["summary"]
    cards = "".join(
        f'<div class="sc" style="border-top-color:'
        f'{FIG[CARD_COL[c["viz"]]]}"><div class="scp">{e(c["phase"])} · '
        f'{e(c["title"])}<span class="scok">{TICK}Gate passed</span></div>'
        f'<div class="scv">{e(c["value"])}</div>'
        f'<div class="scl">{e(c["label"])}</div>'
        f'<div class="scz">{mini_viz(c["viz"], p)}'
        f'</div><div class="scr">{e(c["ref"])}</div></div>'
        for c in s["cards"])
    return f"""<div class="sum2"><div class="box"><h3>Problem</h3>
      <p>{md_inline(s['problem'])}</p></div><div class="box"><h3>Approach</h3>
      <p>{md_inline(s['approach'])}</p></div></div>
      <div class="scards">{cards}</div>
      <div class="tkb row"><div class="tkl">Takeaway</div>
      <p>{md_inline(s['takeaway'])}</p></div>"""


def coming_up(p):
    """One column per step: when, then what as bullets."""
    cols = "".join(
        f'<div class="cu"><div class="cuw">{e(x["when"])}</div><ul>'
        + "".join(f"<li>{md_inline(w)}</li>" for w in x["what"])
        + "</ul></div>" for x in p["next_steps"])
    return (f'<div class="snext"><h3>Coming up</h3>'
            f'<div class="cus">{cols}</div></div>')


def s_changes(p, inc, days=7, per=4):
    """The last week: the few items that matter, from the timeline.

    A timeline item with a "key" (short text, **bold** terms) is picked;
    with none in a block, its latest items are shown instead.
    """
    end = date.fromisoformat(p["meta"]["as_of"])
    start = end - timedelta(days=days - 1)
    status = {r["#"]: r["status"] for r in inc["live"] + inc["ops"]}
    cols = {"done": [], "problem": [], "decision": []}
    for t in p["timeline"]:
        d = date.fromisoformat(t["date"])
        if start <= d <= end:
            for it in t["items"]:
                cols[it["kind"]].append((d, it))
    lab = d_short(start.isoformat()) + " to " + d_short(end.isoformat())

    def pr_day(x):
        """Dates carry no year: a day after the deck's own is last year."""
        d = datetime.strptime(f"{x['date']} {end.year}", "%d %b %Y").date()
        return d if d <= end else d.replace(year=end.year - 1)
    prs = [x for x in p["prs"] if start <= pr_day(x) <= end]

    def col(key, title, one, many, ink):
        items = cols[key]
        pick = ([x for x in items if "key" in x[1]] or items)[-per:]
        rows = ""
        for d, it in pick:
            ids = re.findall(r"I-\d+", it["text"])
            st = status.get(ids[0], "") if ids and key == "problem" else ""
            ch = chip(st.capitalize(), st) if st else ""
            rows += (f'<li><span class="mut">{e(d_short(d.isoformat()))}'
                     f'</span><p>{md_inline(it.get("key", it["text"]))} {ch}'
                     f'</p></li>')
        n = len(items)
        of = (f"{len(pick)} of {n} {one if n == 1 else many}"
              if n > len(pick) else f"{n} {one if n == 1 else many}")
        return (f'<div class="chc" style="border-top-color:{C[ink]}">'
                f'<h3 style="color:{C[ink]}">{title}<span>{of}</span></h3>'
                f'<ul>{rows}</ul></div>')
    return f"""<p class="note" style="margin:0"><b>{e(lab)}</b> ·
      {len(prs)} pull requests merged</p>
      <div class="chg">
      {col("done", "Done", "milestone", "milestones", "done")}
      {col("problem", "Problems", "problem", "problems", "risk")}
      {col("decision", "Decisions", "decision", "decisions", "cur")}
      </div>{coming_up(p)}"""


GATES = 4  # Phases 0 to 3 have a gate; Phase 4 has the launch bar
MARK = "#B8452E"  # evidence marker red, as in the UTS kit


def marker(n, x=None, y=None):
    pos = (f' style="position:absolute;left:{x}%;top:{y}%"'
           if x is not None else "")
    return f'<span class="mk"{pos}>{digit(n)}</span>'


def kpi_row(items, cls="four", mark=None):
    """Headline numbers; mark = (index, n) puts a red marker on one."""
    out = ""
    for i, x in enumerate(items):
        m = f" {marker(mark[1])}" if mark and mark[0] == i else ""
        d = f'<div class="kd">{e(x["detail"])}</div>' if x.get(
            "detail") else ""
        out += (f'<div class="kpi"><div class="kv">{e(x["value"])}{m}</div>'
                f'<div class="kl">{e(x["label"])}</div>{d}</div>')
    return f'<div class="kpis {cls}">{out}</div>'


def svg_marker(n, x, y):
    """The red evidence marker, centred on x, y inside an SVG figure."""
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="{MARK}" '
            f'stroke="#fff" stroke-width="2"/><text x="{x:.1f}" '
            f'y="{y+4:.1f}" font-size="11" font-weight="700" fill="#fff" '
            f'text-anchor="middle">{n}</text>')


def with_takeaways(body, tk, fill):
    """Kit layout: figure left with red markers, interpretation right."""
    pts = tk["points"]
    # a point with no x has its marker drawn inside the figure
    marks = "".join(marker(i, x["x"], x["y"])
                    for i, x in enumerate(pts, 1) if "x" in x)
    li = "".join(
        f'<li>{marker(i)}<div><b>{md_inline(x["title"].format(**fill))}'
        f'</b><p>{md_inline(x["text"].format(**fill))}</p></div></li>'
        for i, x in enumerate(pts, 1))
    return (f'<div class="tkw"><div class="tkm">{body}{marks}</div>'
            f'<aside class="tka"><div class="tkb"><div class="tkl">Takeaway'
            f'</div><p>{md_inline(tk["takeaway"].format(**fill))}</p></div>'
            f'<ol>{li}</ol></aside></div>')


def modes_row():
    names = [("bus", "Bus"), ("train", "Trains"), ("metro", "Metro"),
             ("lightrail", "Light rail"), ("ferry", "Ferries")]
    return '<div class="modes">' + "".join(
        f'<figure><img src="{MODES[k]}" alt="{e(n)}"><figcaption>{e(n)}'
        f'</figcaption></figure>' for k, n in names) + "</div>"


def s_glance(p, inc):
    """Phase cards on one grid, so every row lines up across them."""
    names = {"running": "Running", "passed": "Gate passed",
             "ready": "Launch-ready",
             "built": "Built, waiting", "groundwork": "Under way",
             "later": "Not started"}
    ph = ""
    for x in p["phases"]:
        st = x["state"]
        ink = C[STATUS[st][0]]
        tick = TICK if st in ("passed", "ready") else ""
        ch = (f'<span class="chip" style="color:{ink};background:'
              f'{C[STATUS[st][1]]}">{tick}{names[st]}</span>')
        when = (f'Passed <b>{e(x["passed"])}</b>, target {e(x["target"])}'
                if x.get("passed") else
                f'Ready <b>{e(x["ready"])}</b>, target {e(x["target"])}'
                if x.get("ready") else f'Target <b>{e(x["target"])}</b>')
        # done tasks get a tick, pending ones a clock (Mike, 11 Dec)
        pts = "".join(
            f'<li class="{"dn" if t["done"] else "pd"}">'
            f'{TICK if t["done"] else CLOCK}{md_inline(t["text"])}</li>'
            for t in x["tasks"]) if x.get("tasks") else "".join(
            f"<li>{md_inline(t)}</li>" for t in x["points"])
        ph += f"""<div class="ph" style="border-top-color:{ink}">
          <div class="phh"><span class="phn" style="color:{ink}">Phase
          {e(x['id'])}</span>{ch}</div>
          <div class="pht">{e(x['name'])}</div>
          <div class="phg"><div class="phl">Gate</div>{e(x['gate'])}</div>
          <div class="phg"><div class="phl">Date</div>{when}</div>
          <ul class="php{" tk" if x.get("tasks") else ""}" style="--dot:{ink}">
          {pts}</ul></div>"""
    passed = sum(x["state"] == "passed" for x in p["phases"])
    nums = [(f'{passed} of {GATES}', "phase gates passed",
             p["phases_note"]),
            ("Ready", "to launch",
             f'since {d_short(p["meta"]["ready_since"])}; '
             "no launch date set"),
            (str(inc["counts"]["open"]), "open problems",
             "each with a plan"),
            *[(x["value"], x["label"], x["detail"]) for x in p["kpis"]]]
    k = "".join(f'<div class="kpi"><div class="kv">{e(v)}</div>'
                f'<div class="kl">{e(t)}</div><div class="kd">{e(d)}</div>'
                f'</div>' for v, t, d in nums)
    return f"""<div class="kpis glance-k">{k}</div>
      <div class="phases">{ph}</div>
      <div class="legend tkleg"><span class="dn">{TICK}done</span>
      <span class="pd">{CLOCK}still to do</span></div>"""


def s_roadmap(p, inc):
    r = p["roadmap"]
    a = date.fromisoformat(r["start"])
    b = date.fromisoformat(r["end"])
    today = date.fromisoformat(p["meta"]["as_of"])
    W, L, T, RH = 858, 176, 46, 65
    cw = (W - L) / ((b - a).days + 1)
    yb = T + RH * len(r["bars"])
    H = yb + 20 + 30 * len(r["events"])

    def x(d):
        d = date.fromisoformat(d) if isinstance(d, str) else d
        return L + (d - a).days * cw
    out = ""
    d = a
    while d <= b:
        out += (f'<line x1="{x(d):.1f}" x2="{x(d):.1f}" y1="{T-8}" y2="{yb}" '
                f'stroke="#D8DEE3"/><text x="{x(d):.1f}" y="{T-16}" '
                f'class="ax" text-anchor="{"end" if d == b else "middle"}">'
                f'{d.day} {d.strftime("%b")}</text>')
        d += timedelta(days=7)
    tx = x(today) + cw / 2
    out += (f'<line x1="{tx:.1f}" x2="{tx:.1f}" y1="{T-8}" y2="{yb}" '
            f'stroke="#B23A2E" stroke-width="2"/><text x="{tx:.1f}" '
            f'y="{T-30}" class="axr" text-anchor="'
            f'{"end" if tx > W - 30 else "middle"}">today</text>')
    ph = {q["id"]: q for q in p["phases"]}
    for j, bar in enumerate(r["bars"]):
        q = ph[bar["phase"]]
        ink, fill = STATUS[q["state"]]
        y = T + j * RH + 16
        x0, x1 = x(bar["start"]), x(bar["end"]) + cw
        end = date.fromisoformat(bar["end"])
        out += (f'<text x="0" y="{y+13}" class="lane">Phase '
                f'{e(bar["phase"])}</text><text x="0" y="{y+31}" class="ax">'
                f'{e(bar["label"])}</text><rect x="{x0:.1f}" y="{y}" '
                f'width="{x1-x0:.1f}" height="32" rx="4" fill="{C[fill]}" '
                f'stroke="{C[ink]}" stroke-dasharray="4 3"/>')
        lab, sub = f"Target {d_short(bar['end'])}", ""
        when = q.get("passed") or q.get("ready")
        if when:
            got = datetime.strptime(f"{when} {a.year}",
                                    "%d %b %Y").date()
            early = (end - got).days
            sub = (f"target {d_short(bar['end'])}, "
                   + (f"{early} day{'s' * (early != 1)} early" if early
                      else "on time"))
            lab = f"✓ {'Passed' if q.get('passed') else 'Ready'} {when}"
            out += (f'<rect x="{x0:.1f}" y="{y}" width="'
                    f'{x(got)+cw-x0:.1f}" height="32" rx="4" '
                    f'fill="{C[ink]}"/>')
        elif q["state"] != "later":
            out += (f'<rect x="{x0:.1f}" y="{y}" width="'
                    f'{min(max(x(today)+cw, x0), x1)-x0:.1f}" height="32" '
                    f'rx="4" fill="{C[ink]}"/>')
        lx = max(x1 + 10, tx + 8 if x1 < tx + 8 and x1 > tx - 170 else 0)
        ly = y + (13 if sub else 21)
        out += (f'<text x="{lx:.1f}" y="{ly}" class="axb" '
                f'style="fill:{C[ink] if sub else "#1B2430"}">{lab}</text>'
                f'<text x="{lx:.1f}" y="{y+29}" class="ax halo">{sub}</text>')
        if j == 0:
            out += svg_marker(1, x0 - 18, y + 16)
        if bar["phase"] == "3":
            out += svg_marker(2, x0 - 18, y + 16)
    for k, ev in enumerate(r["events"]):
        ex, ey = x(ev["date"]) + cw / 2, yb + 24 + k * 30
        right = ex > W * .7
        out += (f'<line x1="{ex:.1f}" x2="{ex:.1f}" y1="{yb}" y2="{ey}" '
                f'stroke="#896521" stroke-dasharray="3 3"/><circle '
                f'cx="{ex:.1f}" cy="{ey}" r="5" fill="#896521"/><text '
                f'x="{ex-12 if right else ex+12:.1f}" y="{ey+5}" '
                f'class="ev halo" text-anchor="{"end" if right else "start"}'
                f'">{e(ev["label"])}</text>')
        if ev["label"].startswith("Spark"):
            out += svg_marker(3, ex - 20, ey)

    def key(c, t, st=""):
        return f'<span><i style="background:{c};{st}"></i>{t}</span>'
    return (f'<div class="legend">{key(C["done"], "Passed")}'
            f'{key("#fff", "Planned", "border:1px dashed #89949D")}'
            f'{key(C["pend"], "Milestone")}{key(C["risk"], "Today")}</div>'
            f'<svg viewBox="0 0 {W} {H}" class="road" role="img" '
            f'aria-label="Phase roadmap">{out}</svg>'
            f'<p class="note">{e(r["note"])}</p>')


def s_results(p, inc):
    """Final figures: headline numbers and one stacked bar per day."""
    q = p["results"]
    W, H, L, top, base, vmax = 858, 360, 40, 16, 330, 2.2
    light = "#7FA3C0"  # tint of the data blue, so ghosts stand out on it
    n = len(q["days"])
    bw = (W - L) / n
    y = lambda v: base - (base - top) * v / vmax  # noqa: E731
    out = ""
    for v in (0, 0.5, 1, 1.5, 2):
        out += (f'<line x1="{L}" x2="{W}" y1="{y(v):.1f}" y2="{y(v):.1f}" '
                f'stroke="#D8DEE3"/><text x="{L-8}" y="{y(v)+4:.1f}" '
                f'class="ax" text-anchor="end">{v:g}%</text>')
    notes = ""
    for i, (day, judged, canc, ghost) in enumerate(q["days"]):
        x = L + i * bw + 3
        a, b = 100 * canc / judged, 100 * (canc + ghost) / judged
        out += (f'<rect x="{x:.1f}" y="{y(a):.1f}" width="{bw-6:.1f}" '
                f'height="{base-y(a):.1f}" fill="{light}"/>'
                f'<rect x="{x:.1f}" y="{y(b):.1f}" width="{bw-6:.1f}" '
                f'height="{y(a)-y(b):.1f}" fill="{FIG["violet"]}"/>')
        d = date.fromisoformat(day)
        if d.weekday() == 6:
            last = i == n - 1
            out += (f'<text x="{W if last else x+(bw-6)/2:.1f}" '
                    f'y="{base+18}" class="ax" text-anchor="'
                    f'{"end" if last else "middle"}">{d_short(day)}</text>')
        if day in q["notes"]:
            notes += (f'<text x="{x+(bw-6)/2:.1f}" y="{y(b)-8:.1f}" '
                      f'class="axb halo" text-anchor="middle">'
                      f'{e(q["notes"][day])}</text>')
        mk = {"2026-12-04": (1, y(a / 2)), "2026-12-15": (2, y(a / 2)),
              "2026-12-17": (3, y(b) - 14)}.get(day)
        if mk:
            notes += svg_marker(mk[0], x + (bw - 6) / 2, mk[1])

    def key(c, t):
        return f'<span><i style="background:{c}"></i>{t}</span>'
    return f"""{kpi_row(q["kpis"])}
      <div class="legend" style="margin-top:10px">{key(light,
      "Cancelled in the feed")}{key(FIG["violet"], "Ghost: never seen, or"
      " left the feed mid-route")}</div>
      <svg viewBox="0 0 {W} {H}" class="road" role="img"
      aria-label="Share of checked trips that did not run, by day">{out}
      {notes}</svg>
      <p class="note">Labels mark Sundays. {e(q["source"])}.</p>"""


def s_daily(p, inc):
    """The workflow figure of docs/17_workflow.md, whole."""
    src = b64(HERE.parent.parent / "docs/img/daily-workflow.png",
              "image/png")
    return (f'<img src="{src}" alt="All day: collect, build bronze and '
            'silver, archive raw files, watch. Once a day: gold build at '
            '10:30 am, quality gate, guarded publish at 12 pm, site rebuild, '
            'live at about 12:25 pm. Then what happens when a step fails." '
            'style="display:block;width:100%;height:100%;min-height:0;'
            'object-fit:contain;object-position:left top">')


def balanced(items, per):
    """Split items into the fewest pages of at most per, evenly."""
    if not items:
        return [[]]
    n = -(-len(items) // per)
    size = -(-len(items) // n)
    return [items[i:i + size] for i in range(0, len(items), size)]


def faint_refs(s):
    """Text with its trailing (D-NNN, I-NN) references in grey."""
    return re.sub(r" (\([^()]*(?:[DRI]-\d|PR #)[^()]*\))",
                  r' <span class="ref">\1</span>', md_inline(s))


def s_timeline(p, inc, per=5):
    def col(d):
        items = "".join(
            f'<li><span class="kd2" style="background:{C[KIND[i["kind"]]]}">'
            f'</span><span>{faint_refs(i["text"])}</span></li>'
            for i in d["items"])
        dt = date.fromisoformat(d["date"])
        return f"""<div class="tcol"><div class="tdate"><b>{dt.day}
          {dt.strftime('%b')}</b>{dt.strftime('%A')}</div>
          <ul>{items}</ul></div>"""
    legend = "".join(
        f'<span><i style="background:{C[v]}"></i>{k}</span>'
        for k, v in [("Done", "done"), ("Problem", "risk"),
                     ("Decision", "cur")])
    days = p["timeline"]
    # one or two days over a full page join the early, quieter pages
    n, pages, at = max(1, (len(days) + 2) // per), [], 0
    for k in range(n):
        size = len(days) // n + (k < len(days) % n)
        pages.append(days[at:at + size])
        at += size
    out = []
    for pg in pages:
        cols = "".join(col(d) for d in pg)
        busy = max(sum(len(i["text"]) + 35 for i in d["items"])
                   for d in pg)
        # six narrower columns hold less text than five
        size = " sm" if busy > 750 * per / max(len(pg), per) else ""
        out.append(f'<div class="legend">{legend}</div><div class="tl{size}"'
                   f' style="grid-template-columns:repeat({max(len(pg), per)},'
                   f'minmax(0,1fr))">{cols}</div>')
    return out


def s_gate(p, inc):
    """Capture by day against the 99% gate, with the two 7-day windows."""
    g = p["gate"]
    days = g["days"]
    a = date.fromisoformat(days[0]["date"])
    W, H, L, T, yb = 858, 490, 44, 34, 358
    cw = (W - L) / (len(days) + 1)   # the last slot is gate day

    def x(d):
        return L + cw * ((date.fromisoformat(d) - a).days + .5)

    def y(v):
        return T + (yb - T) * (100 - v) / 8
    out = "".join(
        f'<line x1="{L}" x2="{W}" y1="{y(t)}" y2="{y(t)}" stroke="'
        f'{C["hair"]}"/><text x="{L-10}" y="{y(t)+4}" font-size="12" '
        f'fill="#5A6370" text-anchor="end">{t}%</text>'
        for t in (92, 94, 96, 98, 100))
    out += (f'<line x1="{L}" x2="{W}" y1="{y(99)}" y2="{y(99)}" stroke="'
            f'{FIG["red"]}" stroke-width="1.5" stroke-dasharray="6 4"/>'
            f'<text x="{W}" y="{y(99)+17}" font-size="12" font-weight="700" '
            f'fill="{FIG["red"]}" text-anchor="end">99% gate</text>')
    pts = " ".join(f'{x(d["date"]):.1f},{y(d["lowest"]):.1f}' for d in days)
    out += (f'<polyline points="{pts}" fill="none" stroke="{FIG["blue"]}" '
            f'stroke-width="5" stroke-linejoin="round"/>')
    for d in days:
        col = (FIG["red"] if d["result"] == "fail" else FIG["amber"]
               if "slowdown" in d["note"] else FIG["blue"])
        hot = col != FIG["blue"]
        xx, yy = x(d["date"]), y(d["lowest"])
        v = "100%" if d["lowest"] >= 99.995 else f'{d["lowest"]:.2f}%'
        out += (f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="8" fill="'
                f'{col if hot else "#fff"}" stroke="{col}" '
                f'stroke-width="3.5"/><text x="{xx:.1f}" y="'
                f'{yy + (28 if hot else -16):.1f}" font-size="13" '
                f'font-weight="700" fill="{col if col == FIG["red"] else "#1B2430"}" '
                f'text-anchor="middle">{v}</text><text x="{xx:.1f}" '
                f'y="{yb+24}" font-size="13" fill="#1B2430" '
                f'text-anchor="middle">{e(d_short(d["date"]))}</text>')
        if d["result"] == "fail":
            out += svg_marker(1, xx + 26, yy)
        elif hot:
            out += svg_marker(2, xx + 38, yy + 23)
    gx = L + cw * (len(days) + .5)
    out += (f'<text x="{gx:.1f}" y="{yb+24}" font-size="13" font-weight="700" '
            f'fill="{C["done"]}" text-anchor="middle">28 Nov</text>'
            f'<text x="{gx:.1f}" y="{yb-12}" font-size="13" font-weight="700" '
            f'fill="{C["done"]}" text-anchor="middle">✓ passed</text>')
    for w, dy, ink in ((g["window_old"], 56, "risk"),
                       (g["window_new"], 90, "done")):
        xa = x(w["start"]) - cw / 2 + 4
        xb = x((date.fromisoformat(w["end"])
                - timedelta(days=1)).isoformat()) + cw / 2 - 4
        out += (f'<rect x="{xa:.1f}" y="{yb+dy-16}" width="{xb-xa:.1f}" '
                f'height="28" rx="4" fill="{C[ink + "_f"]}"/><text x="'
                f'{(xa+xb)/2:.1f}" y="{yb+dy+3}" font-size="13" '
                f'font-weight="700" fill="{C[ink]}" text-anchor="middle">'
                f'{e(w["label"])}</text>')
        if ink == "done":
            out += svg_marker(3, xb + 20, yb + dy - 2)
    return (f'<svg viewBox="0 0 {W} {H}" style="width:100%" role="img" '
            f'aria-label="Lowest-feed capture by day">{out}</svg>'
            f'<p class="note"><b>Rule</b> {md_inline(g["rule"])}.</p>')


def s_gate_days(p, inc):
    g = p["gate"]
    rows = "".join(
        f'<tr><td><b>{e(d["day"])}</b></td><td>{e(d_short(d["date"]))}</td>'
        f'<td class="num">{d["lowest"]:.2f}%</td><td>{e(d["lowest_feed"])}'
        f'</td><td>{chip(d["result"])}</td><td>{e(d["note"])}</td></tr>'
        for d in g["days"])
    return f"""<table class="tbl ev"><colgroup><col style="width:6%">
      <col style="width:8%"><col style="width:9%"><col style="width:15%">
      <col style="width:9%"><col style="width:53%"></colgroup>
      <thead><tr><th>Day</th><th>Date</th>
      <th class="num">Lowest feed</th><th>Feed</th><th>Result</th>
      <th>What happened</th></tr></thead><tbody>{rows}</tbody></table>"""


def s_gate1(p, inc):
    q = p["gates"]["g1"]
    W, row, lab = 826, 33, 168
    sc = (W - lab - 50) / q["sla"]
    H = len(q["feeds"]) * row + 26
    out = ""
    for i, (name, v) in enumerate(q["feeds"]):
        y = i * row
        xe = lab + v * sc
        out += (f'<text x="{lab-12}" y="{y+18}" font-size="13.5" '
                f'text-anchor="end" fill="#1B2430">{e(name)}</text>'
                f'<rect x="{lab}" y="{y+3}" width="{v*sc:.1f}" height="21" '
                f'fill="{FIG["blue"]}"/><text x="{xe+8:.1f}" y="{y+18}" '
                f'font-size="13.5" font-weight="700" fill="#1B2430">{v:g} s'
                f'</text>')
        n = 2 if i == 0 else 3 if name == "Bus trip updates" else 0
        if n:
            out += svg_marker(n, xe + 68, y + 13.5)
    x60 = lab + q["sla"] * sc
    out += (f'<line x1="{x60:.1f}" x2="{x60:.1f}" y1="0" y2="{H-22}" '
            f'stroke="{FIG["red"]}" stroke-width="1.5" '
            f'stroke-dasharray="6 4"/><text x="{x60:.1f}" y="{H-4}" '
            f'font-size="13" font-weight="700" text-anchor="middle" '
            f'fill="{FIG["red"]}">{q["sla"]} s limit</text>')
    k = "".join(f'<div class="kpi"><div class="kv">{e(v)}{m}</div>'
                f'<div class="kl">{e(t)}</div></div>' for v, t, m in [
                    (q["identical"], "table-hours identical after replay",
                     " " + marker(1)),
                    (q["replay"], "to replay a full day from raw", ""),
                    (q["peak"], "peak memory, under a 650 MB cap", "")])
    return f"""<div class="kpis three">{k}</div>
      <div class="box"><h3>Time from fetch to stored row, 95th percentile
      by feed</h3><svg viewBox="0 0 {W} {H}" style="width:100%;
      display:block;margin-top:14px">{out}</svg></div>"""


def s_gate2(p, inc):
    q = p["gates"]["g2"]
    names = {"bus": "Bus", "train": "Trains", "metro": "Metro",
             "lightrail": "Light rail", "ferry": "Ferries"}
    good = f'background:{C["done_f"]};color:{C["done"]}'
    bad = f'background:{C["risk"]};color:#fff'
    head = "".join(f'<th>{e(d_short(d["date"]))}</th>' for d in q["days"])
    body = ""
    for m in q["modes"]:
        cells = "".join(
            f'<td><span class="hm" style="'
            f'{good if d["modes"].get(m) == "pass" else bad}">'
            f'{"✓" if d["modes"].get(m) == "pass" else "✕"}</span></td>'
            for d in q["days"])
        mk = " " + marker(1) if "✕" in cells else ""
        body += f'<tr><th class="hml">{e(names[m])}{mk}</th>{cells}</tr>'
    day = "".join(
        f'<td>{chip("pass" if d["status"] == "green" else "fail")}</td>'
        for d in q["days"])
    body += f'<tr class="hmd"><th class="hml">Day {marker(2)}</th>{day}</tr>'
    return f"""<div class="box" style="background:none;padding:0"><h3>Quality checks by mode and service
      day</h3><table class="hmap"><thead><tr><th></th>
      {head}</tr></thead><tbody>{body}</tbody></table></div>
      <p class="note">Each square is every check for that mode that day:
      capture, trip match, delays, timetable agreement, exits, positions
      and arrival distance. A day is green only
      when all five modes
      are. {marker(3)} Warnings are logged separately.</p>"""


def s_gate3(p, inc):
    q = p["gates"]["g3"]
    v = FIG["violet"]
    tiles, seen = "", set()
    for t in sorted(q["trips"], key=lambda t: t["kind"] == "missing"):
        gone = t["kind"] == "missing"
        mk = "" if t["kind"] in seen else marker(2 if gone else 1)
        seen.add(t["kind"])
        mo, dd = t["start"].split()[0].split("-")
        when = f'{int(dd)} {date(2026, int(mo), 1).strftime("%b")}'
        icon = ghost(1, 1, "#fff" if gone else v, v, v if gone else "#fff")
        tiles += (f'<div class="gt3"><svg viewBox="0 0 24 26">{icon}</svg>'
                  f'<div><b>{e(t["route"])}</b><span>{when}, '
                  f'{e(t["start"].split()[1])}</span></div>'
                  f'{mk}<i>{TICK}</i></div>')
    nm = sum(t["kind"] == "missing" for t in q["trips"])
    nv, n = len(q["trips"]) - nm, len(q["trips"])
    fr = q["first_run"]

    def key(f, t):
        return (f'<span><i style="background:{f};border:1.5px solid {v};'
                f'border-radius:2px"></i>{t}</span>')
    return f"""<div class="legend">{key(v, f"Left the feed mid-trip ({nv})")}
      {key("#fff", f"Never in the feed ({nm})")}<span
      style="color:{C['done']}">{TICK}</span><span style="margin-left:-12px">
      held up against the raw files</span></div>
      <div class="gt3s">{tiles}</div>
      <div class="kpis three"><div class="kpi"><div class="kv">{n} of {n}
      </div><div class="kl">ghost trips hold, 18 needed to pass</div></div>
      <div class="kpi"><div class="kv">{q['rerun']['pipeline_miss']}</div>
      <div class="kl">pipeline misses in the final run</div></div>
      <div class="kpi"><div class="kv">{fr['pipeline_miss']} {marker(3)}
      </div><div class="kl">misses in the first run, now fixed</div></div>
      </div>"""


def s_outage(p, inc):
    o = p["outage"]
    t0, t1 = 14 * 60, 16 * 60 + 30
    W, y, h = 1184, 26, 74

    def x(hm):
        a, b = map(int, hm.split(":"))
        return W * (a * 60 + b - t0) / (t1 - t0)
    xa, xb, xc = x(o["start_utc"]), x(o["end_utc"]), x("15:58")
    out = f'<rect x="0" y="{y}" width="{W}" height="{h}" fill="#F1F3F5"/>'
    for t in ["14:00", "14:30", "15:00", "15:30", "16:00", "16:30"]:
        tx = x(t)
        an = "start" if tx < 1 else "end" if tx > W - 1 else "middle"
        out += (f'<line x1="{tx:.0f}" x2="{tx:.0f}" y1="{y-6}" y2="{y+h}" '
                f'stroke="#C3CAD1"/><text x="{tx:.0f}" y="{y-11}" '
                f'font-size="13" fill="#5A6370" text-anchor="{an}">{t}'
                f'</text>')
    for a, b, fill, ink, t, d in (
            (xa, xb, FIG["red"], "#fff", "36 min down",
             "502 on almost every request"),
            (xb, xc, "#F3DCD8", "#7A2820", "56 min recovering",
             "now and then a 502")):
        out += (f'<rect x="{a:.0f}" y="{y}" width="{b-a:.0f}" height="{h}" '
                f'fill="{fill}"/><text x="{a+14:.0f}" y="{y+33}" '
                f'font-size="16" font-weight="700" fill="{ink}">{t}</text>'
                f'<text x="{a+14:.0f}" y="{y+54}" font-size="14" '
                f'fill="{ink}">{d}</text>')
    held = "".join(f"<li>{md_inline(v)}</li>" for v in o["what_held"])
    dec = "".join(f"<li>{md_inline(v)}</li>" for v in o["decision"])
    resp = "".join(
        f'<li><b>{e(r["when"])}</b><span>{md_inline(r["what"])}</span></li>'
        for r in o["response"])
    facts = kpi_row(o["facts"]).replace('class="kpi"', 'class="kpi red"')
    return f"""{facts}<svg viewBox="0 0 {W} {y+h}" style="width:100%"
      role="img" aria-label="Outage timeline">{out}</svg>
      <p class="note" style="margin:-6px 0 0">UTC on 20 Nov, which is
      {e(o['sydney'])}</p>
      <div class="two"><div class="box"><h3>What held up</h3>
        <ul class="ticks">{held}</ul></div>
      <div class="box"><h3>What we decided</h3><ul class="ticks">{dec}</ul>
      </div></div>
      <div class="resp"><h3>How it unfolded</h3><ol>{resp}</ol></div>
      <div class="tkb row" style="margin-top:auto"><div class="tkl">Takeaway
      </div><p>{md_inline(o['lesson'])}</p></div>"""


def bullets(text):
    """Split a long repo cell into short points at '; ' and at sentence
    ends, but never inside brackets or code spans."""
    out, cur, depth, code = [], "", 0, False
    t = text.strip()
    for i, ch in enumerate(t):
        if ch == "`":
            code = not code
        elif not code and ch in "([":
            depth += 1
        elif not code and ch in ")]":
            depth = max(0, depth - 1)
        nxt = t[i + 1:i + 3]
        cut = (not code and depth == 0 and (
            (ch == ";" and nxt[:1] == " ")
            or (ch == "." and nxt[:1] == " " and nxt[1:2].isupper()
                and (cur[-1:].isalnum() or cur.endswith(")"))
                and not cur.endswith(("e.g", "i.e", "approx")))))
        if cut:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    pts = [x.strip().rstrip(".") for x in out if x.strip()]
    return [x[0].upper() + x[1:] if x[0].islower() and not x.startswith(
        ("tests/", "gold.", "stg_")) else x for x in pts]


def when(t):
    """2026-11-29 21:00 reads as 29 Nov 21:00, as on the other slides."""
    return re.sub(r"\d{4}-\d\d-\d\d", lambda m: d_short(m[0]), t)


def inc_table(rows):
    """Incident rows as the main deck's evidence lists: red dots for
    what went wrong, green ticks for the response."""
    out = ""
    for r in rows:
        st = r["status"].lower()
        bad = (f'<li class="rd"><b>Impact</b> {md_inline(r["impact"])}</li>'
               f'<li class="rd"><b>Cause</b> {md_inline(r["cause"])}</li>')
        good = "".join(f'<li class="gt">{md_inline(x)}</li>'
                       for x in bullets(r["response"]))
        out += f"""<tr><td class="id"><b>{e(r['#'])}</b>
          <div class="mut">{e(when(r['date (utc)']))}</div>
          <div class="st">{chip(st)}</div></td>
          <td><div class="what">{md_inline(r['what happened'])}</div>
          <ul class="ipts">{bad}</ul></td>
          <td class="fix"><ul class="ipts">{good}</ul></td></tr>"""
    return f"""<table class="tbl inc"><colgroup><col style="width:9%">
      <col style="width:54%"><col style="width:37%"></colgroup><thead><tr>
      <th>#</th><th>What went wrong</th><th>Response</th></tr></thead>
      <tbody>{out}</tbody></table>"""


INC_TYPES = [("outage", "TfNSW outage"),
             ("feed", "Feed format"),
             ("memory", "Memory or speed"),
             ("rule", "Rule bug"),
             ("hosting", "Hosting and access"),
             ("secret", "Secrets")]


def inc_shape(kind, cx, cy, q, fill):
    """One shape per incident type (Mike, 11 Dec); colour stays status."""
    h = q / 2
    if kind == "memory":
        return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{h:.1f}" '
                f'fill="{fill}"/>')
    if kind == "rule":
        d = h * 1.22
        return (f'<path d="M{cx:.1f} {cy-d:.1f}L{cx+d:.1f} {cy:.1f}L{cx:.1f} '
                f'{cy+d:.1f}L{cx-d:.1f} {cy:.1f}Z" fill="{fill}"/>')
    if kind == "hosting":
        a, b = h * 1.08, h * .94
        pts = " ".join(f"{cx+a*dx:.1f},{cy+b*dy:.1f}" for dx, dy in
                       [(-.5, -1), (.5, -1), (1, 0), (.5, 1), (-.5, 1),
                        (-1, 0)])
        return f'<polygon points="{pts}" fill="{fill}"/>'
    if kind == "feed":
        d = h * 1.3
        return (f'<path d="M{cx-d:.1f} {cy-d*.75:.1f}H{cx+d:.1f}L{cx:.1f} '
                f'{cy+d:.1f}Z" fill="{fill}" stroke="{fill}" '
                f'stroke-linejoin="round" stroke-width="2"/>')
    if kind == "secret":
        return (f'<rect x="{cx-h:.1f}" y="{cy-h:.1f}" width="{q:.1f}" '
                f'height="{q:.1f}" rx="2" fill="#fff" stroke="{fill}" '
                f'stroke-width="2.5"/><rect x="{cx-h+3:.1f}" '
                f'y="{cy-h+3:.1f}" width="{q-6:.1f}" height="{q-6:.1f}" '
                f'rx="1" fill="{fill}"/>')
    return (f'<rect x="{cx-h:.1f}" y="{cy-h:.1f}" width="{q:.1f}" '
            f'height="{q:.1f}" rx="2" fill="{fill}"/>')


def s_incmap(p, inc):
    """One numbered square per incident, by day and source."""
    lanes = [("From TfNSW", "the live feeds", inc["live"]),
             ("From us", "hosting, storage, rules", inc["ops"])]
    first = date.fromisoformat(p["timeline"][0]["date"])
    last = date.fromisoformat(p["meta"]["as_of"])
    # past 36 days a column holds two days, so the numbers stay readable
    step = 1 if (last - first).days < 36 else 2
    nd = -(-((last - first).days + 1) // step)
    W, L, T = 858, 150, 46
    cw = (W - L) / nd
    q = min(cw - 3, 27 if step == 1 else 19)
    gap = 8 if step == 1 else 5

    def day_of(r):
        return (date.fromisoformat(r["date (utc)"][:10])
                - first).days // step
    out, y = "", T
    types = p.get("incident_types", {})
    for i in range(nd):
        d = first + timedelta(days=i * step)
        cx = L + (i + .5) * cw
        out += (f'<text x="{cx:.1f}" y="{T-12}" font-size="12" '
                f'fill="#5A6370" text-anchor="middle">{d.day}</text>')
        if i == 0 or d.day <= step and d.month != first.month:
            out += (f'<text x="{L+i*cw+3:.1f}" y="{T-30}" font-size="13" '
                    f'font-weight="700" fill="#1B2430">{d.strftime("%b")}'
                    f'</text>')
    for n, (lane, sub, rows) in enumerate(lanes):
        per = {}
        for r in rows:
            per.setdefault(day_of(r), []).append(r)
        depth = max(map(len, per.values()))
        lh = depth * (q + gap) + 30
        out += (f'<rect x="0" y="{y}" width="{W}" height="{lh}" fill="'
                f'{"#F4F5F6" if n == 0 else "#fff"}"/><text x="10" '
                f'y="{y+lh/2:.0f}" font-size="15" font-weight="700" '
                f'fill="#1B2430">{lane}</text><text x="10" '
                f'y="{y+lh/2+19:.0f}" font-size="12.5" fill="#5A6370">{sub}'
                f'</text>')
        for i, rs in per.items():
            for k, r in enumerate(rs):
                ink = C[STATUS[r["status"].lower()][0]]
                x = L + (i + .5) * cw - q / 2
                yy = y + 17 + k * (q + gap)
                t = re.sub(r"[`*]", "", r["what happened"])
                kind = types.get(r["#"], "rule")
                out += (f'<g><title>{e(r["#"])}: {e(t)}</title>'
                        f'{inc_shape(kind, x + q / 2, yy + q / 2, q, ink)}'
                        f'<text x="{x+q/2:.1f}" y="'
                        f'{yy+q/2+(1.5 if kind == "feed" else 4.3):.1f}" '
                        f'font-size="12" font-weight="700" fill="#fff" '
                        f'text-anchor="middle">{int(r["#"][2:])}</text></g>')
        out += svg_marker(n + 1, 126 if n == 0 else 92, y + lh / 2 - 5)
        if n == 1:
            dec = (date(2026, 12, 1) - first).days / step
            xd = L + dec * cw
            out += (f'<path d="M{xd:.1f} {y+lh+6}v8H{W}v-8" fill="none" '
                    f'stroke="{MARK}" stroke-width="1.5"/>'
                    + svg_marker(3, (xd + W) / 2, y + lh + 14))
        y += lh
    H = y + 28
    c = inc["counts"]
    tiles = "".join(
        f'<div class="ist" style="border-color:{C[STATUS[k][0]]}">'
        f'<b style="color:{C[STATUS[k][0]]}">{v}</b><span><b>{k}</b><br>'
        f'{lab}</span></div>'
        for k, v, lab in [
            ("fixed", c["fixed"], "a change prevents a repeat"),
            ("handled", c["handled"], "upstream, response in place"),
            ("open", c["open"], "known gaps, each with a plan")])
    used = set(p.get("incident_types", {}).values())
    legend = '<div class="legend shp">' + "".join(
        f'<span><svg viewBox="0 0 22 22" width="18" height="18">'
        f'{inc_shape(k, 11, 11, 14, "#526174")}</svg>{lab}</span>'
        for k, lab in INC_TYPES if k in used) + "</div>"
    return (f'<div class="istrip">{tiles}</div><svg viewBox="0 0 {W} {H}" '
            f'style="width:100%" role="img" aria-label="Incidents by date '
            f'and status">{out}</svg>{legend}<p class="note">'
            + ("Each column is two days, labelled by the first. "
               if step == 2 else "") + f'The number is the incident\'s entry in the appendix (I-01 to I-'
            f'{c["total"]:02d}).</p>')


FONTS = {}


def measure_rows(inc, meta):
    """Render every incident row once in headless Chrome and return each
    row's height and the room a page has for rows, so pages fill exactly.
    Returns None when no browser is found (then rows are estimated)."""
    try:
        chrome = chrome_bin()
    except SystemExit:
        return None
    css = CSS % FONTS
    body = "".join(
        f'<div class="frame" id="m{k}">'
        f'{slide("Appendix", "x", "x", inc_table(inc[k]), 1, 1, meta)}'
        f'</div>' for k in ("live", "ops"))
    js = """<script>window.addEventListener('load',()=>{const o={};
for(const k of ['live','ops']){const f=document.getElementById('m'+k);
const bd=f.querySelector('.bd');const cs=getComputedStyle(bd);
const room=bd.clientHeight-parseFloat(cs.paddingTop)
-parseFloat(cs.paddingBottom);const th=f.querySelector('thead')
.getBoundingClientRect().height;o[k]={room:room-th,rows:[...f
.querySelectorAll('tbody tr')].map(r=>r.getBoundingClientRect().height)}}
const pre=document.createElement('pre');pre.id='out';
pre.textContent=JSON.stringify(o);document.body.appendChild(pre)})
</script>"""
    html = (f'<!doctype html><meta charset="utf-8"><style>{css}'
            f'.frame{{position:static;aspect-ratio:auto;height:720px}}'
            f'.slide{{position:relative}}</style>{body}{js}')
    tmp = HERE / "output" / "_measure.html"
    tmp.parent.mkdir(exist_ok=True)
    tmp.write_text(html)
    try:
        r = subprocess.run([chrome, "--headless", "--no-sandbox",
                            "--disable-gpu", "--virtual-time-budget=5000",
                            "--window-size=1400,900", "--dump-dom",
                            tmp.as_uri()], capture_output=True, text=True,
                           timeout=120)
        m = re.search(r'<pre id="out">(.*?)</pre>', r.stdout, re.S)
        return json.loads(m.group(1).replace("&quot;", '"')) if m else None
    finally:
        tmp.unlink()


def row_lines(r):
    """Rough height of an incident row in px, when not measured."""
    def n(text, chars):
        return -(-len(text) // chars)
    left = (n(r["what happened"], 78) + n("Impact " + r["impact"], 72)
            + n("Cause " + r["cause"], 72))
    right = sum(n(x, 60) for x in bullets(r["response"]))
    return (max(left, right, 3) + 1.0) * 16.5


def paged(rows, size=None):
    """Fill each page in order up to the room (Mike, 10 Dec: no half-empty
    pages). size is {"room": px, "rows": [px, ...]} from measure_rows."""
    room = size["room"] - 6 if size else 500
    h = size["rows"] if size else [row_lines(r) for r in rows]
    pages, cur, tot = [], [], 0.0
    for i, _r in enumerate(rows):
        if cur and tot + h[i] > room:
            pages.append(cur)
            cur, tot = [], 0.0
        cur.append(i)
        tot += h[i]
    if cur:
        pages.append(cur)
    return [inc_table([rows[i] for i in pg]) for pg in pages]


def s_incidents(p, inc):
    """Every incident in number order, as on the incident map."""
    z = inc["size"]
    rows = []
    for k in ("live", "ops"):
        h = z[k]["rows"] if z else [None] * len(inc[k])
        rows += list(zip(inc[k], h))
    rows.sort(key=lambda x: x[0]["#"])
    size = z and {"room": min(z[k]["room"] for k in ("live", "ops")),
                  "rows": [h for _r, h in rows]}
    return paged([r for r, _h in rows], size)


def s_open(p, inc):
    """A card per open problem, then the playbook. The short wording is
    in progress.json; a problem without it shows the repo's own text."""
    short = p["open_short"]
    cards = ""
    for r in inc["open"]:
        x = short.get(r["#"], {"problem": r["problem"], "plan": r["plan"],
                               "why": r["why it matters"]})
        cards += (f'<div class="ph op" style="border-top-color:{C["risk"]}">'
                  f'<div class="phn" style="color:{C["risk"]}">{e(r["#"])}'
                  f'</div><div class="pht">{md_inline(x["problem"])}</div>'
                  f'<div class="phg"><div class="phl">Why it matters</div>'
                  f'{md_inline(x["why"])}</div><div class="phg"><div '
                  f'class="phl">Plan</div>{md_inline(x["plan"])}</div></div>')
    steps = "".join(f'<li><span class="sn">{digit(i)}</span><span>'
                    f'{md_inline(t)}</span></li>'
                    for i, t in enumerate(p["playbook_short"], 1))
    if len(p["playbook_short"]) != len(inc["playbook"]):
        raise SystemExit("playbook_short is out of step with the incidents "
                         "doc")
    return f"""<div class="ops" style="grid-template-columns:repeat({len(inc["open"])},minmax(0,1fr))">{cards}</div>
      <div class="box play"><h3>When TfNSW has an outage, we follow five
      steps</h3><ol class="steps">{steps}</ol></div>"""


def s_volume(p, inc):
    v = p["volume"]
    lim = v["quota_limit"]
    W, H = 415, 250
    bars = ""
    for i, q in enumerate(v["quota_steps"]):
        y = 8 + i * 72
        w = W * q["calls"] / lim
        pct = f'{100*q["calls"]/lim:.0f}%'
        last = i == len(v["quota_steps"]) - 1
        bars += (f'<text x="0" y="{y+10}" font-size="13.5" fill="#1B2430">'
                 f'<tspan font-weight="700">{e(q["label"])}</tspan>, '
                 f'{q["feeds"]} feeds</text><text x="{W-12}" y="{y+10}" '
                 f'font-size="13.5" text-anchor="end" fill="#1B2430">'
                 f'{q["calls"]:,} calls</text><rect x="0" y="{y+18}" '
                 f'width="{W}" height="32" fill="#E3E7EA"/><rect x="0" '
                 f'y="{y+18}" width="{w:.1f}" height="32" fill="'
                 f'{FIG["blue"]}"/><text x="12" y="{y+39}" font-size="15" '
                 f'font-weight="700" fill="#fff">{pct}</text>')
        if last:
            bars += svg_marker(1, w + 20, y + 34)
    bars += (f'<line x1="{W-1}" x2="{W-1}" y1="20" y2="216" stroke="'
             f'{FIG["red"]}" stroke-width="2" stroke-dasharray="6 4"/><text '
             f'x="{W}" y="236" font-size="13" font-weight="700" '
             f'text-anchor="end" fill="{FIG["red"]}">{lim:,} a day limit'
             f'</text>')
    bus = v["bus_tu_share"]
    return f"""<div class="two"><div class="box"><h3>API calls a day</h3>
      <svg viewBox="0 0 {W} {H}" style="width:100%;display:block">{bars}
      </svg></div>
      <div class="box vol"><h3>Data stored a day</h3>
      {kpi_row([{"value": f"{v['received_per_day_gb']} GB",
                 "label": "received"},
                {"value": f"{v['stored_per_day_gb']} GB",
                 "label": "stored after gzip"}], "two-k")}
      <div class="share"><div style="width:{bus}%">Bus trip updates {bus}%
      {marker(2)}</div><div style="width:{100-bus}%">Other 11 feeds</div>
      </div></div></div>
      <h3 class="mt">Hourly move to S3</h3>
      {kpi_row(v["offload"], "three", (2, 3))}
      <p class="box" style="margin:auto 0 0"><b>Trains are two operators.</b> Sydney Trains runs
      the suburban T1 to T9 lines; NSW TrainLink (operator NSW Trains in
      GTFS) runs the intercity CCN, BMT, SCO, SHL and Hunter lines, which
      come in the Sydney Trains feed. NSW TrainLink's separate regional
      feed is not collected (O-03).</p>"""


def work_table(items):
    """Key work items with a tick (or an empty box when still open)."""
    rows = ""
    for x in items:
        op = x.get("open")
        mark = (f'<span class="box-mark" style="border-color:{C["pend"]}">'
                f'</span>' if op else
                f'<span class="box-mark on" style="background:{C["done"]};'
                f'border-color:{C["done"]}">✓</span>')
        rows += (f'<tr><td>{mark}</td><td><b>{e(x["key"][0])}</b></td><td>'
                 f'{md_inline(x["key"][1])}</td></tr>')
    return (f'<table class="tbl p1"><colgroup><col style="width:5%"><col '
            f'style="width:36%"><col></colgroup><thead><tr><th></th>'
            f'<th>What we built</th><th>Result</th></tr></thead><tbody>'
            f'{rows}</tbody></table>')


def s_phase1(p, inc):
    items = p["phase1"]
    key = [x for x in items if "key" in x]
    return (work_table(key) + f'<p class="note">{len(key)} key results; the '
            f'full work list is in docs/9_phase1.md.</p>')


def s_phase2(p, inc):
    q = p["phase2"]
    key = [x for x in q["items"] if "key" in x]
    st = "".join(f"<li>{md_inline(x)}</li>" for x in q["status"])
    return f"""{kpi_row(q["kpis"])}
      <div class="two w64 p2">{work_table(key)}
      <div><div class="box"><h3>Where it stands</h3><ul class="ticks">{st}
      </ul></div><div class="tkb" style="margin-top:16px"><div class="tkl">
      Takeaway</div><p>{md_inline(q['finding'])}</p></div></div></div>"""


def hour_chart(h):
    """Small bar chart: share of bus gaps bunched by local hour."""
    if not h:
        return ""
    W, H, top, base = 540, 184, 18, 162
    n = len(h["values"])
    bw = W / n
    vmax = max(h["values"])
    out = ""
    for i, v in enumerate(h["values"]):
        bh = (base - top) * v / vmax
        x = i * bw + 3
        pk = v == vmax
        out += (f'<rect x="{x:.1f}" y="{base-bh:.1f}" width="{bw-6:.1f}" '
                f'height="{bh:.1f}" rx="2" fill="'
                f'{FIG["amber"] if pk else FIG["blue"]}"/>'
                f'<text x="{x+(bw-6)/2:.1f}" y="{base-bh-3:.1f}" '
                f'font-size="10" text-anchor="middle" fill="#1B2430"'
                f'{" font-weight=\"700\"" if pk else ""}>{v:g}</text>'
                f'<text x="{x+(bw-6)/2:.1f}" y="{base+13}" font-size="10" '
                f'text-anchor="middle" fill="#5B6670">'
                f'{e(h["labels"][i])}</text>')
    return (f'<svg viewBox="0 0 {W} {H}" style="width:100%;height:auto">'
            f'{out}</svg>')


def s_phase3(p, inc):
    q = p["phase3"]
    W, row, lab = 540, 56, 84
    bars = ""
    for i, r in enumerate(q["routes"]):
        y = i * row
        w = (W - lab) * r["share"]
        bars += (f'<text x="0" y="{y+25}" font-size="14" font-weight="700" '
                 f'fill="#1B2430">Route {e(r["route"])}</text><rect '
                 f'x="{lab}" y="{y}" width="{W-lab}" height="40" '
                 f'fill="#E3E7EA"/><rect x="{lab}" y="{y}" width="{w:.1f}" '
                 f'height="40" fill="{FIG["violet"]}"/><text x="{lab+12}" '
                 f'y="{y+25}" font-size="14" font-weight="700" fill="#fff">'
                 f'{e(r["label"])} trips</text>')
    f = "".join(f"<li>{md_inline(x)}</li>" for x in q["findings"])
    return f"""{kpi_row(q["kpis"])}
      <div class="two"><div class="box"><h3>Busways North West, Monday 23
      Nov: judged trips never seen</h3><svg viewBox="0 0 {W}
      {row*len(q['routes'])}" style="width:100%;display:block;
      margin-top:14px">{bars}</svg></div>
      <div class="box"><h3>{e(q["by_hour"]["title"])}</h3>
      {hour_chart(q["by_hour"])}
      <ul class="ticks" style="margin-top:12px">{f}</ul></div></div>
      <div class="tkb row" style="margin-top:auto"><div class="tkl">Takeaway
      </div><p>{md_inline(q['caveat'])}</p></div>"""


def s_examples(p, inc):
    """Two worked examples from real data (images from phase3/examples).

    crop is the part of the image that holds the chart, as fractions of
    its width and height; the rest repeats the text beside it.
    """
    cards = ""
    for x in p.get("examples", []):
        src = b64(HERE / x["image"], "image/png")
        w, h = x["crop"]
        # done tasks get a tick, pending ones a clock (Mike, 11 Dec)
        pts = "".join(
            f'<li class="{"dn" if t["done"] else "pd"}">'
            f'{TICK if t["done"] else CLOCK}{md_inline(t["text"])}</li>'
            for t in x["tasks"]) if x.get("tasks") else "".join(
            f"<li>{md_inline(t)}</li>" for t in x["points"])
        cards += (f'<div class="ex"><h3>{e(x["title"])}</h3><div '
                  f'class="exi" style="aspect-ratio:{x["aspect"]*w/h:.3f}">'
                  f'<img src="{src}" style="width:{100/w:.1f}%" alt="'
                  f'{e(x["alt"])}"></div><ul class="ticks">{pts}</ul></div>')
    return (f'<div class="exs">{cards}</div><div class="tkb row" '
            f'style="margin-top:auto"><div class="tkl">Takeaway</div><p>'
            f'{md_inline(p["examples_note"])}</p></div>')


def s_dictionary(p, inc):
    """Data dictionary summary: one card per layer, left to right."""
    d = p["dictionary"]
    ink = {"Landing": C["slate"], "Bronze": FIG["bronze"],
           "Silver": FIG["silver"], "Gold": FIG["gold"],
           "Public": FIG["blue"]}
    cards = ""
    for i, L in enumerate(d["layers"]):
        arrow = '<div class="dl-arrow">&#8594;</div>' if i else ""
        parts = "".join(f'<li><b>{e(a)}</b> {e(b)}</li>'
                        for a, b in L["parts"])
        c = ink[L["name"]]
        cards += (f'{arrow}<div class="dl-card" style="border-top-color:{c}">'
                  f'<div class="dl-name" style="color:{c}">{e(L["name"])}'
                  f'</div><div class="dl-n">{e(L["count"])}</div>'
                  f'<ul>{parts}</ul></div>')
    pts = "".join(f"<li>{md_inline(x)}</li>" for x in d["points"])
    return (f'{kpi_row(d["kpis"])}<div class="dl-flow">{cards}</div>'
            f'<div class="box"><h3>Why it stays right</h3>'
            f'<ul class="ticks">{pts}</ul></div>')


def s_decisions(p, inc, per=30):
    out = []
    ds = p["decisions"]
    for chunk in balanced(ds, per):
        items = ""
        for d in chunk:
            by = (f' <span class="mut">by {e(d["by"])}</span>'
                  if d.get("by") else "")
            items += (f'<div class="dec"><b>{e(d["id"])}</b><span '
                      f'class="mut">{e(d["date"])}</span><span class="dt">'
                      f'{e(d["text"])}</span>{chip(d["state"])}{by}</div>')
        rows = -(-len(chunk) // 3)
        out.append(f'<div class="decs" style="grid-template-rows:'
                   f'repeat({rows},auto)">{items}</div>')
    return out


def s_prs(p, inc, per=30):
    out = []
    for chunk in balanced(p["prs"], per):
        items = ""
        for r in chunk:
            st = "open" if r.get("open") else "merged"
            items += (f'<div class="pr"><b>#{r["n"]}</b><span>'
                      f'{e(r["title"])}</span><span class="mut">'
                      f'{e(r["area"])} · {e(r["date"])}</span>'
                      f'{chip(st)}</div>')
        rows = -(-len(chunk) // 2)
        dn = " dense" if rows >= 14 else ""
        out.append(f'<div class="prs{dn}" style="grid-template-rows:'
                   f'repeat({rows},auto)">{items}</div>')
    return out if len(out) > 1 else out[0]


def s_evidence(p, inc):
    out = []
    for pg in balanced(p["evidence"], 16):
        rows = "".join(
            f'<tr><td><code>{e(x["id"])}</code></td><td>{e(x["title"])}'
            f'</td><td>{e(x["kind"])}</td><td>{e(x["date"])}</td><td>'
            f'{e(x["status"])}</td></tr>' for x in pg)
        dn = " dense" if len(pg) > 12 else ""
        out.append(f"""<table class="tbl ev{dn}"><thead><tr><th>Id</th>
      <th>What</th><th>Kind</th><th>Date</th><th>Status</th></tr></thead>
      <tbody>{rows}</tbody></table><p class="note">Reports live in
      <code>docs/reports/</code>, PDFs in the project's reports folder; the
      manifest holds every poll attempt and is where capture rate is
      computed from (D-007).</p>""")
    return out if len(out) > 1 else out[0]


def s_open_items(p, inc):
    owners = {"Mike": "pend", "System": "cur", "Build": "done"}
    rows = "".join(
        f'<tr><td>{faint_refs(x["what"])}</td><td><span class="chip" style="color:'
        f'{C[owners[x["owner"]]]};background:{C[owners[x["owner"]]+"_f"]}">'
        f'{e(x["owner"])}</span></td><td>{e(x["when"])}</td></tr>'
        for x in p["open_items"])
    recent = p["changelog"][-3:][::-1]
    cl = "".join(f'<li><b>{e(x["version"])}</b> {e(x["date"])}: '
                 f'{e(x["text"])}</li>' for x in recent)
    if len(p["changelog"]) > len(recent):
        cl += ('<li class="mut">Earlier versions: see changelog in '
               '<code>progress.json</code>.</li>')
    return f"""<div class="two w64"><table class="tbl big"><thead><tr>
      <th>Open item</th><th>Owner</th><th>When</th></tr></thead><tbody>{rows}
      </tbody></table><div class="box"><h3>Deck versions</h3>
      <ul class="cl">{cl}</ul></div></div>"""


SLIDES = [
    ("Overview", "Four phase gates and the live gate passed on live data",
     "The problem, the approach and the result of each phase gate",
     s_summary),
    ("Overview", "This week: 27 Dec red on metro, 28 to 30 Dec green again",
     "The items that mattered most in the last seven days, and what comes "
     "next", s_changes),
    ("Overview", "Four of four phase gates passed; launch-ready since 19 Dec",
     "Where each phase stands against its gate", s_glance),
    ("Overview", "The revised plan held: launch-ready on 19 Dec",
     "Planned window and pass date of each phase gate",
     s_roadmap),
    ("Overview", "Results: 99.1% of 1.16 million checked trips ran",
     "Share of checked trips that did not run, by service day, all modes",
     s_results),
    ("Gates", "Phase 0: seven days at 99% capture, passed 28 Nov after a restart",
     "The lowest feed's capture each day, against the 99% gate",
     s_gate),
    ("Gates", "Phase 1: the replay matched and every feed landed within 60 s",
     "A full day rebuilt from raw files, and fetch-to-row latency on 29 Nov",
     s_gate1),
    ("Gates", "Phase 2: one red day, then seven green in a row",
     "Gold quality checks for every mode, 29 Nov to 6 Dec service days",
     s_gate2),
    ("Gates", "Phase 3: all 20 hand-checked ghost trips held up",
     "Ghost trips from 27 and 28 Nov, each checked against the raw feed",
     s_gate3),
    ("Incidents", "Day 3: TfNSW's gateway went down for 36 minutes",
     "The collector stayed up, kept polling and logged every failed "
     "attempt", s_outage),
    ("Incidents", "{inc} incidents so far: {fixed} fixed, {handled} handled{pending}",
     "One mark per incident on its day (UTC): shape is the kind, colour the status", s_incmap),
    ("Incidents", "Open problems, each with a plan",
     "Two known gaps, and what we do when TfNSW has an outage", s_open),
    ("Build", "A normal day: from raw polls to the live site, hands-off",
     "What runs all day, the once-a-day chain, and what happens when a "
     "step fails", s_daily),
    ("Build", "12 feeds use 70% of the quota; storage moves to S3 hourly",
     "Calls against the quota, data stored a day, and files moved to S3",
     s_volume),
    ("Build", "Phase 1: 697 million stop predictions stored in 7.7 GB",
     "The main pieces of work and what each one measured",
     s_phase1),
    ("Build", "Phase 2: 99.7% of realtime trips match the timetable",
     "dbt on DuckDB; headline numbers from two real bus hours on 17 Nov",
     s_phase2),
    ("Build", "Phase 3: ghosts cluster on five routes, bunching peaks at 4 pm",
     "First results from two real service days, 22 and 23 Nov 2026", s_phase3),
    ("Build", "Two real examples: a ghost route and a bunched pair",
     "Monday 23 Nov 2026, from the replayed realtime feed",
     s_examples),
    ("Build", "Data dictionary: every column in every layer, from the code",
     "Generated page: docs/14_data_dictionary.md",
     s_dictionary),
    ("Record", "What happened, day by day",
     "Since the first poll on 16 November 2026 (UTC dates)", s_timeline),
    ("Record", "{n_dec} decisions, each dated and traceable",
     "Amended or superseded rows show what replaced them", s_decisions),
    ("Record", "Every change reached main through a pull request",
     "Pull requests on github.com/tuannm3812/sydney-transit-lakehouse",
     s_prs),
    ("Record", "Evidence behind every number",
     "Reports, reviews and logs this deck draws on", s_evidence),
    ("Record", "Open items and who they wait on",
     "What is still waiting, and the latest deck versions", s_open_items),
    ("Appendix", "Phase 0 gate, day by day",
     "The lowest feed on every logged day, and what happened", s_gate_days),
    ("Appendix", "Every incident and how it was handled",
     "In the order they happened; the same numbers as the incident map",
     s_incidents),
]


# ---------------------------------------------------------------- page
CSS = """
@font-face{font-family:GS;src:url(%(r)s) format('truetype');font-weight:400}
@font-face{font-family:GS;src:url(%(b)s) format('truetype');font-weight:700}
@font-face{font-family:GSC;src:url(%(c)s) format('truetype')}
/* box padding, see DESIGN.md */
:root{--pad:14px 16px;--ink:#1B2430;--body:#5A6370;--hair:#D8DEE3;--card:#F4F5F6;
 --ground:#E9ECEF;color-scheme:light}
body{background:var(--ground);margin:0;font-family:GS,"Google Sans",
 system-ui,sans-serif;color:var(--ink);
 padding-left:max(16px,env(safe-area-inset-left,0px));
 padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:20px}
.deck{max-width:1280px;margin:0 auto;display:flex;flex-direction:column;
 gap:20px}
.frame{width:100%%;aspect-ratio:16/9;position:relative;overflow:hidden;
 box-shadow:0 1px 3px rgba(27,36,48,.18);background:#fff}
.slide{width:1280px;height:720px;background:#fff;position:absolute;top:0;
 left:0;transform-origin:0 0;box-sizing:border-box;padding:34px 48px 0;
 display:flex;flex-direction:column;font-size:14px;line-height:1.35}
code{font-family:GSC,ui-monospace,monospace;font-size:.92em;
 background:#EDF0F3;padding:0 3px;border-radius:2px}
.hd{display:flex;justify-content:space-between;gap:24px}
.eyebrow{font-size:11px;font-weight:700;letter-spacing:.09em;
 text-transform:uppercase;display:flex;align-items:center;gap:7px}
.eyebrow .dot{width:8px;height:8px;border-radius:50%%;display:inline-block}
h2{font-size:29px;line-height:1.15;margin:6px 0 4px;font-weight:700;
 text-wrap:balance}
.sub{margin:0;color:var(--body);font-size:14px}
.logos{display:flex;gap:12px;align-items:center;flex:none}
.logos .tf{height:30px}.logos .uts{height:42px}
.bd{flex:1;min-height:0;padding:16px 0 10px;display:flex;
 flex-direction:column;gap:12px}
.ft{display:flex;justify-content:space-between;border-top:1px solid
 var(--hair);padding:9px 0 13px;font-size:10.5px;color:var(--body)}
.ft b{color:var(--ink)}
h3{font-size:14px;margin:0 0 8px;font-weight:700;letter-spacing:.02em}
.mt{margin-top:6px}
.mut{color:var(--body);font-size:.9em}
.chip{display:inline-block;font-size:10.5px;font-weight:700;
 padding:2px 7px;border-radius:9px;white-space:nowrap;
 letter-spacing:.02em}
.box{background:var(--card);padding:var(--pad)}
.note{font-size:13px;color:var(--body);margin:8px 0 0}
.sum2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.sum2 p{margin:0;font-size:15px;line-height:1.45}
.scards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;
 flex:1;min-height:0}
.sc{border-top:3px solid #526174;padding:10px 0 0;display:flex;
 flex-direction:column;gap:4px}
.scp{font-size:12.5px;font-weight:700;color:var(--body);display:flex;
 justify-content:space-between;align-items:center;gap:6px}
.scok{font-size:10.5px;font-weight:700;color:#2E6B66;background:#E8F2F0;
 padding:2px 8px;border-radius:9px;white-space:nowrap}
.scv{font-size:34px;font-weight:700;line-height:1.05;color:var(--ink)}
.scl{font-size:13px;color:var(--ink)}
.scz{margin-top:auto;padding-bottom:4px}.scz svg{width:100%%;height:auto;display:block}
.scr{font-size:11.5px;color:var(--body);border-top:1px solid var(--hair);
 padding-top:5px}
.snext{background:#EAF0F5;border-left:3px solid #32658A;padding:var(--pad);
 display:grid;grid-template-columns:100px 1fr;gap:16px}
.snext h3{margin:0;color:#32658A;font-size:15px;line-height:1.35}
.cus{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.cu{border-left:1px solid #BFD0DD;padding-left:16px}
.cuw{font-size:15px;font-weight:700;line-height:1.35;margin-bottom:4px}
.cu ul,.php{margin:0;padding:0;list-style:none;display:flex;
 flex-direction:column;gap:4px}
.cu li,.php li{position:relative;padding-left:14px;font-size:13.5px;
 line-height:1.4}
.cu li::before,.php li::before{content:"";position:absolute;left:0;top:.55em;
 width:5px;height:5px;border-radius:50%%;background:var(--dot,#32658A)}
.tick{width:11px;height:11px;margin-right:4px;vertical-align:-1px}
.tkb.row{display:grid;grid-template-columns:110px 1fr;align-items:center;
 padding:10px 16px}.tkb.row .tkl{margin:0}
.glance-k{gap:12px}
.chg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;
 flex:1;min-height:0}
.chc{border-top:3px solid;background:var(--card);padding:var(--pad)}
.chc h3{display:flex;justify-content:space-between;align-items:baseline;
 font-size:16px;margin-bottom:14px}
.chc h3 span{font-size:12px;font-weight:400;color:var(--body)}
.chc{display:flex;flex-direction:column}
.chc ul{margin:0;padding:0;list-style:none;flex:1;display:grid;
 grid-auto-rows:1fr}
.chc li{display:grid;grid-template-columns:48px 1fr;gap:8px;font-size:16px;
 line-height:1.4;padding:14px 0 0;border-top:1px solid var(--hair)}
.chc li .mut{font-size:12.5px;line-height:22px}
.chc li.mut{display:block}
.chc li p{margin:0}
.tkw{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:26px;
 flex:1;min-height:0}
.tkm{display:flex;flex-direction:column;gap:12px;min-width:0;min-height:0;
 position:relative}
.mk{width:20px;height:20px;border-radius:50%%;background:#B8452E;color:#fff;
 font-size:11px;font-weight:700;display:inline-flex;align-items:center;
 justify-content:center;flex:none;z-index:2;
 box-shadow:0 0 0 2px #fff}
.tka{display:flex;flex-direction:column;gap:18px}
.tkb{background:#F6F1E5;border-left:3px solid #B89245;padding:var(--pad)}
.tkl{font-size:10.5px;font-weight:700;letter-spacing:.08em;
 text-transform:uppercase;color:#765718;margin-bottom:6px}
.tkb p{margin:0;font-size:17px;line-height:1.4;color:var(--ink)}
.tka ol{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;
 gap:14px}
.tka li{display:grid;grid-template-columns:24px 1fr;gap:8px}
.tka li b{font-size:15px;color:var(--ink)}
.tka li p b{font-size:inherit}
.tka li p{margin:3px 0 0;font-size:14px;line-height:1.45;color:var(--body)}
.take{margin-top:10px;background:#F6F1E5;border-left:3px solid #B89245;
 padding:8px 12px;font-weight:700;color:#765718}
/* cover */
.cover{padding:0;flex-direction:row}
.cv-left{width:58%%;padding:40px 48px 40px;display:flex;
 flex-direction:column;justify-content:space-between;box-sizing:border-box}
.cv-right{width:42%%;overflow:hidden;position:relative}
.cv-right img{width:100%%;height:100%%;object-fit:cover;
 object-position:100%% 60%%;display:block}
.motif{width:calc(100%% + 40px);margin-left:-40px;height:auto;display:block}
.logos.big .uts{height:64px}.logos.big .tf{height:40px}
.logos.big{gap:20px}
h1{font-size:50px;line-height:1.04;margin:12px 0 10px;text-wrap:balance}
.h1b{font-size:26px;color:#526174;font-weight:700}
.lede{font-size:15px;color:var(--body);max-width:560px;margin:10px 0 0}
.who{font-size:12.5px;color:var(--body);line-height:1.55}
.cv-head{font-size:19px;line-height:1.32;font-weight:700}
.ctiles{display:grid;grid-template-columns:1fr 1fr;gap:12px 16px}
.ct{border-top:2px solid #5EC962;padding-top:8px}
.cv{font-size:28px;font-weight:700}.cl{font-size:12px;color:#C9D1D9}
.ptrack{display:grid;grid-template-columns:repeat(5,1fr);gap:8px}
.pt{border-top:4px solid;padding-top:7px}
.ptn{font-size:10.5px;font-weight:700;letter-spacing:.08em;
 text-transform:uppercase}
.ptt{font-size:13px;font-weight:700;color:var(--ink);margin:2px 0 6px;
 min-height:34px;line-height:1.25}
.pts{display:inline-block;font-size:11px;font-weight:700;padding:2px 8px;
 border-radius:10px}
.modes{display:flex;gap:14px}
.modes figure{margin:0;text-align:center;font-size:10px;color:#C9D1D9}
.modes img{width:38px;height:38px;display:block;margin:0 auto 4px}
/* agenda */
.agenda{display:grid;gap:12px;flex:1;align-items:start}
.agstrip{display:flex;gap:3px;margin-top:12px}
.agstrip .sq{flex:1;height:14px;border-radius:2px;opacity:.85}
.hdr{position:absolute;top:18px;right:48px;height:38px;display:flex;
 align-items:center;gap:20px}
.hdr .logos .tf{height:28px}.hdr .logos .uts{height:38px}
.trk{display:flex;gap:5px}
.ctk{width:32px;height:34px;position:relative;font-size:12px;
 color:var(--body);display:flex;align-items:center;justify-content:center;
 padding-top:4px;box-sizing:border-box}
.ctk::before{content:"";position:absolute;left:2px;right:2px;top:2px;
 height:3px;background:#D8DEE3}
.ctk.on{font-weight:700}.ctk.on::before{height:5px;background:var(--bar)}
/* digits are trimmed to their cap height, so flex centring is exact */
.dg{display:block;line-height:1;text-box:trim-both cap alphabetic;
 font-variant-numeric:lining-nums}
.dg.one{transform:translateX(.058em)}
.crumb{color:#6B7682;font-weight:400;margin-left:4px;padding-left:10px;
 text-transform:none;letter-spacing:0;font-size:12.5px;
 border-left:1px solid #C3CAD1}
.ag{border-top:5px solid;background:var(--card);padding:var(--pad);
 align-self:stretch;display:flex;flex-direction:column}
.agf{margin-top:auto;border-top:1px solid var(--hair);padding-top:12px;
 font-size:14px;color:var(--body)}
.agf b{display:block;font-size:26px;line-height:1.15}
.agn{font-size:30px;font-weight:700;line-height:1}
.agt{font-size:20px;font-weight:700;margin:6px 0 2px}
.agd{font-size:13.5px;color:var(--body);min-height:40px;margin-bottom:12px}
.ag ul{list-style:none;margin:0;padding:0}
.ag li{border-top:1px solid var(--hair)}
.ag a{display:flex;align-items:baseline;gap:6px;padding:11px 0;
 font-size:14px;color:var(--ink);text-decoration:none;line-height:1.3}
.ag a i{flex:1;border-bottom:1px dotted #B8C0C7;transform:translateY(-3px)}
.ag a b{color:var(--body);font-variant-numeric:tabular-nums;
 white-space:nowrap}
.ag a:hover span{text-decoration:underline}
/* glance */
.phases{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));
 grid-template-rows:repeat(4,auto) 1fr;column-gap:12px;flex:1;margin-top:6px}
.ph{border-top:4px solid;background:var(--card);padding:var(--pad);
 display:grid;grid-row:span 5;grid-template-rows:subgrid;row-gap:0}
.phh{display:flex;justify-content:space-between;align-items:center}
.phn{font-size:11px;font-weight:700;text-transform:uppercase;
 letter-spacing:.08em}
.pht{font-weight:700;font-size:18px;margin:8px 0 12px}
.phg{border-top:1px solid #D8DEE3;padding:8px 0 12px;font-size:13px;
 line-height:1.4}
.phl{font-size:11.5px;color:var(--body)}
.php{border-top:1px solid #D8DEE3;padding-top:12px;gap:8px}
.ph .chip{background:#fff!important}
.ph .php li{font-size:15px}
.legend.shp{flex-wrap:wrap;gap:6px 18px}.legend.shp span{white-space:nowrap}
.php.tk li{padding-left:20px}.php.tk li::before{display:none}
.php.tk li .tick{position:absolute;left:0;top:.3em;width:13px;height:13px}
.php.tk li.dn .tick,.tkleg .dn{color:#2E6B66}
.php.tk li.pd,.tkleg .pd{color:#765718}.php.tk li.pd .tick{color:#896521}
.tkleg{justify-content:flex-end;margin-top:-4px}.tkleg .tick{width:12px;height:12px}.ph .phg{font-size:14px}
.glance2{display:grid;grid-template-columns:2.1fr 1fr;gap:16px;flex:1;align-items:start}
.glance2 .kpis{row-gap:22px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.kpis.four{grid-template-columns:repeat(4,1fr)}
.kpis.three{grid-template-columns:repeat(3,1fr)}
.kpis.two-k{grid-template-columns:1fr 1fr;margin-bottom:12px}
.kpi{border-top:2px solid #526174;padding:8px 0 0}
.kpi.red{border-top-color:#B23A2E}
.kv{font-size:26px;font-weight:700;font-variant-numeric:tabular-nums}
.kl{font-size:14px;font-weight:700}
.kd{font-size:13px;color:var(--body);margin-top:2px}
.next{background:var(--card);padding:var(--pad)}
.next ul{list-style:none;padding:0;margin:0;display:flex;
 flex-direction:column;gap:9px}
.next li{display:flex;flex-direction:column;font-size:13px}
.next li b{font-size:11.5px;color:#32658A}
/* timeline */
.legend{display:flex;gap:16px;font-size:13px;color:var(--body)}
.legend span{display:flex;align-items:center;gap:6px}
.legend i{width:10px;height:10px;border-radius:50%%;display:inline-block}
.legend i.ring{background:#fff;border:2px solid;width:7px;height:7px}
.tl{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;flex:1}
.tcol{border-top:3px solid #526174;padding-top:8px}
.tcol.future{border-top-style:dashed;border-top-color:#9AA3AC;
 color:var(--body)}
.tdate{font-size:13px;color:var(--body);margin-bottom:12px;line-height:1.3}
.tdate b{font-size:24px;color:var(--ink);display:block}
.tcol.future .tdate b{color:#89949D}
.tcol ul{list-style:none;padding:0;margin:0;display:flex;
 flex-direction:column;gap:11px}
.tl.sm .tcol li{font-size:13.5px}
.tl.sm ul{gap:8px}.tcol li{font-size:14.5px;display:flex;gap:8px;line-height:1.3}
.ref{color:var(--body);font-size:.88em;white-space:nowrap}.tcol .ref{white-space:normal}
.kd2{width:8px;height:8px;border-radius:50%%;flex:none;margin-top:5px}
/* gate */
.hmap{border-collapse:separate;border-spacing:6px 5px;width:100%%}
.hmap th{font-size:13px;font-weight:700;color:var(--body)}
.hmap th.hml{text-align:left;color:var(--ink);font-size:14.5px}
.hmap .mk,.kv .mk{vertical-align:middle;margin-left:6px}
.hmap td{text-align:center}
.hm{display:flex;height:64px;align-items:center;justify-content:center;
 font-weight:700;font-size:18px;border-radius:3px}
.hmd td{padding-top:4px}
.gt3s{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}
.gt3{background:var(--card);padding:28px 12px;display:flex;
 align-items:center;gap:10px}
.gt3 svg:first-child{width:26px;flex:none}
.gt3 div{display:flex;flex-direction:column;min-width:0}
.gt3 b{font-size:16px;line-height:1.2}
.gt3 div span{font-size:12px;color:var(--body);white-space:nowrap}
.gt3 > i{margin-left:auto;color:#2E6B66}
.gt3{position:relative}.gt3 > .mk{position:absolute;left:-8px;top:-8px}
.gate2{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.tbl{border-collapse:collapse;width:100%%;font-size:13.5px}
.tbl th{text-align:left;font-size:10.5px;text-transform:uppercase;
 letter-spacing:.06em;color:var(--body);border-bottom:1.5px solid #89949D;
 padding:6px 8px}
.tbl td{border-bottom:1px solid var(--hair);padding:7px 8px;
 vertical-align:top}
.tbl .num{text-align:right;font-variant-numeric:tabular-nums}
.tbl.ev{font-size:14.5px}.tbl.ev td{padding:8.5px 8px}
.tbl.inc{table-layout:fixed;font-size:12.6px;line-height:1.32}
.tbl.inc td{padding:7px 7px}
.tbl.dense{font-size:12px}.tbl.dense td{padding:4px 8px}
.tbl.tight{font-size:11px;line-height:1.2}.tbl.tight td{padding:1px 8px}
.tbl.tight th{padding-top:2px;padding-bottom:2px}
.tbl.inc.dense{font-size:11.6px;line-height:1.25}
.tbl.inc.dense td{padding:4px 6px}
.tbl .id{white-space:nowrap}.tbl .id .mut{white-space:normal}
.cause{color:var(--body);font-size:.92em;margin-top:2px}
.tbl.inc .what{font-weight:700;margin-bottom:4px}
.tbl.inc .st{margin-top:6px}
ul.ipts{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;
 gap:3px}
ul.ipts li{position:relative;padding-left:17px}
ul.ipts li b{color:var(--ink)}
ul.ipts li.rd::before{content:"";position:absolute;left:3px;top:.45em;
 width:7px;height:7px;border-radius:50%%;background:#B23A2E}
ul.ipts li.gt::before{content:"✓";position:absolute;left:1px;top:0;
 color:#2E6B66;font-weight:700}
.fix{background:#F7FAF9}
/* outage */
.two{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.dl-flow{flex:1;display:flex;align-items:stretch;gap:6px;margin:14px 0}
.dl-card{flex:1;background:var(--card);padding:var(--pad);border-top:4px solid;min-height:150px}
.dl-name{font-size:15px;font-weight:700}
.dl-n{font-size:44px;font-weight:700;margin:2px 0 8px}
.dl-card ul{margin:0;padding-left:0;list-style:none;font-size:16px;line-height:1.5}
.dl-arrow{align-self:center;color:#8A96A0;font-size:20px}
.exs{display:grid;grid-template-columns:1.62fr 1fr;gap:24px}
.exi{overflow:hidden;background:#fff}.ex img{display:block}
.ex h3{margin:0 0 10px;font-size:16px}.ex ul.ticks{margin-top:14px;font-size:15px}
.two.w64{grid-template-columns:1.75fr 1fr;align-items:start}
ul.ticks{margin:0;padding-left:18px;display:flex;flex-direction:column;
 gap:8px;font-size:14px}
.box p{margin:0;font-size:14px}
ol.steps{list-style:none;padding:0;margin:0;display:flex;
 flex-direction:column;gap:14px;font-size:13.5px}
ol.steps li{display:flex;gap:10px}
.sn{flex:none;width:22px;height:22px;border-radius:50%%;background:#825578;
 color:#fff;font-weight:700;font-size:12px;display:flex;
 align-items:center;justify-content:center}
ol.steps.small .sn{background:#32658A}
.resp ol{list-style:none;margin:0;padding:0;display:grid;
 grid-template-columns:repeat(4,1fr);gap:16px}
.resp li{border-top:3px solid #825578;padding-top:6px;font-size:14px;
 display:flex;flex-direction:column;gap:2px}
.resp li b{color:#825578}
.istrip{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.ist{border-left:4px solid;padding:14px 16px;display:flex;
 align-items:center;gap:14px;font-size:13px;line-height:1.35;background:var(--card)}
.ist > b{font-size:32px}.ist span b{text-transform:capitalize;font-size:14px}
.road{width:100%%;height:auto;display:block}
.road .ax{font-size:13px;fill:#5A6370;font-family:GS,sans-serif}
.road .axb{paint-order:stroke;stroke:#fff;stroke-width:4px;font-size:14px;fill:#1B2430;font-weight:700;font-family:GS,sans-serif}
.road .halo{paint-order:stroke;stroke:#fff;stroke-width:4px}
.road .axr{font-size:13px;fill:#B23A2E;font-weight:700;font-family:GS,sans-serif}
.road .lane{font-size:15px;font-weight:700;fill:#1B2430;font-family:GS,sans-serif}
.road .ev.halo{stroke-width:6px}
.road .ev{font-size:13.5px;fill:#1B2430;font-family:GS,sans-serif}
/* volume */
.vol{display:flex;flex-direction:column}
.share{display:flex;flex:1;min-height:56px;font-size:13.5px;font-weight:700;color:#fff}
.share div{display:flex;align-items:center;padding:0 8px;
 white-space:nowrap;overflow:hidden}
.share div:first-child{background:#33638D}
.share div:last-child{background:#D3DAE0;color:#1B2430}
.share .mk{margin-left:8px}
.ops{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
 grid-template-rows:auto auto auto auto;column-gap:16px}
.ph.op{grid-row:span 4}.ph.op .pht{font-weight:400;font-size:17px;line-height:1.35}
.ph.op .phg{font-size:15px}
.play{margin-top:8px}.play ol.steps{display:grid;grid-template-columns:
 repeat(5,minmax(0,1fr));gap:16px;font-size:14px;line-height:1.4}
/* phase 1 */
.p2 .tbl.p1 td{padding:13px 8px}
.box-mark{display:inline-flex;width:15px;height:15px;border:2px solid;
 align-items:center;justify-content:center;color:#fff;font-size:11px;
 font-weight:700}
.tbl.p1{font-size:15px}.tbl.p1 td{padding:11px 8px;vertical-align:middle}
/* decisions, prs */
.decs{flex:1;display:grid;grid-template-columns:repeat(3,1fr);
 grid-auto-flow:column;gap:2px 18px;
 font-size:12.2px}
.dec{display:grid;grid-template-columns:46px 44px 1fr auto;gap:6px;
 align-items:baseline;border-bottom:1px solid var(--hair);padding:3px 0}
.dec > .mut:last-child{grid-column:3/5;font-size:11.5px;margin-top:-2px}
.prs{flex:1;display:grid;grid-template-columns:1fr 1fr;grid-auto-flow:column;
 gap:6px 24px;font-size:13.5px}
.pr{display:grid;grid-template-columns:34px 1fr 118px 56px;gap:8px;
 align-items:baseline;border-bottom:1px solid var(--hair);padding:5px 0}
.prs.dense{gap:1px 24px;font-size:13.5px}
.prs.dense .pr{padding:5px 0}
ul.cl{margin:0;padding-left:16px;font-size:13.5px;line-height:1.4;color:#1B2430;
 display:flex;flex-direction:column;gap:10px}
.tbl.big{font-size:17px}.tbl.big td{padding:20px 8px}
@media print{body{padding:0;background:#fff}.deck{gap:0;max-width:none}
 .frame{width:1280px;height:720px;box-shadow:none;aspect-ratio:auto;
 break-after:page}.slide{transform:none!important}}
@page{size:1280px 720px;margin:0}
"""

JS = """
(function(){function fit(){document.querySelectorAll('.frame').forEach(
function(f){var s=f.firstElementChild;s.style.transform='scale('+
(f.clientWidth/1280)+')';});}
if(!window.matchMedia('print').matches){fit();
window.addEventListener('resize',fit);}})();
"""


def build(repo, pdf):
    global LOGO_TF, LOGO_UTS, MODES
    LOGO_TF = b64(A / "tfnsw-logo.png", "image/png")
    LOGO_UTS = b64(A / "uts-logo.svg", "image/svg+xml")
    MODES = {k: b64(A / f"mode-{k}.png", "image/png")
             for k in ["bus", "train", "metro", "lightrail", "ferry"]}
    src = HERE / "progress.json"
    if not src.exists():
        src = HERE / "data/progress.json"
    p = json.loads(src.read_text())
    md = (Path(repo) / p["incident_source"]["repo_path"]).read_text()
    t = parse_tables(md)
    inc = {"live": t.get("Live data incidents", []),
           "ops": t.get("Platform and operations incidents", []),
           "open": t.get("Open problems", []),
           "playbook": parse_playbook(md)}
    allr = inc["live"] + inc["ops"]
    for r in allr:
        # "fix in PR" means the fix is not confirmed yet: show it as open
        # until the repo row says fixed
        st = r["status"].strip().lower()
        st = "open" if st.startswith("fix in") else st
        r["status"] = next((k for k in ("fixed", "handled", "open")
                            if st.startswith(k)), st)
    inc["counts"] = {
        "total": len(allr),
        "fixed": sum(r["status"].lower() == "fixed" for r in allr),
        "handled": sum(r["status"].lower() == "handled" for r in allr),
        "pending": sum(r["status"].lower() == "open" for r in allr),
        "open": len(inc["open"])}
    FONTS.update({"r": b64(A / "GoogleSans-Regular.ttf", "font/ttf"),
                  "b": b64(A / "GoogleSans-Bold.ttf", "font/ttf"),
                  "c": b64(A / "GoogleSansCode-Regular.ttf", "font/ttf")})
    inc["size"] = measure_rows(inc, p["meta"])
    pages = []
    for ch, title, sub, fn in SLIDES:
        title = title.format(n_dec=sum(
            d.get("state") != "proposed" for d in p["decisions"]),
            inc=inc["counts"]["total"],
            fixed=inc["counts"]["fixed"], handled=inc["counts"]["handled"],
            pending=(f', {inc["counts"]["pending"]} awaiting a fix'
                     if inc["counts"]["pending"] else ""))
        body = fn(p, inc)
        tk = p.get("takeaways", {}).get(fn.__name__)
        if tk and isinstance(body, str):
            n = dict(inc["counts"], live=len(inc["live"]),
                     ops=len(inc["ops"]))
            body = with_takeaways(body, tk, n)
        bodies = body if isinstance(body, list) else [body]
        for k, b in enumerate(bodies, 1):
            t = title if len(bodies) == 1 else \
                f"{title} ({k} of {len(bodies)})"
            pages.append((ch, t, sub, b, fn.__name__))
    first = 3  # cover is 1, agenda is 2
    groups = []
    for i, (ch, _t, _s, _b, fn) in enumerate(pages, first):
        if not groups or groups[-1][0] != ch:
            groups.append((ch, []))
        items = groups[-1][1]
        lab = AGENDA_LABEL.get(fn, _t)
        if items and items[-1][0] == lab:
            items[-1] = (lab, items[-1][1], i)
        else:
            items.append((lab, i, i))
    total = len(pages) + 2
    done = sum(x["state"] == "passed" for x in p["phases"])
    facts = {"Overview": ("Ready", "to launch, since "
                          + d_short(p["meta"]["ready_since"])),
             "Gates": (f"{done} of {GATES}", "phase gates passed"),
             "Incidents": (f'{inc["counts"]["fixed"]} of '
                           f'{inc["counts"]["total"]}', "incidents fixed"),
             "Build": (p["dictionary"]["kpis"][0]["value"],
                       "tables and files"),
             "Record": (str(len(p["prs"])), "pull requests logged")}
    parts = [s_cover(p, inc),
             slide("Overview", "Contents",
                   "Click a line or a square to jump to its slide",
                   s_agenda(groups, total, facts), 2, total, p["meta"])]
    for i, (ch, title, sub, body, fn) in enumerate(pages, first):
        parts.append(slide(ch, title, sub, body, i, total, p["meta"],
                           section=AGENDA_LABEL.get(fn, "")))
    css = CSS % FONTS
    frames = "".join(f'<div class="frame" id="s{i}">{s}</div>'
                     for i, s in enumerate(parts, 1))
    page = (f'<meta charset="utf-8">\n<title>Lakehouse Progress Log</title>\n'
            '<meta name="claude:search" content="A 16:9 slide deck that logs '
            'a data engineering project on live Sydney transport feeds: '
            'phase gates, a day-by-day timeline, every incident with its fix, '
            'decisions and pull requests. Opens on a cover with a phase track '
            'and a contents slide that links to each section. A project '
            'status report or progress log.">\n'
            f'<meta name="claude:viewport-fit-sides" content="cover">\n'
            f'<style>{css}</style>\n<main class="deck">{frames}</main>\n'
            f'<script>{JS}</script>\n')
    out = HERE / "output"
    out.mkdir(exist_ok=True)
    (out / "progress-deck.html").write_text(page)
    print("wrote", out / "progress-deck.html", f"{len(page)/1e6:.2f} MB,",
          total, "slides")
    if pdf:
        full = ('<!doctype html><html><head><meta charset="utf-8"></head>'
                f'<body>{page}</body></html>')
        tmp = out / "_print.html"
        tmp.write_text(full)
        subprocess.run([chrome_bin(), "--headless", "--no-sandbox",
                        "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={out / 'progress-deck.pdf'}",
                        tmp.as_uri()], check=True, capture_output=True)
        tmp.unlink()
        print("wrote", out / "progress-deck.pdf")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    # default: the repo this deck sits in (decks/progress/ -> ../..)
    ap.add_argument("--repo", default=str(HERE.parent.parent))
    ap.add_argument("--pdf", action="store_true")
    a = ap.parse_args()
    build(a.repo, a.pdf)
