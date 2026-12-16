"""Appendix glossary (Mike, 17 Dec 2026): every term the deck uses, plain words first. Wording follows docs/14_data_dictionary.md."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
def wrap(d,text,font,width):
    out=[]; line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=width: line=t
        else: out.append(line); line=w
    out.append(line); return out
G=[('The feeds',[
 ('Trip update','Each trip\'s expected stop times, and any cancellation'),
 ('Vehicle position','Where each vehicle is, every 15 to 30 s'),
 ('Service alert','TfNSW\'s own notice of a disruption'),
 ('Poll','One request to a feed; 60,000 a day per key'),
 ('Capture rate','Share of planned polls that worked, from the poll log')]),
 ('Judging a trip',[
 ('Service day','The timetable\'s day; after midnight counts as the day before'),
 ('Checked trip (judged)','Due while the feeds were watching'),
 ('Not judged','Capture missed it, its feed froze, or no realtime'),
 ('Showed up, cancelled, no trace','Ran, cancelled, never seen: one per checked trip'),
 ('Ghost trip','Missing (never showed up) or vanished (left early)'),
 ('Measured time','A real arrival time; trains sent as 0 min late are not')]),
 ('Gaps and build',[
 ('Gap between buses (headway)','Time between two vehicles at one stop'),
 ('Buses arriving together (bunching)','Gap under a third of the timetabled gap'),
 ('Raw, cleaned, answers','Bronze, silver and gold layers'),
 ('Phase gate','Pass mark set before a phase; the next waits for it')])]
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
CW=(W-2*48)/3
for ci,(gname,rows) in enumerate(G):
    x=ci*(CW+48); y=0
    d.text((x,y),gname.upper(),font=f(28,True),fill=BODY); y+=46
    d.line([(x,y),(x+CW,y)],fill=INK,width=3); y+=18
    for term,text in rows:
        d.text((x,y),term,font=f(36,True),fill=INK); y+=48
        for l in wrap(d,text,f(31),CW): d.text((x,y),l,font=f(31),fill=BODY); y+=40
        y+=18; d.line([(x,y),(x+CW,y)],fill=HAIR,width=2); y+=24
    print(gname,y)
im.save(A+'project/glossary.png'); print('glossary.png',W,H)
