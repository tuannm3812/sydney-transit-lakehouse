"""Ask the network slide: the three eval runs on the same 30 questions, and two real answers (one answered, one declined).
Sources on main 57d37ea: docs/reports/analyst-eval-20261210.md (18 of 30, b42be3b), analyst-eval-20261210-rerun.md
(28 of 30, b8677c8), analyst-eval-20261211.md (30 of 30, 772333a); docs/15_phase4.md section 2; D-089.
Answers quoted from analyst-eval-20261211.md, q03 and q29, shortened."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from colours import V
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
FC=A+'fonts/GoogleSansCode-Regular.ttf'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'; TEAL='#2E6B66'; OCHRE='#896521'
def wrap(d,text,font,width):
    out=[]; line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=width: line=t
        else: out.append(line); line=w
    return out+[line]
W,H=1806,880; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)

# left: three runs on the same 30 questions
LW=860
d.text((0,0),'Same 30 questions, 30 Nov to 6 Dec data',font=f(32,True),fill=INK)
RUNS=[(18,'Run 1, strict','Most misses: the right row in too long a list; some: errors in our reference answers',V[0]),
      (28,'Run 2','Reference bugs fixed; the answer query returns only the rows it states',V[2]),
      (30,'Run 3','After the Codex review fixes',V[3])]
x0=0; bx=200; bw=LW-bx-110; y=80
for n,lab,why,c in RUNS:
    d.text((x0,y+6),lab,font=f(30,True),fill=INK)
    d.rounded_rectangle([bx,y,bx+bw,y+56],radius=10,fill=SOFT)
    d.rounded_rectangle([bx,y,bx+bw*n/30,y+56],radius=10,fill=c)
    d.text((bx+bw+14,y+8),f'{n}/30',font=f(34,True),fill=INK)
    for j,l in enumerate(wrap(d,why,f(26),LW-bx)[:2]): d.text((bx,y+68+j*34),l,font=f(26),fill=BODY)
    y+=180
# honesty note
y=640
d.rounded_rectangle([0,y,LW,H-4],radius=14,fill='#F6F0E3',outline=OCHRE,width=3)
paste(im,'warning',OCHRE,38,22,y+22)
d.text((72,y+20),'Tuned on these 30 questions',font=f(30,True),fill=OCHRE)
for j,l in enumerate(wrap(d,'Runs 2 and 3 fixed what run 1 exposed, so 30 of 30 is not a held-out score; a fresh question set is the honest next measure.',f(27),LW-60)):
    d.text((24,y+72+j*38),l,font=f(27),fill=INK)

# right: two real answers
RX=LW+60; RW=W-RX-4
def card(y0,h,q,a,tag,tc):
    d.rounded_rectangle([RX,y0,RX+RW,y0+h],radius=16,fill='white',outline=HAIR,width=3)
    paste(im,'person',BODY,34,RX+20,y0+20)
    yy=y0+18
    for l in wrap(d,q,f(32,True),RW-90): d.text((RX+66,yy),l,font=f(32,True),fill=INK); yy+=42
    yy+=14; d.line([(RX+20,yy),(RX+RW-20,yy)],fill=HAIR,width=2); yy+=18
    paste(im,'psychology',TEAL,34,RX+20,yy+2)
    for l in wrap(d,a,f(31),RW-90): d.text((RX+66,yy),l,font=f(31),fill=INK); yy+=42
    tw=d.textlength(tag,font=f(24,True))+32
    d.rounded_rectangle([RX+RW-20-tw,y0+h-54,RX+RW-20,y0+h-16],radius=19,fill=tc); d.text((RX+RW-20-tw+16,y0+h-50),tag,font=f(24,True),fill='white')
    return yy
yy=card(0,440,'Over the whole week, what share of judged trips actually ran?',
     'About 98.8%: 296,152 of 299,802 trips over the 7 service days. The other 3,650 were cancelled or became ghosts.',
     'Answered, one query',TEAL)
cx=RX+66; yy+=24
for chip in ('Read-only SQL','Public data only','200 rows, 20 s'):
    tw=d.textlength(chip,font=f(24))+28; d.rounded_rectangle([cx,yy,cx+tw,yy+40],radius=20,fill=SOFT,outline=HAIR,width=2); d.text((cx+14,yy+6),chip,font=f(24),fill=BODY); cx+=tw+10
card(470,H-4-470,'How many passengers rode the 333?',
     'I can\'t tell you: this data has no passenger figures. It is built from live vehicle and trip feeds; Opal tap-on data would be needed.',
     'Declined, as it should',V[1])
im.save(A+'project/analyst-eval.png'); print(W,H)
