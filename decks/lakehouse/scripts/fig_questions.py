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
cols=[('ANSWERED WITH EVIDENCE','check_circle',TEAL,[('~3 / s','Real burst limit; 429 after that','Now 1 request a second'),('15.8 GB','Raw a day; 4.9 GB gzipped','Raw to S3 hourly since 18 Nov'),('3 days','Local raw kept after the S3 check','First prune freed 8.06 GB'),('99.7%','Bus trips matching the timetable','Other modes on the first full day')]),
 ('DECIDE BY MARCH 2027','warning',OCHRE,[('Host','Which host after the AWS credits?','AWS USD 50+, or Hetzner AUD 21'),('Retention','How long raw stays in S3 Standard','Glacier IR after 30 days; review cost')]),
 ('ANSWER IN PHASES 2 TO 3','query_stats',PLUM,[('Latency','End-to-end, feed to table','Once the worker is live; SLA 60 s'),('Bunching','Which corridors bunch most at peak?','First answer from the Phase 2 marts'),('Ghost rate','Which operators can be judged?','Only those that publish realtime (R2-01)')])]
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
        paste(im,'check_circle' if c==TEAL else 'schedule',BODY,26,x+44,y+ih/2+38); d.text((x+78,y+ih/2+36),sub,font=f(26),fill=BODY)
        y+=ih+20
im.save(A+'project/questions-board.png'); print(W,H)
