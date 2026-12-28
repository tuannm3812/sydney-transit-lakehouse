"""Public dashboard slide: the live site framed as a desktop browser (overview page) beside three more of its pages.
Inputs are the 28 Dec 2026 screenshots of https://sydney-transit-lakehouse.pages.dev in decks/tools/assets/shots/
(1280x808), the same ones the tools deck shows. Set DASH_SHOTS to another folder to redraw from other shots."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from PIL import Image, ImageDraw, ImageFont
from icons import paste
A=ROOT+'/assets/'
SH=os.environ.get('DASH_SHOTS',ROOT+'/../tools/assets/shots')
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'; TEAL='#2E6B66'
W,H=1806,1000
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)

def shot(name,x,y,w,h,crop=(0,0,1,1)):
    """Paste a screenshot cropped to fractions (x0,y0,x1,y1), scaled to width w and cut at height h."""
    s=Image.open(f'{SH}/dashboard-{name}.jpg').convert('RGB')
    s=s.crop((int(s.width*crop[0]),int(s.height*crop[1]),int(s.width*crop[2]),int(s.height*crop[3])))
    s=s.resize((int(w),int(s.height*w/s.width)),Image.LANCZOS); s=s.crop((0,0,int(w),int(min(h,s.height))))
    im.paste(s,(int(x),int(y))); return s.height

# overview page in a browser window
BW=1196; BH=840
d.rounded_rectangle([0,0,BW,BH],radius=18,fill=SOFT,outline=HAIR,width=3)
for i,c in enumerate(('#E0645A','#E8B448','#5DB86A')): d.ellipse([24+i*30,20,42+i*30,38],fill=c)
d.rounded_rectangle([130,12,BW-24,46],radius=17,fill='white',outline=HAIR,width=2)
d.text((152,15),'sydney-transit-lakehouse.pages.dev',font=f(22),fill=BODY)
shot('home',3,58,BW-6,BH-61,(0.09,0,0.91,1))
d.rounded_rectangle([0,0,BW,BH],radius=18,outline=HAIR,width=3)
# what the site holds
y=BH+22; d.rounded_rectangle([0,y,BW,H-4],radius=14,fill=SOFT)
d.text((26,y+20),'Eight pages, no login',font=f(30,True),fill=INK)
x=26
for t in ['Daily brief','Punctuality','Data quality','About the method']:
    paste(im,'check_circle',TEAL,32,int(x),y+74); d.text((x+42,y+74),t,font=f(27),fill=INK); x+=42+d.textlength(t,font=f(27))+44
# three more pages
X=BW+30; CW=W-4-X; g=20; CH=(H-4-2*g)/3
for i,(n,t,crop) in enumerate([('ghosts','Ghost trips',(0.1,0.195,0.9,1)),('bunching','Bunching radar',(0.1,0.195,0.9,1)),('replay','Map replay, last 7 days',(0.1,0.195,0.9,1))]):
    y=i*(CH+g)
    shot(n,X+3,y+52,CW-6,CH-55,crop)
    d.rounded_rectangle([X,y,X+CW,y+52],radius=14,fill=SOFT); d.rectangle([X,y+36,X+CW,y+52],fill=SOFT)
    d.text((X+20,y+9),t,font=f(27,True),fill=INK)
    d.rounded_rectangle([X,y,X+CW,y+CH],radius=14,outline=HAIR,width=3)
im.save(A+'project/dashboard-live.png'); print(W,H)
