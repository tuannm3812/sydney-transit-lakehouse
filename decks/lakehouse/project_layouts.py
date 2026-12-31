"""Layouts only this deck uses; the kit loads them through "project_layouts" in brief-content.json."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEFT, TOP, WIDTH = 43.5, 131, 875.5


def appendix_contents(layout, page, slide):
    """Appendix contents: headings and rules are the picture, and each row is text that opens its slide.

    scripts/fig_appendix_toc.py writes the picture and the row positions together, so the two always match.
    """
    index = json.loads((HERE / slide['index']).read_text())
    scale = WIDTH / index['width']
    layout.image(page, slide['image'], LEFT, TOP, WIDTH, index['height'] * scale)
    numbers = {s['id']: n for n, s in enumerate(layout.content['slides'], 1)}
    for row in index['rows']:
        x, y, n = LEFT + row['x'] * scale, TOP + row['y'] * scale, numbers[row['slide']]
        for text, left, width, bold in ((str(n), 6, 20, True), (row['label'], 29, 245, False)):
            layout.text(page, text, x + left, y + 2.6, width, 16.2, 12, 'ink', bold)
            box = next(op for op in reversed(page.ops) if op['op'] == 'add-textbox')
            box['href'], box['plain_link'] = f'#slide-{n}', True
            if bold:
                box['color'] = row['color']


LAYOUTS = {'appendix_contents': appendix_contents}
