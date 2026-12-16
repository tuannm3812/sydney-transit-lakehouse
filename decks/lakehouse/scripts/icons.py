"""Material Symbols (Apache 2.0) rasterised to assets/icons; tint and paste helpers."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
D=ROOT+'/assets/icons/'
def icon(name,colour,size):
    a=Image.open(D+name+'.png').convert('RGBA').split()[3].resize((size,size),Image.LANCZOS)
    im=Image.new('RGBA',(size,size),colour); im.putalpha(a); return im
FILLED={'check_box':'status-yes','check_circle':'status-yes','cancel':'status-no'}
def paste(canvas,name,colour,size,x,y):
    """Status marks (Mike, 16 Dec): a tick is a filled green circle with a white tick, a cross a filled red one with a white cross.
    A white tick or cross on a coloured badge keeps its outline glyph."""
    if name in FILLED and str(colour).lower() not in ('white','#ffffff','#fff'):
        s=int(size*0.9); ic=Image.open(D+FILLED[name]+'.png').convert('RGBA').resize((s,s),Image.LANCZOS)
        canvas.paste(ic,(int(x+(size-s)/2),int(y+(size-s)/2)),ic); return
    ic=icon(name,colour,size); canvas.paste(ic,(int(x),int(y)),ic)
