# Tall (2 by 3) versions of the sample covers, from the same pieces as covers.py
import os,re,sys,subprocess,random,math
src=open(sys.argv[1],encoding='utf8').read(); exec(src[:src.index('for n,b in C.items():')])
def cut(n):      # the scene without its words and frame
    b=C[n]; b=re.sub(r'<g font-family="Georgia".*?</g>','',b,flags=re.S); return re.sub(r'<rect x="(26|38)".*?/>','',b)
def fr(c): return f'<rect x="26" y="26" width="948" height="1448" fill="none" stroke="{c}" stroke-width="4"/><rect x="38" y="38" width="924" height="1424" fill="none" stroke="{c}" stroke-width="1.6"/>'
D={}
w=cut('willows'); sky='<rect width="1000" height="1000" fill="url(#s)"/>'; assert sky in w
D['willows_tall']='<rect width="1000" height="1150" fill="url(#s)"/><g transform="translate(0 500)">'+w.replace(sky,'')+f'</g><g {T} fill="#fdf0cf"><text x="500" y="250" font-size="84" font-style="italic">The Wind in</text><text x="500" y="392" font-size="142">the Willows</text><text x="500" y="486" font-size="46" letter-spacing="9">KENNETH GRAHAME</text></g>'+fr("#f3d693")
h=cut('hound'); bg='<rect width="1000" height="1000" fill="url(#g)"/>'; assert bg in h
D['hound_tall']=h.replace(bg,'<rect width="1000" height="1500" fill="url(#g)"/><g transform="translate(0 370)">')+f'</g><rect y="1360" width="1000" height="140" fill="#0a1619"/><g {T} fill="#f0e7c4"><text x="500" y="230" font-size="78" font-style="italic">The Hound of the</text><text x="500" y="362" font-size="132" letter-spacing="3">Baskervilles</text><text x="500" y="1392" font-size="50" letter-spacing="8" fill="#e07a4c">ARTHUR CONAN DOYLE</text></g>'+fr("#c9b98a")
random.seed(11); lv=ro=''; k=0
for i in range(620):
    a=random.uniform(0,6.283); R=random.uniform(.80,1.16); x=500+math.cos(a)*R*430; y=1040+math.sin(a)*R*450
    if y<610 or 330<x<670 and y<1330: continue
    k+=1; lv+=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{random.randint(18,34)}" ry="{random.randint(9,16)}" transform="rotate({random.randint(0,180)} {x:.0f} {y:.0f})" fill="{random.choice(["#2f5a3c","#3f7048","#244a34","#5a8a55"])}"/>'
    if k%10==0: ro+=rose(x,y,random.randint(30,48),*random.choice([("#e8879a","#b9485f"),("#f4c6c4","#cf7f86"),("#d95f74","#96324a")]))
bricks=''.join(f'<rect x="{x+(r%2)*42-42}" y="{r*36+582}" width="80" height="32" fill="{random.choice(["#b2614a","#a4523d","#bb6b52","#9c4c39"])}"/>' for r in range(26) for x in range(0,1090,84))
D['garden_tall']=f'''<rect width="1000" height="1500" fill="#f2e6c8"/><rect y="580" width="1000" height="920" fill="#a8563f"/>{bricks}
<path d="M320 1500 V930 A180 180 0 0 1 680 930 V1500Z" fill="#d9c39a"/><path d="M344 1500 V932 A156 156 0 0 1 656 932 V1500Z" fill="#2f5f6b"/>{"".join(f'<path d="M{x} 1500 V{805 if 440<x<560 else 850}" stroke="#244c57" stroke-width="5"/>' for x in (396,448,500,552,604))}<circle cx="620" cy="1130" r="14" fill="#e8b458"/><path d="M620 1142 v30" stroke="#e8b458" stroke-width="9"/>{lv}{ro}
<g {T} fill="#2c4a3a"><text x="500" y="206" font-size="84" font-style="italic">The</text><text x="500" y="336" font-size="140">Secret Garden</text><text x="500" y="438" font-size="45" letter-spacing="6">FRANCES HODGSON BURNETT</text></g>'''
for n,b in D.items():
    open(n+'.html','w',encoding='utf8').write(f'<body style="margin:0;background:#000"><svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1500" viewBox="0 0 1000 1500">{b}</svg>')
P=[subprocess.Popen(['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','--headless=new','--hide-scrollbars','--window-size=1000,1500','--user-data-dir='+os.path.abspath('prof_'+n),'--screenshot='+os.path.abspath(n+'.png'),'file:///'+os.path.abspath(n+'.html').replace('\\','/')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) for n in D]
[p.wait(40) for p in P]
from PIL import Image
o=Image.new('RGB',(1500,750)); [o.paste(Image.open(n+'.png').convert('RGB').resize((500,750),Image.LANCZOS),(i*500,0)) for i,n in enumerate(D)]; o.save('tall.png')
