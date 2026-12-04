"""Prior work as period rows (harness deck style): cards from the same period sit on one row, left to right by date.
The axis on the left keeps real dates within each period (dots at the true date); the gaps between periods are
compressed and marked with a break. Colour = stream; filled card = key work; flags mark the country.
Each card: a green tick for what it solved, a red cross for its limit (harness deck icons)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; BLUE='#32658A'; TEAL='#2E6B66'; RED='#B23A2E'; OCHRE='#896521'; SLATE='#526174'
LIGHT={BLUE:'#E6EEF5',TEAL:'#E8F2F0',OCHRE:'#F6F0E3',RED:'#F8E9E7'}
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
S={'std':TEAL,'res':BLUE,'syd':OCHRE,'us':RED}
# each row: (year range shown on the axis, ticks, cards); card = (date, label, title, flag, stream, key, solved, limit)
ROWS=[((2011,2016),range(2011,2017),[(2011.6,'Aug 2011','GTFS-realtime standard','us','std',1,'One open format for live transit feeds','Live snapshots only; history left to users'),
                   (2013.0,'c. 2013','Porto: bunching alerts','pt','res',0,'Flags bunching 13.8 stops ahead','Precision 52.5%, one operator'),
                   (2016.0,'2016','Nashville: Transit-Hub','us','res',0,'47% lower arrival error at 15 min','Streaming capture left as future work')]),
      ((2020,2022),range(2020,2023),[(2020.42,'Jun 2020','Xian et al., Sydney buses','au','syd',1,'25 months, 518 GB, every minute','Ends June 2022; no positions or alerts'),
                   (2020.6,'Aug 2020','TransitMatters, Boston','us','std',0,'Public on-time record from open data','4 rapid transit lines only'),
                   (2021.2,'Mar 2021','TfNSW historical API','au','syd',0,'Metro and Ferry history on request','Buses: only 5 days of 2021')]),
      ((2023,2026.7),range(2023,2027),[(2023.0,'By 2023','Cal-ITP, California','us','std',0,'Statewide GTFS-RT archive, dbt models','California feeds only'),
                   (2026.05,'Jan 2026','Montreal: city delays','ca','res',0,'Trip-level error 1.85 min (LSTM)','Needed 7 months of archived positions'),
                   (2026.6,'Aug 2026','GTFS-Observations','au','syd',0,'Bus delay map, polls every 60 s','Raw data kept for 14 days only')]),
      ((2026.85,2026.9),[],[(2026.88,'Nov 2026','Sydney: this project','au','us',1,'12 feeds, every poll kept, replayable','History starts 17 Nov 2026'),'GAP'])]
W,H=1900,1052; AX=150; CX0=196; GX=16; CW=(W-CX0-2*GX)/3; TOP=62; GY=18; RH=(H-TOP-3*GY)/4
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def icon(name,s): return Image.open(A+f'icons/status-{name}.png').convert('RGBA').resize((s,s),Image.LANCZOS)
def fit(t,font,w):
    if d.textlength(t,font=font)>w: raise SystemExit('overflow: '+t)
    return t
# legend: one clean row on top
lx=0; LF=f(23); ly=10
def item(draw,wid,text):
    global lx
    draw(lx); x=lx+wid+10; d.text((x,ly-1),text,font=LF,fill=BODY); lx=x+d.textlength(text,font=LF)+38
for c,t in [(TEAL,'Standards and archives'),(BLUE,'Research'),(OCHRE,'Sydney records'),(RED,'This project')]:
    item(lambda x,c=c: (d.rectangle([x,ly,x+7,ly+26],fill=c),d.rectangle([x+9,ly,x+26,ly+26],fill=LIGHT[c])),26,t)
item(lambda x: d.rectangle([x,ly,x+26,ly+26],fill=SLATE),26,'Filled: key work')
item(lambda x: im.paste(icon('yes',26),(int(x),ly),icon('yes',26)),26,'Solved')
item(lambda x: im.paste(icon('no',26),(int(x),ly),icon('no',26)),26,'Limit')
def brk(x,y): d.line([(x-12,y+4),(x+12,y-4)],fill=BODY,width=3); d.line([(x-12,y+12),(x+12,y+4)],fill=BODY,width=3)
item(lambda x: (d.line([(x+13,ly-2),(x+13,ly+28)],fill='#AEB7C0',width=4),d.rectangle([x,ly+9,x+26,ly+19],fill='white'),brk(x+13,ly+12)),26,'Dates to scale within a period')
d.line([(0,TOP-12),(W,TOP-12)],fill=HAIR,width=2)
# rows
for r,((a,b),ticks,items) in enumerate(ROWS):
    y=TOP+r*(RH+GY); y0a,y1a=y+28,y+RH-28
    d.line([(AX,y),(AX,y+RH)],fill='#AEB7C0',width=4)
    if r: d.rectangle([AX-14,y-GY+2,AX+14,y-2],fill='white'); brk(AX,y-GY/2-4)
    M=(lambda t,a=a,b=b: y0a+(t-a)/(b-a)*(y1a-y0a)) if ticks else (lambda t: y+RH/2)
    for k,yr in enumerate(ticks):
        ty=M(yr); first=k==0; fnt=f(26,True) if first else f(21)
        d.line([(AX-10,ty),(AX,ty)],fill='#AEB7C0',width=3); w=d.textlength(str(yr),font=fnt); d.text((AX-18-w,ty-14),str(yr),font=fnt,fill=INK if first else BODY)
    if not ticks: w=d.textlength('Nov 2026',font=f(26,True)); d.text((AX-18-w,y+RH/2-14),'Nov 2026',font=f(26,True),fill=INK)
    for k,it in enumerate(items):
        x=CX0+k*(CW+GX)
        if it=='GAP':
            x1=W-3; y1=y+RH-2
            d.rounded_rectangle([x,y,x1,y1],radius=10,fill='white',outline=RED,width=4)
            d.text((x+26,y+10),'The gap nobody fills in Sydney',font=f(29,True),fill=RED)
            sx0,sx1=x+26,x1-26; PX=(sx1-sx0)/7; SX=lambda t: sx0+(t-2020)*PX
            L0=y+52; LH=28
            g0,g1=SX(2022.5),SX(2026.88)
            hw,hh=int(g1-g0),int(3*LH+4); hat=Image.new('RGB',(hw,hh),'#F8E9E7'); hd=ImageDraw.Draw(hat)
            for k in range(-hh,hw,18): hd.line([(k,hh),(k+hh,0)],fill='#EFCFCB',width=2)
            im.paste(hat,(int(g0),int(L0-4)))
            # lane 1: Xian dataset
            d.rectangle([SX(2020.42),L0,SX(2022.5),L0+LH-6],fill=OCHRE); d.text((SX(2020.42)+10,L0+1),'Xian et al. data',font=f(20,True),fill='white')
            # lane 2: TfNSW 5 days of bus positions
            tx=SX(2021.38); d.rectangle([tx-3,L0+LH,tx+3,L0+2*LH-6],fill=OCHRE); d.text((tx+12,L0+LH+1),'TfNSW: 5 bus days',font=f(20,True),fill=OCHRE)
            lab='4.4 years with no public bus archive'; w=d.textlength(lab,font=f(25,True)); d.text(((g0+g1)/2-w/2,L0+LH-1),lab,font=f(25,True),fill=RED)
            # lane 3: this project
            d.rectangle([SX(2026.88),L0+2*LH,sx1,L0+3*LH-6],fill=RED)
            lab='This project, from 17 Nov 2026'; w=d.textlength(lab,font=f(20,True)); d.text((SX(2026.88)-12-w,L0+2*LH+1),lab,font=f(20,True),fill=RED)
            ya=L0+3*LH+2; d.line([(sx0,ya),(sx1,ya)],fill='#AEB7C0',width=2)
            for yr in range(2020,2028):
                xx=SX(yr); d.line([(xx,ya),(xx,ya+8)],fill='#AEB7C0',width=2); t=str(yr); w=d.textlength(t,font=f(19))
                d.text((min(max(xx-w/2,sx0),sx1-w),ya+9),t,font=f(19),fill=BODY)
            pt='Proposal: offer this archive to TfNSW Open Data as the bus realtime history'; pf=f(23,True); pw=d.textlength(pt,font=pf)+76
            py=y1-46; d.rounded_rectangle([x+24,py,x+24+pw,py+36],radius=18,fill=RED)
            d.polygon([(x+44,py+10),(x+58,py+18),(x+44,py+26)],fill='white'); d.text((x+68,py+5),pt,font=pf,fill='white')
            continue
        t,when,title,fl,st,key,ok,lim=it; c=S[st]; dy=M(t); rr=13 if key else 9
        d.ellipse([AX-rr,dy-rr,AX+rr,dy+rr],fill=c,outline='white',width=3)
        bg=c if key else LIGHT[c]; tc='white' if key else INK; sc='#F1F3F5' if key else BODY; dc='white' if key else c
        d.rectangle([x,y,x+CW,y+RH],fill=bg); d.rectangle([x,y,x+8,y+RH],fill=c)
        fg=Image.open(A+f'flags/{fl}.png').convert('RGB').resize((48,36)); im.paste(fg,(int(x+CW-66),int(y+20))); d.rectangle([x+CW-66,y+20,x+CW-18,y+56],outline=HAIR,width=1)
        d.text((x+26,y+20),when,font=f(25,True),fill=dc)
        d.text((x+26,y+56),fit(title,f(31,True),CW-50),font=f(31,True),fill=tc)
        for j,(nm,txt) in enumerate([('yes',ok),('no',lim)]):
            yy=y+124+j*48; ic=icon(nm,28)
            if key: d.ellipse([x+25,yy-1,x+55,yy+29],fill='white')
            im.paste(ic,(int(x+26),int(yy)),ic); d.text((x+66,yy-1),fit(txt,f(25),CW-80),font=f(25),fill=tc if j==0 else sc)
        if st=='us':
            bw=d.textlength('WE BUILD',font=f(20,True))+24; d.rectangle([x+CW-bw-16,y+RH-44,x+CW-16,y+RH-14],fill='white'); d.text((x+CW-bw-4,y+RH-41),'WE BUILD',font=f(20,True),fill=RED)
im.save(A+'project/prior-work.png'); print(W,H,round(W/H,3),round(RH),round(CW))
