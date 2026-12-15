"""Final results (R4-01, Final 14 Dec 2026): ghost trips and bunching over the 11 clean service days 30 Nov to 10 Dec 2026.
Source: docs/reports/final-report-20261214.md (R4-01, commit 4d0f0e9; figures from the public extract at f5163d0,
published 13 Dec 19:55 UTC after the D-094 rebuild). Bunching by hour is the weekday bus table, 29 Nov to 12 Dec (R4-01 Limits)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from colours import V
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; TEAL='#2E6B66'; SOFT='#F4F5F6'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
SCHOOL=V[1]; OTHER='#9FB4C8'; PEAK=V[2]; HOURS='#9FD8C9'
# key row on top
kx=0
for c,t in [(SCHOOL,'School or charter route'),(OTHER,'Regular route'),(PEAK,'3 to 6 pm'),(HOURS,'Other hours')]:
    d.rounded_rectangle([kx,6,kx+40,30],radius=6,fill=c); kx+=52; d.text((kx,2),t,font=f(26),fill=BODY); kx+=d.textlength(t,font=f(26))+40
TOP=52; G=22; TW=(W-2*G)/3; TH=196
def tile(i,ic,title,big,sub,col):
    x=i*(TW+G); d.rounded_rectangle([x,TOP,x+TW,TOP+TH],radius=14,outline=HAIR,width=3)
    d.rounded_rectangle([x+22,TOP+22,x+74,TOP+74],radius=12,fill=col); paste(im,ic,'white',36,x+30,TOP+30)
    d.text((x+90,TOP+30),title,font=f(30,True),fill=INK)
    d.text((x+24,TOP+90),big,font=f(66,True),fill=col)
    d.text((x+24,TOP+160),sub,font=f(25),fill=BODY)
tile(0,'check_circle','Trips judged, 11 days','490,857','about 82% of 595,660 scheduled',TEAL)
tile(1,'directions_bus','Ghost trips','400','0.08% of judged; 356 vanished, 44 missing',V[1])
tile(2,'groups','Bus bunching events','27,076','route 333 alone had 2,100',V[2])
# panel A: top ghost routes
y0=TOP+TH+G; PW=(W-G)*0.44; PH=H-4-y0
d.rounded_rectangle([0,y0,PW,y0+PH],radius=14,outline=HAIR,width=3)
d.text((26,y0+20),'Routes with the most ghost trips',font=f(30,True),fill=INK)
rows=[('10T1','North Sydney Bus Charter',33,454,True),('350','Transdev John Holland',28,2509,False),('26T1','Near or Far Bus and Coach',23,326,True),('10F3','CDC Charter',16,500,True),('10T1','CDC Charter',10,178,True)]
bx0=150; bx1=PW-120; yy=y0+80; bh=56; mx=33
for r,op,g,j,sc in rows:
    c=SCHOOL if sc else OTHER
    d.text((bx0-20,yy+4),r,font=f(30,True),fill=INK,anchor='ra')
    w=(bx1-bx0)*g/mx; d.rectangle([bx0,yy,bx0+w,yy+bh-22],fill=c)
    d.text((bx0+w+12,yy-2),str(g),font=f(28,True),fill=INK)
    d.text((bx0,yy+bh-18),f'{op}, {g/j*100:.1f}% of {j:,} judged',font=f(20),fill=BODY)
    yy+=bh+26
d.text((26,y0+PH-80),'Four of the top five are school or charter runs,',font=f(26,True),fill=INK); d.text((26,y0+PH-44),'which can run without tracking: not seen, not proof',font=f(25),fill=BODY)
# panel B: weekday bus bunched share by hour
x0=PW+G; d.rounded_rectangle([x0,y0,W-2,y0+PH],radius=14,outline=HAIR,width=3)
d.text((x0+26,y0+20),'Share of weekday bus gaps bunched, by hour',font=f(30,True),fill=INK)
hrs=[('6',0.81),('7',2.78),('8',3.88),('9',3.32),('10',2.19),('11',1.91),('12',2.15),('1',2.42),('2',2.50),('3',4.11),('4',4.94),('5',4.94),('6',4.84),('7',2.92),('8',1.64)]
cx0=x0+40; cx1=W-40; base=y0+PH-70; ctop=y0+150; mx=4.94; n=len(hrs); bw=(cx1-cx0)/n
for k,(h,v) in enumerate(hrs):
    pm=9<=k<=12; c=PEAK if pm else HOURS; bx=cx0+k*bw
    d.rectangle([bx+5,base-(base-ctop)*v/mx,bx+bw-5,base],fill=c)
    d.text((bx+bw/2,base+10),h,font=f(24),fill=BODY,anchor='ma')
    if k in (1,10): d.text((bx+bw/2,base-(base-ctop)*v/mx-34),f'{v:.1f}%',font=f(24,True),fill=INK,anchor='ma')
d.text((cx0,base+40),'am',font=f(22),fill=BODY); d.text((cx0+7*bw,base+40),'pm',font=f(22),fill=BODY)
d.text((x0+26,y0+62),'4.9% at 4 and 5 pm against 2.8% at 7 am',font=f(27,True),fill=V[2])
im.save(A+'project/final-results.png'); print(W,H)
