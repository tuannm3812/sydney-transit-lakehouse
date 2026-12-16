"""Main slide 5 'Six terms to read the rest of this deck' (Mike, 17 Dec 2026): plain name first, the repo's term underneath,
one sentence and one example each. Wording follows docs/14_data_dictionary.md (fct_trip_outcome, fct_ghost_trip, fct_headway)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from colours import V
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'
BRONZE='#9C6430'; SILVER='#7A858F'; GOLD='#A27C10'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)

def wrap(d,text,font,width):
    out=[]; line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=width: line=t
        else: out.append(line); line=w
    out.append(line); return out

TERMS=[
 ('check_circle',V[2],'Trip we could check','judged trip',
  'A timetabled trip the feeds were watching while it was due, so we can say what happened to it.',
  'About 82% of timetabled trips'),
 ('query_stats',V[1],'Showed up, cancelled, no trace','ran, cancelled, never seen',
  'A checked trip reached its last stops, the feed said it was cancelled, or no update or position ever mentioned it.',
  'Each checked trip gets one of these'),
 ('warning',V[0],'Ghost trip','missing or vanished',
  'A checked trip that never showed up, or left the feed with stops still to go. A candidate, not proof: a tracker can fail.',
  '400 of 490,857 checked trips, 0.08%'),
 ('schedule',V[1],'Gap between buses','headway',
  'The time between two vehicles of a route at the same stop, set against the timetable\'s gap for the same two trips.',
  'Skipped where the feed gave no real time'),
 ('directions_bus',V[2],'Buses arriving together','bunching',
  'A gap shorter than a third of the timetabled gap. A bus overtaking the one ahead counts too.',
  '2.9% of bus gaps'),
 ('layers',None,'Raw, cleaned, answers','bronze, silver, gold',
  'Feed bytes kept as received, then cleaned rows per event, then the answer tables the dashboard reads.',
  'The three layers of the lakehouse'),
]
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
G=28; TW=(W-2*G)/3; TH=(H-G-4)/2
for i,(ic,col,name,term,text,eg) in enumerate(TERMS):
    x=(i%3)*(TW+G); y=(i//3)*(TH+G)
    d.rounded_rectangle([x,y,x+TW,y+TH],radius=16,outline=HAIR,width=3)
    bx,by=x+30,y+30
    if col is None:   # layers tile: three stacked layer swatches
        for j,c in enumerate((GOLD,SILVER,BRONZE)): d.rounded_rectangle([bx,by+j*28,bx+84,by+j*28+22],radius=6,fill=c)
        acc=GOLD
    else:
        d.rounded_rectangle([bx,by,bx+84,by+84],radius=16,fill=col); paste(im,ic,'white',56,bx+14,by+14); acc=col
    tx=bx+112
    d.text((tx,by-2),name,font=f(42,True),fill=INK)
    d.text((tx,by+52),term.upper(),font=f(24,True),fill=BODY)
    lines=wrap(d,text,f(31),TW-60)
    ty=by+124
    for j,l in enumerate(lines): d.text((x+30,ty+j*42),l,font=f(31),fill=BODY)
    d.line([(x+30,y+TH-78),(x+TW-30,y+TH-78)],fill=HAIR,width=2)
    d.text((x+30,y+TH-62),eg,font=f(31,True),fill=acc)
im.save(A+'project/terms.png'); print('terms.png',W,H)
