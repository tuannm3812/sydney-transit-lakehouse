"""Project data colours. Transport modes use TfNSW-style wayfinding colours (Mike, 18 Nov 2026);
every other data encoding in charts and figures uses Viridis samples (kit rule). Diagrams keep palette A."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE={'Bus':'#00B5EF','Trains':'#F6891F','Metro':'#00959A','Light rail':'#EE343F','Ferries':'#5AB031'}
# Viridis samples, dark to light
V=['#440154','#3B528B','#21918C','#5EC962','#FDE725']
FEED={'Positions':V[1],'Trip updates':V[2],'Alerts':V[3],'Timetable':V[0]}
NEUTRAL='#B9C0C7'
LETTER={'Bus':'B','Trains':'T','Metro':'M','Light rail':'L','Ferries':'F'}
SYMBOL={'Bus':'bus','Trains':'train','Metro':'metro','Light rail':'lightrail','Ferries':'ferry'}
def mode_badge(im,mode,x,y,size,planned=False):
    """Official TfNSW mode symbol (Transport Mode Symbols and Pictograms, TfNSW Open Data). Planned modes are shown faded."""
    from PIL import Image
    sym=Image.open(ROOT+f'/assets/project/tfnsw/mode-{SYMBOL[mode]}.png').convert('RGBA').resize((int(size),int(size)),Image.LANCZOS)
    if planned:
        a=sym.getchannel('A').point(lambda v:int(v*0.35)); sym.putalpha(a)
    im.paste(sym,(int(x),int(y)),sym)
