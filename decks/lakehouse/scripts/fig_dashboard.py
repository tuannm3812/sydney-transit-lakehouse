"""Public dashboard slide: the live site framed as a desktop browser (overview page) beside a phone (ghost trips page).
Inputs are screenshots of https://sydney-transit-lakehouse.pages.dev in scripts/data/dashboard/ (desktop 1440 px wide,
phone 390 px wide, deviceScaleFactor 2), taken on Mike's Mac because the cloud build cannot reach pages.dev.
Set DASH_SHOTS to another folder to redraw from other shots."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
SH=os.environ.get('DASH_SHOTS',ROOT+'/scripts/data/dashboard')
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'; FRAME='#2B323B'
W,H=1806,1000
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)

def fit_width(path,w,h,x0=0.0,x1=1.0):
    """Crop a screenshot to the fraction x0..x1 of its width, scale it to width w and keep its top h pixels."""
    s=Image.open(path).convert('RGB'); s=s.crop((int(s.width*x0),0,int(s.width*x1),s.height)); r=w/s.width
    s=s.resize((int(w),int(s.height*r)),Image.LANCZOS)
    return s.crop((0,0,int(w),int(min(h,s.height))))

# desktop browser window
bx,by,bw,bh=0,0,1330,H-4
d.rounded_rectangle([bx,by,bx+bw,by+bh],radius=18,fill=SOFT,outline=HAIR,width=3)
for i,c in enumerate(('#E0645A','#E8B448','#5DB86A')): d.ellipse([bx+24+i*30,by+22,bx+42+i*30,by+40],fill=c)
d.rounded_rectangle([bx+130,by+14,bx+bw-24,by+48],radius=17,fill='white',outline=HAIR,width=2)
d.text((bx+152,by+18),'sydney-transit-lakehouse.pages.dev',font=f(22),fill=BODY)
top=by+62; shot=fit_width(SH+'/home-1440.png',bw-6,bh-62-3,0.09,0.9)
im.paste(shot,(bx+3,top))
d.line([(bx+3,top),(bx+bw-3,top)],fill=HAIR,width=2)

# phone
pw,ph=400,H-4; px=W-pw-6; py=0
d.rounded_rectangle([px,py,px+pw,py+ph],radius=54,fill=FRAME)
sx,sy,sw,shh=px+16,py+16,pw-32,ph-32
scr=fit_width(SH+'/ghosts-390.png',sw,shh)
mask=Image.new('L',(sw,shh),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,sw-1,shh-1],radius=40,fill=255)
canvas=Image.new('RGB',(sw,shh),'white'); canvas.paste(scr,(0,0)); im.paste(canvas,(sx,sy),mask)
im.save(A+'project/dashboard-live.png'); print(W,H)
