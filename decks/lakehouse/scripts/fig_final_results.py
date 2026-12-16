"""Final results as shares (R4-01, Final 14 Dec 2026): ghost and bunching rates over the 11 clean service days 30 Nov to 10 Dec 2026.
Source: docs/reports/final-report-20261214.md (R4-01, commit 4d0f0e9; public extract at f5163d0, published 13 Dec 19:55 UTC after
the D-094 rebuild). Bunching by hour is the weekday bus table, 29 Nov to 12 Dec (R4-01 Limits). Mike, 16 Dec: lead with percentages."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from colours import V, MODE, mode_badge
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; TEAL='#2E6B66'; SOFT='#F4F5F6'; RED='#B23A2E'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def mix(a,b,t):
    a=[int(a[i:i+2],16) for i in (1,3,5)]; b=[int(b[i:i+2],16) for i in (1,3,5)]; return '#'+''.join(f'{round(x+(y-x)*t):02X}' for x,y in zip(a,b))
def vir(t):  # Viridis from light (low) to dark (high), skipping the pale yellow end
    stops=[V[3],V[2],V[1],V[0]]; t=max(0,min(1,t))*(len(stops)-1); i=min(int(t),len(stops)-2); return mix(stops[i],stops[i+1],t-i)
# key row on top
kx=0
d.text((kx,2),'Share of weekday bus gaps bunched:',font=f(26),fill=BODY); kx+=d.textlength('Share of weekday bus gaps bunched:',font=f(26))+16
for k in range(8): d.rectangle([kx+k*30,8,kx+k*30+30,30],fill=vir(k/7))
kx+=240+12; d.text((kx,2),'low to high',font=f(26),fill=BODY)
TOP=52; G=22; TW=(W-2*G)/3; TH=196
def tile(i,ic,title,big,unit,sub,col):
    x=i*(TW+G); d.rounded_rectangle([x,TOP,x+TW,TOP+TH],radius=14,outline=HAIR,width=3)
    d.rounded_rectangle([x+22,TOP+22,x+74,TOP+74],radius=12,fill=col); paste(im,ic,'white',36,x+30,TOP+30)
    d.text((x+90,TOP+30),title,font=f(30,True),fill=INK)
    d.text((x+24,TOP+86),big,font=f(70,True),fill=col); w=d.textlength(big,font=f(70,True))
    d.text((x+24+w+12,TOP+116),unit,font=f(28,True),fill=col)
    d.text((x+24,TOP+162),sub,font=f(25),fill=BODY)
tile(0,'check_circle','Trips we could judge','82%','of scheduled','490,857 of 595,660 trips, 11 days',TEAL)
tile(1,'directions_bus','Ghost trips','0.08%','of judged','about 1 in 1,200: 400 trips',V[1])
tile(2,'groups','Bus gaps bunched','2.9%','of bus gaps','27,076 bunching events',V[0])
# panel A: ghost rate, by mode and by route, on one log-free linear scale per block
y0=TOP+TH+G; PW=(W-G)*0.47; PH=H-4-y0
d.rounded_rectangle([0,y0,PW,y0+PH],radius=14,outline=HAIR,width=3)
d.text((26,y0+18),'Ghost rate: low by mode, high on a few routes',font=f(30,True),fill=INK)
# modes as a compact row of badges
modes=[('Bus','0.09%'),('Trains','0.04%'),('Light rail','0.03%'),('Metro','0%'),('Ferries','0%')]
mx=26; my=y0+70; cw=(PW-52)/5
for m,v in modes:
    mode_badge(im,m,mx,my,44); d.text((mx+54,my+2),v,font=f(28,True),fill=INK); d.text((mx+54,my+36),m,font=f(20),fill=BODY); mx+=cw
d.line([(26,my+76),(PW-26,my+76)],fill=HAIR,width=2)
rows=[('10T1','North Sydney Bus Charter',33,454),('26T1','Near or Far Bus and Coach',23,326),('10T1','CDC Charter',10,178),('10F3','CDC Charter',16,500),('350','Transdev John Holland',28,2509)]
bx0=140; bx1=PW-110; yy=my+100; bh=34; smax=10.5
X=lambda s: bx0+(bx1-bx0)*s/smax
for r,op,g,j in rows:
    s=g/j*100; c=V[1] if r!='350' else '#9FB4C8'
    d.text((bx0-18,yy-2),r,font=f(30,True),fill=INK,anchor='ra')
    d.rounded_rectangle([bx0,yy,X(s),yy+bh],radius=6,fill=c)
    d.text((X(s)+12,yy-2),f'{s:.1f}%',font=f(28,True),fill=INK); tw=d.textlength(f'{s:.1f}%',font=f(28,True))
    d.text((X(s)+22+tw,yy+3),f'{s/0.0815:.0f}x the network',font=f(22),fill=BODY)
    d.text((bx0,yy+bh+4),f'{op}: {g} of {j:,}',font=f(20),fill=BODY)
    yy+=bh+44
d.text((26,y0+PH-78),'School and charter runs (T1, F3) can run untracked:',font=f(25,True),fill=INK)
d.text((26,y0+PH-44),'not seen in the feed is not proof the bus did not run',font=f(25),fill=BODY)
# panel B: bunching share by hour, bars coloured by value, with the two peaks named
x0=PW+G; d.rounded_rectangle([x0,y0,W-2,y0+PH],radius=14,outline=HAIR,width=3)
d.text((x0+26,y0+18),'Share of weekday bus gaps bunched, by hour',font=f(30,True),fill=INK)
hrs=[('6',0.81),('7',2.78),('8',3.88),('9',3.32),('10',2.19),('11',1.91),('12',2.15),('1',2.42),('2',2.50),('3',4.11),('4',4.94),('5',4.94),('6',4.84),('7',2.92),('8',1.64)]
cx0=x0+40; cx1=W-40; base=y0+PH-70; ctop=y0+190; mxv=4.94; n=len(hrs); bw=(cx1-cx0)/n
for lab,a,b,c in [('Morning peak',1,3,V[2]),('Afternoon peak',9,12,V[0])]:
    xa=cx0+a*bw; xb=cx0+(b+1)*bw; d.rounded_rectangle([xa,ctop-104,xb,base],radius=10,fill='#F1F4F7')
    d.text(((xa+xb)/2,ctop-96),lab,font=f(23,True),fill=c,anchor='ma')
for k,(h,v) in enumerate(hrs):
    bx=cx0+k*bw; c=vir((v-0.8)/(mxv-0.8))
    d.rounded_rectangle([bx+6,base-(base-ctop)*v/mxv,bx+bw-6,base],radius=5,fill=c)
    d.text((bx+bw/2,base+10),h,font=f(24),fill=BODY,anchor='ma')
    if k in (2,10,11): d.text((bx+bw/2,base-(base-ctop)*v/mxv-32),f'{v:.1f}%',font=f(22,True),fill=INK,anchor='ma')
d.text((cx0,base+40),'am',font=f(22),fill=BODY); d.text((cx0+7*bw,base+40),'pm',font=f(22),fill=BODY)
d.text((x0+26,y0+58),'Afternoons bunch most: 4.9% at 4 and 5 pm, 3.9% at 8 am',font=f(25,True),fill=V[0])
im.save(A+'project/final-results.png'); print(W,H)
