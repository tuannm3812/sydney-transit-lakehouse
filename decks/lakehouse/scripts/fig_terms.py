"""Main slide 5 'Six terms to read the rest of this deck' as one picture, 'One route, one morning' (Mike, 17 Dec 2026).
Four trips on one drawn route show the outcomes; a bracket marks the checked trips, a brace the ghosts, the bus pair the gap and
bunching, and a strip underneath the three layers. Wording follows docs/14_data_dictionary.md; numbers are R4-01's, as on slides 3 and 21."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from colours import V, MODE
from PIL import Image, ImageDraw, ImageFont, ImageColor
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'; TT='#8A939C'
BRONZE='#9C6430'; SILVER='#7A858F'; GOLD='#A27C10'; BUS=MODE['Bus']
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)

def fade(c,a): return tuple(int(255-(255-v)*a) for v in ImageColor.getrgb(c))
def bus(x,y,c=BUS,a=1.0,dashed=False,w=74,h=34):
    if dashed:
        for i in range(0,w,12): d.line([(x+i,y),(x+min(i+6,w),y)],fill=BODY,width=3); d.line([(x+i,y+h),(x+min(i+6,w),y+h)],fill=BODY,width=3)
        for j in range(0,h,12): d.line([(x,y+j),(x,y+min(j+6,h))],fill=BODY,width=3); d.line([(x+w,y+j),(x+w,y+min(j+6,h))],fill=BODY,width=3)
        return
    d.rounded_rectangle([x,y,x+w,y+h],radius=8,fill=fade(c,a))
    for k in range(3): d.rectangle([x+9+k*21,y+7,x+23+k*21,y+17],fill='white')
def arrow(x0,x1,y,c,width=3):
    d.line([(x0,y),(x1,y)],fill=c,width=width)
    for xx,s in ((x0,1),(x1,-1)): d.polygon([(xx,y),(xx+s*13,y-8),(xx+s*13,y+8)],fill=c)
def mark(kind,x,y,r=17):
    if kind=='ran': d.ellipse([x-r,y-r,x+r,y+r],fill=V[2])
    elif kind=='can':
        d.ellipse([x-r,y-r,x+r,y+r],fill=V[0]); d.line([(x-7,y-7),(x+7,y+7)],fill='white',width=4); d.line([(x+7,y-7),(x-7,y+7)],fill='white',width=4)
    else: d.ellipse([x-r,y-r,x+r,y+r],fill='white',outline=BODY,width=3)
def label(x,y,name,term,col=INK):
    d.text((x,y),name,font=f(32,True),fill=col); d.text((x,y+42),term.upper(),font=f(19,True),fill=BODY)

LX=150; RX0=600; RX1=1640; NS=7
STOPS=[RX0+i*(RX1-RX0)/(NS-1) for i in range(NS)]
def route(y):
    d.line([(RX0,y),(RX1,y)],fill=HAIR,width=5)
    for sx in STOPS: d.ellipse([sx-8,y-8,sx+8,y+8],fill='white',outline=HAIR,width=4)
d.text((RX0-10,0),'FIRST STOP',font=f(20,True),fill=BODY); t='LAST STOP'; d.text((RX1+10-d.textlength(t,font=f(20,True)),0),t,font=f(20,True),fill=BODY)

ROWS=[70,180,290,400]
y=ROWS[0]; route(y); bus(RX1-92,y-17); mark('ran',RX1+46,y); label(LX,y-30,'Showed up','ran')
s_='reached its last stops'; d.text((RX1-92-d.textlength(s_,font=f(24))-24,y-48),s_,font=f(24),fill=BODY)
y=ROWS[1]; route(y); mark('can',STOPS[0],y); label(LX,y-30,'Cancelled','cancelled')
d.text((STOPS[0]+36,y-48),'the feed said so',font=f(24),fill=BODY)
y=ROWS[2]; route(y); bus(STOPS[2]-37,y-17,dashed=True); mark('nev',RX1+46,y); label(LX,y-30,'No trace','never seen')
d.text((STOPS[2]+52,y-48),'in no update or position',font=f(24),fill=BODY)
y=ROWS[3]; route(y)
for k,a in enumerate((1.0,0.6,0.28)): bus(STOPS[1]+k*90-37,y-17,c=V[0],a=a)
label(LX,y-30,'Vanished','partial')
d.text((STOPS[1]+3*90-20,y-48),'left the feed with stops to go',font=f(24),fill=BODY)

# left bracket: rows 1-4 are checked trips
bx=122; y0=ROWS[0]-28; y1=ROWS[3]+28; my=(y0+y1)/2
d.line([(bx,y0),(bx,y1)],fill=V[2],width=5)
for yy in (y0,y1): d.line([(bx,yy),(bx+16,yy)],fill=V[2],width=5)
d.text((0,my-16),'checked',font=f(24,True),fill=V[2])

# right cards
PX=1800
def card(y,h,col,name,term,lines,num):
    d.rounded_rectangle([PX,y,W-3,y+h],radius=14,outline=HAIR,width=3); d.rectangle([PX,y+12,PX+8,y+h-12],fill=col)
    d.text((PX+28,y+14),name,font=f(31,True),fill=INK); d.text((PX+28,y+54),term.upper(),font=f(19,True),fill=BODY)
    for j,l in enumerate(lines): d.ellipse([PX+30,y+96+j*34,PX+40,y+106+j*34],fill=col); d.text((PX+52,y+84+j*34),l,font=f(24),fill=INK)
    d.text((PX+28,y+h-46),num,font=f(26,True),fill=col)
card(0,200,V[2],'Trip we could check','judged trip',['Capture covered its whole run','Its operator was in the feed'],'In 11 days: 82% of timetabled trips')
card(226,200,V[0],'Ghost trip','missing (never seen) or vanished (partial)',['No trace, or vanished','A candidate, not proof'],'In 11 days: 0.08%, 400 of 490,857')
card(452,200,V[2],'Buses arriving together','bunching',['Gap under a third of the timetabled gap','A bus overtaking counts too'],'In 11 days: 2.9% of bus gaps')
# brace: rows 3-4 are ghosts
gx=RX1+86; d.line([(gx,ROWS[2]-26),(gx+20,ROWS[2]-26),(gx+20,ROWS[3]+26),(gx,ROWS[3]+26)],fill=V[0],width=4)
d.line([(gx+20,(ROWS[2]+ROWS[3])/2),(PX-6,326)],fill=V[0],width=3)

# bus pair: gap and bunching
y=560; route(y)
b1=STOPS[2]; bus(b1,y-44); bus(b1+120,y-44)
arrow(b1+76,b1+118,y-62,V[2],width=4); lab='gap under a third: bunched'; d.text((b1+214,y-78),lab,font=f(24,True),fill=V[2]); lend=b1+214+d.textlength(lab,font=f(24,True))+14
tx0=b1+120-(RX1-RX0)*0.33; arrow(tx0,b1+120,y+30,TT); s_='timetabled gap'; d.text((b1+120+16,y+16),s_,font=f(24,True),fill=TT)
d.text((LX,y+42),'time between two buses at one stop',font=f(22),fill=BODY)
label(LX,y-34,'Gap between buses','headway')
d.line([(lend,y-66),(PX-6,552)],fill=V[2],width=3)

# bottom strip: three layers
y=690; d.rounded_rectangle([0,y,W-3,H-3],radius=14,fill=SOFT)
items=[(BRONZE,'Raw','bronze',['Feed files as received, kept on S3','Route 292, 23 Nov 9:00 am: in no file']),
       (SILVER,'Cleaned','silver',['One row per change to a trip or stop','Timetable row only: no feed row beside it']),
       (GOLD,'Answers','gold',['Trip outcomes, ghosts and gaps, nightly','Never seen, high confidence'])]
x=30; gap=70; bw=(W-60-2*gap)/3
for j,(c,n,r,ls) in enumerate(items):
    d.rounded_rectangle([x,y+34,x+bw,H-37],radius=12,fill='white',outline=c,width=4)
    d.text((x+28,y+48),n,font=f(30,True),fill=c); d.text((x+28,y+86),r.upper(),font=f(19,True),fill=BODY)
    for k,l in enumerate(ls):
        yy=y+118+k*32
        if k==0: d.ellipse([x+30,yy+11,x+40,yy+21],fill=c); d.text((x+52,yy),l,font=f(24),fill=INK)
        else: d.ellipse([x+30,yy+11,x+40,yy+21],outline=V[0],width=2); d.text((x+52,yy),l,font=f(24,True),fill=V[0])
    if j<2: d.polygon([(x+bw+22,y+104),(x+bw+48,y+118),(x+bw+22,y+132)],fill=BODY)
    x+=bw+gap
im.save(A+'project/terms.png'); print('terms.png',W,H)
