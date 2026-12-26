"""Detailed plan per later phase: parts as columns, each task with what it involves, and the gate. Drafted from the
project plan (§Architecture and stack, §Data model and DQ, §Phased plan, §Portfolio deliverables) and repo D-015, D-018, D-020."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
LAYER={'Bronze':'#9C6430','Silver':'#7A858F','Gold models':'#A27C10'}   # medallion layers keep their metal colours
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'; BLUE='#32658A'; GREY='#6B7681'; OCHRE='#896521'; TEAL='#2E6B66'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
def wrap(d,text,font,width):
    out=[]; line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=width: line=t
        else: out.append(line); line=w
    return out+[line]
PLANS={
'phase1-plan.png':('Live since 29 Nov with S3 history from 17 Nov; gate passed 29 Nov',BLUE,[
  ('Host','dns',[('Worker fits the small host','Docker with a 900 MB cap: realtime about 530 MB, timetable about 737 MB',1),('Rehearsed on the server','One real S3 hour on 23 Nov: peak 411 MB of a 700 MB cap',1),('Live after the gate','29 Nov, after replaying S3 history from 17 Nov',1)]),
  ('Benchmark','stream',[('Redpanda, on demand','One day, about 3 Dec, outside the Phase 1 gate'),('Spark Streaming, same feeds','Needs 8 to 16 GB while it runs, so it is not always on'),('Compare the two paths','Latency, cost and ops load against the light worker (D-023)')]),
  ('Bronze','database',[('bronze.snapshot','One row per raw file, for lineage and latency (D-027)',1),('Compaction, expiry','Small files merged per closed hour, rows unchanged (D-032)',1)]),
  ('Silver','layers',[('vehicle_position','Change-only against the previous snapshot (D-027)',1),('stop_prediction','Stored relative to the trip delay: 55% of rows at peak (D-028)',1),('alert','Type 2 history, TfNSW field repaired (D-030)',1),('timetable','Versions share stop patterns (D-029)',1)])],
  'Passed 29 Nov: 672 of 672 table-hours identical; replay peak 562 MB of a 650 MB cap'),
'phase2-plan.png':('Nightly gold for every mode; gate passed 7 Dec over 30 Nov to 6 Dec (R2-02)',BLUE,[
  ('Gold models','hub',[('fct_stop_arrival','Last prediction before the stop dropped; the bus a median 48 m away',1),('fct_headway','Gap between consecutive vehicles, with a bunching flag',1),('fct_trip_outcome','Ran, partial, cancelled or never seen; ghosts only where the operator has realtime',1),('mart_route_reliability','On-time share and delay by route, day and hour; excess wait to come',1)]),
  ('Quality tests','check_circle',[('Referential integrity','99.7% of bus trips match the day\'s timetable, bar 95%',1),('Plausibility, delay sanity','Positions inside NSW; 99.9% of delays within -30 to +180 min',1),('Train timetable check','Judged on unaltered runs: 242 of 244 timed train rows were altered runs',1),('Volume','Rows within 3 standard deviations of the same hour over 4 weeks',0)]),
  ('Publish','public',[('dq_results table','Every model and test result from each build',1),('Public quality page','Live with every build check; capture and freshness still to add',0),('Nightly build','Gold for the previous day, one service day at a time, then the gate check',1)])],
  'Passed 7 Dec: 7 green days in a row, 30 Nov to 6 Dec, 5 modes checked every day'),
'phase3-plan.png':('Gate passed 9 Dec on 20 ghost trips from 27 and 28 Nov (R3-02)',BLUE,[
  ('Ghost trips','directions_bus',[('Ghost-trip tracker','0.45% of judged trips missing on Mon 23 Nov (R3-01)',1),('Gate hand-check','20 of 20 held against the raw snapshots; 0 lost by the pipeline',1),('What it caught','First run: trains still listed read as vanished; buses in a frozen feed. Fixed',1),('Cancelled trains','No longer read as ghosts: 4 false flags fixed (I-35)',1)]),
  ('Bunching radar','analytics',[('Headway view','Actual against scheduled headways from fct_headway',1),('Bunching hot spots','2,274 bus bunches on Mon 23 Nov, peak 3 to 7 pm',1)]),
  ('Map replay','location_on',[('Replay a service day','48 Sydney hours, positions every 30 s',1)]),
  ('Serving','dashboard',[('Public dashboard','Live 10 Dec at sydney-transit-lakehouse.pages.dev, rebuilt daily',1),('Portfolio link','Flagship card on the portfolio site')])],
  'Passed 9 Dec: 20 of 20 hand-checked ghost trips held, none a pipeline miss'),
'phase4-plan.png':('Launch-ready 19 Dec; status at 26 Dec',BLUE,[
  ('Ops','dns',[('Disk headroom','14 days of silver kept on the host since 11 Dec (D-090)',1),('Weekday peak latency','Mon 14 Dec, 7 to 10 am: slowest p95 at most 34.9 s to the committed row',1),('Live gate','Passed 19 Dec; 13 green days in a row, 12 to 24 Dec',1),('Alerts and crons','Checked 19 Dec; a failed nightly build now alerts (D-101)',1)]),
  ('Analyst','psychology',[('Ask the network, CLI','Claude writes read-only DuckDB SQL over the public extract',1),('30-question eval','Graded by execution match on the 30 Nov to 6 Dec week',1),('Eval on real data','18, then 28, then 30 of 30 after fixes; tuned on these questions',1),('CLI only','No public endpoint at launch (D-089)',1)]),
  ('Dashboard','dashboard',[('Live, rebuilt daily','Cloudflare Pages since 10 Dec',1),('Redesign, daily brief','New design and a /brief page written each day (D-091)',1),('Read-through fixes','404 page, phone table hint, story menu, hour labels',1),('Links','Repo, final report and data dictionary on About',1)]),
  ('Launch','newspaper',[('README rewrite','Live link, architecture, results in five lines, cost',1),('Final report R4-01','Final 14 Dec: 400 ghosts in 490,857 judged trips',1),('Decks final edition','19 Dec, from the R4-01 numbers; poster still to do',1),('Portfolio card text','Ready to paste 19 Dec, with the live gate line',1)])],
  'Dashboard, README, report and portfolio card tell one story; 30 days of disk on launch day')}
for name,(weeks,cc,parts,gate) in PLANS.items():
    c=cc
    W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
    p1=name in ('phase1-plan.png','phase2-plan.png','phase3-plan.png','phase4-plan.png'); bl=('Passed' if name in ('phase1-plan.png','phase2-plan.png','phase3-plan.png') else 'Launch-ready') if p1 else 'Planned'; bw=d.textlength(bl,font=f(27,True))+48
    d.rounded_rectangle([0,4,bw,44],radius=20,fill='white',outline=c,width=3); d.text((24,8),bl,font=f(27,True),fill=c)
    if p1:
        lx=bw+22; d.text((lx,8),weeks+'.',font=f(29),fill=BODY); lx+=d.textlength(weeks+'.',font=f(29))+30
        paste(im,'check_box',TEAL,30,lx-4,8); d.text((lx+32,8),'Built and tested',font=f(29),fill=BODY); lx+=32+d.textlength('Built and tested',font=f(29))+30
        d.rounded_rectangle([lx,12,lx+22,34],radius=5,outline=BLUE,width=3); d.text((lx+32,8),'Still to do',font=f(29),fill=BODY)
    else: d.text((bw+22,8),weeks+'; drafted from the plan.  Blue: next phase.  Grey: later phase.  Bronze, silver, gold: lakehouse layers',font=f(29),fill=BODY)
    mt=max(len(p[2]) for p in parts); TS,DS,LH={2:(40,34,44),3:(36,30,40)}.get(mt if len(parts)>2 else min(mt,3),(31,27,36))
    n=len(parts); gap=24; cw=(W-4-gap*(n-1))/n; top=66; GB=H-4-104
    for i,(pt,ic,tasks) in enumerate(parts):
        x0=i*(cw+gap); c=LAYER.get(pt,cc)
        d.rounded_rectangle([x0,top,x0+cw,GB-20],radius=14,fill='white',outline=HAIR,width=3)
        d.rounded_rectangle([x0,top,x0+cw,top+70],radius=14,fill=c); d.rectangle([x0,top+44,x0+cw,top+70],fill=c)
        paste(im,ic,'white',40,x0+18,top+15); d.text((x0+70,top+15),pt,font=f(33,True),fill='white')
        y=top+90; th=(GB-20-y-14)/max(mt,2)
        for tk in tasks:
            t,det=tk[0],tk[1]; dn=len(tk)>2 and tk[2]
            if dn: paste(im,'check_box',TEAL,32,x0+12,y+2+(TS-31)//2)
            else: d.rounded_rectangle([x0+18,y+8+(TS-31)//2,x0+38,y+28+(TS-31)//2],radius=5,outline=BLUE if p1 else c,width=3)
            d.text((x0+52,y),t,font=f(TS,True),fill=INK)
            for j,l in enumerate(wrap(d,det,f(DS),cw-72)[:3]): d.text((x0+52,y+TS+14+j*LH),l,font=f(DS),fill=BODY)
            y+=th
    d.rounded_rectangle([0,GB,W-4,H-4],radius=14,fill=SOFT)
    c=cc
    d.polygon([(40,GB+52-20),(60,GB+52),(40,GB+52+20),(20,GB+52)],fill=c)
    d.text((80,GB+32),'Gate',font=f(33,True),fill=INK); d.text((80+d.textlength('Gate',font=f(33,True))+24,GB+33),gate,font=f(33),fill=INK)
    im.save(A+'project/'+name); print(name)
