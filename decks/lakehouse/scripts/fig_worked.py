"""Worked example: one vehicle poll through bronze, silver and gold, with the planned table, its fields, its rule and a pictogram."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; RED='#B23A2E'; SOFT='#F4F5F6'; SLATE='#526174'; TEAL='#2E6B66'; PLUM='#825578'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def dashed_rect(b,c,w=3,dash=12,gap=9):
    x0,y0,x1,y1=b
    for x in range(int(x0),int(x1),dash+gap): d.line([(x,y0),(min(x+dash,x1),y0)],fill=c,width=w); d.line([(x,y1),(min(x+dash,x1),y1)],fill=c,width=w)
    for y in range(int(y0),int(y1),dash+gap): d.line([(x0,y),(x0,min(y+dash,y1))],fill=c,width=w); d.line([(x1,y),(x1,min(y+dash,y1))],fill=c,width=w)
def arrow(x0,y,x1,c=SLATE,w=5):
    d.line([(x0,y),(x1-18,y)],fill=c,width=w); d.polygon([(x1,y),(x1-20,y-12),(x1-20,y+12)],fill=c)
CW=540; GAP=93; xs=[0,CW+GAP,2*(CW+GAP)]
L=[('BRONZE','#9A6334','bronze.snapshot','one row per raw file landed',['feed, mode, kind','fetched_at','source_file, sha12','entities, decode_error'],'Land'),
   ('SILVER','#7D8791','vehicle_position','one row per new vehicle report',['vehicle_id, trip_id','event_ts','lat, lon, speed','quarantined  (flag)'],'Clean'),
   ('GOLD','#A8822A','fct_headway','consecutive vehicles at a stop',['stop_id, route_id','observed_headway_s','scheduled_headway_s','bunched  (flag)'],'Measure')]
# key row on top

TOP=4; BOT=H-4
for i,(nm,col,tbl,sub,fields,verb) in enumerate(L):
    x=xs[i]; d.rounded_rectangle([x,TOP,x+CW,BOT],radius=16,outline=HAIR,width=3)
    d.rounded_rectangle([x,TOP,x+CW,TOP+86],radius=16,fill=col); d.rectangle([x,TOP+60,x+CW,TOP+86],fill=col)
    d.ellipse([x+24,TOP+25,x+60,TOP+61],outline='white',width=4)
    d.text((x+76,TOP+20),nm,font=f(36,True),fill='white')
    w=d.textlength(verb,font=f(26,True)); d.text((x+CW-24-w,TOP+28),verb,font=f(26,True),fill='white')
    y=TOP+108; d.text((x+26,y),tbl,font=f(36,True),fill=INK); d.text((x+26,y+46),sub,font=f(26),fill=BODY)
    y+=96
    for k,fl in enumerate(fields):
        yy=y+k*52; d.rounded_rectangle([x+26,yy,x+CW-26,yy+44],radius=8,fill=SOFT)
        d.rectangle([x+26,yy,x+32,yy+44],fill=col); d.text((x+46,yy+6),fl,font=f(28),fill=INK)
    # pictogram panel
    py=y+4*52+20; d.line([(x+26,py),(x+CW-26,py)],fill=HAIR,width=2); py+=40
    if i==0:
        d.text((x+26,py),'Each poll lands as a file',font=f(28,True),fill=INK)
        for k in range(3):
            fx=x+30+k*96; d.rounded_rectangle([fx,py+52,fx+80,py+160],radius=8,outline=col,width=3,fill='white')
            d.polygon([(fx+58,py+52),(fx+80,py+74),(fx+58,py+74)],fill=col)
            for ln in range(3): d.line([(fx+14,py+96+ln*18),(fx+60,py+96+ln*18)],fill=HAIR,width=4)
            d.text((fx+10,py+170),f'poll {k+1}',font=f(24),fill=BODY)
        rx=x+330; d.rounded_rectangle([rx,py+58,rx+184,py+110],radius=26,fill='white',outline=col,width=3)
        paste(im,'history',col,32,rx+16,py+68); d.text((rx+56,py+66),'replay',font=f(28,True),fill=col)
        d.text((rx,py+124),'a parser fix',font=f(25),fill=BODY); d.text((rx,py+156),'rebuilds silver',font=f(25),fill=BODY)
        rule=['Never edited; a repeat','sha256 is skipped']; ph='Phase 0, live'; pc=TEAL
    elif i==1:
        d.text((x+26,py),'Two polls, one event',font=f(28,True),fill=INK)
        for k,(lab,yy) in enumerate([('poll 1',py+56),('poll 2',py+130)]):
            d.ellipse([x+30,yy,x+74,yy+44],fill='white',outline=col,width=4); d.text((x+84,yy+8),lab,font=f(24),fill=BODY)
            d.line([(x+160,yy+22),(x+222,py+115)],fill=col,width=3)
        d.ellipse([x+222,py+92,x+268,py+138],fill=col); d.text((x+200,py+150),'1 event',font=f(25,True),fill=col)
        d.line([(x+318,py+56),(x+318,py+200)],fill=HAIR,width=2)
        qx=x+400; d.ellipse([qx,py+92,qx+46,py+138],fill='white',outline=RED,width=4)
        d.line([(qx+10,py+102),(qx+36,py+128)],fill=RED,width=4); d.line([(qx+36,py+102),(qx+10,py+128)],fill=RED,width=4)
        w=d.textlength('over 150 km/h',font=f(28,True)); d.text((qx+23-w/2,py+52),'over 150 km/h',font=f(28,True),fill=RED)
        w=d.textlength('quarantined',font=f(25,True)); d.text((qx+23-w/2,py+150),'quarantined',font=f(25,True),fill=RED)
        rule=['One row per new report;','quarantine implausible rows']; ph='Phase 1, live'; pc=PLUM
    else:
        d.text((x+26,py),'Actual gap against the promise',font=f(28,True),fill=INK)
        ry=py+178; d.line([(x+30,ry),(x+CW-30,ry)],fill=SLATE,width=6)
        sx=x+CW-70; d.rectangle([sx-4,ry-62,sx+4,ry],fill=INK); d.rounded_rectangle([sx-34,ry-92,sx+34,ry-60],radius=6,fill=INK); d.text((sx-25,ry-89),'stop',font=f(22,True),fill='white')
        for bx in (x+60,x+170):
            d.rounded_rectangle([bx,ry-48,bx+72,ry-8],radius=8,fill=col); paste(im,'directions_bus','white',30,bx+21,ry-43)
        d.line([(x+96,ry+22),(x+206,ry+22)],fill=RED,width=4)
        for tx in (x+96,x+206): d.line([(tx,ry+12),(tx,ry+32)],fill=RED,width=4)
        d.text((x+96,ry+36),'actual',font=f(25,True),fill=RED)
        for k in range(x+96,x+400,18): d.line([(k,ry+86),(k+10,ry+86)],fill=SLATE,width=4)
        for tx in (x+96,x+400): d.line([(tx,ry+76),(tx,ry+96)],fill=SLATE,width=4)
        d.text((x+240,ry+44),'scheduled',font=f(25),fill=SLATE)
        pw=d.textlength('bunching',font=f(24,True))+32; d.rounded_rectangle([x+96,ry-100,x+96+pw,ry-62],radius=19,fill=RED); d.text((x+112,ry-96),'bunching',font=f(24,True),fill='white')
        rule=['Observed gap against the','timetabled one, and a flag']; ph='Phase 2, nightly'; pc=PLUM
    ry0=BOT-176; d.rounded_rectangle([x+26,ry0,x+CW-26,BOT-20],radius=12,fill=SOFT)
    d.text((x+46,ry0+16),rule[0],font=f(27,True),fill=INK); d.text((x+46,ry0+52),rule[1],font=f(27,True),fill=INK)
    w=d.textlength(ph,font=f(22,True))+28; d.rounded_rectangle([x+CW-46-w,ry0+104,x+CW-46,ry0+136],radius=16,fill=pc); d.text((x+CW-46-w+14,ry0+107),ph,font=f(22,True),fill='white')
for i in range(2):
    ax=xs[i]+CW+10; arrow(ax,TOP+43,xs[i+1]-10)
im.save(A+'project/worked-flow.png'); print(W,H)
