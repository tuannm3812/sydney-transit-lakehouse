"""Live findings: each row strikes the assumption, shows the measured number, and the change it forced."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; OCHRE='#896521'; TEAL='#2E6B66'; RED='#B23A2E'; SOFT='#F4F5F6'; SLATE='#526174'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
C1,C2,C3=0,560,1200   # column starts
for x,lab,c in [(C1,'ASSUMED',SLATE),(C2,'MEASURED LIVE',RED),(C3,'WHAT CHANGED',TEAL)]:
    d.text((x+20 if x else 20,4),lab,font=f(26,True),fill=c)
rows=[('analytics','All modes fit|the quota','60,480','calls a day for 7 modes;','the cap is 60,000','12 feeds, 5 modes','at 70% of the quota'),
 ('sync','5 requests a second|is safe','~3 / s','then 429, with no','rate-limit headers','Throttle to','1 request a second'),
 ('storage','A 30 GB disk|lasts the first week','15.8 GB','raw a day; 68% of what lands','is bus trip updates','Gzip to 4.9 GB a day;','raw moves to S3 hourly'),
 ('warning','Official bindings|read TfNSW alerts','7 of 297','entities put a string','where a message belongs','A tolerant parser;','raw bytes kept in full')]
TOP=52; RH=(H-TOP-3*14)/4
for i,(ic,asm,big,f1,f2,c1,c2) in enumerate(rows):
    y=TOP+i*(RH+14)
    d.rounded_rectangle([0,y,W-4,y+RH],radius=14,fill='white',outline=HAIR,width=3)
    # assumed
    d.rounded_rectangle([20,y+RH/2-34,88,y+RH/2+34],radius=12,fill=SOFT)
    try: paste(im,ic,SLATE,46,31,y+RH/2-23)
    except Exception: paste(im,'warning',SLATE,46,31,y+RH/2-23)
    l1,l2=asm.split('|')
    for k,l in enumerate([l1,l2]):
        ty=y+RH/2-44+k*48; d.text((108,ty),l,font=f(33),fill=BODY); w=d.textlength(l,font=f(33)); d.line([(108,ty+22),(108+w,ty+22)],fill=RED,width=3)
    # arrows
    for ax in (C2-30,C3-30):
        d.line([(ax-26,y+RH/2),(ax+8,y+RH/2)],fill=HAIR,width=5); d.polygon([(ax+20,y+RH/2),(ax+4,y+RH/2-11),(ax+4,y+RH/2+11)],fill=HAIR)
    # measured
    d.text((C2+10,y+RH/2-62),big,font=f(64,True),fill=RED)
    d.text((C2+12,y+RH/2+12),f1,font=f(29),fill=INK); d.text((C2+12,y+RH/2+50),f2,font=f(29),fill=INK)
    # changed
    d.rounded_rectangle([C3,y+18,W-22,y+RH-18],radius=12,fill='#E8F2F0')
    paste(im,'check_circle',TEAL,44,C3+22,y+RH/2-22)
    d.text((C3+82,y+RH/2-44),c1,font=f(34,True),fill=TEAL); d.text((C3+82,y+RH/2+4),c2,font=f(34,True),fill=TEAL)
im.save(A+'project/live-findings.png'); print(W,H)
