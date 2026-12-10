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
        word = {"passed": "Gate passed", "running": "Running",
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
    "s_changes": "What changed this week",
    "s_glance": "Where the project stands", "s_roadmap": "The revised plan",
    "s_timeline": "Day by day", "s_gate": "Phase 0: capture",
    "s_gate1": "Phase 1: replay and latency",
    "s_gate2": "Phase 2: gold quality", "s_gate3": "Phase 3: ghost hand-check",
    "s_gate_days": "Phase 0 gate days, in full",
    "s_outage": "Day 3 outage", "s_incmap": "Incident map",
    "s_inc_live": "Live data incidents, in full",
    "s_inc_ops": "Platform incidents, in full",
    "s_open": "Open problems and the outage playbook",
    "s_volume": "Quota, volume and storage",
    "s_phase1": "Phase 1: the lakehouse", "s_phase2": "Phase 2: gold marts",
    "s_phase3": "Phase 3: ghosts and bunching",
    "s_examples": "Two real examples", "s_dictionary": "Data dictionary",
    "s_decisions": "Decisions", "s_prs": "Pull requests",
    "s_evidence": "Evidence", "s_open_items": "Open items",
}


def s_agenda(groups, total):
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
            f'<ul>{rows}</ul></div>')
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
    prs = [x for x in p["prs"] if start <= datetime.strptime(
        f"{x['date']} {end.year}", "%d %b %Y").date() <= end]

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


MARK = "#B8452E"  # evidence marker red, as in the UTS kit


def marker(n, x=None, y=None):
    pos = (f' style="position:absolute;left:{x}%;top:{y}%"'
           if x is not None else "")
    return f'<span class="mk"{pos}>{digit(n)}</span>'


def with_takeaways(body, tk, fill):
    """Kit layout: figure left with red markers, interpretation right."""
    pts = tk["points"]
    marks = "".join(marker(i, x["x"], x["y"])
                    for i, x in enumerate(pts, 1))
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
             "built": "Built, waiting", "groundwork": "Groundwork started",
             "later": "Not started"}
    ph = ""
    for x in p["phases"]:
        st = x["state"]
        ink = C[STATUS[st][0]]
        tick = TICK if st == "passed" else ""
        ch = (f'<span class="chip" style="color:{ink};background:'
              f'{C[STATUS[st][1]]}">{tick}{names[st]}</span>')
        when = (f'Passed <b>{e(x["passed"])}</b>, target {e(x["target"])}'
                if x.get("passed") else f'Target <b>{e(x["target"])}</b>')
        pts = "".join(f"<li>{md_inline(t)}</li>" for t in x["points"])
        ph += f"""<div class="ph" style="border-top-color:{ink}">
          <div class="phh"><span class="phn" style="color:{ink}">Phase
          {e(x['id'])}</span>{ch}</div>
          <div class="pht">{e(x['name'])}</div>
          <div class="phg"><div class="phl">Gate</div>{e(x['gate'])}</div>
          <div class="phg"><div class="phl">Date</div>{when}</div>
          <ul class="php" style="--dot:{ink}">{pts}</ul></div>"""
    passed = sum(x["state"] == "passed" for x in p["phases"])
    left = (date.fromisoformat(p["meta"]["launch_target"])
            - date.fromisoformat(p["meta"]["as_of"])).days
    nums = [(f'{passed} of {len(p["phases"])}', "gates passed",
             p["phases_note"]),
            (f"~{left} days", "to launch",
             f'target ~{d_short(p["meta"]["launch_target"])}'),
            (str(inc["counts"]["open"]), "open problems",
             "each with a plan"),
            *[(x["value"], x["label"], x["detail"]) for x in p["kpis"]]]
    k = "".join(f'<div class="kpi"><div class="kv">{e(v)}</div>'
                f'<div class="kl">{e(t)}</div><div class="kd">{e(d)}</div>'
                f'</div>' for v, t, d in nums)
    return f"""<div class="phases">{ph}</div>
      <div class="kpis glance-k">{k}</div>"""


def s_roadmap(p, inc):
    r = p["roadmap"]
    a = date.fromisoformat(r["start"])
    b = date.fromisoformat(r["end"])
    today = date.fromisoformat(p["meta"]["as_of"])
    n = (b - a).days + 1
    W, L, T, RH = 1184, 190, 34, 50
    H = T + RH * len(r["bars"]) + 40 + 26 * len(r["events"])
    cw = (W - L - 10) / n

    def x(d):
        return L + (date.fromisoformat(d) - a).days * cw if isinstance(
            d, str) else L + (d - a).days * cw
    out = [f'<svg viewBox="0 0 {W} {H}" class="road" role="img" '
           f'aria-label="Phase roadmap">']
    for i in range(n):
        d = a + timedelta(days=i)
        if d.weekday() == 0:
            out.append(f'<line x1="{x(d):.1f}" x2="{x(d):.1f}" y1="{T-6}" '
                       f'y2="{T+RH*len(r["bars"])}" stroke="#D8DEE3"/>'
                       f'<text x="{x(d)+3:.1f}" y="{T-12}" class="ax"'
                       f'{" text-anchor=\"end\"" if i > n - 5 else ""}>'
                       f'{d.day} {d.strftime("%b")}</text>')
    st = {x_["id"]: x_["state"] for x_ in p["phases"]}
    for j, bar in enumerate(r["bars"]):
        y = T + j * RH + 10
        state = st.get(bar["phase"], "later")
        ink, fill = STATUS[state]
        x0 = x(bar["start"])
        x1 = x(bar["end"]) + cw
        done_x = min(max(x(today), x0), x1)
        out.append(f'<text x="0" y="{y+19}" class="lane">Phase '
                   f'{e(bar["phase"])}</text><text x="70" y="{y+19}" '
                   f'class="ax">{e(bar["label"])}</text>'
                   f'<rect x="{x0:.1f}" y="{y}" width="{x1-x0:.1f}" '
                   f'height="28" rx="4" fill="{C[fill]}" stroke="{C[ink]}" '
                   f'stroke-width="1.5"/>')
        if done_x > x0:
            out.append(f'<rect x="{x0:.1f}" y="{y}" width="{done_x-x0:.1f}"'
                       f' height="28" rx="4" fill="{C[ink]}" opacity=".85"/>')
        end = date.fromisoformat(bar["end"])
        out.append(f'<text x="{x1+6:.1f}" y="{y+19}" class="axb">gate '
                   f'~{end.day} {end.strftime("%b")}</text>')
    tx = x(today) + cw / 2
    yb = T + RH * len(r["bars"])
    out.append(f'<line x1="{tx:.1f}" x2="{tx:.1f}" y1="{T-4}" y2="{yb}" '
               f'stroke="#B23A2E" stroke-width="2"/><text x="{tx+4:.1f}" '
               f'y="{yb+14}" class="axr">today</text>')
    for k, ev in enumerate(r["events"]):
        ex = x(ev["date"]) + cw / 2
        ey = yb + 34 + k * 26
        out.append(f'<line x1="{ex:.1f}" x2="{ex:.1f}" y1="{yb}" '
                   f'y2="{ey-10}" stroke="#896521" stroke-dasharray="3 3"/>'
                   f'<circle cx="{ex:.1f}" cy="{ey-5}" r="5" fill="#896521"/>'
                   f'<text x="{ex+10 if ex < W*0.7 else ex-10:.1f}" y="{ey}" '
                   f'class="ev" text-anchor="{"start" if ex < W*0.7 else "end"}">'
                   f'{e(ev["label"])}</text>')
    out.append("</svg>")
    return (f'<div class="legend"><span><i style="background:{C["cur"]}">'
            f'</i>Running</span><span><i style="background:{C["done"]}">'
            f'</i>Built</span><span><i style="background:{C["grey"]}"></i>'
            f'Not started</span><span><i style="background:#B23A2E"></i>'
            f'Today; the filled part of a bar is time elapsed</span></div>'
            f'{"".join(out)}<p class="note">{e(r["note"])}</p>')


def vlab(v, n):
    """Point label; shorter when the chart is crowded."""
    if n <= 8:
        return f"{v:.2f}%"
    return "100%" if v >= 99.995 else f"{v:.2f}"


def gate_strip(p):
    g = p["gate"]
    start = date.fromisoformat(g["window_new"]["start"])
    clean = [d for d in g["days"]
             if date.fromisoformat(d["date"]) >= start
             and d["result"] in ("pass", "counted") and not d.get("partial")]
    segs = ""
    today = date.fromisoformat(p["meta"]["as_of"])
    for i in range(7):
        day = start + timedelta(days=i)
        dl = f'{day.day} {day.strftime("%b")}'
        if i < len(clean):
            segs += (f'<div class="gs on"><b>{clean[i]["lowest"]:.2f}%</b>'
                     f'<span>{dl}</span></div>')
        elif any(d["date"] == day.isoformat()
                 and d["result"] == "pending" for d in g["days"]):
            segs += (f'<div class="gs" style="border-color:{C["pend"]}">'
                     f'<b style="color:{C["pend"]}">pending</b>'
                     f'<span>{dl}</span></div>')
        elif day == today:
            segs += f'<div class="gs live"><b>live</b><span>{dl}</span></div>'
        else:
            segs += f'<div class="gs"><b>to come</b><span>{dl}</span></div>'

    return f"""<div class="gstrip"><div class="gsl"><div class="gsn">
      {len(clean)}<small> of 7</small></div><div>clean days toward the
      Phase 0 gate</div></div><div class="gsegs">{segs}</div>
      <div class="gse"><b>Gate</b>{e(g['earliest_pass'])}</div></div>"""


def balanced(items, per):
    """Split items into the fewest pages of at most per, evenly."""
    if not items:
        return [[]]
    n = -(-len(items) // per)
    size = -(-len(items) // n)
    return [items[i:i + size] for i in range(0, len(items), size)]


def s_timeline(p, inc, per=5):
    def col(d):
        items = "".join(
            f'<li><span class="kd2" style="background:{C[KIND[i["kind"]]]}">'
            f'</span>{e(i["text"])}</li>' for i in d["items"])
        dt = date.fromisoformat(d["date"])
        return f"""<div class="tcol"><div class="tdate"><b>{dt.day}</b>
          {dt.strftime('%a')}<br>{dt.strftime('%b')}</div>
          <ul>{items}</ul></div>"""
    future = f"""<div class="tcol future"><div class="tdate"><b>Next</b>
      coming up<br>&nbsp;</div><ul>{''.join(
        f'<li><span class="kd2" style="background:{C["grey"]}"></span>'
        f'<span><b>{e(x["when"])}</b><br>{"<br>".join(e(w.replace("**", "")) for w in x["what"])}</span></li>'
        for x in p["next_steps"])}</ul></div>"""
    legend = "".join(
        f'<span><i style="background:{C[v]}"></i>{k}</span>'
        for k, v in [("Done", "done"), ("Problem", "risk"),
                     ("Decision", "cur"), ("Planned", "grey")])
    days = p["timeline"] + [None]
    pages = balanced(days, per)
    out = []
    for n, pg in enumerate(pages):
        cols = "".join(future if d is None else col(d) for d in pg)
        out.append(f'<div class="legend">{legend}</div><div class="tl">'
                   f'{cols}</div>')
    return out


def gate_chart(g):
    days = g["days"]
    W, H, L, R, T, B = 560, 260 if len(days) > 5 else 300, 54, 20, 22, 64
    lo, hi = 92.0, 101.0
    n = len(days)
    xs = [L + (W - L - R) * (i + 0.5) / n for i in range(n)]

    def y(v):
        return T + (H - T - B) * (hi - v) / (hi - lo)
    out = [f'<svg viewBox="0 0 {W} {H}" class="chart" role="img" '
           f'aria-label="Lowest-feed capture by day">']
    for t in [92, 94, 96, 98, 100]:
        out.append(f'<line x1="{L}" x2="{W-R}" y1="{y(t):.1f}" '
                   f'y2="{y(t):.1f}" stroke="{C["hair"]}" stroke-width="1"/>'
                   f'<text x="{L-8}" y="{y(t)+4:.1f}" text-anchor="end" '
                   f'class="ax">{t}%</text>')
    out.append(f'<line x1="{L}" x2="{W-R}" y1="{y(99):.1f}" y2="{y(99):.1f}"'
               f' stroke="{C["pend"]}" stroke-width="1.5" '
               f'stroke-dasharray="5 4"/><text x="{L+6}" y="{y(99)+15:.1f}" '
               f'text-anchor="start" class="ax" fill="{C["pend"]}" '
               f'style="fill:{C["pend"]}">99% gate</text>')
    for x, d in zip(xs, days):
        ink = C[STATUS[d["result"]][0]]
        yy = y(d["lowest"])
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y(lo):.1f}" '
                   f'y2="{yy:.1f}" stroke="{ink}" stroke-width="2" '
                   f'opacity=".35"/>')
        fill = "#fff" if d.get("partial") else ink
        out.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="7" fill="{fill}" '
                   f'stroke="{ink}" stroke-width="2.5"/>')
        lab_y = yy - 14
        out.append(f'<text x="{x:.1f}" y="{lab_y:.1f}" text-anchor="middle" '
                   f'class="val" style="fill:{ink}">{vlab(d["lowest"], len(days))}</text>')
        dl = "Day " + d["day"] if d["day"][0].isdigit() and " " not in \
            d["day"] else (d["day"] if len(days) > 8 else d["day"] + " report")
        out.append(f'<text x="{x:.1f}" y="{H-B+20}" text-anchor="middle" '
                   f'class="axb">{e(dl)}</text><text x="{x:.1f}" '
                   f'y="{H-B+36}" text-anchor="middle" class="ax">'
                   f'{e(d_short(d["date"]))}</text>')
    out.append("</svg>")
    return "".join(out)


def gate_calendar(g, today=None):
    start = date(2026, 11, 17)
    end = date.fromisoformat(g["window_new"]["end"])
    byd = {}
    for d in g["days"]:
        byd[d["date"]] = d
    cells = ""
    cur = start
    i = 0
    while cur <= end:
        d = byd.get(cur.isoformat())
        if d:
            st = d["result"]
            ink, fill = STATUS[st]
            lab = {"pass": "pass", "counted": "counted", "fail": "fail",
                   "pending": "pending"}[st]
            if d.get("partial"):
                lab += " (part)"
        elif cur.isoformat() == "2026-11-28":
            if g["earliest_pass"].startswith("Passed"):
                ink, fill, lab = "done", "done_f", "gate passed"
            else:
                ink, fill, lab = "pend", "pend_f", "gate"
        elif today and cur == today:
            ink, fill, lab = "cur", "cur_f", "live"
        else:
            ink, fill, lab = "grey", "grey_f", "to come"
        prev = byd.get((cur - timedelta(days=1)).isoformat())
        rs = " restart" if prev and prev["result"] == "fail" else ""
        cells += (f'<div class="cal{rs}" style="grid-column:{i+1};'
                  f'background:{C[fill]};color:{C[ink]};border-color:'
                  f'{C[ink]}"><b>{cur.day}</b><span>{lab}</span></div>')
        cur += timedelta(days=1)
        i += 1

    def bracket(w, row, ink):
        a = (date.fromisoformat(w["start"]) - start).days + 1
        b = (date.fromisoformat(w["end"]) - start).days + 1
        return (f'<div class="br" style="grid-column:{a}/{b};grid-row:{row};'
                f'border-color:{C[ink]};color:{C[ink]}">{e(w["label"])}'
                f'</div>')
    return (f'<div class="calg" style="grid-template-columns:repeat({i},1fr)">'
            f'{cells}{bracket(g["window_old"], 2, "risk")}'
            f'{bracket(g["window_new"], 3, "cur")}</div>')


def s_gate(p, inc):
    g = p["gate"]
    return f"""<div class="legend"><span><i style="background:{C['done']}">
      </i>Pass or counted</span><span><i style="background:{C['risk']}">
      </i>Fail</span><span><i class="ring" style="border-color:
      {C['slate']}"></i>Partial day</span></div>
      <div class="g0c">{gate_chart(g)}</div>
      {gate_calendar(g, date.fromisoformat(p["meta"]["as_of"]))}
      <p class="note" style="margin:0"><b>Rule</b> {e(g['rule'])}.</p>"""


def s_gate_days(p, inc):
    g = p["gate"]
    rows = "".join(
        f'<tr><td><b>{e(d["day"])}</b></td><td>{e(d_short(d["date"]))}</td>'
        f'<td class="num">{d["lowest"]:.2f}%</td><td>{e(d["lowest_feed"])}'
        f'</td><td>{chip(d["result"])}</td><td>{e(d["note"])}</td></tr>'
        for d in g["days"])
    return f"""<table class="tbl"><colgroup><col style="width:6%">
      <col style="width:8%"><col style="width:9%"><col style="width:15%">
      <col style="width:9%"><col style="width:53%"></colgroup>
      <thead><tr><th>Day</th><th>Date</th>
      <th class="num">Lowest feed</th><th>Feed</th><th>Result</th>
      <th>What happened</th></tr></thead><tbody>{rows}</tbody></table>"""


def s_gate1(p, inc):
    q = p["gates"]["g1"]
    W, row, lab = 560, 24, 170
    sc = (W - lab - 40) / q["sla"]
    bars = ""
    for i, (name, v) in enumerate(q["feeds"]):
        y = 10 + i * row
        bars += (f'<text x="{lab-8}" y="{y+13}" font-size="11.5" '
                 f'text-anchor="end" fill="#1B2430">{e(name)}</text>'
                 f'<rect x="{lab}" y="{y+2}" width="{v*sc:.1f}" height="'
                 f'{row-8}" fill="{C["done"]}"/><text x="{lab+v*sc+5:.1f}" '
                 f'y="{y+13}" font-size="11" fill="#1B2430">{v:g} s</text>')
    H = 10 + len(q["feeds"]) * row + 22
    x60 = lab + q["sla"] * sc
    bars += (f'<line x1="{x60:.1f}" x2="{x60:.1f}" y1="4" y2="{H-18}" '
             f'stroke="{C["risk"]}" stroke-width="2"/><text x="{x60:.1f}" '
             f'y="{H-4}" font-size="11" text-anchor="end" '
             f'fill="{C["risk"]}">{q["sla"]} s bar</text>')
    k = "".join(f'<div class="kpi"><div class="kv">{e(v)}</div>'
                f'<div class="kl">{e(t)}</div></div>' for v, t in [
                    (q["identical"], "table-hours identical after replay"),
                    (q["replay"], "to replay a full day from raw"),
                    (q["peak"], "peak memory, under a 650 MB cap")])
    return f"""<div class="kpis three">{k}</div>
      <div class="box"><h3>p95 time from fetch to stored row, per feed
      ({e(q['source'])})</h3><svg viewBox="0 0 {W} {H}"
      style="width:100%;height:auto;max-height:330px">{bars}</svg></div>"""


def s_gate2(p, inc):
    q = p["gates"]["g2"]
    names = {"bus": "Bus", "train": "Trains", "metro": "Metro",
             "lightrail": "Light rail", "ferry": "Ferries"}
    head = "".join(f'<th>{e(d_short(d["date"]))}</th>' for d in q["days"])
    body = ""
    for m in q["modes"]:
        cells = "".join(
            f'<td><span class="hm" style="background:'
            f'{C["done"] if d["modes"].get(m) == "pass" else C["risk"]}">'
            f'{"✓" if d["modes"].get(m) == "pass" else "✕"}</span></td>'
            for d in q["days"])
        body += f'<tr><th class="hml">{e(names[m])}</th>{cells}</tr>'
    day = "".join(
        f'<td>{chip("pass" if d["status"] == "green" else "fail")}</td>'
        for d in q["days"])
    body += f'<tr class="hmd"><th class="hml">Day</th>{day}</tr>'
    bars = p["gates"].get("g2_bars", [])
    return f"""<div class="box"><h3>Gold quality by mode and service day
      ({e(q['source'])})</h3><table class="hmap"><thead><tr><th></th>
      {head}</tr></thead><tbody>{body}</tbody></table></div>
      <p class="note">Each square is every check for that mode that day:
      capture, trip match, delays, timetable agreement, exits, positions
      and arrival distance. A day is green only when all five modes
      are.</p>"""


def s_gate3(p, inc):
    q = p["gates"]["g3"]
    ink = {"missing": C["risk"], "vanished": C["pend"]}
    tiles = "".join(
        f'<div class="gt3" style="border-top-color:{ink[t["kind"]]}">'
        f'<b>{e(t["route"])}</b><span>{e(t["start"])}</span>'
        f'<i>✓</i></div>' for t in q["trips"])
    nm = sum(t["kind"] == "missing" for t in q["trips"])
    nv = len(q["trips"]) - nm
    fr = q["first_run"]
    return f"""<div class="legend"><span><i style="background:{C['risk']}">
      </i>Never in the feed ({nm})</span><span><i style="background:
      {C['pend']}"></i>Left the feed mid-trip ({nv})</span><span>✓ held
      up against the raw files</span></div>
      <div class="gt3s">{tiles}</div>
      <div class="kpis three"><div class="kpi"><div class="kv">
      {fr['pipeline_miss']} → {q['rerun']['pipeline_miss']}</div>
      <div class="kl">pipeline misses, first run to rerun</div></div>
      <div class="kpi"><div class="kv">{len(q['trips'])} of
      {len(q['trips'])}</div><div class="kl">ghost trips Mike agreed
      with</div></div><div class="kpi"><div class="kv">18</div>
      <div class="kl">needed to pass</div></div></div>"""


def s_outage(p, inc):
    o = p["outage"]
    facts = "".join(
        f'<div class="kpi red"><div class="kv">{e(f["value"])}</div>'
        f'<div class="kl">{e(f["label"])}</div><div class="kd">'
        f'{e(f["detail"])}</div></div>' for f in o["facts"])
    # time strip 14:00 to 16:30 UTC
    t0, t1 = 14 * 60, 16 * 60 + 30

    def pct(hm):
        h, m = map(int, hm.split(":"))
        return 100 * (h * 60 + m - t0) / (t1 - t0)
    ticks = "".join(
        f'<span class="tk" style="left:{pct(t):.2f}%">{t}</span>'
        for t in ["14:00", "14:30", "15:00", "15:30", "16:00", "16:30"])
    strip = f"""<div class="strip">
      <div class="band hard" style="left:{pct(o['start_utc']):.2f}%;
        width:{pct(o['end_utc'])-pct(o['start_utc']):.2f}%">502 on almost
        every request</div>
      <div class="band soft" style="left:{pct(o['end_utc']):.2f}%;
        width:{pct('15:58')-pct(o['end_utc']):.2f}%">intermittent 502s</div>
      {ticks}</div>
      <div class="strip-cap">20 Nov 2026, UTC ({e(o['sydney'])})</div>"""
    held = "".join(f"<li>{e(x)}</li>" for x in o["what_held"])
    resp = "".join(
        f'<li><b>{e(r["when"])}</b><span>{e(r["what"])}</span></li>'
        for r in o.get("response", []))
    return f"""<div class="kpis four">{facts}</div>{strip}
      <div class="two"><div class="box"><h3>What held up</h3>
        <ul class="ticks">{held}</ul></div>
      <div class="box"><h3>Decision</h3><p>{e(o['decision'])}</p>
        <div class="take">{e(o['lesson'])}</div></div></div>
      <div class="resp"><h3>How it unfolded</h3><ol>{resp}</ol></div>"""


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
          <div class="mut">{md_inline(r['date (utc)'])}</div>
          <div class="st">{chip(st)}</div></td>
          <td><div class="what">{md_inline(r['what happened'])}</div>
          <ul class="ipts">{bad}</ul></td>
          <td class="fix"><ul class="ipts">{good}</ul></td></tr>"""
    return f"""<table class="tbl inc"><colgroup><col style="width:9%">
      <col style="width:54%"><col style="width:37%"></colgroup><thead><tr>
      <th>#</th><th>What went wrong</th><th>Response</th></tr></thead>
      <tbody>{out}</tbody></table>"""


def wrap(text, width, lines):
    words, out, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= width:
            cur = f"{cur} {w}".strip()
        else:
            out.append(cur)
            cur = w
            if len(out) == lines:
                break
    if len(out) < lines and cur:
        out.append(cur)
    out = out[:lines]
    if " ".join(out) != " ".join(words):
        out[-1] = out[-1][:width - 1].rstrip(" ,;") + "…"
    return out


def s_incmap(p, inc):
    lanes = [("Live data", "TfNSW feeds", inc["live"]),
             ("Platform and ops", "hosting, storage, tools", inc["ops"])]
    first = date.fromisoformat(p["timeline"][0]["date"])
    last = date.fromisoformat(p["meta"]["as_of"])
    ndays = (last - first).days + 1
    W, L, R, T, CH, GAP = 1184, 150, 4, 30, 62, 5
    cw = (W - L - R) / ndays

    def day_of(r):
        return (date.fromisoformat(r["date (utc)"][:10]) - first).days
    heights = []
    for _, _, rows in lanes:
        per = {}
        for r in rows:
            per[day_of(r)] = per.get(day_of(r), 0) + 1
        heights.append(16 + max(per.values() or [1]) * (CH + GAP))
    H = T + sum(heights) + 4
    out = [f'<svg viewBox="0 0 {W} {H}" class="imap" role="img" '
           f'aria-label="Incidents by date and status">']
    for i in range(ndays):
        d = first + timedelta(days=i)
        x = L + i * cw
        out.append(f'<rect x="{x:.1f}" y="{T}" width="{cw:.1f}" '
                   f'height="{sum(heights)}" '
                   f'fill="{"#F4F6F7" if i % 2 else "#fff"}"/>'
                   f'<text x="{x+cw/2:.1f}" y="{T-10}" text-anchor="middle" '
                   f'class="ax"><tspan font-weight="700" fill="#1B2430">'
                   f'{d.day}</tspan> {d.strftime("%b")}</text>')
    y0 = T
    for (lane, sub, rows), lh in zip(lanes, heights):
        out.append(f'<line x1="0" x2="{W}" y1="{y0}" y2="{y0}" '
                   f'stroke="#C3CAD1"/><text x="0" y="{y0+24}" '
                   f'class="lane">{lane}</text><text x="0" y="{y0+42}" '
                   f'class="ax">{sub}</text>')
        stack = {}
        for r in rows:
            i = day_of(r)
            k = stack.get(i, 0)
            stack[i] = k + 1
            ink, fill = STATUS[r["status"].lower()]
            x = L + i * cw + 5
            y = y0 + 10 + k * (CH + GAP)
            title = re.sub(r"[`*]", "", r["what happened"])
            ln = wrap(title, int((cw - 22) / 5.6), 3)
            t = "".join(f'<tspan x="{x+9:.1f}" dy="{13 if j else 0}">'
                        f'{e(l)}</tspan>' for j, l in enumerate(ln))
            out.append(f'<g><title>{e(r["#"])}: {e(title)}</title>'
                       f'<rect x="{x:.1f}" y="{y}" width="{cw-10:.1f}" '
                       f'height="{CH}" rx="4" fill="{C[fill]}"/>'
                       f'<rect x="{x:.1f}" y="{y}" width="4" height="{CH}" '
                       f'fill="{C[ink]}"/><text x="{x+9:.1f}" y="{y+15}" '
                       f'class="pill" fill="{C[ink]}">{e(r["#"])}</text>'
                       f'<text y="{y+29}" class="pilt">{t}</text></g>')
        y0 += lh
    out.append(f'<line x1="0" x2="{W}" y1="{y0}" y2="{y0}" '
               f'stroke="#C3CAD1"/></svg>')
    c = inc["counts"]
    tiles = "".join(
        f'<div class="ist" style="border-color:{C[STATUS[k][0]]}">'
        f'<b style="color:{C[STATUS[k][0]]}">{v}</b><span>{lab}</span></div>'
        for k, v, lab in [
            ("fixed", c["fixed"], "fixed: a change prevents a repeat"),
            ("handled", c["handled"], "handled: upstream, response in place"),
            ("open", c["open"], "open problems, each with a plan")])
    return f"""<div class="istrip">{tiles}</div>
      <div class="imap-wrap">{"".join(out)}</div>"""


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


def s_inc_live(p, inc):
    return paged(inc["live"], (inc.get("size") or {}).get("live"))


def s_inc_ops(p, inc):
    # ops rows run long (code spans, multi-line causes), so page at 6
    return paged(inc["ops"], (inc.get("size") or {}).get("ops"))


def s_open(p, inc):
    rows = "".join(
        f'<tr><td class="id"><b>{e(r["#"])}</b></td><td>'
        f'{md_inline(r["problem"])}</td><td>{md_inline(r["why it matters"])}'
        f'</td><td class="fix">{md_inline(r["plan"])}</td></tr>'
        for r in inc["open"])
    steps = "".join(
        f'<li><span class="sn">{digit(i)}</span><span>{md_inline(s)}</span></li>'
        for i, s in enumerate(inc["playbook"], 1))
    return f"""<div class="two w64"><div><h3>Open problems</h3>
      <table class="tbl"><colgroup><col style="width:9%"><col style="width:27%">
      <col style="width:30%"><col style="width:34%"></colgroup><thead><tr>
      <th>#</th><th>Problem</th><th>Why it matters</th><th>Plan</th></tr>
      </thead><tbody>{rows}</tbody></table></div>
      <div class="box"><h3>Standard response to an upstream outage</h3>
      <ol class="steps">{steps}</ol></div></div>"""


def s_volume(p, inc):
    v = p["volume"]
    lim = v["quota_limit"]
    bars = ""
    for s in v["quota_steps"]:
        w = 100 * s["calls"] / lim
        bars += f"""<div class="qrow"><div class="ql">{e(s['label'])}<br>
          <span class="mut">{s['feeds']} feeds</span></div>
          <div class="qt"><div class="qb" style="width:{w:.1f}%"></div>
          <span class="qv" style="left:calc({w:.1f}% + 8px)">
          {s['calls']:,} calls · {w:.0f}%</span></div></div>"""
    bars += (f'<div class="qrow"><div class="ql"></div><div class="qt axis">'
             f'<span style="left:0">0</span><span style="left:50%">30,000'
             f'</span><span style="left:100%">60,000 a day limit</span></div>'
             f'</div>')
    off = "".join(
        f'<div class="kpi"><div class="kv">{e(x["value"])}</div>'
        f'<div class="kl">{e(x["label"])}</div><div class="kd">'
        f'{e(x["detail"])}</div></div>' for x in v["offload"])
    bus = v["bus_tu_share"]
    return f"""<div class="two"><div class="box"><h3>Daily API calls against
      the 60,000 quota</h3>{bars}</div>
      <div class="box"><h3>Storage a day (24 h report)</h3>
      <div class="kpis two-k"><div class="kpi"><div class="kv">
      {v['received_per_day_gb']} GB</div><div class="kl">received</div></div>
      <div class="kpi"><div class="kv">{v['stored_per_day_gb']} GB</div>
      <div class="kl">stored after gzip</div></div></div>
      <div class="share"><div style="width:{bus}%">Bus trip updates {bus}%
      </div><div style="width:{100-bus}%">other 11 feeds</div></div></div></div>
      <h3 class="mt">Offload to S3 (D-026)</h3><div class="kpis three">{off}
      </div>"""


def s_phase1(p, inc):
    rows = ""
    for x in p["phase1"]:
        op = x.get("open")
        mark = (f'<span class="box-mark" style="border-color:{C["pend"]}">'
                f'</span>' if op else
                f'<span class="box-mark on" style="background:{C["done"]};'
                f'border-color:{C["done"]}">✓</span>')
        rows += (f'<tr><td>{mark}</td><td>{e(x["item"])}</td><td>'
                 f'{e(x["result"])}</td><td class="mut">{e(x["ref"])}</td>'
                 f'</tr>')
    dn = " dense" if len(p["phase1"]) > 10 else ""
    dn += " tight" if len(p["phase1"]) > 12 else ""
    return f"""<table class="tbl p1{dn}"><colgroup><col style="width:5%">
      <col style="width:50%"><col style="width:35%"><col style="width:10%">
      </colgroup><thead><tr><th></th><th>Work item</th><th>Result</th>
      <th>Ref</th></tr></thead><tbody>{rows}</tbody></table>"""


def s_phase2(p, inc):
    q = p["phase2"]
    k = "".join(
        f'<div class="kpi"><div class="kv">{e(x["value"])}</div>'
        f'<div class="kl">{e(x["label"])}</div><div class="kd">'
        f'{e(x["detail"])}</div></div>' for x in q["kpis"])
    rows = ""
    for x in q["items"]:
        op = x.get("open")
        mark = (f'<span class="box-mark" style="border-color:{C["pend"]}">'
                f'</span>' if op else
                f'<span class="box-mark on" style="background:{C["done"]};'
                f'border-color:{C["done"]}">✓</span>')
        rows += (f'<tr><td>{mark}</td><td>{e(x["item"])}</td><td>'
                 f'{e(x["result"])}</td><td class="mut">{e(x["ref"])}</td>'
                 f'</tr>')
    return f"""<div class="kpis three">{k}</div>
      <div class="two w64"><table class="tbl{' tight' if len(q['items']) > 8 else ''}"><colgroup><col style="width:6%">
      <col style="width:56%"><col style="width:28%"><col style="width:10%">
      </colgroup><thead><tr><th></th><th>Work item</th><th>Result</th>
      <th>Ref</th></tr></thead><tbody>{rows}</tbody></table>
      <div class="box"><h3>Status</h3><p>{e(q['status'])}</p>
      <div class="take">{e(q['finding'])}</div></div></div>"""


def hour_chart(h):
    """Small bar chart: share of bus gaps bunched by local hour."""
    if not h:
        return ""
    W, H, top, base = 520, 100, 14, 80
    n = len(h["values"])
    bw = W / n
    vmax = max(h["values"])
    out = ""
    for i, v in enumerate(h["values"]):
        bh = (base - top) * v / vmax
        x = i * bw + 3
        pk = v == vmax
        out += (f'<rect x="{x:.1f}" y="{base-bh:.1f}" width="{bw-6:.1f}" '
                f'height="{bh:.1f}" rx="2" fill="#00B5EF" '
                f'opacity="{1 if pk else 0.75}"/>'
                f'<text x="{x+(bw-6)/2:.1f}" y="{base-bh-3:.1f}" '
                f'font-size="10" text-anchor="middle" fill="#1B2430"'
                f'{" font-weight=\"700\"" if pk else ""}>{v:g}</text>'
                f'<text x="{x+(bw-6)/2:.1f}" y="{base+13}" font-size="10" '
                f'text-anchor="middle" fill="#5B6670">'
                f'{e(h["labels"][i])}</text>')
    return (f'<p class="note" style="margin:0 0 2px">{e(h["title"])}</p>'
            f'<svg viewBox="0 0 {W} {H}" style="width:100%;height:auto">'
            f'{out}</svg>')


def s_phase3(p, inc):
    q = p["phase3"]
    k = "".join(
        f'<div class="kpi"><div class="kv">{e(x["value"])}</div>'
        f'<div class="kl">{e(x["label"])}</div><div class="kd">'
        f'{e(x["detail"])}</div></div>' for x in q["kpis"])
    bars = "".join(
        f'<div class="qrow"><div class="ql"><b>Route {e(r["route"])}</b>'
        f'</div><div class="qt"><div class="qb" style="width:'
        f'{100*r["share"]:.1f}%;background:#00B5EF"></div><span class="qv" '
        f'style="left:8px;color:#1B2430">{e(r["label"])} missing</span></div></div>' for r in q["routes"])
    f = "".join(f"<li>{e(x)}</li>" for x in q["findings"])
    return f"""<div class="kpis four">{k}</div>
      <div class="two"><div class="box"><h3>Busways North West, Monday
      23 Nov: share of judged trips never seen</h3>{bars}
      <p class="note">{e(q['data'])}</p></div>
      <div class="box"><h3>What else the two days showed</h3>
      {hour_chart(q.get("by_hour"))}
      <ul class="ticks">{f}</ul><div class="take">{e(q['caveat'])}</div>
      </div></div><p class="note"><b>Status</b> {e(q['status'])}</p>"""


def s_examples(p, inc):
    """Two worked examples from real data (images from phase3/examples)."""
    cards = ""
    for x in p.get("examples", []):
        src = b64(HERE / x["image"], "image/png")
        cards += (f'<div class="ex"><img src="{src}" alt="{e(x["alt"])}">'
                  f'<h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></div>')
    note = e(p.get("examples_note", ""))
    return (f'<div class="exs">{cards}</div>'
            f'<p class="note">{note}</p>')


def s_dictionary(p, inc):
    """Data dictionary summary: one card per layer, left to right."""
    d = p["dictionary"]
    k = "".join(
        f'<div class="kpi"><div class="kv">{e(x["value"])}</div>'
        f'<div class="kl">{e(x["label"])}</div><div class="kd">'
        f'{e(x["detail"])}</div></div>' for x in d["kpis"])
    cards = ""
    for i, L in enumerate(d["layers"]):
        arrow = '<div class="dl-arrow">&#8594;</div>' if i else ""
        parts = "".join(f'<li><b>{e(a)}</b> {e(b)}</li>'
                        for a, b in L["parts"])
        cards += (f'{arrow}<div class="dl-card"><div class="dl-name">'
                  f'{e(L["name"])}</div><div class="dl-n">{e(L["count"])}'
                  f'</div><ul>{parts}</ul></div>')
    pts = "".join(f"<li>{e(x)}</li>" for x in d["points"])
    return (f'<div class="kpis four">{k}</div>'
            f'<div class="dl-flow">{cards}</div>'
            f'<div class="box"><h3>Why it stays right</h3>'
            f'<ul class="ticks">{pts}</ul></div>'
            f'<p class="note"><b>Status</b> {e(d["status"])}</p>')


def s_decisions(p, inc, per=33):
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


def s_prs(p, inc, per=32):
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
        out.append(f"""<table class="tbl{dn}"><thead><tr><th>Id</th>
      <th>What</th><th>Kind</th><th>Date</th><th>Status</th></tr></thead>
      <tbody>{rows}</tbody></table><p class="note">Reports live in
      <code>docs/reports/</code>, PDFs in the project's reports folder; the
      manifest holds every poll attempt and is where capture rate is
      computed from (D-007).</p>""")
    return out if len(out) > 1 else out[0]


def s_open_items(p, inc):
    owners = {"Mike": "pend", "System": "cur", "Build": "done"}
    rows = "".join(
        f'<tr><td>{e(x["what"])}</td><td><span class="chip" style="color:'
        f'{C[owners[x["owner"]]]};background:{C[owners[x["owner"]]+"_f"]}">'
        f'{e(x["owner"])}</span></td><td>{e(x["when"])}</td></tr>'
        for x in p["open_items"])
    recent = p["changelog"][-4:][::-1]
    cl = "".join(f'<li><b>{e(x["version"])}</b> {e(x["date"])}: '
                 f'{e(x["text"])}</li>' for x in recent)
    if len(p["changelog"]) > len(recent):
        cl += ('<li class="mut">Earlier versions: see changelog in '
               '<code>progress.json</code>.</li>')
    return f"""<div class="two w64"><div><table class="tbl"><thead><tr>
      <th>Open item</th><th>Owner</th><th>When</th></tr></thead><tbody>{rows}
      </tbody></table></div><div class="box"><h3>How this deck updates</h3>
      <ol class="steps small"><li><span class="sn"><span class="dg one">1</span></span><span>Problems:
      add a row to <code>docs/10_incidents.md</code> in the repo.</span></li>
      <li><span class="sn"><span class="dg">2</span></span><span>Progress, gate days, decisions, PRs:
      edit <code>decks/progress/progress.json</code>.</span></li><li><span class="sn"><span
      class="dg">3</span></span><span>Run <code>python build.py --repo &lt;repo&gt; --pdf
      </code> and republish.</span></li></ol><h3 class="mt">Change log</h3>
      <ul class="cl">{cl}</ul></div></div>"""


SLIDES = [
    ("Overview", "Four gates passed on live data; Phase 4 is next",
     "The problem, the approach and the result of each phase gate",
     s_summary),
    ("Overview", "What changed this week",
     "Milestones, problems and decisions from the last seven days, and "
     "what comes next", s_changes),
    ("Overview", "Where the project stands",
     "Each phase and its gate, and the numbers that matter", s_glance),
    ("Overview", "Revised plan: later phases run in parallel, launch about 20 Dec",
     "Phase windows and gate targets after D-039 to D-044 (24 Nov 2026)",
     s_roadmap),
    ("Gates", "Phase 0: seven days at 99% capture, passed 28 Nov after a restart",
     "Lowest-feed capture for each logged day against the 99% rule (R0-02)",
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
    ("Incidents", "Every incident so far, and every one has a response",
     "Incidents by the day they happened (UTC); colour is the status in "
     "docs/10_incidents.md", s_incmap),
    ("Incidents", "Open problems, each with a plan",
     "And the standard response when TfNSW has an outage", s_open),
    ("Build", "12 feeds use 70% of the quota; storage moves to S3 hourly",
     "Measured in the 24-hour report (D-024) and the offload runs (D-026)",
     s_volume),
    ("Build", "Phase 1: what the lakehouse build delivered",
     "Work items from docs/9_phase1.md with their measured results",
     s_phase1),
    ("Build", "Phase 2 groundwork: the first gold marts pass on real data",
     "dbt on DuckDB over two real bus hours, report R2-01 (PR #22)",
     s_phase2),
    ("Build", "Phase 3 first results: ghosts cluster on Busways routes, bunching peaks at 4 pm",
     "Ghost tracker and bunching radar on two real service days, 22 and 23 "
     "Nov 2026 (report R3-01)", s_phase3),
    ("Build", "Two real examples behind the Phase 3 numbers",
     "Monday 23 Nov 2026, from the replayed realtime feed (R3-01)",
     s_examples),
    ("Build", "Data dictionary: every column in every layer, from the code",
     "39 tables and files, 530 columns (docs/14_data_dictionary.md)",
     s_dictionary),
    ("Record", "What happened, day by day",
     "Every working day since the first poll on 16 November 2026 (UTC dates)", s_timeline),
    ("Record", "{n_dec} decisions, each dated and traceable",
     "docs/3_decisions.md; amended or superseded rows show what replaced "
     "them", s_decisions),
    ("Record", "Every change reached main through a pull request",
     "Pull requests on github.com/tuannm3812/sydney-transit-lakehouse",
     s_prs),
    ("Record", "Evidence behind every number",
     "Reports, reviews and logs this deck draws on", s_evidence),
    ("Record", "Open items and who they wait on",
     "Plus how to update this deck", s_open_items),
    ("Appendix", "Phase 0 gate, day by day",
     "Every logged day of the 7-day capture gate (R0-02)", s_gate_days),
    ("Appendix", "Live data incidents and how each was handled",
     "Problems that came from the TfNSW feeds (repo docs/10_incidents.md)",
     s_inc_live),
    ("Appendix", "Platform incidents and each response",
     "Hosting, storage, review and tooling problems (repo "
     "docs/10_incidents.md)", s_inc_ops),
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
h3{font-size:13px;margin:0 0 8px;font-weight:700;letter-spacing:.02em}
.mt{margin-top:6px}
.mut{color:var(--body);font-size:.9em}
.chip{display:inline-block;font-size:10.5px;font-weight:700;
 padding:2px 7px;border-radius:9px;white-space:nowrap;
 letter-spacing:.02em}
.box{background:var(--card);padding:var(--pad)}
.note{font-size:12px;color:var(--body);margin:8px 0 0}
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
.glance-k{gap:16px}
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
.tkb p{margin:0;font-size:15px;line-height:1.4;color:var(--ink)}
.tka ol{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;
 gap:14px}
.tka li{display:grid;grid-template-columns:24px 1fr;gap:8px}
.tka li b{font-size:14px;color:var(--ink)}
.tka li p{margin:3px 0 0;font-size:12.5px;line-height:1.4;color:var(--body)}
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
 align-self:stretch}
.agn{font-size:30px;font-weight:700;line-height:1}
.agt{font-size:17px;font-weight:700;margin:6px 0 2px}
.agd{font-size:12px;color:var(--body);min-height:32px;margin-bottom:8px}
.ag ul{list-style:none;margin:0;padding:0}
.ag li{border-top:1px solid var(--hair)}
.ag a{display:flex;align-items:baseline;gap:6px;padding:7px 0;
 font-size:12.5px;color:var(--ink);text-decoration:none;line-height:1.3}
.ag a i{flex:1;border-bottom:1px dotted #B8C0C7;transform:translateY(-3px)}
.ag a b{color:var(--body);font-variant-numeric:tabular-nums;
 white-space:nowrap}
.ag a:hover span{text-decoration:underline}
/* glance */
.phases{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));
 grid-template-rows:repeat(4,auto) 1fr;column-gap:12px;min-height:400px;
 margin-bottom:8px}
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
.ph .php li{font-size:14.5px}
.glance2{display:grid;grid-template-columns:2.1fr 1fr;gap:16px;flex:1;align-items:start}
.glance2 .kpis{row-gap:22px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.kpis.four{grid-template-columns:repeat(4,1fr)}
.kpis.three{grid-template-columns:repeat(3,1fr)}
.kpis.two-k{grid-template-columns:1fr 1fr;margin-bottom:12px}
.kpi{border-top:2px solid #21918C;padding:8px 0 0}
.kpi.red{border-top-color:#B23A2E}
.kv{font-size:26px;font-weight:700;font-variant-numeric:tabular-nums}
.kl{font-size:12.5px;font-weight:700}
.kd{font-size:11.5px;color:var(--body);margin-top:2px}
.next{background:var(--card);padding:var(--pad)}
.next ul{list-style:none;padding:0;margin:0;display:flex;
 flex-direction:column;gap:9px}
.next li{display:flex;flex-direction:column;font-size:13px}
.next li b{font-size:11.5px;color:#32658A}
/* timeline */
.legend{display:flex;gap:16px;font-size:11.5px;color:var(--body)}
.legend span{display:flex;align-items:center;gap:6px}
.legend i{width:10px;height:10px;border-radius:50%%;display:inline-block}
.legend i.ring{background:#fff;border:2px solid;width:7px;height:7px}
.tl{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;flex:1}
.tcol{border-top:3px solid #526174;padding-top:8px}
.tcol.future{border-top-style:dashed;border-top-color:#9AA3AC;
 color:var(--body)}
.tdate{font-size:12px;color:var(--body);margin-bottom:8px;line-height:1.2}
.tdate b{font-size:26px;color:var(--ink);display:block}
.tcol.future .tdate b{color:#9AA3AC;font-size:22px}
.tcol ul{list-style:none;padding:0;margin:0;display:flex;
 flex-direction:column;gap:9px}
.tcol li{font-size:13px;display:flex;gap:7px;line-height:1.3}
.kd2{width:8px;height:8px;border-radius:50%%;flex:none;margin-top:4px}
/* gate */
.g0c{flex:none;height:250px}.g0c svg{height:250px;width:auto}
.hmap{border-collapse:separate;border-spacing:6px 5px;width:100%%}
.hmap th{font-size:11.5px;font-weight:700;color:var(--body)}
.hmap th.hml{text-align:left;color:var(--ink);font-size:13px}
.hmap td{text-align:center}
.hm{display:flex;height:40px;align-items:center;justify-content:center;
 color:#fff;font-weight:700;font-size:15px;border-radius:3px}
.hmd td{padding-top:4px}
.gt3s{display:grid;grid-template-columns:repeat(10,1fr);gap:8px;
 margin:10px 0 18px}
.gt3{border-top:4px solid;background:var(--card);padding:6px 6px 7px;
 display:flex;flex-direction:column;position:relative;min-height:125px;
 justify-content:flex-end;gap:2px}
.gt3 b{font-size:17px}.gt3 span{font-size:11px;color:var(--body)}
.gt3 i{position:absolute;right:6px;top:5px;color:#2E6B66;font-style:normal;
 font-weight:700}
.gate2{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.chart{width:100%%;height:auto;display:block}
.chart .ax{font-size:11px;fill:#5A6370;font-family:GS,sans-serif}
.chart .axb{font-size:12px;fill:#1B2430;font-weight:700;
 font-family:GS,sans-serif}
.chart .val{font-size:12.5px;font-weight:700;font-family:GS,sans-serif}
.calg{display:grid;gap:4px 3px}
.cal{grid-row:1;border:1px solid;border-top-width:3px;padding:4px 3px;
 text-align:center;font-size:9.5px;display:flex;flex-direction:column}
.cal b{font-size:15px}
.br{border:1.5px solid;border-top:none;font-size:10.5px;
 text-align:center;padding:4px 2px 2px;font-weight:700;height:14px}
.tbl{border-collapse:collapse;width:100%%;font-size:13.5px}
.tbl th{text-align:left;font-size:10.5px;text-transform:uppercase;
 letter-spacing:.06em;color:var(--body);border-bottom:1.5px solid #89949D;
 padding:6px 8px}
.tbl td{border-bottom:1px solid var(--hair);padding:7px 8px;
 vertical-align:top}
.tbl .num{text-align:right;font-variant-numeric:tabular-nums}
.tbl.inc{font-size:12.6px;line-height:1.32}
.tbl.inc td{padding:7px 7px}
.tbl.dense{font-size:12px}.tbl.dense td{padding:4px 8px}
.tbl.tight{font-size:11px;line-height:1.2}.tbl.tight td{padding:1px 8px}
.tbl.tight th{padding-top:2px;padding-bottom:2px}
.tbl.inc.dense{font-size:11.6px;line-height:1.25}
.tbl.inc.dense td{padding:4px 6px}
.tbl .id{white-space:nowrap}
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
.strip{position:relative;height:46px;background:#F1F3F5;margin:22px 0 2px}
.band{position:absolute;top:0;bottom:0;color:#fff;font-size:11px;
 font-weight:700;padding:6px;box-sizing:border-box;overflow:hidden}
.band.hard{background:#B23A2E}
.band.soft{background:repeating-linear-gradient(45deg,#E3B7B1 0 6px,
 #F3DCD8 6px 12px);color:#7A2820}
.tk{position:absolute;top:-18px;font-size:10.5px;color:var(--body);
 transform:translateX(-50%%)}
.tk::after{content:"";position:absolute;left:50%%;top:16px;height:50px;
 border-left:1px dashed #C3CAD1}
.strip-cap{font-size:11px;color:var(--body)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.dl-flow{display:flex;align-items:stretch;gap:6px;margin:14px 0}
.dl-card{flex:1;background:var(--card);padding:var(--pad);border-top:3px solid #2E6B66}
.dl-name{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#2E6B66}
.dl-n{font-size:26px;font-weight:700;margin:2px 0 4px}
.dl-card ul{margin:0;padding-left:0;list-style:none;font-size:12.5px;line-height:1.35}
.dl-arrow{align-self:center;color:#8A96A0;font-size:20px}
.exs{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.ex img{width:100%%;height:auto;display:block;border:1px solid var(--hair)}
.ex h3{margin:12px 0 4px;font-size:16px}
.ex p{margin:0;font-size:13.5px;color:#1B2430}
.two.w64{grid-template-columns:1.75fr 1fr;flex:1}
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
 grid-template-columns:repeat(5,1fr);gap:10px}
.resp li{border-top:3px solid #825578;padding-top:6px;font-size:12.5px;
 display:flex;flex-direction:column;gap:2px}
.resp li b{color:#825578}
.gstrip{display:grid;grid-template-columns:190px 1fr 170px;gap:14px;
 align-items:center;background:#F6F1E5;padding:10px 14px}
.gsl{display:flex;align-items:center;gap:10px;font-size:12px;
 color:#765718;font-weight:700;line-height:1.2}
.gsn{font-size:30px;color:#896521;white-space:nowrap}
.gsn small{font-size:14px}
.gsegs{display:grid;grid-template-columns:repeat(7,1fr);gap:4px}
.gs{border:1.5px solid #C9D0D6;padding:4px 7px;font-size:10.5px;
 display:flex;flex-direction:column;color:#7A858F;background:#F1F3F5}
.gs.on{border-color:#2E6B66;background:#E8F2F0;color:#2E6B66}
.gs.live{border-color:#32658A;background:#EAF0F6;color:#32658A}
.gs b{font-size:16px;font-variant-numeric:tabular-nums}
.gs:not(.on):not(.live) b{font-size:12px;font-weight:400;padding:2px 0}
.cal.restart{position:relative}
.cal.restart::before{content:"clock restarts";position:absolute;left:-4px;
 top:-15px;font-size:9px;color:#B23A2E;white-space:nowrap;font-weight:700}
.cal.restart::after{content:"";position:absolute;left:-3px;top:-4px;
 bottom:-4px;border-left:2.5px solid #B23A2E}
.gse{font-size:11.5px;color:#765718;display:flex;flex-direction:column}
.istrip{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.ist{border-left:4px solid;padding:4px 12px;display:flex;
 align-items:center;gap:12px;font-size:13px;background:#F7F8F9}
.ist b{font-size:30px}
.imap{width:100%%;height:auto;display:block}
.imap .ax{font-size:12px;fill:#5A6370;font-family:GS,sans-serif}
.imap .lane{font-size:15px;font-weight:700;fill:#1B2430;font-family:GS,sans-serif}
.imap .pill{font-size:12px;font-weight:700;font-family:GS,sans-serif}
.imap .pilt{font-size:10.5px;fill:#1B2430;font-family:GS,sans-serif}
.imap-wrap{flex:1;display:flex;align-items:flex-start}
.road{width:100%%;height:auto;display:block}
.road .ax{font-size:12px;fill:#5A6370;font-family:GS,sans-serif}
.road .axb{font-size:12px;fill:#1B2430;font-weight:700;font-family:GS,sans-serif}
.road .axr{font-size:11px;fill:#B23A2E;font-weight:700;font-family:GS,sans-serif}
.road .lane{font-size:14px;font-weight:700;fill:#1B2430;font-family:GS,sans-serif}
.road .ev{font-size:12.5px;fill:#1B2430;font-family:GS,sans-serif}
/* volume */
.qrow{display:grid;grid-template-columns:130px 1fr;gap:10px;
 align-items:center;margin-bottom:18px;font-size:13.5px}
.qt{position:relative;height:38px;background:#fff;border-right:2px solid
 #B23A2E}
.qb{height:100%%;background:#3B528B}
.qv{position:absolute;top:10px;font-size:13.5px;font-weight:700;
 white-space:nowrap}
.qt.axis{height:14px;background:none;border:none;font-size:10.5px;
 color:var(--body)}
.qt.axis span{position:absolute;transform:translateX(-50%%);
 white-space:nowrap}
.qt.axis span:last-child{transform:translateX(-100%%)}
.share{display:flex;height:40px;font-size:11.5px;font-weight:700;color:#fff}
.share div{display:flex;align-items:center;padding:0 8px;
 white-space:nowrap;overflow:hidden}
.share div:first-child{background:#21918C}
.share div:last-child{background:#5EC962;color:#1B2430}
/* phase 1 */
.box-mark{display:inline-flex;width:15px;height:15px;border:2px solid;
 align-items:center;justify-content:center;color:#fff;font-size:11px;
 font-weight:700}
.tbl.p1{font-size:15px}.tbl.p1 td{padding:10px 8px}
.tbl.p1.dense{font-size:13.5px}.tbl.p1.dense td{padding:6px 8px}
.tbl.p1.tight{font-size:12.5px}.tbl.p1.tight td{padding:3px 8px}
/* decisions, prs */
.decs{display:grid;grid-template-columns:repeat(3,1fr);
 grid-auto-flow:column;gap:2px 18px;
 font-size:11.8px}
.dec{display:grid;grid-template-columns:44px 40px 1fr auto;gap:6px;
 align-items:baseline;border-bottom:1px solid var(--hair);padding:3px 0}
.dec > .mut:last-child{grid-column:3/5;font-size:10px;margin-top:-2px}
.prs{display:grid;grid-template-columns:1fr 1fr;grid-auto-flow:column;
 gap:6px 24px;font-size:13.5px}
.pr{display:grid;grid-template-columns:34px 1fr 118px 56px;gap:8px;
 align-items:baseline;border-bottom:1px solid var(--hair);padding:5px 0}
.prs.dense{gap:1px 24px;font-size:12.5px}
.prs.dense .pr{padding:3px 0}
ul.cl{margin:0;padding-left:16px;font-size:12.5px;color:#1B2430}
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
        # the repo sometimes writes "fixed in PR" before a merge
        st = r["status"].strip().lower()
        r["status"] = next((k for k in ("fixed", "handled", "open")
                            if st.startswith(k)), st)
    inc["counts"] = {
        "total": len(allr),
        "fixed": sum(r["status"].lower() == "fixed" for r in allr),
        "handled": sum(r["status"].lower() == "handled" for r in allr),
        "open": len(inc["open"])}
    FONTS.update({"r": b64(A / "GoogleSans-Regular.ttf", "font/ttf"),
                  "b": b64(A / "GoogleSans-Bold.ttf", "font/ttf"),
                  "c": b64(A / "GoogleSansCode-Regular.ttf", "font/ttf")})
    inc["size"] = measure_rows(inc, p["meta"])
    pages = []
    for ch, title, sub, fn in SLIDES:
        title = title.format(n_dec=sum(
            d.get("state") != "proposed" for d in p["decisions"]))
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
    parts = [s_cover(p, inc),
             slide("Overview", "Contents",
                   "Status first, then what broke and how it was fixed, "
                   "then the full record; click a line or square to jump",
                   s_agenda(groups, total), 2, total, p["meta"])]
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
