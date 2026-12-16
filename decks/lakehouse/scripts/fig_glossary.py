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
 ('Trip update','TfNSW\'s live feed of each trip\'s expected times, stop by stop, and whether it is cancelled.'),
 ('Vehicle position','TfNSW\'s live feed of where each vehicle is, polled every 15 to 30 seconds.'),
 ('Service alert','TfNSW\'s own notices of disruptions, such as a line ending early.'),
 ('Poll and quota','One request to a feed; TfNSW allows 60,000 a day per key.'),
 ('Capture rate','Share of planned polls that came back with data, from the poll log.')]),
 ('Judging a trip',[
 ('Service day','The timetable\'s day: a trip after midnight still belongs to the day before.'),
 ('Checked trip (judged)','A timetabled trip the feeds were watching while it was due.'),
 ('Not judged','Capture did not cover the trip, its feed was frozen or empty, or its operator publishes no realtime.'),
 ('Showed up, cancelled, no trace','Ran, cancelled or never seen: the outcome of each checked trip.'),
 ('Ghost trip','A checked trip that never showed up (missing) or left the feed early (vanished).'),
 ('Measured time','A real arrival time; Sydney Trains sends most trains as 0 min late, which is not counted.')]),
 ('Gaps and build',[
 ('Gap between buses (headway)','Time between two vehicles of a route at one stop, against the timetable\'s gap.'),
 ('Buses arriving together (bunching)','A gap under a third of the timetabled gap; an overtake counts.'),
 ('Raw, cleaned, answers','Bronze, silver and gold: the three layers of the lakehouse.'),
 ('Phase gate','A pass mark set before a phase starts; the next phase waits until it passes.')])]
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
CW=(W-2*48)/3
for ci,(gname,rows) in enumerate(G):
    x=ci*(CW+48); y=0
    d.text((x,y),gname.upper(),font=f(28,True),fill=BODY); y+=46
    d.line([(x,y),(x+CW,y)],fill=INK,width=3); y+=18
    for term,text in rows:
        d.text((x,y),term,font=f(32,True),fill=INK); y+=42
        for l in wrap(d,text,f(28),CW): d.text((x,y),l,font=f(28),fill=BODY); y+=36
        y+=10; d.line([(x,y),(x+CW,y)],fill=HAIR,width=2); y+=16
    print(gname,y)
im.save(A+'project/glossary.png'); print('glossary.png',W,H)
