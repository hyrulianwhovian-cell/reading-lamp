import math,random,subprocess,os
random.seed(4)
def willow(x,y,h,col):      # a trunk and hanging strands
    o=f'<path d="M{x-16} {y} C{x-8} {y-h*.5} {x-30} {y-h*.7} {x-6} {y-h} L{x+10} {y-h} C{x+4} {y-h*.6} {x+14} {y-h*.4} {x+24} {y}Z" fill="{col}"/>'
    for i in range(64):
        a=(i/63-.5)*2; tx=x+a*h*.56; ty=y-h*(1.12-.30*a*a)+random.uniform(-12,12); l=h*random.uniform(.38,.78)*(1-.25*abs(a))
        o+=f'<path d="M{x+a*30} {y-h*.98} Q{(x+tx)/2} {ty-22} {tx} {ty} q{a*14} {l*.5} {a*4+random.uniform(-8,8)} {l}" fill="none" stroke="{col}" stroke-width="{random.uniform(3,6.5):.1f}" stroke-linecap="round" stroke-dasharray="1 0"/>'
    return o
T='font-family="Georgia" text-anchor="middle"'
frame=lambda c:f'<rect x="26" y="26" width="948" height="948" fill="none" stroke="{c}" stroke-width="4"/><rect x="38" y="38" width="924" height="924" fill="none" stroke="{c}" stroke-width="1.6"/>'
def refl(cx,y0,y1,c):
    return ''.join(f'<rect x="{cx-w/2+random.uniform(-14,14):.0f}" y="{y}" width="{w:.0f}" height="5" rx="2.5" fill="{c}" opacity="{.85-.6*(y-y0)/(y1-y0):.2f}"/>' for y in range(y0,y1,15) for w in [random.uniform(50,150)+(y-y0)*.25])
C={}
C['willows']=f'''<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1f4a52"/><stop offset=".55" stop-color="#d98d4a"/><stop offset="1" stop-color="#f3c877"/></linearGradient><linearGradient id="w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e2a35c"/><stop offset=".5" stop-color="#3f7470"/><stop offset="1" stop-color="#143a40"/></linearGradient></defs>
<rect width="1000" height="1000" fill="url(#s)"/><rect y="640" width="1000" height="360" fill="url(#w)"/><circle cx="620" cy="520" r="92" fill="#fbe3a6"/>
<path d="M0 600 Q180 540 360 590 T720 585 T1000 560 V650 H0Z" fill="#5d7a52"/><path d="M0 630 Q260 590 520 628 T1000 610 V655 H0Z" fill="#34584a"/>{refl(620,662,900,"#fbe3a6")}
<g fill="#132a2b"><path d="M470 772 Q600 800 745 766 Q720 820 610 822 Q500 822 470 772Z"/><path d="M560 778 q-4 -52 18 -62 q-6 -22 12 -26 q20 2 14 26 q24 14 18 64Z"/><path d="M660 778 q0 -40 16 -48 q-8 -20 10 -24 q18 4 10 24 q18 10 16 46Z"/><path d="M548 730 L450 846" stroke="#132a2b" stroke-width="6"/></g>
{willow(170,905,500,"#17393a")}<path d="M0 860 Q160 820 330 900 Q420 950 470 1000 H0Z" fill="#102a2c"/>{"".join(f'<path d="M{x} 1000 q{random.randint(-12,12)} -70 {random.randint(-16,16)} -{random.randint(90,190)}" stroke="#102a2c" stroke-width="5" fill="none"/>' for x in range(690,1000,13))}
<g {T} fill="#fdf0cf"><text x="640" y="180" font-size="58" font-style="italic">The Wind in</text><text x="640" y="272" font-size="96">the Willows</text><text x="640" y="336" font-size="34" letter-spacing="6">KENNETH GRAHAME</text></g>{frame("#f3d693")}'''
C['hound']=f'''<defs><radialGradient id="g" cx=".62" cy=".36" r=".8"><stop offset="0" stop-color="#8fb0a4"/><stop offset=".35" stop-color="#3c625f"/><stop offset="1" stop-color="#0d1c22"/></radialGradient></defs><rect width="1000" height="1000" fill="url(#g)"/><circle cx="620" cy="462" r="176" fill="#f0e7c4"/>
<path d="M0 640 L120 600 L200 520 L262 540 L300 610 L520 660 L760 600 L1000 660 V1000 H0Z" fill="#22403f"/><path d="M0 740 Q250 640 520 690 T1000 720 V1000 H0Z" fill="#13282b"/>
<g transform="translate(415 392) scale(1.18)" fill="#0a1417"><path d="M40 262 L62 180 Q50 130 92 112 L190 100 Q222 60 232 34 L240 8 L256 30 L270 6 L280 40 Q322 58 330 74 Q318 90 284 88 Q272 122 256 146 L262 262 H240 L228 176 Q180 190 130 178 L106 210 L98 262 H76 L84 204 L62 262Z"/><path d="M62 132 Q14 118 2 64 Q26 100 70 112Z"/></g><circle cx="727" cy="461" r="6" fill="#e2552f"/>
<path d="M0 800 Q300 700 560 700 Q800 700 1000 800 V1000 H0Z" fill="#0a1619"/><g fill="#b9d0c4" opacity=".16"><ellipse cx="250" cy="730" rx="420" ry="26"/><ellipse cx="780" cy="770" rx="420" ry="22"/></g>
<g {T} fill="#f0e7c4"><text x="500" y="140" font-size="50" font-style="italic">The Hound of the</text><text x="500" y="222" font-size="88" letter-spacing="4">Baskervilles</text><text x="500" y="905" font-size="38" letter-spacing="7" fill="#e07a4c">ARTHUR CONAN DOYLE</text></g>{frame("#c9b98a")}'''
def rose(x,y,r,c,d): return f'<g transform="translate({x:.0f} {y:.0f}) rotate({random.randint(0,360)})"><circle r="{r}" fill="{d}"/>'+''.join(f'<circle cx="{math.cos(a)*r*.42:.1f}" cy="{math.sin(a)*r*.42:.1f}" r="{r*.55:.1f}" fill="{c}" stroke="{d}" stroke-width="2"/>' for a in [k*1.257 for k in range(5)])+f'<circle r="{r*.42:.1f}" fill="{c}" stroke="{d}" stroke-width="3"/><path d="M{-r*.2:.1f} 0 a{r*.2:.1f} {r*.2:.1f} 0 1 1 {r*.24:.1f} {r*.18:.1f}" fill="none" stroke="{d}" stroke-width="3"/></g>'
lv=ro=''
for i in range(420):
    a=random.uniform(0,6.283); R=random.uniform(318,520); x=500+math.cos(a)*R*.98; y=560+math.sin(a)*R*1.02
    if y<345 and 60<x<940: continue
    lv+=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{random.randint(16,30)}" ry="{random.randint(8,14)}" transform="rotate({random.randint(0,180)} {x:.0f} {y:.0f})" fill="{random.choice(["#2f5a3c","#3f7048","#244a34","#5a8a55"])}"/>'
    if i%11==0: ro+=rose(x,y,random.randint(26,42),*random.choice([("#e8879a","#b9485f"),("#f4c6c4","#cf7f86"),("#d95f74","#96324a")]))
C['garden']=f'''<rect width="1000" height="1000" fill="#f2e6c8"/><rect y="330" width="1000" height="670" fill="#a8563f"/>{"".join(f'<rect x="{x+(r%2)*42-42}" y="{r*36+332}" width="80" height="32" fill="{random.choice(["#b2614a","#a4523d","#bb6b52","#9c4c39"])}"/>' for r in range(19) for x in range(0,1090,84))}
<path d="M340 1000 V610 A160 160 0 0 1 660 610 V1000Z" fill="#d9c39a"/><path d="M362 1000 V612 A138 138 0 0 1 638 612 V1000Z" fill="#2f5f6b"/>{"".join(f'<path d="M{x} 1000 V{500 if 440<x<560 else 540}" stroke="#244c57" stroke-width="5"/>' for x in (408,454,500,546,592))}<circle cx="606" cy="760" r="13" fill="#e8b458"/><path d="M606 772 v26" stroke="#e8b458" stroke-width="8"/>{lv}{ro}
<g {T} fill="#2c4a3a"><text x="500" y="170" font-size="54" font-style="italic">The</text><text x="500" y="256" font-size="92">Secret Garden</text><text x="500" y="312" font-size="32" letter-spacing="5">FRANCES HODGSON BURNETT</text></g>'''
for n,b in C.items():
    open(n+'.html','w',encoding='utf8').write(f'<body style="margin:0;background:#000"><svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1000" viewBox="0 0 1000 1000">{b}</svg>')
    subprocess.run(['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','--headless=new','--hide-scrollbars','--window-size=1000,1000','--user-data-dir='+os.path.abspath('prof_'+n),'--screenshot='+os.path.abspath(n+'.png'),'file:///'+os.path.abspath(n+'.html').replace('\\','/')],capture_output=True,timeout=40)
from PIL import Image
o=Image.new('RGB',(1500,500)); [o.paste(Image.open(n+'.png').convert('RGB').resize((500,500),Image.LANCZOS),(i*500,0)) for i,n in enumerate(C)]; o.save('covers.png')
