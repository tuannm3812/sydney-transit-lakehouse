"""Appendix glossary (Mike, 17 Dec 2026), polished to slide 5's style: plain name first, repo term beside it in small
caps, one-line definition, and a small mark per term reusing slide 5's marks. Wording follows docs/14_data_dictionary.md."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from colours import V, MODE
from PIL import Image, ImageDraw, ImageFont, ImageColor
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; GREY='#8A939C'
BRONZE='#9C6430'; SILVER='#7A858F'; GOLD='#A27C10'; BUS=MODE['Bus']
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def fade(c,a): return tuple(int(255-(255-v)*a) for v in ImageColor.getrgb(c))

def bus(x,y,c=BUS,w=30,h=16):
    d.rounded_rectangle([x,y,x+w,y+h],radius=4,fill=c)
    for k in range(3): d.rectangle([x+4+k*8,y+4,x+9+k*8,y+8],fill='white')
def ring(x,y,r,c,w=3): d.ellipse([x-r,y-r,x+r,y+r],outline=c,width=w)
def dot(x,y,r,c): d.ellipse([x-r,y-r,x+r,y+r],fill=c)
def cross(x,y,r=11):
    dot(x,y,r,V[0]); s=r*0.45; d.line([(x-s,y-s),(x+s,y+s)],fill='white',width=3); d.line([(x+s,y-s),(x-s,y+s)],fill='white',width=3)

# icon(kind, cx, cy): each fits a 56 px square
def icon(k,cx,cy):
    if k=='update':
        d.line([(cx-26,cy),(cx+26,cy)],fill=HAIR,width=4)
        for sx in (cx-22,cx,cx+22): dot(sx,cy,6,V[1])
    elif k=='position': bus(cx-15,cy-8)
    elif k=='alert':
        d.polygon([(cx,cy-22),(cx+24,cy+18),(cx-24,cy+18)],fill=V[1])
        d.rectangle([cx-2,cy-8,cx+2,cy+6],fill='white'); d.rectangle([cx-2,cy+10,cx+2,cy+14],fill='white')
    elif k=='timetable':
        d.rounded_rectangle([cx-22,cy-20,cx+22,cy+20],radius=4,outline=V[1],width=3)
        for yy in (cy-7,cy+6): d.line([(cx-22,yy),(cx+22,yy)],fill=V[1],width=2)
        d.line([(cx-6,cy-20),(cx-6,cy+20)],fill=V[1],width=2)
    elif k=='poll':
        d.line([(cx-24,cy),(cx+14,cy)],fill=V[1],width=4); d.polygon([(cx+24,cy),(cx+12,cy-9),(cx+12,cy+9)],fill=V[1])
    elif k=='capture':
        ring(cx,cy,20,HAIR,6); d.arc([cx-20,cy-20,cx+20,cy+20],start=-90,end=230,fill=V[1],width=6)
    elif k=='day':
        dot(cx,cy,20,V[0]); dot(cx+10,cy-8,17,'white')
    elif k=='judged':
        d.line([(cx-6,cy-22),(cx-16,cy-22),(cx-16,cy+22),(cx-6,cy+22)],fill=V[2],width=4)
        dot(cx+10,cy,10,V[2])
    elif k=='notjudged':
        ring(cx,cy,19,GREY,3); q='?'; fq=f(26,True); d.text((cx-d.textlength(q,font=fq)/2,cy-16),q,font=fq,fill=GREY)
    elif k=='outcomes':
        dot(cx-13,cy-13,10,V[2]); cross(cx+13,cy-13,10); ring(cx-13,cy+13,9,BODY,3)
        d.rounded_rectangle([cx+3,cy+6,cx+25,cy+20],radius=3,fill=fade(V[0],0.45))
    elif k=='ghost':
        ring(cx-12,cy,13,V[0],3); d.rounded_rectangle([cx+4,cy-7,cx+28,cy+7],radius=3,fill=fade(V[0],0.4))
    elif k=='measured':
        ring(cx,cy,19,V[0],3); d.line([(cx,cy),(cx,cy-12)],fill=V[0],width=3); d.line([(cx,cy),(cx+9,cy+4)],fill=V[0],width=3)
    elif k=='headway':
        bus(cx-30,cy-2,w=22,h=13); bus(cx+8,cy-2,w=22,h=13)
        d.line([(cx-20,cy-12),(cx+20,cy-12)],fill=GREY,width=2)
        for xx,s in ((cx-20,1),(cx+20,-1)): d.polygon([(xx,cy-12),(xx+s*7,cy-16),(xx+s*7,cy-8)],fill=GREY)
    elif k=='bunching':
        bus(cx-24,cy-6,w=22,h=13); bus(cx+1,cy-6,w=22,h=13)
        d.line([(cx-6,cy-14),(cx+6,cy-14)],fill=V[2],width=3)
    elif k in ('bronze','silver','gold'):
        c={'bronze':BRONZE,'silver':SILVER,'gold':GOLD}[k]
        d.rounded_rectangle([cx-20,cy-18,cx+20,cy+18],radius=6,outline=c,width=4)
        d.rectangle([cx-10,cy-4,cx+10,cy+4],fill=c)
    elif k=='gate':
        dot(cx,cy,19,V[2]); d.line([(cx-9,cy),(cx-3,cy+7),(cx+10,cy-7)],fill='white',width=4)

G=[('The feeds',V[1],[
 ('update','Trip update','','Each trip\'s expected stop times, any cancellation'),
 ('position','Vehicle position','','Where each vehicle is, every 15 to 30 s'),
 ('alert','Service alert','','TfNSW\'s own notice of a disruption'),
 ('timetable','Timetable','static GTFS','The planned trips, stops and times'),
 ('poll','Poll','','One request to a feed; 60,000 a day per key'),
 ('capture','Capture rate','','Share of planned polls that worked')]),
 ('Judging a trip',V[0],[
 ('day','Service day','','Timetable day: after midnight counts as the day before'),
 ('judged','Trip we could check','judged','Capture covered its whole run; operator in feed'),
 ('notjudged','Not judged','','Capture missed it, its feed froze, or no realtime'),
 ('outcomes','Trip outcome','ran, cancelled, never seen, partial','Showed up, cancelled, no trace, or vanished'),
 ('ghost','Ghost trip','missing or vanished','Never seen or left early: a candidate, not proof'),
 ('measured','Measured time','time_known','A real arrival time; trains sent as 0 min late aren\'t')]),
 ('Gaps and layers',V[2],[
 ('headway','Gap between buses','headway','Time between two vehicles at one stop'),
 ('bunching','Buses arriving together','bunching','Gap under a third of the timetabled gap'),
 ('bronze','Raw','bronze','Feed files as received, kept on S3'),
 ('silver','Cleaned','silver','One row per change to a trip or stop'),
 ('gold','Answers','gold','Trip outcomes, ghosts and gaps, rebuilt nightly'),
 ('gate','Phase gate','','Pass mark set before a phase; the next waits for it')])]

GAP=56; CW=(W-2*GAP)/3; ROW=(H-78)/6; TX=78
bad=[]
for ci,(gname,acc,rows) in enumerate(G):
    x=ci*(CW+GAP); y=0
    d.text((x,y),gname.upper(),font=f(26,True),fill=acc); y+=44
    d.line([(x,y),(x+CW,y)],fill=acc,width=4); y+=34
    for j,(k,name,term,text) in enumerate(rows):
        top=y+j*ROW
        icon(k,x+30,top+ROW/2-6)
        d.text((x+TX,top+18),name,font=f(32,True),fill=INK)
        if term:
            nx=x+TX+d.textlength(name,font=f(32,True))+16
            d.text((nx,top+30),term.upper(),font=f(18,True),fill=GREY)
            if nx+d.textlength(term.upper(),font=f(18,True))>x+CW: bad.append(name)
        d.text((x+TX,top+64),text,font=f(26),fill=BODY)
        if TX+d.textlength(text,font=f(26))>CW: bad.append(text)
        if j<5: d.line([(x+TX,top+ROW-4),(x+CW,top+ROW-4)],fill=HAIR,width=2)
print('overflow:',bad)
im.save(A+'project/glossary.png'); print('glossary.png',W,H)
