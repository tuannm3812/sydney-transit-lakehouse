"""One normal day, unattended: what runs all day, the once-a-day chain in Sydney time, and what happens when a step fails.
Writes docs/img/daily-workflow.png (docs/17_workflow.md). Run from decks/lakehouse: python3 scripts/fig_daily.py
Sources: config/feeds.toml, docker-compose.yml, scripts/gold_nightly.sh, scripts/dashboard_publish.sh, scripts/bootstrap_vm.sh, docs/8_offload.md,
.github/workflows/dashboard-deploy.yml; build and deploy durations from STATUS.md (20 to 25 Dec 2026)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'; ARROW='#89949D'
TEAL='#2E6B66'; BLUE='#32658A'; GOLD='#A27C10'; OCHRE='#896521'; GREY='#6B7681'; RED='#B23A2E'; PLUM='#825578'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=2400,1240; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def wrap(t,font,w):
    out=[]; cur=''
    for wd in t.split():
        tr=(cur+' '+wd).strip()
        if d.textlength(tr,font=font)<=w: cur=tr
        else: out.append(cur); cur=wd
    return out+[cur]
def para(x,y,t,w,fs=26,col=INK,lh=35):
    for l in wrap(t,f(fs),w): d.text((x,y),l,font=f(fs),fill=col); y+=lh
    return y
def head(y,t,sub):
    d.text((0,y),t,font=f(34,True),fill=INK); d.text((d.textlength(t,font=f(34,True))+20,y+7),sub,font=f(26),fill=BODY)
# 1 all day
head(0,'All day','on one small AWS server in Sydney')
G=26; n=4; cw=(W-2-G*(n-1))/n; y0=60; h0=206
for i,(ic,t,c,when,txt) in enumerate([
  ('stream','Collect',TEAL,'every 15 to 60 s','Polls 11 live feeds and logs every attempt; the timetable every 6 hours'),
  ('layers','Build bronze and silver',TEAL,'every 30 s','The light worker commits new rows to Iceberg; big tables keep 14 days'),
  ('cloud','Archive raw files',BLUE,'every hour','Closed hours go to S3 and are read back before local copies are pruned'),
  ('warning','Watch',OCHRE,'every 5 minutes','Silent or empty feed, low disk or failed build: one phone alert')]):
    x=i*(cw+G); d.rounded_rectangle([x,y0,x+cw,y0+h0],radius=14,fill=SOFT); d.rectangle([x,y0+14,x+7,y0+h0-14],fill=c)
    paste(im,ic,c,38,x+28,y0+22); d.text((x+78,y0+20),t,font=f(30,True),fill=c)
    d.text((x+28,y0+68),when,font=f(26,True),fill=INK); para(x+28,y0+108,txt,cw-50,col=BODY)
# 2 once a day
y1=316; head(y1,'Once a day, one after the other','Sydney summer time; yesterday\'s service day goes live by about 12:25 pm')
G=46; n=5; cw=(W-2-G*(n-1))/n; y=y1+62; h=282
steps=[('10:30 am','Build gold','database',GOLD,'dbt on DuckDB builds yesterday\'s service day and runs every test. 15 to 18 minutes.'),
 ('straight after','Judge the day','check_circle',OCHRE,'The quality gate marks the day green or red for each mode: capture, trip match, delays.'),
 ('12:00 pm','Guard, then publish','cloud',BLUE,'Stops if the build failed. Otherwise writes the public extract, the daily brief and the map replay to S3.'),
 ('about 12:20 pm','Rebuild the site','sync',BLUE,'The server starts GitHub Actions, which builds the Evidence site from that extract. About 3 minutes.'),
 ('about 12:25 pm','Live','public',TEAL,'Cloudflare Pages serves the new day to every reader. No server of ours is in the path.')]
for i,(when,t,ic,c,txt) in enumerate(steps):
    x=i*(cw+G); d.rounded_rectangle([x,y,x+cw,y+h],radius=14,fill='white',outline=c,width=3)
    d.rounded_rectangle([x,y,x+cw,y+62],radius=14,fill=c); d.rectangle([x,y+42,x+cw,y+62],fill=c)
    d.text((x+22,y+13),when,font=f(28,True),fill='white')
    if ic=='check_circle': paste(im,ic,'white',36,x+cw-54,y+13)
    else: paste(im,ic,'white',36,x+cw-54,y+13)
    d.text((x+22,y+82),t,font=f(32,True),fill=INK); para(x+22,y+134,txt,cw-40,col=BODY)
    if i<n-1:
        ax=x+cw+4; ay=y+h/2
        d.line([(ax,ay),(ax+G-14,ay)],fill=ARROW,width=5); d.polygon([(ax+G-8,ay),(ax+G-22,ay-11),(ax+G-22,ay+11)],fill=ARROW)
yb=y+h+18
d.text((0,yb),'Also daily:',font=f(26,True),fill=INK); d.text((150,yb),'11:05 am, capture check on every feed for the last 24 hours.   12:40 pm, raw files older than 3 days pruned from the server once verified in S3.',font=f(26),fill=BODY)
# 3 when a step fails
y3=yb+76; head(y3,'When a step fails','the site keeps the last good day, and history can be rebuilt')
rows=[('A feed goes quiet','Polling carries on, every failed attempt is logged, and the phone alert repeats every 3 hours until it clears.'),
 ('The gold build fails','One alert. The guard stops the publish, so the site keeps the last good day until that day is rebuilt.'),
 ('The site rebuild does not start','GitHub\'s own schedule tries again later the same day.'),
 ('A rule turns out wrong','The raw files are the source of truth: replay the days from S3 and rebuild silver and gold.')]
yy=y3+62; rh=76
for t,txt in rows:
    d.rounded_rectangle([0,yy,W-2,yy+rh-12],radius=10,fill=SOFT); d.rectangle([0,yy+8,7,yy+rh-20],fill=RED)
    d.text((28,yy+15),t,font=f(27,True),fill=INK); d.text((480,yy+16),txt,font=f(26),fill=BODY); yy+=rh
print(W,H,'content ends',yy)
out=os.path.join(ROOT,'..','..','docs','img','daily-workflow.png'); im.crop((0,0,W,int(yy))).save(out)
