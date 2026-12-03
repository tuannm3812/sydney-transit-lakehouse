import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from colours import FEED
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'
W,H=1900,720; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
ft=ImageFont.truetype(FB,36); fs=ImageFont.truetype(FR,30); fl=ImageFont.truetype(FR,28)
x0,x1=380,1570; start=x0+(x1-x0)/3; sec=(x1-x0)/180
d.rectangle([x0,20,start,620],fill='#F4F5F6')
d.text((x0+14,30),'Not kept',font=ft,fill=BODY)
d.line([(start,10),(start,630)],fill=INK,width=4)
d.text((start+14,30),'Collector starts',font=ft,fill=INK)
rows=[('Positions','15 s',FEED['Positions'],15,'location_on'),('Trip updates','30 s',FEED['Trip updates'],30,'update'),('Alerts','60 s',FEED['Alerts'],60,'warning'),('Timetable','zip on change',FEED['Timetable'],None,'calendar_month')]
for i,(name,cad,col,step,ic) in enumerate(rows):
    y=150+i*130
    d.rounded_rectangle([0,y-38,76,y+38],radius=14,fill=col); paste(im,ic,'white',56,10,y-28)
    d.text((96,y-34),name,font=ft,fill=INK); d.text((96,y+8),cad,font=fs,fill=BODY)
    d.line([(x0,y),(x1,y)],fill=HAIR,width=3)
    if step:
        t=0
        while x0+t*sec<=x1+1:
            x=x0+t*sec
            if x<start-1: d.rounded_rectangle([x-10,y-24,x+10,y+24],radius=4,outline='#B9C0C7',width=3)
            else: d.rounded_rectangle([x-12,y-28,x+12,y+28],radius=4,fill=col)
            t+=step
    else:
        x=start+140; d.rounded_rectangle([x-36,y-32,x+36,y+32],radius=6,fill=col)
for m in range(4):
    x=x0+m*60*sec; d.line([(x,630),(x,650)],fill=BODY,width=3)
    d.text((x-(70 if m==3 else 28),660),f'{m} min',font=fl,fill=BODY)
# per-day column
cx=1640; d.rounded_rectangle([cx,20,1895,620],radius=14,fill='#F6F7F9')
d.text((cx+22,32),'Snapshots',font=ft,fill=INK); d.text((cx+22,72),'a day, per feed',font=fs,fill=BODY)
for i,(v,col) in enumerate([('5,760','#32658A'),('2,880','#825578'),('1,440','#896521'),('4','#526174')]):
    y=150+i*130; d.text((cx+22,y-26),v,font=ImageFont.truetype(FB,44),fill=col)
    if v=='4': d.text((cx+60,y-12),'checks',font=fs,fill=BODY)
im.save(A+'project/poll-timeline.png')
