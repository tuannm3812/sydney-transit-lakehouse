# Presentation deck

**Sydney Transport Live Lakehouse**, the project's presentation deck (38 slides: an 18-slide main story and a 20-slide appendix).

- Built PDF: [lakehouse-deck.pdf](lakehouse-deck.pdf) (compressed for git)
- Live copy: published as a private Claude artifact; ask Mike for access

## What is here

| Path | What it holds |
|---|---|
| `brief-content.json` | Every slide: title, subtitle, figures, annotations, takeaway, alt text and speaker notes |
| `scripts/fig_*.py` | One script per figure; writes the PNGs in `assets/project/` |
| `scripts/data/` | Small extracts behind the example maps, plus cached OpenStreetMap tiles |
| `scripts/appendix-tables.json` | Rows for the appendix table figures (`fig_table.py`) |
| `claims-register.md` | Every number on a slide face and the repo file and commit it came from |
| `QA.md` | Version log: what changed in each version and what was checked |
| `sources.md` | External sources and image credits |
| `assets/` | Figures, photos (Wikimedia Commons, credited on the last slide), logos, icons, fonts (Google Sans, SIL OFL; see `assets/fonts/OFL.txt`) |

Figures and scripts of slides cut in v117 stay in `assets/project/` and `scripts/` for reuse; only the paths named in `brief-content.json` are in the deck.

## Updating it

1. Read the new result in this repo (STATUS.md, `docs/3_decisions.md`, `docs/reports/`). A number goes on a slide only once it is committed here.
2. Edit `brief-content.json`, and the matching `scripts/fig_*.py` if a figure changes. Run `python3 scripts/fig_<name>.py` from this folder.
3. Register each new number in `claims-register.md` and add a version entry to `QA.md`.
4. Build with Mike's UTS deck kit (private repository `tuannm3812/uts-deck-kit`, version in `kit-pin.json`): `build.py`, `export_pdf.py`, then `check_deck.py`, `audit_layout.py` and `check_markers.py` against this folder. All three checks must report 0.
5. Compress the PDF and commit it as `lakehouse-deck.pdf`:
   `gs -q -dNOPAUSE -dBATCH -sDEVICE=pdfwrite -dPDFSETTINGS=/ebook -sOutputFile=lakehouse-deck.pdf output/deck.pdf`

The street photos on slide 4 are cropped from raw Wikimedia downloads that are not committed; set `DECK_PHOTOS` to that folder to redraw them.

## Face rules

Status colours: teal done, ochre pending, red risk or fail; blue is the current or next phase, grey later. Data uses Viridis, transport modes use TfNSW mode colours. No decision IDs or photo credits on slide faces. Never show the API key, `.env` contents or the alert topic name.
