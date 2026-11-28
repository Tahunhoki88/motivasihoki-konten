from PIL import Image, ImageDraw, ImageFont
import math, textwrap
W=1080
NAVY=(14,22,48); NAVY2=(28,40,82); GOLD=(232,184,74); CREAM=(250,243,228); MUTED=(170,180,210)
PB="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
IB="/usr/share/fonts/opentype/inter/Inter-Bold.otf"
IM="/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
def F(p,s): return ImageFont.truetype(p,s)
def bg(h=1350):
    im=Image.new("RGB",(W,h),NAVY); d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/h; c=tuple(int(NAVY[i]*(1-t)+NAVY2[i]*t) for i in range(3)); d.line([(0,y),(W,y)],fill=c)
    # soft stars
    import random; random.seed(7)
    for _ in range(60):
        x,y=random.randint(0,W),random.randint(0,h); r=random.choice([1,1,2])
        d.ellipse([x-r,y-r,x+r,y+r],fill=(200,190,150))
    return im,d
def star(d,cx,cy,R,r,fill):
    pts=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rr=R if i%2==0 else r
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    d.polygon(pts,fill=fill)
def center(d,y,text,font,fill,maxw=900,gap=14):
    lines=[]
    for para in text.split("\n"):
        words=para.split(); cur=""
        for w in words:
            t=(cur+" "+w).strip()
            if d.textlength(t,font=font)<=maxw: cur=t
            else: lines.append(cur); cur=w
        lines.append(cur)
    for ln in lines:
        w=d.textlength(ln,font=font); d.text(((W-w)/2,y),ln,font=font,fill=fill)
        y+=font.size+gap
    return y
def handle(d,h):
    f=F(IM,30); t="@motivasihoki"; w=d.textlength(t,font=f); d.text(((W-w)/2,h-80),t,font=f,fill=MUTED)

# 1 profile picture
im=Image.new("RGB",(W,W),NAVY); d=ImageDraw.Draw(im)
for r in range(540,0,-2):
    t=r/540; c=tuple(int(NAVY2[i]*(1-t)+NAVY[i]*t) for i in range(3)); d.ellipse([540-r,540-r,540+r,540+r],fill=c)
d.ellipse([190,190,890,890],outline=GOLD,width=10)
star(d,540,470,190,80,GOLD)
f=F(PB,120); t="HOKI"; w=d.textlength(t,font=f); d.text(((W-w)/2,640),t,font=f,fill=CREAM)
im.save("/home/claude/ig/01_foto_profil.jpg",quality=92)

# 2 single quote post
im,d=bg(); star(d,540,400,70,30,GOLD)
y=center(d,540,"Hoki bukan ditunggu.",F(PB,78),CREAM)
y=center(d,y+10,"Hoki datang ke orang yang sudah siap saat pintunya terbuka.",F(PB,62),GOLD,maxw=880)
center(d,y+60,"Simpan ini buat pengingat besok pagi 🔖".replace(" 🔖",""),F(IM,36),MUTED)
handle(d,1350); im.save("/home/claude/ig/02_post_kutipan.jpg",quality=92)

# 3 carousel
slides=[("5 KEBIASAAN","yang bikin 2027 jadi tahun hokimu","Geser →"),
("1","Tulis 3 target kecil, bukan 1 target raksasa","Target kecil bikin kamu menang tiap minggu. Menang kecil = semangat besar."),
("2","Bangun 30 menit lebih awal","Waktu tenang sebelum dunia ramai adalah waktu paling produktif."),
("3","Pilih lingkaran yang bikin kamu tumbuh","Kamu adalah rata-rata dari 5 orang yang paling sering kamu temui."),
("4","Berani coba satu hal baru tiap bulan","Kesempatan sering menyamar jadi hal yang belum pernah kamu coba."),
("5","Bersyukur sebelum tidur","Orang yang bersyukur lebih peka melihat peluang di sekitarnya."),
("Kebiasaan nomor berapa","yang mau kamu mulai duluan?","Tulis di komentar 👇".replace(" 👇","") )]
for i,(a,b,c) in enumerate(slides,1):
    im,d=bg()
    if i==1:
        star(d,540,460,80,34,GOLD)
        y=center(d,600,a,F(PB,96),GOLD); y=center(d,y+10,b,F(PB,64),CREAM,maxw=860)
        center(d,y+80,c,F(IB,40),MUTED)
    elif i==len(slides):
        y=center(d,520,a,F(PB,70),CREAM,maxw=880); y=center(d,y,b,F(PB,70),GOLD,maxw=880)
        center(d,y+70,c,F(IB,44),MUTED)
    else:
        d.ellipse([440,330,640,530],fill=GOLD); f=F(PB,120); w=d.textlength(a,font=f); d.text(((W-w)/2,338),a,font=f,fill=NAVY)
        y=center(d,630,b,F(PB,68),CREAM,maxw=880); center(d,y+50,c,F(IM,42),MUTED,maxw=860,gap=18)
    f=F(IM,28); t=f"{i}/{len(slides)}"; d.text((W-110,60),t,font=f,fill=MUTED)
    handle(d,1350); im.save(f"/home/claude/ig/03_carousel_{i}.jpg",quality=92)

# 4 pick a number
im,d=bg(); y=center(d,230,"PILIH SATU ANGKA",F(PB,72),GOLD)
y=center(d,y,"Itu pesan hokimu minggu ini ✨".replace(" ✨",""),F(IM,40),CREAM)
for j,(n,x) in enumerate([("1",210),("2",540),("3",870)]):
    d.rounded_rectangle([x-140,530,x+140,930],radius=36,fill=NAVY2,outline=GOLD,width=6)
    star(d,x,660,55,23,GOLD)
    f=F(PB,150); w=d.textlength(n,font=f); d.text((x-w/2,720),n,font=f,fill=CREAM)
center(d,1020,"Jawabannya ada di caption.\nTulis angkamu di komentar!",F(IB,44),CREAM,gap=18)
handle(d,1350); im.save("/home/claude/ig/04_post_pilih_angka.jpg",quality=92)
print("ok")
