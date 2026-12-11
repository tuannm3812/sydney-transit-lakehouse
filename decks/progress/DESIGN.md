# Progress deck design rules

Sizes are CSS pixels on a 1280 × 720 slide. Colours and takeaways follow the presentation deck ([DESIGN.project.md](../lakehouse/DESIGN.project.md)) and the UTS deck kit. `qa_check.js` checks the rules marked **(checked)**.

## Text alignment

| What | Rule |
|---|---|
| Titles, body text, labels, card text | Left, on one shared edge inside each card. Never justified |
| Numbers in table columns | Right, with the same decimals down a column; the header aligns with its numbers |
| Short status chips | Left in tables; right, level with the label, on cards |
| Numbers in circles and tracker cells | Dead centre both ways, by the digit's ink and not its line box. Build it with `digit()`, which trims it to cap height **(checked, within 0.5 px)** |
| Figure labels | Centred on the mark they name; row labels left; end-of-axis labels flush with the axis end |
| Red marker and its point | The circle lines up with the point's heading, not with the whole paragraph |

## Cell padding and gaps

| What | Rule |
|---|---|
| Boxes, cards and takeaway columns on a fill | 14 px top and bottom, 16 px left and right (`--pad`) |
| One-line bands (takeaway, coming up) | 10 px top and bottom, 16 px left and right |
| Cards with only a top rule (no fill) | 10 px above, 0 at the sides, so text lines up with the rule |
| Table cells | 7 px top and bottom, 8 px sides; dense tables 4 px, the incident appendix may go tighter |
| Chips | 2 px top and bottom, 7 to 8 px sides |
| Between cards | 16 px across, 12 px down |
| Slide edges | 48 px left and right |

If text does not fit, shorten it or move it to another slide. Do not shrink the padding.

## Text and cards

- **Key terms:** bold two to four terms in a paragraph and one in a bullet. If more are bold, none stand out.
- **Long passages:** three bullets a card; move references to the appendix.
- **Cards side by side** share one grid, so the same row (status, gate, date, points) sits at the same height in each. A passed status carries a green tick.
- **Headline numbers** answer the slide's question. Counts of work done (pull requests, tests) go in the Record chapter.

## Header

Section name and slide topic on the left; on the right, in one row, the numbered section cells, then the Transport for NSW and UTS logos, as in the presentation deck. The current cell has a pale fill and a thick rule in its chapter colour.

## Colour in figures

Teal means done or passed, so it is never a data colour. A colour must say something:

| Colour | Meaning |
|---|---|
| Red `#B23A2E` | A limit or a failure |
| Amber `#D98E04` | The one value to look at, such as the worst day |
| Bronze, silver, gold `#9C6430` `#7A858F` `#A27C10` | The lakehouse layers |
| Viridis, from blue `#33638D` to violet `#482677` | All other data |
