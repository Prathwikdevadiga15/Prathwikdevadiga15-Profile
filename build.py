#!/usr/bin/env python3
"""Regenerate the profile SVGs from public GitHub data (standard library only)."""
import re, urllib.request, datetime as dt, collections, os, html
U="Prathwikdevadiga15"
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":U}),timeout=30).read().decode()

c=get(f"https://github.com/users/{U}/contributions")
tips=dict(re.findall(r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)',c))
days=[]
for t in re.findall(r'<td[^>]*data-date[^>]*>',c):
    a=dict(re.findall(r'([\w-]+)="([^"]*)"',t)); m=re.match(r'\s*(\d+)',tips.get(a["id"],""))
    days.append((dt.date.fromisoformat(a["data-date"]),int(m[1]) if m else 0,int(a["data-level"])))
days.sort(); assert len(days)>300,"calendar format changed"
repos=[]
for p in (1,2,3):
    for b in re.split(r'<li class="col-12',get(f"https://github.com/{U}?tab=repositories&page={p}"))[1:]:
        n=re.search(r'itemprop="name codeRepository"[^>]*>\s*([^<]+)',b); l=re.search(r'programmingLanguage">([^<]+)',b)
        if n: repos.append((n[1].strip(),l[1] if l else None,"Forked from" in b))
assert repos,"repository page format changed"

total=sum(d[1] for d in days); active=sum(d[1]>0 for d in days)
best=run=0
for d in days: run=run+1 if d[1] else 0; best=max(best,run)
cur=0
for d in reversed(days if days[-1][1] else days[:-1]):
    if not d[1]: break
    cur+=1
start=days[0][0]
cells=[((d-start).days//7,(d.weekday()+1)%7,n,l,d) for d,n,l in days]
weeks=cells[-1][0]+1
COL=["#1b2340","#3b3f9f","#6a4fd8","#b155e0","#38e1d6"]
FONT="font-family='Segoe UI,Ubuntu,sans-serif'"
def svg(name,w,h,body,label):
    os.makedirs("assets",exist_ok=True)
    open(f"assets/{name}.svg","w").write(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' width='{w}' height='{h}' role='img' aria-label='{html.escape(label)}'><defs><linearGradient id='bg' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#0b1026'/><stop offset='.55' stop-color='#1a1240'/><stop offset='1' stop-color='#062a3a'/></linearGradient><linearGradient id='ac'><stop stop-color='#38e1d6'/><stop offset='1' stop-color='#b155e0'/></linearGradient></defs><rect width='{w}' height='{h}' rx='18' fill='url(#bg)'/>{body}</svg>")
def text(x,y,s,size=14,fill="#e8ecff",extra=""):
    return f"<text x='{x}' y='{y}' font-size='{size}' fill='{fill}' {FONT} {extra}>{html.escape(str(s))}</text>"

# header
b="".join(f"<circle cx='{(i*137)%880+10}' cy='{(i*61)%190+10}' r='1.5' fill='#8fe9ff'><animate attributeName='opacity' values='.1;1;.1' dur='{2+i%4}s' repeatCount='indefinite'/></circle>" for i in range(45))
b+=text(450,88,"Prathwik H Devadiga",44,"url(#ac)","text-anchor='middle' font-weight='700'")
b+=text(450,128,"Aspiring AI/ML Engineer & Software Developer",19,extra="text-anchor='middle'")
b+=text(450,160,"B.Tech AI & ML · Mangaluru · Open to internships",14,"#9aa6d8","text-anchor='middle'")
b+="<rect x='350' y='178' width='200' height='3' rx='2' fill='url(#ac)'><animate attributeName='width' values='60;200;60' dur='5s' repeatCount='indefinite'/><animate attributeName='x' values='420;350;420' dur='5s' repeatCount='indefinite'/></rect>"
svg("header",900,210,b,"Prathwik H Devadiga, aspiring AI/ML engineer")

# 3D isometric city
def shade(h,f): return "#"+"".join(f"{int(int(h[i:i+2],16)*f):02x}" for i in (1,3,5))
TW,TH=7.2,4.1; peak=max(d[1] for d in days) or 1
b=text(30,38,"Contribution City",22,extra="font-weight='700'")+text(30,60,f"{total} contributions in the last year",13,"#9aa6d8")
for w,d,n,l,date in sorted(cells,key=lambda c:(c[0]+c[1],c[0])):
    x=80+(w-d)*TW+6*TW; y=85+(w+d)*TH
    H=8+62*(n/peak)**.5 if n else 2; col=COL[l]
    faces=(f"<path d='M{-TW} 0L0 {TH}V{TH-H}L{-TW} {-H}Z' fill='{shade(col,.7)}'/><path d='M0 {TH}L{TW} 0V{-H}L0 {TH-H}Z' fill='{shade(col,.5)}'/>"
           f"<path d='M0 {-H-TH}L{TW} {-H}L0 {TH-H}L{-TW} {-H}Z' fill='{col}'/>")
    if n: faces=f"<g>{faces}<animateTransform attributeName='transform' type='scale' values='1 0;1 0;1 1;1 1' keyTimes='0;{w/weeks*.25:.3f};{w/weeks*.25+.08:.3f};1' dur='12s' repeatCount='indefinite'/></g>"
    b+=f"<g transform='translate({x:.1f} {y:.1f})'><title>{date}: {n}</title>{faces}</g>"
svg("city",900,360,b,f"3D city of {total} contributions")

# stats
b=text(30,38,"GitHub Stats",22,extra="font-weight='700'")
own=sum(not r[2] for r in repos)
for i,(v,k) in enumerate([(total,"contributions / year"),(active,"active days"),(best,"longest streak (days)"),(cur,"current streak (days)"),(own,"original repos"),(len(repos)-own,"forks")]):
    x=30+(i%3)*165; y=62+(i//3)*92
    b+=f"<rect x='{x}' y='{y}' width='152' height='78' rx='12' fill='#ffffff' fill-opacity='.06' stroke='url(#ac)' stroke-opacity='.4'/>"+text(x+76,y+40,v,30,"#38e1d6","text-anchor='middle' font-weight='700'")+text(x+76,y+62,k,11,"#9aa6d8","text-anchor='middle'")
langs=collections.Counter(r[1] for r in repos if r[1] and not r[2]); n=sum(langs.values()) or 1
b+=text(550,58,"Main language of original repos",13,"#9aa6d8")
for i,(k,v) in enumerate(langs.most_common(4)):
    y=82+i*42; b+=text(550,y,k,13)+text(870,y,f"{v} repos",12,"#9aa6d8","text-anchor='end'")
    b+=f"<rect x='550' y='{y+8}' width='320' height='8' rx='4' fill='#ffffff' fill-opacity='.08'/><rect x='550' y='{y+8}' width='{320*v/n:.0f}' height='8' rx='4' fill='url(#ac)'><animate attributeName='width' from='0' to='{320*v/n:.0f}' dur='1.5s'/></rect>"
svg("stats",900,255,b,"GitHub statistics")

# fish eating empty days, snaking column by column
S=15; X=52; Y=72; D=40
pos={(c[0],c[1]):c for c in cells}
path=[(w,d) for w in range(weeks) for d in (range(7) if w%2==0 else range(6,-1,-1))]
while path[-1] not in pos: path.pop()
b=text(30,38,"Hungry Fish",22,extra="font-weight='700'")+text(30,58,"Snacking on every empty day",13,"#9aa6d8")
for i,k in enumerate(path):
    if k not in pos: continue
    w,d,n,l,date=pos[k]; r=f"<rect x='{X+w*S}' y='{Y+d*S}' width='11' height='11' rx='3' fill='{COL[l] if n else '#3a466f'}'"
    t=max(i/(len(path)-1)*.95,.001)
    b+=r+"/>" if n else r+f"><animate attributeName='opacity' calcMode='discrete' values='1;.08' keyTimes='0;{t:.4f}' dur='{D}s' repeatCount='indefinite'/></rect>"
route="M"+"L".join(f"{X+w*S+5.5} {Y+d*S+5.5}" for w,d in path)
fish=("<g><path d='M-8 0L-17 -7V7Z' fill='#ff8a5c'><animateTransform attributeName='transform' type='scale' values='1 1;1 .55;1 1' dur='.4s' repeatCount='indefinite'/></path>"
      "<ellipse rx='11' ry='7.5' fill='#ffb347'/><circle cx='5' cy='-2.5' r='2' fill='#0b1026'/><path d='M11 1L4 3L11 5Z' fill='#0b1026'/></g>")
b+=f"<g>{fish}<animateMotion path='{route}' dur='{D}s' rotate='auto' repeatCount='indefinite' calcMode='linear' keyPoints='0;1;1' keyTimes='0;.95;1'/></g>"
svg("fish",900,200,b,"A fish eating empty contribution days")
print(total,active,best,cur,own,len(repos)-own,langs.most_common())
