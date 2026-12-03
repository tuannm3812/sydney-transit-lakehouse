"""Street photos with a colour-coded data strip on top: accent = the feed (glossary colours), icon + dataset."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
P=os.environ.get('DECK_PHOTOS', ROOT+'/photos/')  # raw Wikimedia downloads, not committed; see sources.md
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
C={'blue':'#32658A','plum':'#825578','slate':'#526174'}
W=1080; STRIP=210
def icon(d,kind,x,y,s,col):
    if kind=='bus':
        d.rounded_rectangle([x,y+8,x+s,y+s-14],radius=10,fill='white')
        for k in range(3): d.rectangle([x+8+k*(s-16)/3,y+18,x+(k+1)*(s-16)/3,y+40],fill=col)
        d.ellipse([x+10,y+s-26,x+30,y+s-6],fill='white'); d.ellipse([x+s-30,y+s-26,x+s-10,y+s-6],fill='white')
    elif kind=='clock':
        d.ellipse([x,y,x+s,y+s],outline='white',width=7); c=x+s/2; m=y+s/2
        d.line([(c,m),(c,y+14)],fill='white',width=7); d.line([(c,m),(x+s-16,m)],fill='white',width=7)
    else:  # archive: stacked snapshots
        for k in range(3): d.rounded_rectangle([x+k*9,y+18-k*9,x+s-18+k*9,y+s-k*9],radius=6,fill=col if k<2 else 'white',outline='white',width=5)
def make(src,out,align,accent,kind,head,body):
    im=Image.open(P+src).convert('RGB'); w,h=im.size
    ph=int(W*0.8)  # photo area height (square-ish under the strip)
    tw=int(h*W/ph)
    if tw>w: tw=w
    x0=int((w-tw)*align); im=im.crop((x0,0,x0+tw,h)).resize((W,ph))
    c=Image.new('RGB',(W,STRIP+ph),'white'); c.paste(im,(0,STRIP)); d=ImageDraw.Draw(c)
    d.rectangle([0,0,W,STRIP],fill=C[accent])
    icon(d,kind,36,52,104,C[accent])
    d.text((176,30),head,font=ImageFont.truetype(FB,56),fill='white')
    d.text((176,110),body,font=ImageFont.truetype(FR,46),fill='white')
    c.save(A+'project/'+out,quality=88)
make('c3.jpg','street-bunching.jpg',0.62,'blue','bus','Vehicle positions','every 15 s → headways')
make('c6.jpg','street-waiting.jpg',0.95,'plum','clock','Trip updates + timetable','every 30 s, joined daily')
make('c0.jpg','street-board.jpg',0.35,'slate','archive','Raw snapshot archive','every poll kept, replayable')
