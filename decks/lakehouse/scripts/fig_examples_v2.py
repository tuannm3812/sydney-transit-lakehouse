"""Worked examples, version 2 (Mike, 26 Nov: add maps; strip too tall; Marey chart hard to read).
Ghost (route 292): route map, a shorter strip of every trip, trips by outcome, when the tracked trips ran.
Bunching (route 309): route map coloured by share of gaps bunched at each stop (whole Monday), minutes between the
two buses at each stop (timetable says 20), and the buses arriving at Redfern.
Data in scripts/data/: gold export on PR 42 (D-051, D-053, D-054, gold 099131a) and the 23 Nov timetable
(stops and shapes, fetched 21 Nov 23:38 UTC), all from the 'Run Phase 3 on 2 real days' thread. No basemap."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import csv, math
from collections import Counter
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'; DATA=ROOT+'/scripts/data/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'; NEU='#B9C0C7'
V=['#440154','#3B528B','#21918C','#5EC962','#FDE725']
W,H=1806,1000; G=22
def key(d,items,y=6,x=0):
    for c,t in items:
        d.rounded_rectangle([x,y,x+40,y+24],radius=6,fill=c); x+=52; d.text((x,y-4),t,font=f(26),fill=BODY); x+=d.textlength(t,font=f(26))+40
    return x
def panel(d,x0,y0,x1,y1,title):
    d.rounded_rectangle([x0,y0,x1,y1],radius=14,outline=HAIR,width=3); d.text((x0+26,y0+20),title,font=f(30,True),fill=INK)
mins=lambda s: int(s[:2])*60+int(s[3:5])+(int(s[6:8])/60 if len(s)>5 else 0)
def ampm(m):
    h=int(m//60)%24; return f"{h%12 or 12}:{int(m%60):02d} {'am' if h<12 else 'pm'}"
STOPS=list(csv.DictReader(open(DATA+'route_stops.csv'))); SHP=list(csv.DictReader(open(DATA+'route_shapes.csv')))
def shape(trip): return [(float(r['shape_pt_lat']),float(r['shape_pt_lon'])) for r in sorted((r for r in SHP if r['trip_id']==trip),key=lambda r:int(r['shape_pt_sequence']))]
def stops(trip): return sorted((r for r in STOPS if r['trip_id']==trip),key=lambda r:int(r['stop_sequence']))
def projector(pts,x0,y0,x1,y1):
    la=[p[0] for p in pts]; lo=[p[1] for p in pts]; k=math.cos(math.radians(sum(la)/len(la)))
    w=(max(lo)-min(lo))*k; h=max(la)-min(la); s=min((x1-x0)/w,(y1-y0)/h)
    cx=(x0+x1)/2-(min(lo)+max(lo))/2*k*s; cy=(y0+y1)/2+(min(la)+max(la))/2*s
    return (lambda lat,lon:(cx+lon*k*s, cy-lat*s)), s
def scalebar(d,P,s,x,y,km):
    px=km/111.32*s*1.0  # degrees of latitude per km times scale; projector keeps 1 deg lat = s px
    d.line([(x,y),(x+px,y)],fill=INK,width=4); d.line([(x,y-8),(x,y+8)],fill=INK,width=3); d.line([(x+px,y-8),(x+px,y+8)],fill=INK,width=3)
    d.text((x+px+12,y-16),f'{km} km',font=f(24),fill=BODY)
def north(d,x,y):
    d.polygon([(x,y-30),(x-14,y+8),(x,y),(x+14,y+8)],fill=INK); d.text((x,y+14),'N',font=f(24,True),fill=INK,anchor='ma')
def label(d,x,y,t,side='r',bold=False,dy=0):
    fn=f(25,bold); y+=dy
    if side=='r': d.text((x+16,y-15),t,font=fn,fill=INK)
    else: d.text((x-16,y-15),t,font=fn,fill=INK,anchor='ra')
def halo(d,x,y,t,side='r',dy=0):
    fn=f(25,True); y+=dy; tw=d.textlength(t,font=fn); tx=x+16 if side=='r' else x-16-tw
    d.rounded_rectangle([tx-6,y-17,tx+tw+6,y+15],radius=6,fill='white'); d.text((tx,y-15),t,font=fn,fill=INK)
def kmbar(d,P,st,x,y,km):
    a=st[0]; la,lo_=float(a['lat']),float(a['lon']); x0,_=P(la,lo_); x1,_=P(la,lo_+km/(111.32*math.cos(math.radians(la))))
    L=x1-x0; d.rectangle([x-8,y-30,x+L+80,y+14],fill='white')
    d.line([(x,y),(x+L,y)],fill=INK,width=4); d.line([(x,y-8),(x,y+8)],fill=INK,width=3); d.line([(x+L,y-8),(x+L,y+8)],fill=INK,width=3); d.text((x+L+12,y-16),f'{km} km',font=f(24),fill=BODY)
def vir(t):  # Viridis 0..1 via 5 anchors
    t=max(0,min(1,t)); c=[tuple(int(h[i:i+2],16) for i in (1,3,5)) for h in V]; i=min(3,int(t*4)); u=t*4-i
    return tuple(int(c[i][j]+(c[i+1][j]-c[i][j])*u) for j in range(3))


import os, subprocess
TILES=DATA+'tiles/'
def _world(lat,lon,z):
    n=256*2**z; r=math.radians(lat)
    return (lon+180)/360*n, (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n
def _tile(z,x,y):
    fn=f'{TILES}{z}_{x}_{y}.png'
    if not os.path.exists(fn):   # OpenStreetMap standard tiles, cached once (tile usage policy: light use, attribution)
        subprocess.run(['curl','-s','-f','-A','lakehouse-deck-figures/1.0 (static slide maps)','-o',fn,f'https://tile.openstreetmap.org/{z}/{x}/{y}.png'],check=True)
    return Image.open(fn).convert('RGB')
def basemap(pts,w,h,pad=60,zmax=16):
    for z in range(zmax,8,-1):
        xs,ys=zip(*[_world(a,b,z) for a,b in pts])
        if max(xs)-min(xs)<=w-2*pad and max(ys)-min(ys)<=h-2*pad: break
    ox=(min(xs)+max(xs))/2-w/2; oy=(min(ys)+max(ys))/2-h/2
    img=Image.new('RGB',(w,h),'white')
    for tx in range(int(ox//256),int((ox+w)//256)+1):
        for ty in range(int(oy//256),int((oy+h)//256)+1):
            img.paste(_tile(z,tx,ty),(int(tx*256-ox),int(ty*256-oy)))
    g=img.convert('L').convert('RGB'); img=Image.blend(g,Image.new('RGB',(w,h),'white'),0.55)   # light grey, simple
    return img,(lambda lat,lon:(_world(lat,lon,z)[0]-ox,_world(lat,lon,z)[1]-oy)),z
def attribution(d,x1,y1):
    t='© OpenStreetMap contributors'; fn=f(20); tw=d.textlength(t,font=fn)
    d.rectangle([x1-tw-16,y1-30,x1,y1],fill='white'); d.text((x1-tw-8,y1-27),t,font=fn,fill=BODY)
def mapscale(d,P,x,y,km):
    # pixel length of km at the map's latitude from two projected points
    pass

def ghost():
    rows=list(csv.DictReader(open(DATA+'ghost_route292_20261123.csv')))
    im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
    col={'ran':V[2],'never_seen':V[0],'not_judged':NEU}
    kx=key(d,[(V[2],'Ran (seen in the feed)'),(V[0],'Never appeared'),(NEU,'Not judged (capture gap)')])
    d.line([(kx,18),(kx+40,18)],fill=V[1],width=8); d.text((kx+52,2),'Route 292',font=f(26),fill=BODY)
    top=52; MW=600
    # map
    panel(d,0,top,MW,H-4,'Where route 292 runs')
    s0=shape('2744637'); s1=shape('2227067'); mx0,my0,mw,mh=4,top+70,MW-8,H-4-top-74
    bm,Pm,z=basemap(s0+s1,mw,mh,pad=70); mk=Image.new('L',bm.size,0); ImageDraw.Draw(mk).rounded_rectangle([0,0,bm.size[0]-1,bm.size[1]-1],radius=12,fill=255); im.paste(bm,(mx0,my0),mk); P=lambda a,b:(Pm(a,b)[0]+mx0,Pm(a,b)[1]+my0)
    d.rounded_rectangle([0,top,MW,H-4],radius=14,outline=HAIR,width=3)
    d.line([P(*p) for p in s1],fill='#9DB1D6',width=6,joint='curve'); d.line([P(*p) for p in s0],fill=V[1],width=8,joint='curve')
    st=stops('2744637')
    for r in st:
        x,y=P(float(r['lat']),float(r['lon'])); d.ellipse([x-6,y-6,x+6,y+6],fill='white',outline=V[1],width=3)
    for seq,name,side,dy in [(1,'City, Sussex St','l',0),(4,'Lane Cove','l',22),(8,'West Chatswood','r',-26),(20,'Macquarie Park','r',8),(33,'Macquarie Centre','r',-30),(42,'Marsfield','r',-20)]:
        r=st[seq-1]; x,y=P(float(r['lat']),float(r['lon'])); d.ellipse([x-10,y-10,x+10,y+10],fill=V[1]); halo(d,x,y,name,side,dy)
    north(d,MW-50,top+120); kmbar(d,P,st,26,H-40,2); attribution(d,MW-6,H-8)
    # strip
    x0p=MW+G; ph=430; panel(d,x0p,top,W-2,top+ph,'Every timetabled trip, Monday 23 Nov')
    x0,x1=x0p+200,W-60; t0,t1=4*60,24*60; px=lambda m:x0+(x1-x0)*(m-t0)/(t1-t0)
    lanes=[('1','To City'),('0','To Marsfield')]; ly=[top+92,top+232]; lh=120
    for (dr,a),y in zip(lanes,ly):
        d.rectangle([x0,y,x1,y+lh],fill=SOFT); d.text((x0-20,y+lh/2-16),a,font=f(29,True),fill=INK,anchor='ra')
        for r in rows:
            if r['direction_id']==dr:
                x=px(mins(r['start_local'])); d.rounded_rectangle([x-4,y+10,x+4,y+lh-10],radius=3,fill=col[r['outcome']])
    base=ly[1]+lh+14
    for h in range(4,25,4):
        x=px(h*60); lab={12:'noon',24:'midnight'}.get(h,f"{h%12} {'am' if h<12 else 'pm'}")
        d.line([(x,base-6),(x,base+2)],fill=BODY,width=2); d.text((x,base+8),lab,font=f(23),fill=BODY,anchor='ma')
    # bottom: outcomes and when trips ran
    y0=top+ph+G; panel(d,x0p,y0,W-2,H-4,'What the feed showed that day')
    c=Counter((r['direction_id'],r['outcome']) for r in rows); tot=max(sum(c[(dr,o)] for o in col) for dr in '01')
    bx0=x0+0; bx1=x0p+620; yy=y0+92
    for dr,lab in lanes:
        d.text((bx0-20,yy+12),lab,font=f(27,True),fill=INK,anchor='ra'); x=bx0
        for o in ['ran','never_seen','not_judged']:
            n=c[(dr,o)]; w=(bx1-bx0)*n/tot
            d.rectangle([x,yy,x+w-3,yy+64],fill=col[o]); d.text((x+w/2,yy+32),str(n),font=f(27,True),fill='white' if o!='not_judged' else INK,anchor='mm'); x+=w
        ran=sorted(mins(r['start_local']) for r in rows if r['direction_id']==dr and r['outcome']=='ran')
        d.text((bx1+36,yy-2),f'Ran only {ampm(ran[0])} to {ampm(ran[-1])}',font=f(27,True),fill=V[2])
        d.text((bx1+36,yy+34),'every judged trip outside it missing',font=f(24),fill=BODY)
        yy+=100
    judged=[r for r in rows if r['outcome']!='not_judged']; miss=sum(r['outcome']=='never_seen' for r in judged)
    # what happened after: the route's record in docs/reports/content-check-20261228.md
    yb=H-160; d.rounded_rectangle([x0p+20,yb,W-22,H-20],radius=12,fill=SOFT)
    d.text((x0p+44,yb+16),'It did not repeat: 0 ghosts in 3,150 later checked trips',font=f(29,True),fill=INK)
    d.text((x0p+44,yb+58),'29 Nov to 27 Dec: 3,083 ran and 67 were cancelled in the feed',font=f(25),fill=BODY)
    d.text((x0p+44,yb+94),f"On 23 Nov, all {miss} missing trips came from one timetable service",font=f(25),fill=BODY)
    im.save(A+'project/example-ghost.png'); return c,miss,len(judged)

def bunching():
    pts={}
    for r in csv.DictReader(open(DATA+'bunching_route309_dir1_20261123.csv')):
        pts.setdefault(r['trip_id'],[]).append((int(r['stop_sequence']),mins(r['arrival_local'])))
    for t,seq in pts.items():
        same=Counter(x for _,x in seq); pts[t]=[(s,x) for s,x in seq if same[x]<=3]   # drop capped runs (D-054)
    lead,follow='2335764','2335879'; a,b=dict(pts[lead]),dict(pts[follow]); sh=sorted(set(a)&set(b))
    im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
    key(d,[(V[0],'Bus timetabled first'),(V[2],'Bus timetabled 20 min later'),(NEU,'Other route 309 buses')])
    top=52; MW=560
    # map coloured by share of gaps bunched
    bs={int(r['stop_sequence']):int(r['bunched'])/int(r['gaps']) for r in csv.DictReader(open(DATA+'route309_dir1_bunching_by_stop_20261123.csv'))}
    lo,hi=0.10,0.30
    panel(d,0,top,MW,H-4,'Bunching by stop, Monday')
    sp=shape('2335764'); mx0,my0,mw,mh=4,top+150,MW-8,H-4-top-154
    bm,Pm,z=basemap(sp,mw,mh,pad=50); mk=Image.new('L',bm.size,0); ImageDraw.Draw(mk).rounded_rectangle([0,0,bm.size[0]-1,bm.size[1]-1],radius=12,fill=255); im.paste(bm,(mx0,my0),mk); P=lambda a,b:(Pm(a,b)[0]+mx0,Pm(a,b)[1]+my0)
    d.rounded_rectangle([0,top,MW,H-4],radius=14,outline=HAIR,width=3)
    d.line([P(*p) for p in sp],fill='#8A939C',width=8,joint='curve')
    st=stops('2335764')
    for r in st:
        x,y=P(float(r['lat']),float(r['lon'])); c=vir((bs[int(r['stop_sequence'])]-lo)/(hi-lo)); d.ellipse([x-11,y-11,x+11,y+11],fill=c,outline='white',width=2)
    for seq,name,side,dy in [(1,'Port Botany','l',0),(16,'Botany','l',0),(26,'Mascot','r',0),(37,'Green Square','r',0),(43,'Redfern','r',0)]:
        r=st[seq-1]; x,y=P(float(r['lat']),float(r['lon'])); halo(d,x+(6 if side=='r' else -6),y,name,side,dy)
    kmbar(d,P,st,26,H-40,1); attribution(d,MW-6,H-8)
    # gradient legend
    gx,gy,gw=26,top+80,MW-200
    for i in range(int(gw)): d.line([(gx+i,gy),(gx+i,gy+20)],fill=vir(i/gw))
    d.text((gx,gy+28),f'{int(lo*100)}%',font=f(22),fill=BODY); d.text((gx+gw,gy+28),f'{int(hi*100)}%',font=f(22),fill=BODY,anchor='ra')
    d.text((gx+gw/2,gy+28),'of gaps bunched',font=f(22),fill=BODY,anchor='ma')
    north(d,MW-60,top+110)
    # gap chart
    x0p=MW+G; ph=460; panel(d,x0p,top,W-2,top+ph,'How far apart the two buses were, stop by stop')
    x0,x1=x0p+120,W-60; y0,y1=top+ph-80,top+110; mx=22
    px=lambda q:x0+(x1-x0)*(q-1)/42; py=lambda v:y0-(y0-y1)*v/mx
    for v in (0,10,20):
        d.line([(x0,py(v)),(x1,py(v))],fill=SOFT if v else HAIR,width=2); d.text((x0-14,py(v)-14),f'{v} min',font=f(23),fill=BODY,anchor='ra')
    for xx in range(int(x0),int(x1),28): d.line([(xx,py(20)),(xx+14,py(20))],fill=INK,width=3)
    d.text((x0+12,py(20)-42),'Timetable: 20 minutes apart',font=f(27,True),fill=INK)
    gap=[(q,abs(b[q]-a[q])) for q in sh]
    d.polygon([(px(sh[0]),py(0))]+[(px(q),py(g)) for q,g in gap]+[(px(sh[-1]),py(0))],fill='#CDE9E4')
    d.line([(px(q),py(g)) for q,g in gap],fill=V[2],width=6,joint='curve')
    flip=next(q for q in sh if b[q]<a[q])
    d.text((px(sh[0]),py(gap[0][1])-40),f'Actual: {gap[0][1]:.0f} min or less',font=f(26,True),fill=V[2])
    d.line([(px(flip),py(0)),(px(flip),py(9))],fill=V[0],width=3); d.text((px(flip)+10,py(9)-4),'Later bus overtakes',font=f(26,True),fill=V[0])
    for q,n in [(1,'Port Botany'),(16,'Botany'),(26,'Mascot'),(37,'Green Square'),(43,'Redfern')]:
        d.text((px(q),y0+14),n,font=f(23),fill=BODY,anchor='ma')
    # Redfern arrivals
    yb=top+ph+G; panel(d,x0p,yb,W-2,H-4,'Route 309 buses arriving at Redfern, 4:20 to 5:15 pm')
    red=sorted((dict(v)[43],t) for t,v in pts.items() if 43 in dict(v))
    t0,t1=mins('16:20'),mins('17:15'); qx=lambda m:x0+(x1-x0)*(m-t0)/(t1-t0); ly=H-80
    d.line([(x0,ly),(x1,ly)],fill=HAIR,width=4)
    for hh in ['16:30','16:45','17:00','17:15']:
        x=qx(mins(hh)); d.line([(x,ly-8),(x,ly+8)],fill=BODY,width=2); d.text((x,ly+16),ampm(mins(hh)),font=f(23),fill=BODY,anchor='ma')
    arr=[(m,t) for m,t in red if t0<=m<=t1]; prev=-99; lvl=0
    for m,t in arr:
        c=V[0] if t==lead else V[2] if t==follow else NEU; x=qx(m)
        lvl=lvl+1 if m-prev<1.2 else 0; prev=m; yo=lvl*44
        d.rounded_rectangle([x-14,ly-52-yo,x+14,ly-14-yo],radius=7,fill=c)
    times=[m for m,_ in arr]; i=times.index(min(a[43],b[43])); j=i
    while j+1<len(times) and times[j+1]-times[j]<4: j+=1
    s0=i
    while s0>0 and times[s0]-times[s0-1]<4: s0-=1
    cs,ce=times[s0],times[j]; wait=cs-times[s0-1]
    d.line([(qx(times[s0-1])+22,ly-120),(qx(cs)-30,ly-120)],fill=BODY,width=3)
    d.text(((qx(times[s0-1])+qx(cs))/2,ly-160),f'{wait:.0f} min gap',font=f(27,True),fill=INK,anchor='ma')
    d.rounded_rectangle([qx(cs)-24,ly-114,qx(ce)+24,ly-2],radius=12,outline=V[0],width=3)
    d.text(((qx(cs)+qx(ce))/2,ly-160),f'{j-s0+1} buses in {ce-cs:.0f} min',font=f(27,True),fill=V[0],anchor='ma')
    im.save(A+'project/example-bunching.png')
    return gap[0][1],flip,len(sh),sum(1 for q in sh if b[q]<a[q]),wait,j-s0+1,ce-cs,min(bs.values()),max(bs.values())

if __name__=='__main__':
    print('ghost',ghost()); print('bunching',bunching())
