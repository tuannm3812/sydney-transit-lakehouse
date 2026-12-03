"""Risk register by likelihood: each risk card shows what triggers it and its mitigations; a retired risk shows what live runs settled."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; OCHRE='#896521'; TEAL='#2E6B66'; RED='#B23A2E'; SOFT='#F4F5F6'; SLATE='#526174'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
# legend on top
lx=0
for c,t in [(RED,'High likelihood'),(OCHRE,'Medium likelihood'),(TEAL,'Mitigation')]:
    if t=='Mitigation': paste(im,'check_circle',TEAL,28,lx,4)
    else: d.rounded_rectangle([lx,6,lx+40,32],radius=6,fill=c)
    d.text((lx+(36 if t=='Mitigation' else 52),2),t,font=f(26),fill=BODY); lx+=(36 if t=='Mitigation' else 52)+d.textlength(t,font=f(26))+40
risks=[('Medium',OCHRE,'account_tree','trip_id mismatch with the timetable','Realtime trips must match that day\'s static GTFS',['Timetable versioned in silver (D-029)','Buses matched 99.7% on real data, bar 95%','A dbt test reports it for each mode'],'First full day of the other modes'),
 ('High',RED,'layers','Scope creep across eight angles','Eight product ideas compete for 8 weeks',['MVP: ghost buses, bunching radar, replay','Other angles stay in the backlog'],'Every week, as new ideas arrive'),
 ('Medium',OCHRE,'cloud','Host cost after the credits','Only the Spark benchmark needs 8 to 16 GB',['Worker fits a 900 MB cap on the t3.small','Hourly compaction, raw to S3 (Glacier IR)','Hetzner fallback'],'When the credits end, early March 2027'),
 ('Medium',OCHRE,'dns','Collector downtime loses history','A missed poll can never be fetched again',['Phone alert within 5 min of a silent feed','A lone 401 now retries at normal cadence','Raw copied to S3 every hour'],'20 Nov reset the gate; short ones now allowed')]
TOP=56; G=22; CW=(W-4-G)/2; CH=(H-TOP-150-G)/2
for i,(lk,c,ic,t,why,mit,when) in enumerate(risks):
    x=(i%2)*(CW+G); y=TOP+(i//2)*(CH+G)
    d.rounded_rectangle([x,y,x+CW,y+CH],radius=14,fill='white',outline=HAIR,width=3); d.rectangle([x,y+12,x+9,y+CH-12],fill=c)
    d.rounded_rectangle([x+30,y+26,x+94,y+90],radius=12,fill=c); paste(im,ic,'white',46,x+39,y+35)
    pw=d.textlength(lk,font=f(24,True))+30; d.rounded_rectangle([x+CW-26-pw,y+30,x+CW-26,y+66],radius=18,fill='white',outline=c,width=3); d.text((x+CW-26-pw+15,y+34),lk,font=f(24,True),fill=c)
    d.text((x+114,y+22),t,font=f(34,True),fill=INK); d.text((x+114,y+66),why,font=f(26),fill=BODY)
    yy=y+120
    for m in mit:
        paste(im,'check_circle',TEAL,32,x+34,yy+2); d.text((x+78,yy),m,font=f(30),fill=INK); yy+=48
    by=y+CH-70; d.rounded_rectangle([x+28,by,x+CW-26,by+48],radius=10,fill=SOFT)
    paste(im,'calendar_month',c,30,x+42,by+9); d.text((x+84,by+8),'Bites: '+when,font=f(27,True),fill=c)
# retired risk
y=H-140; d.rounded_rectangle([0,y,W-4,H-4],radius=14,fill=SOFT)
paste(im,'check_box',TEAL,48,28,y+42)
t='Quota, rate limits and disk space'; d.text((96,y+26),t,font=f(34,True),fill=BODY); w=d.textlength(t,font=f(34,True)); d.line([(96,y+48),(96+w,y+48)],fill=TEAL,width=3)
d.text((96,y+76),'Retired: 12 feeds at 70% of the quota, 0 limit hits; the first daily prune freed 8.06 GB, leaving 58 GB',font=f(30),fill=INK)
im.save(A+'project/risk-register.png'); print(W,H,CH)
