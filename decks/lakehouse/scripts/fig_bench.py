"""Spark benchmark day vs the light worker on the same real day (R1-04, D-083).
Source: repo docs/reports/spark-benchmark-20261207.md: 2 Dec 2026 replayed on an m7i-flex.large (8 GB);
worker latency figure from R1-03 (D-064)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'; TEAL='#2E6B66'
V=['#3B528B','#21918C']  # Viridis: Spark, light worker
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
kx=0
for c,t in [(V[0],'Spark Structured Streaming, 8 GB instance'),(V[1],'Light worker, 900 MB cap')]:
    d.rounded_rectangle([kx,8,kx+40,36],radius=6,fill=c); kx+=52; d.text((kx,2),t,font=f(30),fill=BODY); kx+=d.textlength(t,font=f(30))+48
# rows: label, sub, spark value, spark bar, worker value, worker bar, max
R=[('Replay the full day','2 Dec, flat out','3.7 h',3.7*60,'47 min',47,3.7*60),
   ('Peak memory','while replaying','6.0 GB',6030,'789 MiB',827,6030),
   ('Commit latency, p95','two separate runs','8.2 to 19.4 s, replayed',19.4,'up to 26.8 s, live host',26.8,30)]
L=620; Rx=W-560; top=64; rh=206
for i,(lab,sub,sv,sb,wv,wb,mx) in enumerate(R):
    y=top+i*rh
    d.text((0,y+28),lab,font=f(38,True),fill=INK); d.text((0,y+80),sub,font=f(30),fill=BODY)
    for k,(v,bv,c) in enumerate([(sv,sb,V[0]),(wv,wb,V[1])]):
        by=y+14+k*80; bw=max(12,(Rx-L)*bv/mx)
        d.rounded_rectangle([L,by,L+bw,by+56],radius=10,fill=c)
        d.text((L+bw+18,by+8),v,font=f(38,True),fill=c)
    d.line([(0,y+rh-24),(W,y+rh-24)],fill=HAIR,width=2)
y=top+3*rh+4
d.rounded_rectangle([0,y,W-4,H-4],radius=14,fill=SOFT)
paste(im,'check_circle',TEAL,44,24,y+26)
d.text((84,y+20),'Same tables: 672 of 672 table-hours identical, against both Spark runs',font=f(36,True),fill=INK)
d.text((84,y+72),'Spark flat out only at 50 snapshots a batch; 400 and 100 were killed at 6 GiB',font=f(30),fill=BODY)
d.text((84,y+130),'Verdict: the light worker stays the production path; Spark stays an on-demand benchmark',font=f(32,True),fill=TEAL)
im.save(A+'project/bench-result.png'); print(W,H,y)
