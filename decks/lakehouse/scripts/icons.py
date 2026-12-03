"""Material Symbols (Apache 2.0) rasterised to assets/icons; tint and paste helpers."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
D=ROOT+'/assets/icons/'
def icon(name,colour,size):
    a=Image.open(D+name+'.png').convert('RGBA').split()[3].resize((size,size),Image.LANCZOS)
    im=Image.new('RGBA',(size,size),colour); im.putalpha(a); return im
def paste(canvas,name,colour,size,x,y):
    ic=icon(name,colour,size); canvas.paste(ic,(int(x),int(y)),ic)
