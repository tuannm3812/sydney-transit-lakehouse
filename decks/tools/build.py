"""Build the tools deck: one slide per tool, each with a screenshot.

    python3 decks/tools/build.py [--pdf]

Reads tools.json, the screenshots in assets/shots/ and the captured
terminal output in assets/terminal/, and writes output/tools-deck.html
and, with --pdf, output/tools-deck.pdf (Playwright's Chromium).
Edit tools.json and the assets, not this file.
"""
import argparse
import base64
import html
import json
import re
import subprocess
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = HERE / "assets"
KIT = HERE.parent / "lakehouse" / "assets"
OUT = HERE / "output"

# UTS palette A and the decks' status colours (see ../progress/DESIGN.md)
C = {
    "ink": "#1B2430", "ink_f": "#E9ECEF", "body": "#5A6370", "hair": "#D8DEE3",
    "card": "#F4F5F6", "ground": "#E9ECEF",
    "done": "#2E6B66", "done_f": "#E8F2F0",
    "pend": "#896521", "pend_f": "#F6F1E5",
    "risk": "#B23A2E", "risk_f": "#F8EAE8",
    "cur": "#32658A", "cur_f": "#EAF0F6",
    "plum": "#825578", "plum_f": "#F3EDF3",
    "slate": "#526174", "slate_f": "#EDF0F3",
    "grey": "#9AA3AC", "grey_f": "#F1F3F5",
    "bronze": "#9C6430", "bronze_f": "#F5ECE4",
    "silver": "#7A858F", "silver_f": "#EFF1F3",
    "gold": "#A27C10", "gold_f": "#F7F1DE",
}
STATUS = {"captured": ("done", "done_f"), "preview": ("pend", "pend_f"),
          "todo": ("grey", "grey_f")}
MODE_INK = [("bus", "#00B5EF"), ("train", "#F6891F"), ("metro", "#168388"),
            ("lightrail", "#EE343F"), ("ferry", "#5AB031")]


def e(s):
    return html.escape(str(s), quote=True)


def md(s):
    """Escape, then **bold** and `code`."""
    s = e(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", s)


def b64(path, mime):
    data = base64.b64encode(Path(path).read_bytes()).decode()
    return f"data:{mime};base64,{data}"


def img(path):
    p = Path(path)
    mime = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
            ".svg": "image/svg+xml"}[p.suffix.lower()]
    return b64(p, mime)


LOGO_TF = img(KIT / "project" / "tfnsw" / "tfnsw-logo.png")
LOGO_UTS = img(KIT / "brand" / "uts-logo.svg")
MODES = {k: img(KIT / "project" / "tfnsw" / f"mode-{k}.png")
         for k, _ in MODE_INK}


def d_long(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"


TICK = ('<svg class="tick" viewBox="0 0 12 12"><path d="M2 6.4l2.8 2.8L10 '
        '3.4" fill="none" stroke="currentColor" stroke-width="2.2"/></svg>')
# Bullet markers: green tick or red cross in a filled circle (Mike, 17 Dec)
OK_DOT = ('<svg class="mk" viewBox="0 0 16 16"><circle cx="8" cy="8" r="8" '
          'fill="#2E8540"/><path d="M4.4 8.3l2.4 2.4 4.9-5" fill="none" '
          'stroke="#fff" stroke-width="2"/></svg>')
NO_DOT = ('<svg class="mk" viewBox="0 0 16 16"><circle cx="8" cy="8" r="8" '
          'fill="#C62828"/><path d="M5.2 5.2l5.6 5.6M10.8 5.2l-5.6 5.6" '
          'stroke="#fff" stroke-width="2" stroke-linecap="round"/></svg>')


def bullet(x):
    """One list item. A point starting with "x " is a negative one."""
    neg = x.startswith("x ")
    text = x[2:] if neg else x
    return (f'<li><span class="tk">{NO_DOT if neg else OK_DOT}</span>'
            f'<span>{md(text)}</span></li>')


def chip(status, words):
    ink, fill = STATUS[status]
    tick = TICK if status == "captured" else ""
    return (f'<span class="chip" style="background:{C[fill]};'
            f'color:{C[ink]}">{tick}{e(words[status])}</span>')


def tracker(chapters, current):
    out = []
    for i, ch in enumerate(chapters, 1):
        ink = C[ch["ink"]]
        on = ch["id"] == current
        st = (f' style="background:{C[ch["ink"] + "_f"]};color:{ink};'
              f'--bar:{ink}"' if on else "")
        out.append(f'<span class="ctk{" on" if on else ""}"{st}>'
                   f'<span class="dg">{i}</span></span>')
    return '<div class="trk">' + "".join(out) + "</div>"


def slide(meta, chapters, chapter, title, sub, body, n, total, cls="",
          crumb=""):
    ch = next((c for c in chapters if c["id"] == chapter), None)
    ink = C[ch["ink"]] if ch else C["slate"]
    cr = f'<span class="crumb">{e(crumb)}</span>' if crumb else ""
    return f"""
<section class="slide {cls}" id="s{n}">
  <header class="hd">
    <div>
      <div class="eyebrow" style="color:{ink}"><span class="dot"
        style="background:{ink}"></span>{e(chapter)}{cr}</div>
      <h2>{e(title)}</h2>
      <p class="sub">{e(sub)}</p>
    </div>
    <div class="hdr">{tracker(chapters, chapter)}<div class="logos"><img
      src="{LOGO_TF}" alt="Transport for NSW" class="tf"><img
      src="{LOGO_UTS}" alt="UTS" class="uts"></div></div>
  </header>
  <div class="bd">{body}</div>
  <footer class="ft"><b>{e(meta['project'])}</b>
    <span>Tools deck {e(meta['version'])} · as of
    {e(d_long(meta['as_of']))}</span><span>{n} / {total}</span></footer>
</section>"""


# ---------------------------------------------------------------- frames
def term_lines(lines):
    """Bash colours on $ lines, Python inside a python heredoc."""
    out, lang = [], None
    for ln in lines:
        if lang and ln.strip() == "EOF":
            out.append(f'<div><span class="dc">{e(ln)}</span></div>')
            lang = None
        elif lang:
            out.append(f"<div>{hl(ln, lang) or '&nbsp;'}</div>")
        elif ln.startswith("$ "):
            out.append(f'<div class="pr"><span class="ps">$</span> '
                       f'{hl(ln[2:], "bash")}</div>')
            if "<<'EOF'" in ln and "python" in ln:
                lang = "python"
        elif ln.startswith((">>> ", "... ")):  # Python prompt
            out.append(f'<div class="dp"><span class="ps">{e(ln[:3])}</span> '
                       f'{hl(ln[4:], "python")}</div>')
        elif ln.startswith(("D ", "‣ ")):  # DuckDB prompt, continuation
            out.append(f'<div class="dp"><span class="ps">{e(ln[0])}</span> '
                       f'{hl(ln[2:], "sql")}</div>')
        elif ln.startswith("# "):
            out.append(f'<div><span class="cm">{e(ln)}</span></div>')
        elif ln[:1] in "┌│├└":
            out.append(f'<div class="bx">{e(ln)}</div>')
        else:
            out.append(f"<div>{e(ln) or '&nbsp;'}</div>")
    return out


def terminal_html(name):
    lines = (A / "terminal" / name).read_text().rstrip("\n").split("\n")
    out = term_lines(lines)
    wide = max(len(x) for x in lines)
    small = (" small" if wide > 96 else
             " big" if wide <= 80 and len(lines) <= 16 else "")
    return (f'<div class="term{small}"><div class="tbar"><i></i><i></i><i>'
            f'</i><span>bash</span></div><div class="tbody">'
            + "".join(out) + "</div></div>")


def placeholder(t):
    kind = {"browser": "Browser screenshot", "terminal": "Terminal capture",
            "phone": "Phone screenshot", "document": "Document page"}
    return (f'<div class="ph"><div class="phk">{e(kind[t["frame"]])} to '
            f'capture</div><div class="phn">{e(t["capture"])}</div></div>')


def frame(t):
    f = t["frame"]
    shot = t.get("shot")
    if f == "terminal":
        if t.get("terminal"):
            return terminal_html(t["terminal"])
        return ('<div class="term"><div class="tbar"><i></i><i></i><i></i>'
                '<span>bash</span></div><div class="tbody tph">'
                + placeholder(t) + "</div></div>")
    if f == "phone":
        inner = (f'<img src="{img(A / "shots" / shot)}" alt="">' if shot
                 else placeholder(t))
        return f'<div class="phone-wrap"><div class="phone">{inner}</div></div>'
    if f == "document":
        inner = (f'<img src="{img(A / "shots" / shot)}" alt="">' if shot
                 else placeholder(t))
        return f'<div class="doc">{inner}</div>'
    fit = ' class="contain"' if t.get("fit") == "contain" else ""
    inner = (f'<img src="{img(A / "shots" / shot)}"{fit} alt="">' if shot
             else placeholder(t))
    return (f'<div class="browser"><div class="bbar"><i></i><i></i><i></i>'
            f'<span class="url">{e(t.get("url", ""))}</span></div>'
            f'<div class="bview">{inner}</div></div>')


# ---------------------------------------------------------------- slides
def s_cover(p):
    m = p["meta"]
    tiles = "".join(
        f'<div class="ctile t{i}"><div class="bbar"><i></i><i></i><i></i>'
        f'</div><img src="{img(A / "shots" / f)}" alt=""></div>'
        for i, f in enumerate(m["cover_shots"]))
    lines = "".join(f'<span style="background:{ink}"></span>'
                    for _, ink in MODE_INK)
    return f"""
<section class="slide cover">
  <div class="cv-left">
    <div class="logos big"><img src="{LOGO_UTS}" alt="UTS" class="uts">
      <img src="{LOGO_TF}" alt="Transport for NSW" class="tf"></div>
    <div class="cv-title">
      <div class="eyebrow" style="color:{C['slate']}">{e(m['subject'])}
        · Tools deck {e(m['version'])}</div>
      <h1>{e(m['project'])}</h1>
      <div class="h1b">{e(m['title'])}</div>
      <p class="lede">A screenshot of every tool the project runs on, with
      one line on what we use it for.</p>
      <div class="modebar">{lines}</div>
    </div>
    <div class="who"><b>{e(m['author'])}</b><br>{e(m['org'])}<br>
      As of {e(d_long(m['as_of']))}</div>
  </div>
  <div class="cv-right">{tiles}</div>
</section>"""


def s_contents(p, n, total, entries):
    cols = []
    strip = [f'<a href="#s3" class="sq" title="3" '
             f'style="background:{C["ink"]}"></a>']
    for i, ch in enumerate(p["chapters"], 1):
        ink = C[ch["ink"]]
        rows = []
        for label, k in entries[ch["id"]]:
            rows.append(f'<li><a href="#s{k}"><span>{e(label)}</span>'
                        f'<i></i><b>{k}</b></a></li>')
            strip.append(f'<a href="#s{k}" class="sq" title="{k}" '
                         f'style="background:{ink}"></a>')
        tools = [t for t in p["tools"] if t["chapter"] == ch["id"]]
        if tools:
            got = sum(t["status"] == "captured" for t in tools)
            foot = (f'<b style="color:{ink}">{got} of {len(tools)}</b>'
                    f'tools captured')
        else:
            foot = ""
        cols.append(
            f'<div class="ag" style="border-color:{ink}">'
            f'<div class="agn" style="color:{ink}">{i:02d}</div>'
            f'<div class="agt">{e(ch["id"])}</div>'
            f'<div class="agd">{e(ch["note"])}</div><ul>{"".join(rows)}'
            f'</ul><div class="agf">{foot}</div></div>')
    if any(t["status"] != "captured" for t in p["tools"]):
        strip.append(f'<a href="#s{total}" class="sq" title="{total}" '
                     f'style="background:{C["grey"]}"></a>')
    body = (f'<div class="agenda" style="grid-template-columns:repeat('
            f'{len(p["chapters"])},minmax(0,1fr))">{"".join(cols)}</div>'
            f'<div class="agstrip">{"".join(strip)}</div>')
    return slide(p["meta"], p["chapters"], "Overview", "Contents",
                 "Click a line or a square to jump to its slide", body, n,
                 total)


def phase_tools(ph):
    out = []
    for st in ph["steps"]:
        out += st["tools"]
    out += ph["around"]
    return list(dict.fromkeys(out))


def logo(t):
    ref = t.get("logo")
    if not ref:
        return ""
    path = (KIT / ref[4:]) if ref.startswith("kit:") else (A / "logos" / ref)
    wide = " wide" if "tfnsw" in ref else ""
    return f'<img class="flg{wide}" src="{img(path)}" alt="">'


def s_flow(p, f, n, total, slide_of, new=()):
    tools = {t["id"]: t for t in p["tools"]}
    ink = {k: c for k, _, c in p["purposes"]}

    def chip(tid):
        t = tools[tid]
        tag = ('<span class="fnew">new</span>' if tid in new else "")
        return (f'<a href="#s{slide_of[tid]}" class="fc" style="border-left-'
                f'color:{C[ink[t["purpose"]]]}">{logo(t)}<span class="fcn">'
                f'{e(t.get("chip", t["name"]))}</span><b>{slide_of[tid]}</b>{tag}'
                f'</a>')

    def card(i, st):
        k = ink[st["kind"]]
        br = " br" if st["branch"] else ""
        no = "+" if st["branch"] else str(i)
        return (f'<div class="fs{br}" style="border-top-color:{C[k]};'
                f'background:{C[k + "_f"]}"><div class="fsn"><span '
                f'class="fno" style="background:{C[k]}">{no}</span>'
                f'{e(st["label"])}</div><div class="fst">{e(st["text"])}'
                f'</div><div class="fch">'
                + "".join(chip(t) for t in st["tools"]) + "</div></div>")

    main = [s for s in f["steps"] if not s["branch"]]
    side = [s for s in f["steps"] if s["branch"]]
    flow = '<span class="far">&#8594;</span>'.join(
        card(i, st) for i, st in enumerate(main, 1))
    if side:
        flow += '<span class="fsep"></span>' + "".join(
            card(0, st) for st in side)
    ids = [t for s in f["steps"] for t in s["tools"]] + f["around"]
    kinds = {s["kind"] for s in f["steps"]} | {
        tools[t]["purpose"] for t in ids}
    legend = ('<div class="flegend">' + "".join(
        f'<span><i style="background:{C[c]}"></i>{e(w)}</span>'
        for k, w, c in p["purposes"] if k in kinds)
        + ('<span><span class="fnew st">new</span> first used in this '
           'phase</span>' if new else "")
        + ('<span><i class="dsh"></i>side path</span>' if side else "")
        + '<span class="fnum">the number on a tool is its slide</span>'
        + '</div>')
    around = ('<div class="fr"><div class="frn">Around it</div>'
              + "".join(chip(t) for t in f["around"]) + "</div>")
    bd = f["band"]
    gk = bd["state"]
    gate = (f'<div class="band fgate" style="background:{C[gk + "_f"]}">'
            f'<span class="chip" style="background:#fff;color:{C[gk]}">'
            f'{TICK if gk == "done" else ""}{e(bd["label"])}</span>'
            f'<span>{e(bd["text"])}</span></div>')
    body = f'{legend}<div class="flow">{flow}</div>{around}{gate}'
    return slide(p["meta"], p["chapters"], f["chapter"], f["headline"],
                 f["sub"], body, n, total, crumb=f["crumb"])


def phase_flow(ph, new):
    used = phase_tools(ph)
    passed = ph["gate"].startswith(("Passed", "Launch-ready"))
    return {"chapter": ph["chapter"], "crumb": f'Phase {ph["id"]} flow',
            "headline": ph["headline"].replace("{n}", str(len(used))),
            "sub": f'Phase {ph["id"]}: {ph["name"]}. {len(used)} tools, '
                   f'{len(new)} of them new',
            "steps": ph["steps"], "around": ph["around"],
            "band": {"label": "Gate", "text": ph["gate"],
                     "state": "done" if passed else "pend"}}


def s_tool(p, t, n, total):
    words = p["status_words"]
    pts = "".join(bullet(x) for x in t["points"])
    refs = (f'<div class="kv"><div class="k">Decisions</div>'
            f'<div class="v">{e(t["refs"])}</div></div>' if t["refs"] else "")
    side = f"""
<aside class="side">
  <div class="sk">What it does here</div>
  <ul class="pts">{pts}</ul>
  <div class="kv"><div class="k">Where</div>
    <div class="v mono">{e(t['where'])}</div></div>
  {refs}
  <div class="kv"><div class="k">Screenshot</div>
    <div class="v">{chip(t['status'], words)}</div></div>
</aside>"""
    body = f'<div class="tool"><div class="stage">{frame(t)}</div>{side}</div>'
    return slide(p["meta"], p["chapters"], t["chapter"], t["headline"],
                 t["use"], body, n, total, crumb=t["name"])


QDIR = HERE.parent.parent / "docs" / "queries"


try:  # SQL colours; plain text if Pygments is missing
    from pygments.lexers import get_lexer_by_name
    from pygments.token import Comment, Keyword, Name, Number, Operator
    from pygments.token import String

    SQL_LEXER = get_lexer_by_name("sql")
    LEXERS = {k: get_lexer_by_name(k) for k in ("sql", "bash", "python")}
    TOKEN_CLS = [(Comment, "cm"), (Keyword, "kw"), (String, "st"),
                 (Number, "nu"), (Name.Builtin, "fn"), (Operator, "op")]
except ImportError:  # pragma: no cover
    SQL_LEXER = None
    LEXERS = {}


def hl(ln, lang):
    lexer = LEXERS.get(lang)
    if lexer is None:
        return e(ln)
    out = []
    for tok, val in lexer.get_tokens(ln):
        val = val.rstrip("\n")
        cls = next((c for t, c in TOKEN_CLS if tok in t), "")
        if not cls and tok in Name.Function:
            cls = "fn"
        out.append(f'<span class="{cls}">{e(val)}</span>' if cls
                   else e(val))
    return "".join(out)


def sql_line(ln):
    if ln.startswith("."):  # DuckDB CLI dot command
        return f'<span class="dc">{e(ln)}</span>'
    if SQL_LEXER is None:
        return e(ln)
    out = []
    for tok, val in SQL_LEXER.get_tokens(ln):
        val = val.rstrip("\n")
        cls = next((c for t, c in TOKEN_CLS if tok in t), "")
        if not cls and tok in Name and val.lower() in ("getvariable",):
            cls = "fn"
        out.append(f'<span class="{cls}">{e(val)}</span>' if cls
                   else e(val))
    return "".join(out)


def code_html(lines, cls=""):
    out = [f"<div>{sql_line(ln) or '&nbsp;'}</div>" for ln in lines]
    return f'<div class="code {cls}">' + "".join(out) + "</div>"


def table_html(rows, cls=""):
    head = "".join(f"<th>{e(c)}</th>" for c in rows[0])
    body = "".join(
        "<tr>" + "".join(
            f'<td class="{"r-" + c.replace(" ", "") if c in ("ran", "cancelled", "never seen") else ""}">{e(c)}</td>'
            for c in r) + "</tr>" for r in rows[1:])
    return (f'<table class="qt {cls}"><thead><tr>{head}</tr></thead>'
            f"<tbody>{body}</tbody></table>")


def cap_html(lines, cls="cap"):
    if len(lines) <= 22 and "x3" not in cls:
        cls = cls.replace("tight", "") + " roomy"
    return (f'<div class="term {cls}"><div class="tbar"><i></i><i></i><i>'
            f'</i><span>duckdb, read-only</span></div><div class="tbody">'
            + "".join(term_lines(lines)) + "</div></div>")


def q_capture(q, split=False):
    lines = (A / "terminal" / q["capture"]).read_text().rstrip(
        "\n").split("\n")
    if split and q.get("split"):
        cuts = [0] + q["split"] + [len(lines)]
        parts = [lines[a:b] for a, b in zip(cuts, cuts[1:])]
        widths = " ".join(
            f"minmax(0,{max(len(x) for x in pt)}fr)" for pt in parts)
        return (f'<div class="capsplit" style="grid-template-columns:'
                f'{widths}">' + "".join(
                    cap_html(pt, "cap tight" + (" x3" if len(parts) > 2
                                               else "")) for pt in parts)
                + "</div>")
    return cap_html(lines)


def q_output(q):
    if q.get("capture"):
        return q_capture(q)
    if q.get("terminal"):
        return terminal_html(q["terminal"])
    tabs = q.get("tables") or [q.get("table") or [[""]]]
    note = (f'<div class="qnote">{e(q["out_note"])}</div>'
            if q.get("out_note") else "")
    if len(tabs) == 1 and len(tabs[0]) > 16:
        rows = tabs[0]
        half = (len(rows) - 1 + 1) // 2
        a, b = rows[:1] + rows[1:half + 1], rows[:1] + rows[half + 1:]
        return (f'<div class="qout">{note}<div class="qsplit">'
                f'{table_html(a, "dense")}{table_html(b, "dense")}'
                f'</div></div>')
    return (f'<div class="qout">{note}' + "".join(
        table_html(t) for t in tabs) + "</div>")


def q_expect(case, q):
    return (f'<div class="band qexp"><span class="chip" style="background:'
            f'#fff;color:{C["done"]}">{TICK}You should get</span><span>'
            f'{e(q["expect"])}</span><span class="lg">{e(case["run"]["src"])}'
            f'</span></div>')


def s_run(p, case, n, total):
    run = (["# on the collector: DuckDB from the gold image, data read-only"]
           + ["$ " + case["run"]["code"][0]]
           + [f"  {x}" for x in case["run"]["code"][1:]]
           + ["# steps.py: import duckdb, open /data/gold/transit.duckdb",
              "# with read_only=True, 300 MB and 1 thread, then send each",
              "# step's set lines and the text of its .sql file to con.sql()"])
    vars_ = []
    for q in case["queries"]:
        vars_ += [v for v in q["vars"] if v.startswith("set")]
        vars_.append(f'.read docs/queries/{q["file"]}')
    left = code_html(["-- the steps as typed in the DuckDB CLI (on a copy of"
                      " gold);", "-- the session panels show them this way"]
                     + vars_, "mid")
    pts = "".join(bullet(x) for x in case["run"]["notes"])
    body = (f'<div class="qrun"><div>{terminal_html_lines(run)}{left}</div>'
            f'<aside class="side"><div class="sk">Before you start</div>'
            f'<ul class="pts">{pts}</ul></aside></div>')
    return slide(p["meta"], p["chapters"], case["chapter"],
                 case["run"]["headline"], case["run"]["sub"], body, n,
                 total, crumb="How to run")


def terminal_html_lines(lines):
    return (f'<div class="term qterm"><div class="tbar"><i></i><i></i><i>'
            f'</i><span>bash</span></div><div class="tbody">'
            + "".join(term_lines(lines)) + "</div></div>")


def s_query(p, case, q, n, total, part="both"):
    sql = (QDIR / q["file"]).read_text().rstrip("\n").split("\n")
    crumb = f'Step {q["step"]} · {q["file"]}'
    vars_ = code_html(q["vars"] + [f'.read docs/queries/{q["file"]}'],
                      "vars")
    if part == "sql":
        body = f'<div class="qsql">{code_html(sql, "cols")}</div>'

        return slide(p["meta"], p["chapters"], case["chapter"],
                     q["headline"], f'Step {q["step"]}: {q["name"]}. The '
                     f'full query, {len(sql)} lines; the values to set are '
                     f'on the next slide', body, n, total,
                     crumb=crumb)
    if part == "out":
        body = (f'<div class="qwide">{q_capture(q, split=True)}</div>'
                f'{q_expect(case, q)}')
        return slide(p["meta"], p["chapters"], case["chapter"],
                     q["out_headline"], f'Step {q["step"]}: {q["name"]}. '
                     f'{q["read"]}', body, n, total,
                     crumb=crumb + " output")
    small = " small" if len(sql) > 26 else ""
    body = (f'<div class="qgrid"><div class="qleft"><div class="sk">'
            f'Query</div>{code_html(sql, small)}</div><div class="qright">'
            f'<div class="sk">Run it: the session on the collector</div>'
            f'{q_output(q)}<div class="qread">{md(q["read"])}'
            f'</div></div></div>{q_expect(case, q)}')
    return slide(p["meta"], p["chapters"], case["chapter"], q["headline"],
                 f'Step {q["step"]}: {q["name"]}', body, n, total,
                 crumb=crumb)


def s_news(p, case, n, total):
    nw = case["news"]

    def ul(xs):
        return "<ul class=\"pts\">" + "".join(bullet(x) for x in xs) + "</ul>"

    body = (f'<div class="qnews"><div class="card"><div class="sk">Step 6. '
            f'Check the cause outside the feed</div>{ul(nw["points"])}</div>'
            f'<div class="card"><div class="sk">What it shows</div>'
            f'{ul(nw["shows"])}</div></div>')
    return slide(p["meta"], p["chapters"], case["chapter"], nw["headline"],
                 "Step 6: the news check, links in docs/queries/"
                 "WALKTHROUGH.md", body, n, total, crumb="Step 6 · news")


def s_todo(p, n, total):
    rows = "".join(
        f'<tr><td>{e(t["name"])}</td><td>{chip(t["status"], p["status_words"])}'
        f'</td><td>{e(t["capture"])}</td></tr>'
        for t in p["tools"] if t["status"] != "captured")
    body = (f'<table class="tt"><thead><tr><th>Tool</th><th>Now</th>'
            f'<th>What to capture</th></tr></thead><tbody>{rows}</tbody>'
            f'</table><div class="band"><span>Never in a screenshot:</span>'
            f' API keys, the ntfy topic, .env, account IDs, instance IDs, '
            f'IP addresses or email addresses.</div>')
    return slide(p["meta"], p["chapters"], "Appendix",
                 "Screenshots still to capture",
                 "Public pages can be captured from the Mac; consoles that "
                 "need Mike's sign-in are his to take", body, n, total)


CSS = """
@font-face{font-family:GS;src:url(%(r)s) format('truetype');font-weight:400}
@font-face{font-family:GS;src:url(%(b)s) format('truetype');font-weight:700}
@font-face{font-family:GSC;src:url(%(c)s) format('truetype')}
:root{--pad:14px 16px;--ink:#1B2430;--body:#5A6370;--hair:#D8DEE3;
 --card:#F4F5F6;--ground:#E9ECEF;color-scheme:light}
*{box-sizing:border-box}
body{background:var(--ground);margin:0;font-family:GS,"Google Sans",
 Arial,sans-serif;color:var(--ink)}
.slide{width:1280px;height:720px;background:#fff;margin:24px auto;
 position:relative;overflow:hidden;display:flex;flex-direction:column;
 padding:0 48px;box-shadow:0 1px 4px rgba(0,0,0,.12)}
@media print{body{background:#fff}.slide{margin:0;box-shadow:none;
 page-break-after:always;break-after:page}}
@page{size:1280px 720px;margin:0}
.hd{display:flex;justify-content:space-between;align-items:flex-start;
 padding-top:26px;min-height:112px}
.eyebrow{font-size:13px;font-weight:700;letter-spacing:.06em;
 text-transform:uppercase;display:flex;align-items:center;gap:8px}
.dot{width:8px;height:8px;border-radius:50%%;display:inline-block}
h2{font-size:30px;margin:6px 0 2px;letter-spacing:-.01em}
.sub{margin:0;color:var(--body);font-size:16px;max-width:820px;
 line-height:1.35}
.hdr{display:flex;align-items:center;gap:22px}
.trk{display:flex;gap:4px}
.ctk{width:26px;height:26px;border-top:2px solid var(--hair);
 display:flex;align-items:center;justify-content:center;color:#9AA3AC;
 font-size:12px;font-weight:700}
.ctk.on{border-top:4px solid var(--bar)}
.logos{display:flex;align-items:center;gap:14px}
.logos .tf{height:30px}.logos .uts{height:26px}
.bd{flex:1;min-height:0;padding:8px 0 10px}
.ft{display:flex;gap:18px;border-top:1px solid var(--hair);height:34px;
 align-items:center;font-size:11.5px;color:var(--body)}
.ft span:last-child{margin-left:auto}
code,.mono{font-family:GSC,monospace;font-size:.92em}
.chip{display:inline-block;padding:2px 8px;border-radius:3px;
 font-size:12px;font-weight:700;white-space:nowrap}
/* tool slide */
.tool{display:grid;grid-template-columns:minmax(0,1fr) 312px;gap:24px;height:100%%}
.stage{min-height:0;display:flex}
.side{border-top:3px solid var(--ink);padding-top:10px;font-size:14.5px;
 line-height:1.4}
.sk,.k{font-size:11.5px;font-weight:700;letter-spacing:.06em;
 text-transform:uppercase;color:var(--body)}
.pts{margin:6px 0 14px;padding-left:18px}
.pts li{margin:0 0 7px}
.kv{border-top:1px solid var(--hair);padding:8px 0}
.v{margin-top:3px;word-break:break-word}
.browser,.term{flex:1;display:flex;flex-direction:column;border-radius:8px;
 overflow:hidden;border:1px solid #C9D0D6;box-shadow:0 2px 10px
 rgba(27,36,48,.10)}
.bbar,.tbar{height:30px;flex:none;display:flex;align-items:center;gap:6px;
 padding:0 12px;background:#EEF1F3;border-bottom:1px solid #D8DEE3}
.bbar i,.tbar i{width:10px;height:10px;border-radius:50%%;background:#C3CAD1;
 display:inline-block}
.url{margin-left:14px;flex:1;background:#fff;border-radius:12px;
 font-size:11.5px;color:var(--body);padding:3px 12px;white-space:nowrap;
 overflow:hidden;text-overflow:ellipsis}
.bview{flex:1;min-height:0;overflow:hidden;background:#fff;display:flex}
.bview img{width:100%%;height:100%%;object-fit:cover;object-position:top}
.bview img.contain{object-fit:contain;object-position:center top}
.term{background:#141B24;border-color:#141B24}
.tbar{background:#222B36;border-color:#222B36;color:#8C97A3;font-size:11.5px}
.tbar i{background:#3C4652}.tbar span{margin-left:10px}
.tbody{flex:1;padding:14px 18px;font-family:GSC,monospace;font-size:13.5px;
 line-height:1.5;color:#DCE3EA;white-space:pre;overflow:hidden}
.term.small .tbody{font-size:11.6px}
.term.big .tbody{font-size:16px;line-height:1.6;padding:20px 24px}
.tbody .bx{line-height:1.12}
.tbody .pr{color:#fff;margin-bottom:6px}.ps{color:#7AD151}
.tph{display:flex;white-space:normal}
.doc{flex:1;background:#DDE2E6;border-radius:8px;display:flex;
 justify-content:center;overflow:hidden;padding:22px 0 0}
.doc img{width:78%%;height:auto;align-self:flex-start;
 box-shadow:0 2px 12px rgba(27,36,48,.25)}
.phone-wrap{flex:1;display:flex;justify-content:center;background:var(--card);
 border-radius:8px}
.phone{width:236px;margin:14px 0;border:10px solid #1B2430;border-radius:30px;
 overflow:hidden;display:flex;background:#fff}
.phone img{width:100%%;object-fit:contain;object-position:top}
.ph{flex:1;margin:14px;border:2px dashed #AEB7BF;border-radius:6px;
 display:flex;flex-direction:column;justify-content:center;
 align-items:center;text-align:center;padding:24px;background:#F7F8F9;
 color:var(--body);font-family:GS,sans-serif}
.term .ph{background:#1B2430;border-color:#4A5563;color:#AEB7BF}
.phk{font-weight:700;font-size:17px;margin-bottom:8px}
.phn{font-size:14px;max-width:420px;line-height:1.4}
.crumb{color:var(--body);font-weight:400;letter-spacing:0;text-transform:none;
 border-left:1px solid var(--hair);padding-left:8px;margin-left:4px}
.tick{width:11px;height:11px;margin-right:4px;vertical-align:-1px}
.pts{list-style:none;padding-left:0}
.pts li{display:flex;gap:8px}
.pts .tk{color:#2E6B66;flex:none;margin-top:1px}
.pts .tk .tick{width:13px;height:13px;margin:0}
.pts .tk .mk{width:15px;height:15px;display:block;margin-top:1px}
a{color:inherit;text-decoration:none}
.agenda{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;
 flex:1;height:calc(100%% - 26px)}
.agstrip{display:flex;gap:3px;margin-top:12px}
.agstrip .sq{flex:1;height:14px;border-radius:2px;opacity:.85}
.ag{border-top:5px solid;background:var(--card);padding:var(--pad);
 display:flex;flex-direction:column}
.agf{margin-top:auto;border-top:1px solid var(--hair);padding-top:10px;
 font-size:13px;color:var(--body)}
.agf b{display:block;font-size:26px;line-height:1.15}
.agn{font-size:30px;font-weight:700;line-height:1}
.agt{font-size:20px;font-weight:700;margin:6px 0 2px}
.agd{font-size:13.5px;color:var(--body);min-height:40px;margin-bottom:8px}
.ag ul{list-style:none;margin:0;padding:0}
.ag li{border-top:1px solid var(--hair)}
.ag li a{display:flex;align-items:baseline;gap:6px;padding:7px 0;
 font-size:14px}
.ag li a i{flex:1;border-bottom:1px dotted #B8C0C7;transform:translateY(-3px)}
.ag li a b{color:var(--body);font-variant-numeric:tabular-nums;
 font-weight:400}
/* phases */
.archfig{height:100%%;display:flex;justify-content:center;align-items:flex-start}
.archfig img{max-width:100%%;max-height:100%%;object-fit:contain}
.flegend{display:flex;gap:16px;align-items:center;font-size:12.5px;
 color:var(--body);margin:2px 0 10px}
.flegend span{display:inline-flex;align-items:center;gap:6px}
.flegend i{width:14px;height:10px;border-radius:2px;display:inline-block}
.flegend i.dsh{background:#fff;border:1.5px dashed var(--body)}
.flow{display:flex;align-items:stretch;gap:6px;height:340px}
.fs{flex:1;border-top:5px solid;padding:var(--pad);display:flex;
 flex-direction:column;gap:8px;min-width:0}
.fs.br{border:1.5px dashed #9AA3AC;border-top:5px dashed;flex:.95}
.fsn{font-size:16px;font-weight:700;display:flex;align-items:center;gap:8px;
 line-height:1.2}
.fno{width:22px;height:22px;border-radius:50%%;color:#fff;font-size:12px;
 display:inline-flex;align-items:center;justify-content:center;flex:none}
.fst{font-size:13.5px;color:var(--body);line-height:1.4}
.fch{margin-top:auto;display:flex;flex-direction:column;gap:10px}
.far{align-self:center;color:#9AA3AC;font-size:22px}
.fsep{width:1px;margin:0 10px;background:repeating-linear-gradient(
 #9AA3AC 0 4px,transparent 4px 8px)}
.fc{position:relative;display:flex;align-items:center;gap:7px;border:1px solid var(--hair);
 border-left:4px solid;border-radius:4px;padding:6px 8px;font-size:13px;
 font-weight:700;color:var(--ink);background:#fff;line-height:1.2}
.fcn{min-width:0}
.flg{height:20px;width:20px;object-fit:contain;flex:none}
.flg.wide{width:auto;height:13px}
.fc b{margin-left:auto;font-weight:400;color:var(--body);font-size:12px}
.fnew{position:absolute;top:-8px;right:6px;background:var(--ink);color:#fff;
 font-size:9.5px;font-weight:700;border-radius:3px;padding:1px 5px;
 text-transform:uppercase;letter-spacing:.04em;line-height:1.3}
.fnew.st{position:static}
.fnum{margin-left:auto}
.fr{display:flex;gap:9px 7px;align-items:center;margin-top:16px;flex-wrap:wrap}
.frn{width:84px;flex:none;font-size:12px;font-weight:700;letter-spacing:.06em;
 text-transform:uppercase;color:var(--body)}
.fr .fc{display:inline-flex;padding:5px 7px;font-size:12.5px;white-space:nowrap}
.fr .fc b{margin-left:4px}
.fgate{margin-top:14px}
.fgate .lg{font-size:12.5px}
/* case study */
.code{background:#F6F7F8;border:1px solid var(--hair);border-radius:6px;
 padding:10px 12px;font-family:GSC,monospace;font-size:11.5px;line-height:1.38;
 white-space:pre;color:var(--ink);overflow:hidden}
.code.small{font-size:10px;line-height:1.22}
.code.big{font-size:13px;line-height:1.5;margin-top:10px}
.code.mid{font-size:12px;line-height:1.38;margin-top:10px}
.code.cols{column-count:2;column-gap:28px;font-size:9.2px;line-height:1.16;
 height:100%%;column-fill:auto}
.code .cm{color:#6E7781;font-style:italic}
.code .kw{color:#CF222E;font-weight:700}
.code .st{color:#0A3069}
.code .nu{color:#0550AE}
.code .fn{color:#8250DF}
.code .op{color:#0550AE}
.code .dc{color:#953800;font-weight:700}
.term .cm{color:#8B949E;font-style:italic}
.term .kw{color:#FF7B72}
.term .st{color:#A5D6FF}
.term .nu{color:#79C0FF}
.term .fn{color:#D2A8FF}
.term .op{color:#79C0FF}
.term .dc{color:#FFA657}
.code.vars{font-size:11px;padding:7px 10px;background:#fff}
.qgrid{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);
 gap:22px;height:calc(100%% - 52px)}
.qleft,.qright{min-height:0;display:flex;flex-direction:column;gap:6px}
.qleft .code{flex:1}
.sk{font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;
 color:var(--body)}
.qright .sk{margin-top:4px}
.qt{border-collapse:collapse;font-size:12.5px;width:100%%}
.qt th{text-align:left;font-weight:700;border-bottom:2px solid var(--ink);
 padding:4px 8px;font-family:GSC,monospace;font-size:11.5px}
.qt td{padding:3px 8px;border-bottom:1px solid var(--hair)}
.qt.dense{font-size:11.5px}
.qt.dense td{padding:1.5px 8px}
.qt + .qt{margin-top:12px}
.qt td.r-cancelled{color:#B23A2E;font-weight:700}
.qt td.r-neverseen{color:#896521;font-weight:700}
.qt td.r-ran{color:#2E6B66}
.qnote{font-size:12.5px;color:var(--body);margin-bottom:4px}
.qread{font-size:13px;color:var(--body);line-height:1.45;margin-top:6px}
.qexp{display:flex;align-items:center;gap:12px;margin-top:10px}
.qexp .code.vars{flex:1;column-count:2;padding:4px 10px;line-height:1.35}
.qsql{height:100%%}
.qv2 .code.vars{column-count:2;margin:4px 0 8px}
.qwide{height:calc(100%% - 52px);overflow:hidden}
.qsplit{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.qsplit .qt + .qt{margin-top:0}
.qrun{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:24px;
 height:100%%}
.qterm{flex:none}
.term.cap{flex:1;min-height:0}
.term.cap .tbody{font-size:10.8px;line-height:1.3;padding:10px 14px;
 white-space:pre;overflow:hidden}
.term.cap.tight .tbody{font-size:9.6px;line-height:1.18;padding:8px 12px}
.term.cap .tbody .bx{line-height:1.1}
.term.cap.roomy .tbody{font-size:12px;line-height:1.4;padding:14px 16px}
.term.cap.x3 .tbody{font-size:8.6px;padding:8px 8px}
.capsplit{gap:10px}
.tbody .dp{color:#fff}
.capsplit{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);
 gap:14px;height:100%%}
.qwide{display:flex;flex-direction:column}
.qterm .tbody{font-size:15px;line-height:1.6}
.qnews{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.qnews .card{background:var(--card);padding:18px 22px}
.qnews .pts{font-size:16px}
/* contents */
.cgrid{display:grid;grid-template-columns:repeat(5,1fr);gap:16px}
.cc{border-top:4px solid;background:var(--card);padding:var(--pad)}
.ccn{font-weight:700;font-size:17px;display:flex;align-items:center;gap:8px}
.ccn .dg{font-size:13px;border:2px solid currentColor;border-radius:50%%;
 width:24px;height:24px;display:inline-flex;align-items:center;
 justify-content:center}
.ccd{color:var(--body);font-size:12.5px;margin:4px 0 10px;min-height:34px}
.cc ul{list-style:none;margin:0;padding:0}
.cc li{display:flex;justify-content:space-between;gap:6px;font-size:13.5px;
 padding:6px 0;border-top:1px solid var(--hair);align-items:center}
.band{margin-top:10px;background:var(--card);padding:10px 16px;
 display:flex;gap:10px;align-items:center;font-size:14px}
.band .lg{color:var(--body);margin-left:auto}
/* appendix table */
.tt{width:100%%;border-collapse:collapse;font-size:12.5px}
.tt th{text-align:left;font-size:11.5px;text-transform:uppercase;
 letter-spacing:.06em;color:var(--body);border-bottom:2px solid var(--ink);
 padding:5px 8px}
.tt td{padding:3px 8px;border-bottom:1px solid var(--hair);
 vertical-align:top}
.tt td:first-child{font-weight:700;white-space:nowrap}
/* cover */
.cover{flex-direction:row;padding:0}
.cv-left{width:560px;padding:44px 48px;display:flex;flex-direction:column;
 justify-content:space-between}
.logos.big .uts{height:34px}.logos.big .tf{height:40px}
.cv-title h1{font-size:50px;line-height:1.05;margin:12px 0 6px;
 letter-spacing:-.02em}
.h1b{font-size:22px;color:var(--body);font-weight:700}
.lede{font-size:17px;color:var(--body);line-height:1.45;max-width:440px}
.modebar{display:flex;gap:6px;margin-top:14px}
.modebar span{width:44px;height:6px;border-radius:3px}
.who{font-size:14px;color:var(--body);line-height:1.5}
.who b{color:var(--ink)}
.cv-right{flex:1;background:#EEF1F3;position:relative;overflow:hidden}
.ctile{position:absolute;width:470px;border-radius:8px;overflow:hidden;
 background:#fff;box-shadow:0 6px 24px rgba(27,36,48,.22);
 border:1px solid #C9D0D6}
.ctile img{width:100%%;height:226px;object-fit:cover;object-position:top;
 display:block}
.ctile .bbar{height:22px}
.t0{left:40px;top:36px}.t1{left:200px;top:178px}
.t2{left:56px;top:320px}.t3{left:216px;top:458px}
"""


def build(p):
    fonts = KIT / "fonts"
    css = CSS % {
        "r": b64(fonts / "GoogleSans-Regular.ttf", "font/ttf"),
        "b": b64(fonts / "GoogleSans-Bold.ttf", "font/ttf"),
        "c": b64(fonts / "GoogleSansCode-Regular.ttf", "font/ttf"),
    }
    extra = {f["id"]: f for f in p["flows"]}
    seen, flows = set(), {c["id"]: [] for c in p["chapters"]}
    for ph in p["phases"]:
        new = [t for t in phase_tools(ph) if t not in seen]
        seen.update(new)
        flows[ph["chapter"]].append(
            (f'Phase {ph["id"]} flow', phase_flow(ph, new), new))
    for f in p["flows"]:
        if f["chapter"] in flows:
            flows[f["chapter"]].append((f'{f["crumb"]}', f, ()))
    # Order: cover, contents, overview, then each chapter's flows and tools
    plan, n = [], 4
    entries = {c["id"]: [] for c in p["chapters"]}
    slide_of = {}
    for ch in p["chapters"]:
        for label, f, new in flows[ch["id"]]:
            plan.append(("flow", f, new, n))
            entries[ch["id"]].append((label, n))
            n += 1
        for t in p["tools"]:
            if t["chapter"] == ch["id"]:
                plan.append(("tool", t, None, n))
                entries[ch["id"]].append((t["name"], n))
                slide_of[t["id"]] = n
                n += 1
    case = p.get("case")
    if case:
        cplan = [("run", None)]
        for q in case["queries"]:
            if q.get("sql_only"):
                cplan += [("sql", q), ("out", q)]
            else:
                cplan.append(("both", q))
        cplan.append(("news", None))
        for kind, q in cplan:
            plan.append(("case", (kind, q), None, n))
            label = {"run": "How to run", "news": "6 · News check"}.get(
                kind) or (f'{q["step"]} · {q["short"]}'
                          + (" output" if kind == "out" else ""))
            entries[case["chapter"]].append((label, n))
            n += 1
    # the appendix slide only exists while a screenshot is missing
    todo = any(t["status"] != "captured" for t in p["tools"])
    total = n if todo else n - 1
    slides = [s_cover(p), s_contents(p, 2, total, entries),
              s_flow(p, extra["overview"], 3, total, slide_of)]
    for kind, obj, new, k in plan:
        if kind == "flow":
            slides.append(s_flow(p, obj, k, total, slide_of, new))
        elif kind == "case":
            ck, q = obj
            if ck == "run":
                slides.append(s_run(p, case, k, total))
            elif ck == "news":
                slides.append(s_news(p, case, k, total))
            else:
                slides.append(s_query(p, case, q, k, total, ck))
        else:
            slides.append(s_tool(p, obj, k, total))
    if todo:
        slides.append(s_todo(p, total, total))
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<title>{e(p["meta"]["title"])}: {e(p["meta"]["project"])}'
            f'</title><style>{css}</style></head><body>'
            + "".join(slides) + "</body></html>")


PDF_JS = """
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage();
  await pg.goto('file://' + process.argv[1], {waitUntil: 'load'});
  await pg.pdf({path: process.argv[2], width: '1280px', height: '720px',
                printBackground: true});
  await b.close();
})();
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pdf", action="store_true")
    a = ap.parse_args()
    p = json.loads((HERE / "tools.json").read_text())
    case = HERE / "case-strathfield.json"
    if case.exists():
        p["case"] = json.loads(case.read_text())
    OUT.mkdir(exist_ok=True)
    out = OUT / "tools-deck.html"
    out.write_text(build(p))
    print(out)
    if a.pdf:
        pdf = OUT / "tools-deck.pdf"
        subprocess.run(["node", "-e", PDF_JS, str(out), str(pdf)],
                       check=True, cwd="/tmp")
        print(pdf)


if __name__ == "__main__":
    main()
