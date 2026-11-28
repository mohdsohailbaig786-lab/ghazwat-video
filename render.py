"""Fikr_e_Akhirat_77 documentary renderer. No transcription, no music.
Chapter timings are proportional editorial estimates, NOT word-level alignment.
All overlays Roman Urdu. Source register: approved working reference, pp18-27.
"""
import os, json, math, time, subprocess as sp, textwrap, hashlib, shutil
from pathlib import Path
from fractions import Fraction
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
W,H,FPS=1920,1080,25
GOLD=(228,194,116); GREEN=(5,31,25)
OUT=Path('output'); OUT.mkdir(exist_ok=True)
QA=OUT/'review'; QA.mkdir(exist_ok=True)
TMP=Path('work'); TMP.mkdir(exist_ok=True)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def run(args):
    print(' '.join(map(str,args)),flush=True)
    sp.run(list(map(str,args)),check=True)
def probe(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def text(d,xy,s,size=42,fill=GOLD,bold=False):
    assert all(ord(c)<128 for c in s),s
    f=ImageFont.truetype(BOLD if bold else FONT,size)
    assert d.textbbox((0,0),s,font=f)[2] < 1760, s
    d.text(xy,s,font=f,fill=fill)
def panel(im,title,lines=None,center=False):
    layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer)
    if center:
        d.rounded_rectangle((90,210,1830,860),28,fill=(4,30,24,235),outline=GOLD,width=2)
        text(d,(145,255),title,56,bold=True)
        y=365
        for line in lines or []:
            for s in textwrap.wrap(line,78):
                text(d,(150,y),s,34); y+=46
            y+=15
        assert y<845,(title,y)
    else:
        d.rounded_rectangle((85,830,1835,1020),22,fill=(4,30,24,222))
        d.rectangle((110,860,116,980),fill=GOLD)
        text(d,(145,855),title,48,bold=True)
        for i,s in enumerate(lines or []): text(d,(148,925+i*40),s,29)
    return Image.alpha_composite(im.convert('RGBA'),layer).convert('RGB')
IDS='0876d337 e8ca5a49 a38fd222 8d511697 62cc35f3 e0c9598a 387dd205 e5d11214 250fba7a d81d2dbe 9d71ecea 9e1ba84e a0ca9011 50e6c4ff 5fcb6cce b201067a c45be5ef'.split()
KEYS='title badr uhud khandaq khaybar makkah hunain taif tabuk madinah hudaybiyyah caravan battlefield lantern mutah palace ships'.split()
SC=dict(zip(KEYS,[Path('scenes')/('photo-'+x+'.jpg') for x in IDS]))
for p in SC.values(): assert p.exists(),p
# Edge shading is baked into the base image and remains throughout camera movement.
def base(key):
    im=ImageOps.fit(Image.open(SC[key]).convert('RGB'),(W,H),method=Image.Resampling.LANCZOS)
    mask=Image.new('L',(W,H)); px=mask.load()
    for y in range(H):
        for x in range(W): px[x,y]=int(48*min(1,((x-W/2)/(W/2))**2+((y-H/2)/(H/2))**2))
    im=Image.composite(Image.new('RGB',(W,H)),im,mask)
    return im
CACHE={k:base(k) for k in SC}
# Minimal commander/destination lines only. Disputed entries are not elaborated.
RAW='''Hamzah ibn Abd al-Muttalib|Sif al-Bahr
Ubaydah ibn al-Harith|Rabigh / Thaniyyat al-Murrah
Sad ibn Abi Waqqas|Al-Kharrar
Abdullah ibn Jahsh|Nakhlah
Muhammad ibn Maslamah|Madinah; Kab ibn al-Ashraf
Zayd ibn Harithah|Al-Qaradah
Abu Salamah ibn Abd al-Asad|Qatan; Banu Asad
Abdullah ibn Unays|Uranah
Asim ibn Thabit / Marthad ibn Abi Marthad|Al-Raji
Al-Mundhir ibn Amr|Bir Maunah
Abdullah ibn Atik|Khaybar; Abu Rafi
Muhammad ibn Maslamah|Al-Qurata / Najd
Ukashah ibn Mihsan|Al-Ghamr
Muhammad ibn Maslamah|Dhu al-Qassah
Abu Ubaydah ibn al-Jarrah|Dhu al-Qassah
Zayd ibn Harithah|Al-Jumum
Zayd ibn Harithah|Al-Is
Zayd ibn Harithah|Al-Tarif
Zayd ibn Harithah|Hisma; Judham
Zayd ibn Harithah|Wadi al-Qura
Abdur Rahman ibn Awf|Dumat al-Jandal
Ali ibn Abi Talib|Fadak; Banu Sad
Abu Bakr Siddique / Zayd ibn Harithah|Wadi al-Qura; Fazarah
Abdullah ibn Rawahah|Khaybar; Usayr ibn Rizam
Kurz ibn Jabir|Uraniyyin ka taaqub
Amr ibn Umayyah al-Damri|Makkah; Abu Sufyan ki taraf mission
Ghalib ibn Abdullah|Al-Kadid; Banu Mulawwah
Umar ibn al-Khattab|Turabah
Abu Bakr Siddique|Najd; Banu Kilab
Bashir ibn Sad|Fadak; Banu Murrah
Ghalib ibn Abdullah|Al-Mayfaah
Bashir ibn Sad|Yumn / Jabar
Abu Hadrad ke farzand Abdullah|Al-Ghabah
Abu al-Awja al-Sulami|Banu Sulaym
Ghalib ibn Abdullah|Fadak
Shuja ibn Wahb|Al-Siyy; Hawazin
Kab ibn Umayr al-Ghifari|Dhat Atlah
Zayd, Jafar aur Abdullah ibn Rawahah|Mutah; aaj ka Jordan
Amr ibn al-As|Dhat al-Salasil
Abu Ubaydah ibn al-Jarrah|Al-Khabat / Sif al-Bahr
Abu Qatadah|Khadirah / Khadirah; Ghatafan
Abu Qatadah|Batn Idam
Khalid ibn al-Walid|Nakhlah; Al-Uzza
Amr ibn al-As|Ruhat; Suwa
Sad ibn Zayd al-Ashhali|Al-Mushallal; Manat
Khalid ibn al-Walid|Banu Jadhimah
Abu Amir al-Ashari; phir Abu Musa al-Ashari|Awtas
Uyaynah ibn Hisn|Banu Tamim
Qutbah ibn Amir|Tabalah; Khatham
Al-Dahhak ibn Sufyan al-Kilabi|Banu Kilab
Alqamah ibn Mujazziz|Jeddah ke qareeb sahil
Ali ibn Abi Talib|Tayy; Al-Fuls / Al-Qullus
Ukashah ibn Mihsan|Al-Jinab; Uzrah aur Bali
Khalid ibn al-Walid|Dumat al-Jandal; Ukaydir
Khalid ibn al-Walid|Najran; Banu al-Harith
Ali ibn Abi Talib|Yemen
Jarir ibn Abdullah al-Bajali|Dhu al-Khalasah
Usamah ibn Zayd|Balqa / Sham ki sarhad
Chapter timings are proportional editorial estimates, NOT word-level alignment.
All overlays Roman Urdu. Source register: approved working reference, pp18-27.
"""
import os, json, math, time, subprocess as sp, textwrap, hashlib, shutil
from pathlib import Path
from fractions import Fraction
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
W,H,FPS=1920,1080,25
GOLD=(228,194,116); GREEN=(5,31,25)
OUT=Path('output'); OUT.mkdir(exist_ok=True)
QA=OUT/'review'; QA.mkdir(exist_ok=True)
TMP=Path('work'); TMP.mkdir(exist_ok=True)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def run(args):
    print(' '.join(map(str,args)),flush=True)
    sp.run(list(map(str,args)),check=True)
def probe(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def text(d,xy,s,size=42,fill=GOLD,bold=False):
    assert all(ord(c)<128 for c in s),s
    f=ImageFont.truetype(BOLD if bold else FONT,size)
    assert d.textbbox((0,0),s,font=f)[2] < 1760, s
    d.text(xy,s,font=f,fill=fill)
def panel(im,title,lines=None,center=False):
    layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer)
    if center:
        d.rounded_rectangle((150,210,1770,860),28,fill=(4,30,24,235),outline=GOLD,width=2)
        text(d,(205,255),title,56,bold=True)
        y=365
        for line in lines or []:
            for s in textwrap.wrap(line,78):
                text(d,(210,y),s,34); y+=46
            y+=15
        assert y<845,(title,y)
    else:
        d.rounded_rectangle((150,790,1770,950),22,fill=(4,30,24,222))
        d.rectangle((175,815,181,925),fill=GOLD)
        text(d,(205,810),title,48,bold=True)
        for i,s in enumerate(lines or []): text(d,(208,880+i*35),s,29)
    return Image.alpha_composite(im.convert('RGBA'),layer).convert('RGB')
IDS='0876d337 e8ca5a49 a38fd222 8d511697 62cc35f3 e0c9598a 387dd205 e5d11214 250fba7a d81d2dbe 9d71ecea 9e1ba84e a0ca9011 50e6c4ff 5fcb6cce b201067a c45be5ef'.split()
KEYS='title badr uhud khandaq khaybar makkah hunain taif tabuk madinah hudaybiyyah caravan battlefield lantern mutah palace ships'.split()
SC=dict(zip(KEYS,[Path('scenes')/('photo-'+x+'.jpg') for x in IDS]))
for p in SC.values(): assert p.exists(),p
# Edge shading is baked into the base image and remains throughout camera movement.
def base(key):
    im=ImageOps.fit(Image.open(SC[key]).convert('RGB'),(W,H),method=Image.Resampling.LANCZOS)
    mask=Image.new('L',(W,H)); px=mask.load()
    for y in range(H):
        for x in range(W): px[x,y]=int(48*min(1,((x-W/2)/(W/2))**2+((y-H/2)/(H/2))**2))
    im=Image.composite(Image.new('RGB',(W,H)),im,mask)
    return im
CACHE={k:base(k) for k in SC}
# Minimal commander/destination lines only. Disputed entries are not elaborated.
RAW='''Hamzah ibn Abd al-Muttalib|Sif al-Bahr
Ubaydah ibn al-Harith|Rabigh / Thaniyyat al-Murrah
Sad ibn Abi Waqqas|Al-Kharrar
Abdullah ibn Jahsh|Nakhlah
Muhammad ibn Maslamah|Madinah; Kab ibn al-Ashraf
Zayd ibn Harithah|Al-Qaradah
Abu Salamah ibn Abd al-Asad|Qatan; Banu Asad
Abdullah ibn Unays|Uranah
Asim ibn Thabit / Marthad ibn Abi Marthad|Al-Raji
Al-Mundhir ibn Amr|Bir Maunah
Abdullah ibn Atik|Khaybar; Abu Rafi
Muhammad ibn Maslamah|Al-Qurata / Najd
Ukashah ibn Mihsan|Al-Ghamr
Muhammad ibn Maslamah|Dhu al-Qassah
Abu Ubaydah ibn al-Jarrah|Dhu al-Qassah
Zayd ibn Harithah|Al-Jumum
Zayd ibn Harithah|Al-Is
Zayd ibn Harithah|Al-Tarif
Zayd ibn Harithah|Hisma; Judham
Zayd ibn Harithah|Wadi al-Qura
Abdur Rahman ibn Awf|Dumat al-Jandal
Ali ibn Abi Talib|Fadak; Banu Sad
Abu Bakr Siddique / Zayd ibn Harithah|Wadi al-Qura; Fazarah
Abdullah ibn Rawahah|Khaybar; Usayr ibn Rizam
Kurz ibn Jabir|Uraniyyin ka taaqub
Amr ibn Umayyah al-Damri|Makkah; Abu Sufyan ki taraf mission
Ghalib ibn Abdullah|Al-Kadid; Banu Mulawwah
Umar ibn al-Khattab|Turabah
Abu Bakr Siddique|Najd; Banu Kilab
Bashir ibn Sad|Fadak; Banu Murrah
Ghalib ibn Abdullah|Al-Mayfaah
Bashir ibn Sad|Yumn / Jabar
Abu Hadrad ke farzand Abdullah|Al-Ghabah
Abu al-Awja al-Sulami|Banu Sulaym
Ghalib ibn Abdullah|Fadak
Shuja ibn Wahb|Al-Siyy; Hawazin
Kab ibn Umayr al-Ghifari|Dhat Atlah
Zayd, Jafar aur Abdullah ibn Rawahah|Mutah; aaj ka Jordan
Amr ibn al-As|Dhat al-Salasil
Abu Ubaydah ibn al-Jarrah|Al-Khabat / Sif al-Bahr
Abu Qatadah|Khadirah / Khadirah; Ghatafan
Abu Qatadah|Batn Idam
Khalid ibn al-Walid|Nakhlah; Al-Uzza
Amr ibn al-As|Ruhat; Suwa
Sad ibn Zayd al-Ashhali|Al-Mushallal; Manat
Khalid ibn al-Walid|Banu Jadhimah
Abu Amir al-Ashari; phir Abu Musa al-Ashari|Awtas
Uyaynah ibn Hisn|Banu Tamim
Qutbah ibn Amir|Tabalah; Khatham
Al-Dahhak ibn Sufyan al-Kilabi|Banu Kilab
Alqamah ibn Mujazziz|Jeddah ke qareeb sahil
Ali ibn Abi Talib|Tayy; Al-Fuls / Al-Qullus
Ukashah ibn Mihsan|Al-Jinab; Uzrah aur Bali
Khalid ibn al-Walid|Dumat al-Jandal; Ukaydir
Khalid ibn al-Walid|Najran; Banu al-Harith
Ali ibn Abi Talib|Yemen
Jarir ibn Abdullah al-Bajali|Dhu al-Khalasah
Usamah ibn Zayd|Balqa / Sham ki sarhad
Zayd ibn Harithah|Madyan
Salim ibn Umayr|Abu Afak
Umayr ibn Adi|Asma bint Marwan'''
REG=[]
for i,line in enumerate(RAW.splitlines(),1):
    name,place=line.split('|'); honor='Radiyallahu Anhum' if i in (38,47) else 'Radiyallahu Anhu'
    REG.append(f'{i}. {name} {honor} - {place}')
assert len(REG)==61
INDEX='Waddan / Abwa|Buwat|Ushayrah|Badr-ul-Ula / Safwan|Badr-ul-Kubra|Banu Sulaym / Al-Kudr|As-Sawiq|Ghatafan / Dhu Amar|Bahran|Uhud|Hamra-ul-Asad|Banu Nadir|Dhat-ur-Riqa|Badr-ul-Akhirah|Dumat-ul-Jandal|Khandaq|Banu Qurayza|Banu Lihyan|Dhu Qarad|Banu Mustaliq|Hudaybiyyah|Khaybar|Umrat-ul-Qada|Fath-e-Makkah|Hunain|Taif|Tabuk'.split('|')
# Coordinates from approximate city locations, equirectangular schematic, not historic boundaries.
LOC={'Madinah':(39.61,24.47),'Makkah':(39.83,21.42),'Badr':(38.79,23.78),'Uhud':(39.61,24.55),'Khaybar':(39.29,25.70),'Tabuk':(36.57,28.38),'Taif':(40.42,21.27),'Dumat-ul-Jandal':(39.87,29.81),"Mutah":(35.70,31.10),'Hudaybiyyah':(39.62,21.44),'Hunain':(40.15,21.44),'Khandaq':(39.59,24.49)}
def point(ll): return (int(310+(ll[0]-34)*62),int(245+(32-ll[1])*36))
def mapframe(dest,t,master=False):
    im=Image.new('RGB',(W,H),(3,18,19)); d=ImageDraw.Draw(im)
    coast=[(34.7,29.5),(35.0,28.2),(36.5,26.4),(37.8,24.4),(39.2,21.5),(42.8,16.0),(44.0,13.0),(48.0,14.5),(54.0,17.0),(56.0,23.0),(52.0,24.5),(50.0,27.0),(48.0,30.0),(40.0,32.0)]
    d.polygon([point(p) for p in coast],fill=(8,44,34),outline=(129,110,64),width=3)
    text(d,(110,70),'Jazirat-ul-Arab - Naqsha-e-khaka',48,bold=True)
    text(d,(112,140),'Maqamat taqribi hain',28)
    routes=['Badr','Uhud','Khaybar','Makkah','Taif','Tabuk'] if master else [dest]
    a=point(LOC['Madinah'])
    for j,k in enumerate(routes):
        q=max(0,min(1,t*len(routes)-j)) if master else min(1,t*1.45)
        b=point(LOC[k]); c=(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q)
        if q>0:
            d.line([a,c],fill=GOLD,width=5)
            ang=math.atan2(b[1]-a[1],b[0]-a[0]); r=15
            d.polygon([c,(c[0]-r*math.cos(ang-.5),c[1]-r*math.sin(ang-.5)),(c[0]-r*math.cos(ang+.5),c[1]-r*math.sin(ang+.5))],fill=GOLD)
            rad=9+int(5*math.sin(t*30)**2) if q==1 else 7
            d.ellipse((b[0]-rad,b[1]-rad,b[0]+rad,b[1]+rad),outline=GOLD,width=3)
    # Only selected destinations are labelled, avoiding crowded western city clusters.
    labels=['Madinah']+([k for k in routes if k!='Madinah'])
    for j,k in enumerate(labels):
        x,y=point(LOC[k]); d.ellipse((x-5,y-5,x+5,y+5),fill=GOLD)
        dx,dy=(24,-15)
        if k in ('Makkah','Hudaybiyyah','Hunain'): dx,dy=-220,25
        if k=='Uhud': dx,dy=160,-75
        if k=='Khaybar': dx,dy=-185,-55
        if k=='Madinah': dx,dy=80,5
        if k=='Taif': dx,dy=50,40
        d.line([(x,y),(x+dx,y+dy+15)],fill=(100,91,58),width=1)
        if k=='Badr': dx,dy=-170,5
        text(d,(x+dx,y+dy),k,27)
    if t>.7: text(d,(110,940),('Madinah se aham maqamat' if master else dest),46,bold=True)
    return im

def timeline(t):
    im=CACHE['madinah'].copy(); layer=Image.new('RGBA',(W,H),(3,25,20,210)); im=Image.alpha_composite(im.convert('RGBA'),layer).convert('RGB'); d=ImageDraw.Draw(im)
    text(d,(120,150),'Hijri safar - 1 se 11 Hijri',60,bold=True)
    d.line((150,550,1770,550),fill=(68,78,57),width=6)
    d.line((150,550,150+1620*t,550),fill=GOLD,width=8)
    names={2:'Badr',3:'Uhud',5:'Khandaq',6:'Hudaybiyyah',7:'Khaybar',8:'Makkah / Hunain',9:'Tabuk'}
    for yr in range(1,12):
        x=150+(yr-1)*162
        text(d,(x-25,590),str(yr),32)
        if (yr-1)/10<=t:
            d.ellipse((x-8,542,x+8,558),fill=GOLD)
            if yr in names:
                text(d,(max(110,x-70),370 if yr%2 else 710),names[yr],26)
    return im

def listframe(title,lines,t=1,stagger=False):
    im=Image.new('RGB',(W,H),GREEN); d=ImageDraw.Draw(im)
    d.rounded_rectangle((70,60,1850,1020),25,outline=GOLD,width=2)
    text(d,(120,95),title,48,bold=True)
    y=200
    for j,line in enumerate(lines):
        alpha=max(0,min(1,t*len(lines)*2-j)) if stagger else 1
        col=tuple(int(GREEN[k]+(GOLD[k]-GREEN[k])*alpha) for k in range(3))
        for s in textwrap.wrap(line,98):
            text(d,(125,y),s,29,fill=col); y+=39
        y+=17
    assert y<995,(title,y)
    return im
# Chapters with proportional weights. Opening, route and timeline segments are inside part 1.
def ch(title,key,weight=4,route=None): return dict(title=title,key=key,weight=weight,route=route,kind='scene')
PARTS=[
[ch('Islam ke Ghazwat','title',.35),dict(title='Naqsha-e-safar',kind='master',weight=.55),dict(title='Hijri safar',kind='timeline',weight=.45),ch('Madinah - Pas-e-manzar','madinah',.45),ch('Badr - Pas-e-manzar','caravan',.7),ch('Ghazwa-e-Badr - 2 Hijri','badr',5,'Badr'),ch('Banu Qaynuqa','madinah',2),ch('Ghazwa-e-Uhud - 3 Hijri','uhud',5,'Uhud'),ch('Banu Nadir','madinah',2)],
[ch('Khandaq / Ahzab - 5 Hijri','khandaq',5,'Khandaq'),ch('Banu Qurayza','khandaq',3),ch('Sulh-e-Hudaybiyyah - 6 Hijri','hudaybiyyah',5,'Hudaybiyyah'),ch('Ghazwa-e-Khaybar - 7 Hijri','khaybar',5,'Khaybar'),ch('Fath-e-Makkah - 8 Hijri','makkah',5,'Makkah'),ch('Ghazwa-e-Hunain - 8 Hijri','hunain',5,'Hunain')],
[ch('Muhasara-e-Taif - 8 Hijri','taif',5,'Taif'),ch('Ghazwa-e-Tabuk - 9 Hijri','tabuk',5,'Tabuk')]+[dict(title=f'Ghazwat ki fehrist - {i+1}',kind='list',lines=[f'{j+1}. {INDEX[j]}' for j in range(i,min(i+7,27))],weight=1.4) for i in range(0,27,7)]+[ch('Banu Qaynuqa / Wadi-ul-Qura','madinah',.5)],
[],
[ch(t,k,w) for t,k,w in [('Izafi muhimmaat','madinah',1),('Ridda','battlefield',2),('Yamama','battlefield',3),('Quran ki jama','lantern',2),('Iraq ki muhim','battlefield',3),('Yarmuk','battlefield',4),('Qadisiyyah','palace',4),('Madain','palace',3),('Nahavand','battlefield',3),('Bait al-Maqdis','battlefield',2),('Misr','battlefield',2),('Ifriqiya','battlefield',2),('Cyprus','ships',2),('Dhat al-Sawari','ships',3),('Jamal','battlefield',2),('Siffin','battlefield',2)]],
[ch('Siffin / Tahkim','battlefield',4),ch('Ammar ibn Yasir Radiyallahu Anhu','battlefield',2),ch('Nahrawan','battlefield',3),ch('Sabaq aur rehnumai','lantern',4),ch('Hawalay aur source notes','lantern',3),ch('Fikr-e-Akhirat','lantern',.6)]
]
# Six entries per readable card, with Mu'tah's own scenic insert counted in its share.
for i in range(0,61,6):
    PARTS[3].append(dict(title=f'Saraya ki fehrist - {i+1} se {min(i+6,61)}',kind='register',lines=REG[i:i+6],weight=len(REG[i:i+6])))
    if i<=37<i+6:
        PARTS[3].append(ch('Mutah - 8 Hijri','mutah',1.5))
        PARTS[3][-1]['subtitle']="Zayd ibn Haritha, Jafar ibn Abi Talib, Abdullah ibn Rawaha Radiyallahu Anhum"
# Decode each source separately to preserve actual spoken samples (MP3 delay/padding removed).
DURS=[]; pcm=[]
for i in range(1,7):
    p=TMP/f'part{i}.wav'
    run(['ffmpeg','-v','warning','-y','-i',f'audio/ghazwat-part{i}.mp3','-vn','-ar','48000','-ac','2','-c:a','pcm_s16le',p])
    import wave
    with wave.open(str(p)) as a: n=a.getnframes(); DURS.append(Fraction(n,48000))
    pcm.append(p)
with wave.open(str(TMP/'narration.wav'),'wb') as out:
    out.setnchannels(2); out.setsampwidth(2); out.setframerate(48000)
    for p in pcm:
        with wave.open(str(p)) as a: out.writeframes(a.readframes(a.getnframes()))
TOTAL=sum(DURS); NF=math.ceil(TOTAL*FPS)
# Plan in integer frames, rounded only at cumulative part boundaries.
PLAN=[]; previous=0; elapsed=Fraction(0)
for part,chapters in enumerate(PARTS,1):
    elapsed+=DURS[part-1]; end=round(elapsed*FPS) if part<6 else NF
    available=end-previous; weights=sum(c['weight'] for c in chapters); used=0
    for j,c0 in enumerate(chapters):
        c=c0.copy(); n=round(available*sum(x['weight'] for x in chapters[:j+1])/weights)-used
        c.update(part=part,start=previous+used,frames=n); used+=n
        if c.get('route'):
            r=c.copy(); r.update(kind='map',title=c['route'],frames=min(250,n//3)); PLAN.append(r)
            c['start']+=r['frames']; c['frames']-=r['frames']
        PLAN.append(c)
    previous=end
assert sum(c['frames'] for c in PLAN)==NF
# Camera shots <=20 seconds, four alternating motions.
SHOTS=[]
for c in PLAN:
    n=c['frames']; count=math.ceil(n/500)
    for j in range(count):
        a=round(n*j/count); b=round(n*(j+1)/count)
        s=c.copy(); s.update(start=c['start']+a,frames=b-a,first=(j==0)); SHOTS.append(s)
PRESET='medium'; CRF=20
MAXRATE=max(300,int((1_850_000_000*8/float(TOTAL)-192000)/1000))
def encoding(): return ['-c:v','libx264','-preset',PRESET,'-crf',str(CRF),'-maxrate',f'{MAXRATE}k','-bufsize',f'{MAXRATE*2}k','-pix_fmt','yuv420p','-r','25','-threads','2','-bf','0','-an']
def still(s,idx):
    im=CACHE[s['key']].copy()
    sub=s.get('subtitle')
    if s['title']=='Islam ke Ghazwat':
        return panel(im,s['title'],['Badr se Tabuk tak - Mukammal Documentary'],True)
    if s['title']=='Fikr-e-Akhirat': return panel(im,s['title'],['Dekhne ka shukriya'],True)
    subs=textwrap.wrap(sub,95) if sub else []
    return panel(im,s['title'],subs)
def frame(s,t):
    k=s['kind']
    if k=='map': return mapframe(s['title'],t)
    if k=='master': return mapframe('Tabuk',t,True)
    if k=='timeline': return timeline(t)
    if k in ('list','register'): return listframe(s['title'],s['lines'],t,k=='register')
    return still(s,0)
def render(s,idx,path,bench=False):
    n=s['frames']; sec=n/FPS; k=s['kind']; fade=min(.4,sec/4)
    if k=='scene':
        p=TMP/f'base-{idx}.png'; still(s,idx).save(p)
        motions=[("1+0.06*on/%d"%n,'iw/2-iw/zoom/2','ih/2-ih/zoom/2'),("1.06-0.06*on/%d"%n,'iw/2-iw/zoom/2','ih/2-ih/zoom/2'),('1.06',f'(iw-iw/zoom)*on/{n}','ih/2-ih/zoom/2'),('1.06',f'(iw-iw/zoom)*(1-on/{n})','ih/2-ih/zoom/2')]
        z,x,y=motions[idx%4]
        vf=f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s=1920x1080:fps=25,fade=t=in:st=0:d={fade},fade=t=out:st={sec-fade}:d={fade},setsar=1"
        run(['ffmpeg','-v','warning','-y','-i',p,'-vf',vf,'-frames:v',n,*encoding(),path]); p.unlink()
    else:
        # PNG sequence through pipe: no large intermediate sequence retained on disk.
        import io
        cmd=['ffmpeg','-v','warning','-y','-f','image2pipe','-framerate','25','-vcodec','png','-i','-','-vf',f'fade=t=in:st=0:d={fade},fade=t=out:st={sec-fade}:d={fade},setsar=1','-frames:v',str(n),*encoding(),str(path)]
        proc=sp.Popen(cmd,stdin=sp.PIPE)
        for f in range(n):
            im=frame(s,f/max(1,n-1)); buf=io.BytesIO(); im.save(buf,format='PNG',compress_level=1); proc.stdin.write(buf.getvalue())
        proc.stdin.close(); assert proc.wait()==0
# Benchmark the actual 1080p scene path for 60 seconds, conservative overhead allowance.
bench=ch('Ghazwa-e-Badr - 2 Hijri','badr'); bench.update(frames=1500)
t0=time.monotonic(); render(bench,0,TMP/'benchmark.mp4',True); cost=time.monotonic()-t0
estimate=cost/60*float(TOTAL)*1.6
if estimate>17000: PRESET='fast'; CRF=21
if estimate>26000: PRESET='veryfast'; CRF=21
print(json.dumps(dict(benchmark_seconds=cost,estimated_seconds=estimate,preset=PRESET,crf=CRF,total=float(TOTAL))),flush=True)
(TMP/'benchmark.mp4').unlink()
files=[]
for idx,s in enumerate(SHOTS):
    p=TMP/f'shot-{idx:04}.mp4'; render(s,idx,p); files.append(p)
    if s['first']:
        # Extract every chapter/card/animation at a clear, fully revealed point.
        run(['ffmpeg','-v','error','-y','-ss',max(.5,s['frames']/25*.8),'-i',p,'-frames:v','1',QA/f'card-{idx:03}.png'])
    print(f'RENDER {idx+1}/{len(SHOTS)}',flush=True)
(TMP/'concat.txt').write_text(''.join("file '"+p.name+"'\n" for p in files))
run(['ffmpeg','-v','warning','-y','-f','concat','-safe','0','-i',TMP/'concat.txt','-i',TMP/'narration.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-bsf:v',f"setts=pts=N*1920:dts=N*1920:duration=if(eq(N\,{NF-1})\,{int(TOTAL*48000)-(NF-1)*1920}\,1920):time_base=1/48000",'-video_track_timescale','48000','-movie_timescale','48000','-c:a','aac','-b:a','192k','-t',f'{float(TOTAL):.9f}','-movflags','+faststart',OUT/'Islam-ke-Ghazwat.mp4'])
# Container validation. CFR 25 fps can represent duration only to 40ms; audio is sample-exact.
p=probe(OUT/'Islam-ke-Ghazwat.mp4'); v=next(x for x in p['streams'] if x['codec_type']=='video'); a=next(x for x in p['streams'] if x['codec_type']=='audio')
assert (v['width'],v['height'],v['pix_fmt'],v['r_frame_rate'])==(1920,1080,'yuv420p','25/1')
assert abs(float(p['format']['duration'])-float(TOTAL))<.000002
assert (OUT/'Islam-ke-Ghazwat.mp4').stat().st_size<2_000_000_000
meta=dict(resolution=[1920,1080],fps=25,total_audio_duration=float(TOTAL),total_video_duration=float(p['format']['duration']),duration_tolerance_seconds=.000002,audio_samples=int(TOTAL*48000),audio_sample_rate=48000,part_durations=[float(x) for x in DURS],timing_method='Proportional chapter estimates, not transcription. 25 fps with sample-exact shortened terminal video sample.',preset=PRESET,crf=CRF,benchmark_seconds=cost,chapters=[dict(part=c['part'],title=c['title'],kind=c['kind'],start=c['start']/25,end=(c['start']+c['frames'])/25) for c in PLAN])
(OUT/'metadata.json').write_text(json.dumps(meta,indent=2))
starts=[0]; z=0
for d in DURS: z+=float(d); starts.append(z)
samples=[('title',3),('opening-map',min(starts[1]*.045,30)),('opening-timeline',min(starts[1]*.08,60)),('index',next(c['start']/25+5 for c in PLAN if c['kind']=='list')),('register',next(c['start']/25+8 for c in PLAN if c['kind']=='register')),('closing',float(TOTAL)-3)]
samples += [(f'part-{i+1}',starts[i]+float(DURS[i])*.5) for i in range(6)]
for i,(name,t) in enumerate(samples,1): run(['ffmpeg','-v','error','-y','-ss',t,'-i',OUT/'Islam-ke-Ghazwat.mp4','-frames:v','1',OUT/f'sample-{i:02}-{name}.png'])
thumb=panel(CACHE['title'],'ISLAM KE GHAZWAT',[],True).resize((1280,720),Image.Resampling.LANCZOS); thumb.save(OUT/'thumbnail.png')
(OUT/'youtube-metadata.txt').write_text('''Title: Islam ke Ghazwat | Badr se Tabuk tak | Fikr-e-Akhirat

Description:
Seerah, ghazwat aur saraya ki tareekhi documentary. Rashidun daur ke aham waqiat aur sabaq bhi shamil hain.
Rasoolullah Sallallahu Alaihi Wasallam aur Sahaba-e-Kiram Radiyallahu Anhum ke zikr mein adab malhooz rakhein.
Tasaveer aur naqshay tamseeli hain. Bab ke auqat taqribi hain; lafz-ba-lafz tarjuma ya subtitles nahin.
Tareekhi riwayat ke darajat mukhtalif hain. Aalim ke review ke baad hi nashr karein.
Koi music nahin. Channel: Fikr_e_Akhirat_77

Tags: Islam ke Ghazwat, Seerah, Badr, Uhud, Khandaq, Khaybar, Tabuk, Roman Urdu, Islamic history, Fikr e Akhirat
''')
print('SUCCESS',json.dumps(meta),flush=True)

# Publish inspectable contact sheets of every extracted chapter/animation card.
review_files=sorted(QA.glob('card-*.png'))
for start in range(0,len(review_files),4):
    sheet=Image.new('RGB',(1920,1160),(3,18,19))
    sd=ImageDraw.Draw(sheet)
    for pos,pth in enumerate(review_files[start:start+4]):
        x=(pos%2)*960; y=(pos//2)*580
        sheet.paste(Image.open(pth).resize((960,540)),(x,y))
        sd.text((x+12,y+545),pth.stem,font=ImageFont.truetype(FONT,24),fill=GOLD)
    sheet.save(OUT/f'review-sheet-{start//4+1:02}.png')
(OUT/'metadata-readable.txt').write_text(json.dumps(meta,indent=2))
