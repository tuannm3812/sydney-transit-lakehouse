"""Phase plan with live status: revised 5-week bar to scale by day (D-039 to D-044), five phase cards (work, gate, status), a we-are-here pin and the blocking decision."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; TEAL='#2E6B66'; BODY='#5A6370'; HAIR='#B9C0C7'; BLUE='#32658A'; OCHRE='#896521'; RED='#B23A2E'; SOFT='#F4F5F6'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=2400,1011; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
phases=[('Phase 0','Collect first','stream',['Collector on EC2','Raw snapshots','SLA checks'],['7 days at 99%','capture; quota','confirmed'],'done',0,13,0),
 ('Phase 1','Build the lakehouse','storage',['Light worker','Bronze and silver','Backfill from S3'],['Replay of bronze','rebuilds silver','identically'],'done',12,14,1),
 ('Phase 2','Reliability marts','hub',['dbt gold marts','DQ tests','Public quality page'],['DQ page green','for 7 straight','days'],'done',14,22,0),
 ('Phase 3','Headline product','directions_bus',['Ghost trips','Bunching radar','Map replay'],['Ghost flags','hand-checked','on 20 trips'],'done',9,24,2),
 ('Phase 4','Analyst, launch','psychology',['Text-to-SQL CLI','30-question eval','Final report'],['One story across','every product;','30 days of disk'],'run',21,34,1)]
x0=0; ND=35; dw=(W-6)/ND; ww=7*dw
for wk in range(5):
    x=x0+wk*ww; d.rectangle([x+2,0,x+ww-2,52],fill=SOFT); t=f'Week {wk+1}  ·  {(16+7*wk-1)%30+1} {"Nov" if 16+7*wk<=30 else "Dec"}'; w=d.textlength(t,font=f(30)); d.text((x+(ww-w)/2,8),t,font=f(30),fill=BODY)
G=24; cardw=(W-6-4*G)/5; CT=212; CB=H-4
for i,(p,name,ic,work,gate,st,a,b,ln) in enumerate(phases):
    x=x0+i*(cardw+G); cur=st=='run'
    col=BLUE if cur else (TEAL if st=='done' else '#89949D')
    by=64+ln*42; d.rounded_rectangle([x0+a*dw+3,by,x0+b*dw-3,by+32],radius=14,fill=col); d.text((x0+a*dw+16,by+2),p,font=f(24,True),fill='white')
    d.rounded_rectangle([x,CT,x+cardw,CB],radius=16,fill='#EAF0F6' if cur else 'white',outline=BLUE if cur else HAIR,width=5 if cur else 2)
    d.rounded_rectangle([x+24,CT+24,x+84,CT+84],radius=12,fill=BLUE if cur else '#89949D'); paste(im,ic,'white',44,x+32,CT+32)
    d.text((x+100,CT+22),p,font=f(30,True),fill=BLUE if cur else BODY)
    d.text((x+100,CT+54),name,font=f(36,True),fill=INK)
    y=CT+120
    for l in work: d.text((x+28,y),l,font=f(37),fill=INK); y+=54
    y+=14; d.line([(x+24,y),(x+cardw-24,y)],fill=HAIR,width=2); y+=24
    d.polygon([(x+40,y+6),(x+54,y+20),(x+40,y+34),(x+26,y+20)],fill=BLUE if cur else HAIR); d.text((x+66,y),'Gate',font=f(32,True),fill=INK); y+=52
    for l in gate: d.text((x+28,y),l,font=f(37),fill=BODY); y+=54
    sy=CB-196
    if st=='done':
        t1,t2,t3={0:('Passed 28 Nov','All 12 feeds above 99%','lowest 99.84%'),1:('Passed 29 Nov','672 of 672 table-hours','identical on replay'),2:('Passed 7 Dec','7 green days in a row','30 Nov to 6 Dec'),3:('Passed 9 Dec','20 of 20 ghost trips held','Dashboard live 10 Dec')}[i]
        d.rounded_rectangle([x+16,sy,x+cardw-16,CB-16],radius=12,fill=TEAL)
        paste(im,'check_circle','white',34,x+34,sy+16); d.text((x+78,sy+14),t1,font=f(32,True),fill='white')
        d.text((x+34,sy+64),t2,font=f(28,True),fill='white'); d.text((x+34,sy+104),t3,font=f(28),fill='white')
    elif st=='run':
        d.rounded_rectangle([x+16,sy,x+cardw-16,CB-16],radius=12,fill=BLUE)
        d.text((x+34,sy+14),'Launch-ready 19 Dec',font=f(32,True),fill='white'); d.text((x+34,sy+64),'Live gate passed',font=f(28,True),fill='white')
        d.text((x+34,sy+104),'7 green days, 12 to 18 Dec',font=f(26),fill='white')
    else:
        lines={3:('Building now','on replayed S3 hours','gate about 13 Dec'),4:('Not started','from about 7 Dec','launch about 20 Dec')}[i]
        hot=i==3
        d.rounded_rectangle([x+16,sy,x+cardw-16,CB-16],radius=12,fill='#F6F0E3' if hot else SOFT,outline=OCHRE if hot else SOFT,width=3)
        d.text((x+34,sy+14),lines[0],font=f(32,True),fill=OCHRE if hot else BODY)
        d.text((x+34,sy+64),lines[1],font=f(28,True),fill=INK); d.text((x+34,sy+104),lines[2],font=f(28),fill=BODY)
# status label: the date falls after the last week drawn
t='Status at 31 Dec, after week 5'; tw=d.textlength(t,font=f(26,True)); px=W-6-tw-64
d.rounded_rectangle([px,150,W-6,192],radius=21,fill=RED); paste(im,'location_on','white',30,int(px)+10,156); d.text((px+46,156),t,font=f(26,True),fill='white')
im.save(A+'project/phased-plan-wide.png'); print(W,H)
