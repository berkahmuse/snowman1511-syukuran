#!/usr/bin/env python3
"""Snowman ice-cream seller sitting INSIDE his open freezer cart.
Deterministic PIL illustration -> /output/entry.png (1024x1024).
Badge: https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/berkahmuse/snowman1511-syukuran/rank.svg
"""
import math, os
from PIL import Image, ImageDraw, ImageFilter

S = 2
W = 1024 * S
img = Image.new("RGB", (W, W), (140, 220, 240))
d = ImageDraw.Draw(img, "RGBA")

def C(c, a=255): return c + (a,)
def lerp(a, b, t): return tuple(int(a[i] + (b[i]-a[i])*t) for i in range(3))
def sc(v): return v * S
def box(x0,y0,x1,y1): return [x0*S,y0*S,x1*S,y1*S]
def ell(x0,y0,x1,y1,fill,outline=None,width=1):
    d.ellipse(box(x0,y0,x1,y1), fill=fill, outline=outline, width=int(width*S))
def circ(x,y,r,fill,outline=None,width=1): ell(x-r,y-r,x+r,y+r,fill,outline,width)
def rrect(x0,y0,x1,y1,r,fill,outline=None,width=1):
    d.rounded_rectangle(box(x0,y0,x1,y1), radius=r*S, fill=fill, outline=outline, width=int(width*S))
def poly(pts,fill,outline=None,width=1):
    d.polygon([(x*S,y*S) for x,y in pts], fill=fill)
    if outline:
        d.line([(x*S,y*S) for x,y in pts]+[(pts[0][0]*S,pts[0][1]*S)], fill=outline, width=int(width*S), joint="curve")
def line(pts,fill,width=6):
    d.line([(x*S,y*S) for x,y in pts], fill=fill, width=int(width*S), joint="curve")
    for x,y in (pts[0],pts[-1]): circ(x,y,width/2,fill)
def arc(x0,y0,x1,y1,a0,a1,fill,width=6):
    d.arc(box(x0,y0,x1,y1), a0, a1, fill=fill, width=int(width*S))
def bez(p0,p1,p2,p3,n=40):
    pts=[]
    for i in range(n+1):
        t=i/n; u=1-t
        pts.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],
                    u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    return pts
def blob(cx,cy,rx,ry,fill,wob=0.08,seed=1):
    pts=[]
    for i in range(48):
        a=2*math.pi*i/48
        r=1+wob*math.sin(a*3+seed)+wob*0.6*math.cos(a*5+seed*2)
        pts.append((cx+rx*r*math.cos(a), cy+ry*r*math.sin(a)))
    poly(pts,fill)

# ---------- sky / sea / sand ----------
strip=Image.new("RGB",(1,1024))
for y in range(1024):
    col = lerp((86,196,235),(205,245,248),min(1,y/560)) if y<560 else lerp((250,224,160),(246,196,120),(y-560)/464)
    strip.putpixel((0,y),col)
img.paste(strip.resize((W,W)),(0,0)); d=ImageDraw.Draw(img,"RGBA")
# sea band
rrect(-20,452,1044,612,30,C((38,170,205)))
for i,(x,y,w) in enumerate([(60,500,150),(300,532,190),(620,498,170),(830,545,160),(140,565,200),(520,575,180)]):
    arc(x,y,x+w,y+34,0,180,C((255,255,255),150),5)
    arc(x+30,y+16,x+w-20,y+44,0,180,C((160,230,245),160),4)
# sand foam edge
blob(512,612,560,42,C((255,248,220)),0.03,3)
for x in range(30,1000,90):
    ell(x,596+((x//90)%2)*10,x+70,622+((x//90)%2)*10,C((255,255,255),170))

# sun top-right, big, rays
sx,sy=872,138
for i in range(12):
    a=2*math.pi*i/12+0.2
    x1,y1=sx+118*math.cos(a),sy+118*math.sin(a)
    x2,y2=sx+168*math.cos(a),sy+168*math.sin(a)
    line([(x1,y1),(x2,y2)],C((255,190,60),210),16)
circ(sx,sy,104,C((255,205,64)))
circ(sx,sy,88,C((255,222,92)))
# sun face: smug grin (the antagonist)
circ(sx-32,sy-14,9,C((150,90,20))); circ(sx+34,sy-14,9,C((150,90,20)))
arc(sx-36,sy-6,sx+38,sy+52,15,165,C((150,90,20)),7)
circ(sx-58,sy+18,15,C((255,160,90),160)); circ(sx+58,sy+18,15,C((255,160,90),160))
# heat waves between sun and snowman
for (x,y) in [(705,245),(752,325),(688,405)]:
    pts=[(x+13*math.sin(t*0.62), y+t*6) for t in range(19)]
    line(pts,C((255,140,60),175),8)
# clouds
for (cx,cy,s) in [(150,120,1.0),(360,72,0.7),(640,96,0.55)]:
    for dx,dy,r in [(-70,10,42),(-25,-16,56),(35,-8,50),(80,12,38)]:
        circ(cx+dx*s,cy+dy*s,r*s,C((255,255,255),235))
    rrect(cx-105*s,cy, cx+112*s,cy+42*s,20*s,C((255,255,255),235))
# distant sailboat + palm silhouette left
poly([(92,470),(150,470),(138,492),(104,492)],C((230,90,80)))
poly([(120,468),(120,408),(152,468)],C((255,255,255)))
poly([(116,468),(116,424),(92,468)],C((255,214,120)))
line([(120,405),(120,472)],C((120,80,50)),5)

# ground shadow under cart
ell(150,852,900,962,C((190,140,80),110))
ell(210,872,850,948,C((170,120,70),90))

# melting snowy footprints trail from left
for i,(x,y) in enumerate([(70,930),(150,898),(96,862),(185,838)]):
    blob(x,y,34-i*3,15,C((255,255,255),200),0.12,i+2)
    blob(x+18,y+8,16,8,C((170,225,245),170),0.1,i)

# ---------- open freezer lid (behind, leaning left) ----------
poly([(238,585),(150,330),(330,268),(392,560)],C((255,250,240)),C((210,170,150)),4)
poly([(258,560),(190,352),(322,306),(368,540)],C((190,235,242)))
# frost stars on lid
for (x,y) in [(255,380),(310,430),(240,480),(330,350)]:
    for a in (0,60,120):
        dx,dy=20*math.cos(math.radians(a)),20*math.sin(math.radians(a))
        line([(x-dx,y-dy),(x+dx,y+dy)],C((255,255,255),220),5)
    circ(x,y,5,C((255,255,255)))
# lid handle
arc(205,300,285,360,180,360,C((240,110,110)),10)

# ---------- snowman torso emerging (behind cart front, above rim) ----------
# belly / chest
blob(512,575,185,165,C((248,252,255)),0.02,5)
blob(512,575,185,165,C((200,228,245),0),0.02,5)
# soft shading right side (sun side warm, left cool)
ell(585,455,695,690,C((255,232,200),90))
ell(340,470,450,680,C((185,220,245),80))
# coal buttons
for y in (545,605,660): circ(512,y,13,C((45,50,70)))
# vendor bowtie
poly([(512,505),(452,478),(452,532)],C((240,80,100)))
poly([(512,505),(572,478),(572,532)],C((240,80,100)))
circ(512,505,16,C((200,50,80)))
# teal vendor scarf separating head from torso
arc(392,448,628,560,15,165,C((35,165,175)),34)
arc(392,448,628,560,15,165,C((90,205,210)),14)
poly([(420,528),(472,540),(462,618),(414,604)],C((35,165,175)))
for yy in (560,586): line([(418,yy),(466,yy+8)],C((255,220,110)),7)

# ---------- head (BIG) ----------
hx,hy,hr=500,330,172
# melt drip behind right cheek first
blob(hx+150,hy+95,34,86,C((240,250,255)),0.10,7)
blob(hx+158,hy+185,20,42,C((225,245,255)),0.1,8)
circ(hx,hy,hr,C((252,253,255)))
# shading: cool left crescent, warm right
ell(hx-hr,hy-hr+30,hx-40,hy+hr-10,C((190,224,248),85))
ell(hx+55,hy-hr+25,hx+hr,hy+hr-20,C((255,236,205),80))
circ(hx,hy,hr,C((0,0,0),0))
# re-cover centre to keep face clean
ell(hx-125,hy-140,hx+125,hy+150,C((252,253,255),235))
# drip ON right face running down
blob(hx+128,hy+38,24,74,C((235,248,255)),0.12,9)
line([(hx+132,hy-28),(hx+140,hy+70),(hx+132,hy+128)],C((205,238,252)),13)
circ(hx+132,hy+150,15,C((205,238,252)))
circ(hx+128,hy+118,6,C((255,255,255)))
# sweat drops flying (pretending not melting)
for (x,y,r) in [(hx+196,hy-70,14),(hx+228,hy+6,11),(hx-205,hy-38,12)]:
    poly([(x,y-r*1.7),(x-r,y+r*0.4),(x+r,y+r*0.4)],C((140,215,250)))
    circ(x,y+r*0.45,r,C((140,215,250)))
    circ(x-r*0.35,y+r*0.2,r*0.32,C((255,255,255)))
# vendor cap, tilted look via offset stripes
d.pieslice(box(hx-128,hy-205,hx+128,hy-35),180,360,fill=C((255,255,255)))
for i in range(-3,4):
    x=hx+i*36
    def dome(dx): return (hy-120)-85*math.sqrt(max(0.0,1-(dx/128)**2))+4
    poly([(x,dome(i*36)),(x+18,dome(i*36+18)),(x+26,hy-118),(x-8,hy-118)],C((240,90,110)))
arc(hx-128,hy-205,hx+128,hy-35,180,360,C((215,70,95)),5)
# cap brim
ell(hx-140,hy-138,hx+150,hy-92,C((240,90,110)))
ell(hx-140,hy-138,hx+150,hy-104,C((255,130,150)))
circ(hx,hy-198,17,C((255,205,64)))
# eyes: left wink-ish proud, right wide; raised brows
arc(hx-108,hy-58,hx-38,hy-6,200,340,C((40,45,65)),10)   # wink arc
circ(hx+72,hy-34,17,C((40,45,65)))
circ(hx+78,hy-41,6,C((255,255,255)))
arc(hx-112,hy-92,hx-34,hy-48,205,330,C((40,45,65)),8)  # brow
arc(hx+38,hy-100,hx+112,hy-56,210,335,C((40,45,65)),8)
# carrot nose, drooping from heat
poly([(hx-6,hy-8),(hx+118,hy+34),(hx-2,hy+30)],C((250,130,40)))
poly([(hx-6,hy-8),(hx+118,hy+34),(hx+40,hy+16)],C((255,160,70)))
for t in (0.35,0.6,0.82):
    x=hx-4+122*t; y=hy+2+30*t
    line([(x,y-8),(x+4,y+10)],C((215,95,25)),5)
circ(hx+118,hy+36,7,C((190,225,250)))  # drip off nose tip
# big proud grin (open smile)
d.pieslice(box(hx-92,hy+18,hx+72,hy+138),8,168,fill=C((120,45,55)))
d.pieslice(box(hx-70,hy+58,hx+50,hy+132),0,180,fill=C((245,120,140)))  # tongue
arc(hx-92,hy+18,hx+72,hy+138,8,168,C((40,45,65)),8)
# teeth
rrect(hx-58,hy+90,hx+38,hy+112,8,C((255,255,255)))
line([(hx-10,hy+92),(hx-10,hy+110)],C((220,200,200)),4)
# rosy cheeks
circ(hx-118,hy+52,30,C((255,150,160),150))
circ(hx+122,hy+62,26,C((255,150,160),130))
blob(hx+150,hy+118,30,58,C((238,250,255)),0.12,11)  # slumping right cheek
circ(hx+150,hy+186,16,C((205,238,252)))
circ(hx+118,hy+205,10,C((205,238,252)))

# ---------- arms (twig) ----------
# left arm raised holding a cone high, proud
line(bez((360,545),(265,500),(215,420),(228,330)),C((110,72,42)),17)
line([(228,330),(196,292)],C((110,72,42)),11)
line([(228,330),(258,296)],C((110,72,42)),11)
line([(228,330),(226,288)],C((110,72,42)),11)
# right arm reaching out handing cone to crab queue
line(bez((655,555),(770,540),(845,585),(878,655)),C((110,72,42)),17)
line([(878,655),(912,632)],C((110,72,42)),11)
line([(878,655),(916,668)],C((110,72,42)),11)
line([(878,655),(900,692)],C((110,72,42)),11)

def cone(cx,cy,s,flavour,tilt=0):
    """ice cream cone, tip down, scoop centre cx,cy; returns (layer, xy)"""
    lw,lh=int(170*s*S),int(240*s*S)
    layer=Image.new("RGBA",(lw,lh),(0,0,0,0)); ld=ImageDraw.Draw(layer)
    ox,oy=85*s,85*s  # scoop centre in local 1024-space units
    def L(x,y): return ((ox+x*s)*S,(oy+y*s)*S)
    def LB(x0,y0,x1,y1): return [(ox+x0*s)*S,(oy+y0*s)*S,(ox+x1*s)*S,(oy+y1*s)*S]
    ld.polygon([L(-42,18),L(42,18),L(0,128)],fill=C((232,170,95)))
    for i in range(-2,3):
        ld.line([L(i*20,26),L(i*7,112)],fill=C((196,130,62)),width=max(1,int(5*s*S)))
        ld.line([L(-38,40+abs(i)*16),L(38,40+abs(i)*16)],fill=C((205,142,72),160),width=max(1,int(4*s*S)))
    ld.ellipse(LB(-52,-52,52,38),fill=C(flavour))
    for dx in (-34,-12,12,34):
        ld.ellipse(LB(dx-13,16,dx+13,48),fill=C(flavour))
    ld.ellipse(LB(-34,-44,2,-12),fill=C((255,255,255),110))
    ld.ellipse(LB(-13,-72,13,-46),fill=C((225,45,75)))
    ld.ellipse(LB(-7,-67,2,-58),fill=C((255,255,255),180))
    for (dx,dy,col) in [(-28,-18,(255,90,120)),(8,-30,(80,190,240)),(26,-6,(255,205,60)),(-6,2,(120,220,140)),(34,-34,(180,120,255))]:
        ld.line([L(dx,dy),L(dx+11,dy+5)],fill=C(col),width=max(1,int(6*s*S)))
    if tilt: layer=layer.rotate(tilt,center=(ox*S,oy*S),resample=Image.BICUBIC)
    return layer,(int((cx-ox)*S),int((cy-oy)*S))

def paste(item):
    global img,d
    layer,xy=item
    img.paste(layer,xy,layer)
    d=ImageDraw.Draw(img,"RGBA")

paste(cone(228,262,1.05,(255,150,185),tilt=8))     # held high
paste(cone(898,622,0.92,(150,225,190),tilt=-14))   # being handed over

# ---------- freezer cart front ----------
# interior rim (open top) behind front panel
ell(215,585,825,700,C((38,120,140)))
ell(240,600,800,688,C((70,175,195)))
# rows of colourful cones inside freezer around his waist
flavours=[(255,150,185),(150,225,190),(255,220,110),(180,160,255),(255,170,110),(140,210,250)]
for i,fx in enumerate([285,360,655,730]):
    paste(cone(fx,622,0.62,flavours[i%len(flavours)],tilt=(-6 if i%2 else 6)))
# cold vapour curls rising from freezer
for (x,y,s) in [(300,560,1.0),(705,548,1.1),(620,585,0.8),(395,590,0.75)]:
    pts=bez((x,y),(x-34*s,y-44*s),(x+36*s,y-78*s),(x-6*s,y-128*s))
    line(pts,C((255,255,255),165),15*s)
    line(pts,C((210,242,252),140),8*s)
for (x,y,r) in [(270,668,26),(345,682,20),(455,690,24),(585,688,22),(690,680,26),(765,666,20)]:
    poly([(x-r,y),(x-r*0.4,y-r*0.8),(x+r*0.5,y-r*0.7),(x+r,y),(x+r*0.4,y+r*0.55),(x-r*0.5,y+r*0.5)],C((215,245,252)),C((160,215,235)),3)
    circ(x-r*0.25,y-r*0.3,5,C((255,255,255)))
# front panel
rrect(215,660,825,885,36,C((255,248,232)),C((215,175,145)),4)
# pastel stripes on panel
for i,x in enumerate(range(245,800,74)):
    col=[(255,183,197),(168,230,207),(255,224,150),(170,215,250)][i%4]
    rrect(x,690,x+40,855,18,C(col),)
rrect(215,660,825,712,26,C((240,110,125)))
rrect(215,660,825,688,26,C((255,145,160)))
# big scoop emblem on cart (no text/logo): cone medallion centre
circ(520,782,66,C((255,255,255)),C((240,110,125)),7)
paste(cone(520,758,0.55,(255,150,185)))
# handle + wheels
line([(825,720),(905,700)],C((150,110,80)),13)
circ(905,700,14,C((240,110,125)))
for wx in (300,735):
    circ(wx,902,46,C((70,70,90)))
    circ(wx,902,30,C((240,240,245)))
    circ(wx,902,12,C((240,110,125)))
    for a in range(0,360,60):
        line([(wx,902),(wx+26*math.cos(math.radians(a)),902+26*math.sin(math.radians(a)))],C((180,185,200)),6)
# melt puddle spilling from cart bottom
blob(520,928,215,34,C((190,232,250),215),0.10,4)
blob(430,922,90,20,C((255,255,255),200),0.12,6)
circ(700,918,10,C((255,255,255),220)); circ(360,936,8,C((255,255,255),200))

# ---------- crab queue (customers) bottom right ----------
def crab(cx,cy,s,body=(245,110,80),reach=False):
    ell(cx-52*s,cy-30*s,cx+52*s,cy+34*s,C(body))
    ell(cx-52*s,cy-30*s,cx+52*s,cy+8*s,C(lerp(body,(255,255,255),0.25)))
    # legs
    for side in (-1,1):
        for i in range(3):
            line([(cx+side*44*s,cy+(6+i*10)*s),(cx+side*(72+i*8)*s,cy+(26+i*12)*s)],C(lerp(body,(120,40,30),0.35)),8*s)
    # claws
    for side in (-1,1):
        ax,ay=(cx+side*66*s, cy-52*s) if (reach and side==-1) else (cx+side*62*s, cy-34*s)
        line([(cx+side*40*s,cy-8*s),(ax,ay+16*s)],C(body),11*s)
        circ(ax,ay,24*s,C(body))
        poly([(ax,ay-6*s),(ax+side*30*s,ay-30*s),(ax+side*8*s,ay+8*s)],C(lerp(body,(255,255,255),0.2)))
    # eye stalks, eager
    for side in (-1,1):
        line([(cx+side*18*s,cy-26*s),(cx+side*22*s,cy-52*s)],C(body),7*s)
        circ(cx+side*22*s,cy-58*s,13*s,C((255,255,255)))
        circ(cx+side*22*s-3*s,cy-60*s,6*s,C((40,45,65)))
    arc(cx-18*s,cy-8*s,cx+18*s,cy+20*s,15,165,C((120,45,40)),5*s)
    circ(cx-32*s,cy+4*s,9*s,C((255,160,150),160)); circ(cx+32*s,cy+4*s,9*s,C((255,160,150),160))

crab(905,815,1.05,reach=True)                 # front crab reaching for cone
crab(812,925,0.78,(250,140,90))
crab(935,955,0.62,(240,95,95))
# coin in front crab's other claw
circ(972,762,17,C((255,205,64)),C((215,160,40)),4)
circ(972,762,9,C((255,228,130)))

# ---------- seagull customer left, already got a cone ----------
gx,gy=118,742
ell(gx-58,gy-34,gx+62,gy+42,C((255,255,255)))
ell(gx-58,gy-34,gx+62,gy+6,C((225,235,245)))
poly([(gx-52,gy-6),(gx-108,gy-34),(gx-46,gy+22)],C((200,215,230)))  # wing/tail
circ(gx+48,gy-44,34,C((255,255,255)))
poly([(gx+76,gy-48),(gx+118,gy-36),(gx+76,gy-26)],C((250,150,50)))  # beak
circ(gx+56,gy-54,6,C((40,45,65)))
arc(gx+34,gy-72,gx+72,gy-44,200,330,C((40,45,65)),5)
line([(gx-6,gy+40),(gx-6,gy+72)],C((250,150,50)),7)
line([(gx+24,gy+40),(gx+24,gy+72)],C((250,150,50)),7)
line([(gx-18,gy+74),(gx+6,gy+74)],C((250,150,50)),7)
line([(gx+12,gy+74),(gx+36,gy+74)],C((250,150,50)),7)
paste(cone(gx+96,gy-78,0.55,(255,220,110),tilt=16))
# starfish + shells foreground
def star(cx,cy,r,col):
    pts=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rr=r if i%2==0 else r*0.48
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    poly(pts,C(col))
    circ(cx,cy,r*0.2,C((255,255,255),160))
star(88,972,34,(250,150,90)); star(660,978,24,(255,130,150))
for (x,y) in [(250,972),(600,962),(150,830)]:
    ell(x-24,y-15,x+24,y+15,C((255,205,215)))
    for dx in (-14,0,14): line([(x+dx,y-12),(x+dx*1.4,y+12)],C((235,150,170)),4)
# beach ball far left
circ(66,640,42,C((255,255,255)))
d.pieslice(box(24,598,108,682),-60,60,fill=C((240,90,110)))
d.pieslice(box(24,598,108,682),120,240,fill=C((80,190,240)))
circ(66,640,10,C((255,220,110)))

# gentle vignette warmth
vig=Image.new("L",(W,W),0); vd=ImageDraw.Draw(vig)
vd.ellipse(box(-260,-260,1284,1284),fill=255)
vig=vig.filter(ImageFilter.GaussianBlur(35*S))
warm=Image.new("RGB",(W,W),(255,214,160))
img=Image.composite(img,Image.blend(img,warm,0.16),vig)

out=img.resize((1024,1024),Image.LANCZOS)
os.makedirs("/output",exist_ok=True)
out.save("/output/entry.png",optimize=True)
print("wrote /output/entry.png", out.size)
