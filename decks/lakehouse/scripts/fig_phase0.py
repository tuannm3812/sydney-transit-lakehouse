"""Phase 0 status: four work items with evidence and status, and the 7-day run strip toward the gate."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; BLUE='#32658A'; OCHRE='#896521'; TEAL='#2E6B66'; RED='#B23A2E'; SOFT='#F4F5F6'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
rows=[('engineering','Collector and checks',['CI green: lint, tests, Docker build','Push alerts on a silent feed, checked every 5 min'],'Done 18 Nov','done'),
 ('cloud','Always-on host',['AWS EC2 t3.small in Sydney; 12 feeds since 18 Nov','Daily prune keeps 3 days: 0 failed, 59 GB free'],'Done 18 Nov','done'),
 ('query_stats','24-hour quota and size report',['27,339 requests in 24 h: 46%, 0 rejections','4.9 GB a day on disk, 15.8 GB received'],'Done 18 Nov','done'),
 ('schedule','7 days at 99% capture',['Day 3 fell to 93.82% in a TfNSW outage','21 to 28 Nov: all 12 feeds passed, lowest 99.84%'],'Passed 28 Nov','done')]
RH=168; G=16; y=0
for ic,t,ev,st,k in rows:
    c={'done':TEAL,'prog':OCHRE,'run':BLUE}[k]
    d.rounded_rectangle([0,y,W-4,y+RH],radius=14,fill='white',outline=HAIR,width=3); d.rectangle([0,y+10,8,y+RH-10],fill=c)
    d.rounded_rectangle([30,y+44,110,y+124],radius=14,fill=c)
    try: paste(im,ic,'white',56,42,y+56)
    except Exception: paste(im,'dns','white',56,42,y+56)
    d.text((140,y+60),t,font=f(38,True),fill=INK)
    d.text((140,y+86),ev[0],font=f(30),fill=BODY) if False else None
    ex=760
    for j,l in enumerate(ev): d.text((ex,y+38+j*48),l,font=f(30),fill=BODY)
    sw=d.textlength(st,font=f(30,True))+80; sx=W-34-sw
    if k=='done': d.rounded_rectangle([sx,y+58,sx+sw,y+110],radius=26,fill=c); paste(im,'check_circle','white',32,sx+16,y+68); d.text((sx+58,y+66),st,font=f(30,True),fill='white')
    else: d.rounded_rectangle([sx,y+58,sx+sw,y+110],radius=26,fill='white',outline=c,width=4); paste(im,'update' if k=='prog' else 'sync',c,32,sx+16,y+68); d.text((sx+58,y+66),st,font=f(30,True),fill=c)
    y+=RH+G
# 7-day strip
y+=14; d.text((0,y),'The 7-day capture run',font=f(34,True),fill=INK)
d.text((d.textlength('The 7-day capture run',font=f(34,True))+24,y+4),'a clean week at 99% on every feed; passed on the restarted run, 21 to 28 Nov',font=f(30),fill=BODY)
y+=64; X1=W-170; n=10; gp=8; dw=(X1-n*gp)/n
T=[('Day 1','17–18 Nov','100%','done'),('Day 2','19 Nov','99.58%','done'),('Day 3','20 Nov','93.82%','fail')]+[(f'Day {4+i}',f'{21+i} Nov',{0:'99.98%',1:'100%',2:'99.31%',3:'100%',4:'100%',5:'99.93%',6:'99.58%'}[i],'done') for i in range(7)]
for k,(lab,dt,v,st) in enumerate(T):
    x=k*(dw+gp); fl={'done':TEAL,'fail':RED,'live':BLUE,'todo':SOFT}[st]; on=st!='todo'
    d.rounded_rectangle([x,y,x+dw,y+106],radius=10,fill=fl)
    d.text((x+12,y+6),lab,font=f(28,True),fill='white' if on else INK); d.text((x+12,y+38),dt,font=f(24),fill='white' if on else BODY)
    if v: d.text((x+12,y+66),v,font=f(30,True),fill='white' if on else BODY)
rx=3*(dw+gp)-gp/2; d.line([(rx,y-14),(rx,y+120)],fill=RED,width=4)
d.text((rx+8,y+112),'clock restarts',font=f(24,True),fill=RED)
d.text((0,y+112),'First run',font=f(24,True),fill=BODY)
gx=X1+80; d.polygon([(gx,y+15),(gx+40,y+53),(gx,y+91),(gx-40,y+53)],fill=TEAL); paste(im,'check_circle','white',40,gx-20,y+33)
d.line([(X1+2,y+53),(gx-44,y+53)],fill=TEAL,width=4)
d.text((gx,y+104),'Gate passed',font=f(28,True),fill=TEAL,anchor='ma'); d.text((gx,y+136),'28 Nov',font=f(24),fill=TEAL,anchor='ma')
im.save(A+'project/phase0-status.png'); print(W,H,y+150)
