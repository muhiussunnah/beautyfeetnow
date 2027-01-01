import html,os,subprocess,tempfile,sys
from PIL import Image
CH=next(p for p in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"] if os.path.exists(p))
src=open('F:/ubersuggest/beautyfeetnow/site_build/bar_chart.py',encoding='utf-8').read()
CSS=src.split('CSS = """')[1].split('"""')[0]
e=html.escape
NP='M60,44 Q100,30 140,44 Q148,48 148,62 L148,128 Q146,150 124,156 Q100,162 76,156 Q54,150 52,128 L52,62 Q52,48 60,44 Z'
def toe(fill='#F0B9AC',extra='',clip=True,uid='a'):
    return f'''<svg viewBox="0 0 200 190" width="176" height="167" style="position:static"><defs><clipPath id="c{uid}"><path d="{NP}"/></clipPath></defs>
<path d="M30,190 L30,86 Q30,14 100,14 Q170,14 170,86 L170,190 Z" fill="#E9BFA4"/>
<path d="M30,190 L30,86 Q30,14 100,14 Q170,14 170,86 L170,190" fill="none" stroke="#C99A7E" stroke-width="2.5"/>
<g clip-path="url(#c{uid})"><rect x="40" y="20" width="120" height="145" fill="{fill}"/>{extra}</g>
<path d="{NP}" fill="none" stroke="#B98770" stroke-width="2.5"/></svg>'''
MOON='<ellipse cx="100" cy="160" rx="34" ry="17" fill="#FBEDE6"/>'
C=[("Pink, even",toe('#F0B9AC',MOON,uid='1'),"Healthy nail bed seen through a clear plate","No action","ok"),
("Small white dots",toe('#F0B9AC',MOON+'<circle cx="84" cy="88" r="7" fill="#fff"/><circle cx="116" cy="104" r="5" fill="#fff"/><circle cx="102" cy="70" r="4.5" fill="#fff"/>',uid='2'),"Usually an old knock to the nail","Let it grow out","ok"),
("Chalky white",toe('#F0B9AC',MOON+'<path d="M50,30 L150,30 L150,84 Q128,104 110,86 Q92,108 74,92 Q60,104 50,90 Z" fill="#F7F5EC"/>',uid='3'),"Surface fungus, or polish damage","Have it checked","warn"),
("Yellow",toe('#E3C766','<path d="M50,30 L150,30 L150,58 Q100,78 50,58 Z" fill="#C9A544"/>',uid='4'),"Polish stain, fungus, psoriasis","Check texture first","warn"),
("Brown",toe('#9A6A42','<path d="M50,30 L150,30 L150,62 Q100,80 50,60 Z" fill="#7C5231"/>',uid='5'),"Fungus, stain, medicine","Have it checked","warn"),
("Black or purple patch",toe('#F0B9AC',MOON+'<path d="M66,78 Q96,58 128,76 Q142,104 122,126 Q92,140 72,118 Q58,98 66,78 Z" fill="#4A2338"/>',uid='6'),"Blood under the nail from a knock","Should move to the tip","warn"),
("Dark stripe",toe('#F0B9AC',MOON+'<path d="M92,20 L110,20 L114,170 L88,170 Z" fill="#3F2A20"/>',uid='7'),"Harmless pigment, or melanoma","New or changing: see a doctor","bad"),
("Green",toe('#F0B9AC',MOON+'<path d="M50,30 L150,30 L150,100 Q118,126 90,102 Q68,112 50,92 Z" fill="#4E7F55"/>',uid='8'),"Bacteria under a loose nail","See a doctor","bad"),
("Blue",toe('#8FA3C4','<ellipse cx="100" cy="160" rx="34" ry="17" fill="#C9D3E6"/>',uid='9'),"Low oxygen, or some medicines","Short of breath: call 911","bad"),
("Half white, half pink",toe('#F8F3EE','<rect x="40" y="20" width="120" height="72" fill="#C9786A"/>',uid='10'),"Linked to kidney disease, also seen in healthy people","Mention at a checkup","warn")]
TN={'ok':('#E3F3EC','#0B6B4F'),'warn':('#FDF0DA','#8A5200'),'bad':('#FBE6E3','#A3261B')}
cards=''.join(f'<div class="cd">{s}<b>{e(n)}</b><p>{e(c)}</p><i style="background:{TN[t][0]};color:{TN[t][1]}">{e(a)}</i></div>' for n,s,c,a,t in C)
CSS+='''.gr{position:absolute;left:50px;right:50px;top:208px;display:grid;grid-template-columns:repeat(5,1fr);gap:12px}
.cd{height:292px;border:1.5px solid #DCE3DF;border-radius:16px;text-align:center;padding:10px 12px;display:flex;flex-direction:column;align-items:center}
.cd svg{width:154px;height:146px}.cd b{font-size:23px;margin-top:4px}.cd p{font-size:18px;color:#4A4640;line-height:1.22;margin:4px 0 0}
.cd i{font-style:normal;font-weight:700;font-size:17px;border-radius:999px;padding:5px 13px;margin-top:auto}'''
pg=f'''<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="hd"><span class="pill">Toenail color chart</span><h1>What each toenail color can mean</h1><p>Common causes from dermatology sources. Color alone cannot name the cause.</p>
<div class="brand"><b>Beauty Feet Now</b><span>Drawings, not photos</span></div></div><div class="gr">{cards}</div>
<div class="ft" style="bottom:14px;padding-top:8px"><div><div class="u" style="font-size:18px">beautyfeetnow.com/toenail-color/</div><div class="s" style="margin-top:2px;font-size:15px">AAD, Merck Manual, DermNet, Cleveland Clinic Journal of Medicine, Am J Clin Dermatol 2022</div></div><div class="r">Free to share with credit and a link</div></div>'''
t=tempfile.mkdtemp(prefix='bfn_nail_'); h=os.path.join(t,'n.html'); open(h,'w',encoding='utf-8').write(pg); png=os.path.join(t,'n.png')
subprocess.run([CH,'--headless=new','--disable-gpu',f'--user-data-dir={os.path.join(t,"p")}','--hide-scrollbars','--no-first-run','--window-size=1600,900',f'--screenshot={png}','file:///'+h.replace('\\','/')],capture_output=True)
im=Image.open(png).convert('RGB'); print(im.size)
im.save('F:/ubersuggest/beautyfeetnow/assets/images/diagrams/toenail-color-diagram.webp',quality=90,method=6)
im.resize((1120,630)).save('dia.png')
