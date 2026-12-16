"""Open questions board: answered in week 1 (with the measured answer), decide before Phase 1, answer in Phases 1-2."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; TEAL='#2E6B66'; PALE='#E8F2F0'; SOFT='#F4F5F6'; OCHRE='#896521'; PLUM='#825578'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
G=24; CW=(W-4-2*G)/3
cols=[('ANSWERED IN WEEK 1','check_circle',TEAL,[('~3 / s','Real burst limit; 429 after that','Now 1 request a second'),('15.8 GB','Raw a day; 4.9 GB gzipped','Raw to S3 hourly since 18 Nov'),('3 days','Local raw kept after the S3 check','First prune freed 8.06 GB'),('99.7%','Bus trips matching the timetable','Every mode now 99.6% or more')]),
 ('ANSWERED IN PHASES 1 TO 4','check_circle',PLUM,[('34.9 s','Weekday peak, fetch to committed row','Mon 14 Dec, under the 60 s SLA'),('Route 333','Bunches most: 2,100 of 27,076 events','Weekday bus peak 4.9% at 4 to 5 pm'),('0.08%','Ghost trips among judged trips','Only operators with realtime (D-038)')]),
 ('DECIDE BY MID-JANUARY 2027','warning',OCHRE,[('Host','Which host after the AWS credits?','Paid AWS USD 40 to 57, or Hetzner AUD 7'),('Retention','How long raw stays in S3 Standard','Glacier IR after 30 days; review cost')])]
for i,(head,ic,c,items) in enumerate(cols):
    x=i*(CW+G)
    d.rounded_rectangle([x,0,x+CW,H-4],radius=16,fill=SOFT)
    d.rounded_rectangle([x,0,x+CW,90],radius=16,fill=c); d.rectangle([x,66,x+CW,90],fill=c)
    paste(im,ic,'white',44,x+24,23); d.text((x+82,26),head,font=f(30,True),fill='white')
    n=len(items); ih=(H-4-110-20*(n-1)-20)/n; y=110
    for big,txt,sub in items:
        d.rounded_rectangle([x+20,y,x+CW-20,y+ih],radius=12,fill='white')
        d.text((x+44,y+ih/2-82),big,font=f(52,True),fill=c)
        d.text((x+44,y+ih/2-8),txt,font=f(28),fill=INK)
        paste(im,'check_circle' if ic=='check_circle' else 'schedule',BODY,26,x+44,y+ih/2+38); d.text((x+78,y+ih/2+36),sub,font=f(26),fill=BODY)
        y+=ih+20
im.save(A+'project/questions-board.png'); print(W,H)
