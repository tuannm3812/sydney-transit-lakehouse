"""Phase 3 first real results (R3-01, interim): ghost trips and bunching on Sun 22 and Mon 23 Nov 2026.
Source: docs/reports/phase3-realdays-20261124.md refreshed for D-048/D-052 (PR 39 head cff027a, report at 8ae76fa); ghosts D-053 and bunching D-054 on PR 42 head 39fc8e2 (report at 099131a)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; TEAL='#2E6B66'; RED='#B23A2E'; SOFT='#F4F5F6'
V=['#3B528B','#21918C','#5EC962']
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
# key row on top
kx=0
for c,t in [(V[0],'Busways North West routes'),(V[1],'3 to 7 pm'),('#9FD8C9','Other hours')]:
    d.rounded_rectangle([kx,6,kx+40,30],radius=6,fill=c); kx+=52; d.text((kx,2),t,font=f(26),fill=BODY); kx+=d.textlength(t,font=f(26))+40
TOP=52; G=22; TW=(W-2*G)/3; TH=196
def tile(i,ic,title,big,sub,col):
    x=i*(TW+G); d.rounded_rectangle([x,TOP,x+TW,TOP+TH],radius=14,outline=HAIR,width=3)
    d.rounded_rectangle([x+22,TOP+22,x+74,TOP+74],radius=12,fill=col); paste(im,ic,'white',36,x+30,TOP+30)
    d.text((x+90,TOP+30),title,font=f(30,True),fill=INK)
    d.text((x+24,TOP+90),big,font=f(66,True),fill=col)
    d.text((x+24,TOP+160),sub,font=f(25),fill=BODY)
tile(0,'directions_bus','Never appeared, Mon 23 Nov','0.45%','166 of 37,248 judged trips',V[0])
tile(1,'groups','One operator','161 of 166','all Busways North West',V[0])
tile(2,'check_circle','Hand-check, 40 trips','0 lost','no trip dropped by the pipeline',TEAL)
# panel A: missing share by route, Monday
y0=TOP+TH+G; PW=(W-G)*0.44; PH=H-4-y0
d.rounded_rectangle([0,y0,PW,y0+PH],radius=14,outline=HAIR,width=3)
d.text((26,y0+20),'Share of judged trips missing, Mon 23 Nov',font=f(30,True),fill=INK)
rows=[('293',23,25),('292',66,98),('523',23,43),('524',23,46),('513',15,30)]
bx0=130; bx1=PW-150; yy=y0+86; bh=50
for r,m,j in rows:
    v=m/j; d.text((bx0-20,yy+8),r,font=f(30,True),fill=INK,anchor='ra')
    d.rectangle([bx0,yy,bx1,yy+bh],fill=SOFT); d.rectangle([bx0,yy,bx0+(bx1-bx0)*v,yy+bh],fill=V[0])
    d.text((bx0+(bx1-bx0)*v+12,yy+4),f'{round(v*100)}%',font=f(28,True),fill=V[0]); d.text((bx0+(bx1-bx0)*v+12,yy+34),f'{m} of {j}',font=f(19),fill=BODY)
    yy+=bh+22
d.line([(bx0,yy),(bx1,yy)],fill=HAIR,width=2)
d.text((bx0-20,yy+12),'All',font=f(30,True),fill=INK,anchor='ra'); d.rectangle([bx0,yy+16,bx0+max(4,(bx1-bx0)*0.0045),yy+50],fill=BODY)
d.text((bx0+16,yy+16),'0.45% across all routes',font=f(26,True),fill=BODY)
d.text((26,y0+PH-80),'Sunday 22 Nov: only 3 trips missing',font=f(27,True),fill=INK); d.text((26,y0+PH-44),'network-wide, so one day is not a pattern',font=f(25),fill=BODY)
# panel B: bunches by starting hour, Monday
x0=PW+G; d.rounded_rectangle([x0,y0,W-2,y0+PH],radius=14,outline=HAIR,width=3)
d.text((x0+26,y0+20),'Share of bus gaps bunched, by hour, Mon 23 Nov',font=f(30,True),fill=INK)
hrs=[('6',0.9),('7',2.8),('8',3.9),('9',3.2),('10',1.8),('11',1.3),('12',1.6),('1',1.8),('2',1.6),('3',3.2),('4',4.3),('5',4.2),('6',3.5),('7',1.5),('8',1.1)]
cx0=x0+40; cx1=W-40; base=y0+PH-70; ctop=y0+150; mx=4.3; n=len(hrs); bw=(cx1-cx0)/n
for k,(h,v) in enumerate(hrs):
    pm=9<=k<=12; c=V[1] if pm else '#9FD8C9'; bx=cx0+k*bw
    d.rectangle([bx+5,base-(base-ctop)*v/mx,bx+bw-5,base],fill=c)
    d.text((bx+bw/2,base+10),h,font=f(24),fill=BODY,anchor='ma')
    if k in (2,10): d.text((bx+bw/2,base-(base-ctop)*v/mx-34),f'{v}%',font=f(24,True),fill=INK,anchor='ma')
d.text((cx0,base+40),'am',font=f(22),fill=BODY); d.text((cx0+7*bw,base+40),'pm',font=f(22),fill=BODY)
d.text((x0+26,y0+62),'1,003 of 2,274 bunches start 3 to 7 pm',font=f(27,True),fill=V[1])
im.save(A+'project/phase3-first.png'); print(W,H)
