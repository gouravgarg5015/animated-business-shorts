#!/usr/bin/env python3
"""Full Collector Rate video on approved scene-sample-v2 system.
Rigged characters (seth/beta/bahu/munim/babu), speaker-turn mouth,
word-by-word yellow captions, info cards, no top title, polished bg set."""
import math, subprocess, wave, struct, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.expanduser("~/workspace/content/sethji-sample1/background"))
from chandni_chowk import draw_street, draw_shop_interior, draw_office

W,H,FPS=1080,1920,30
AUDIO="/tmp/cr_voice/full_voice.mp3"
DUR=46.532449
FRAMES=int(DUR*FPS)
OUTDIR=os.path.expanduser("~/workspace/content/sethji-sample1/.frames_full_v2"); os.makedirs(OUTDIR,exist_ok=True)
FB="/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"
FR="/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"
def font(s,bold=True): return ImageFont.truetype(FB if bold else FR,int(s))

subprocess.run(["ffmpeg","-y","-v","error","-i",AUDIO,"-ar","16000","-ac","1","/tmp/full_voice.wav"],check=True)
w=wave.open("/tmp/full_voice.wav"); n=w.getnframes(); sr=w.getframerate()
samples=struct.unpack("<%dh"%n,w.readframes(n)); amp=[]
for f in range(FRAMES):
    a=int(f/FPS*sr); b=int((f+1)/FPS*sr); seg=samples[a:b] or [0]
    amp.append(min(1.0,(sum(s*s for s in seg)/len(seg))**0.5/6000))

def clamp(x,a=0,b=1): return max(a,min(b,x))
def ease(x): x=clamp(x); return 1-(1-x)**3
def lerp(a,b,x): return a+(b-a)*x

# scene boundaries
S4,S5,S6,S7,S8=14.973,19.829,26.384,32.629,38.126
LINES=[(0.0,5.9,"नवासी लाख का प्लॉट, इक्यानवे लाख में क्यों लिया? फिर भी सबसे सस्ता पड़ा!"),
       (6.3,9.9,"चांदनी चौक की दुकान पर बेटा खुश था। प्लॉट नवासी लाख में मिल गया!"),
       (10.1,14.72,"लेकिन सेठ जी बोले, रजिस्ट्री इक्यानवे लाख पर होगी। सब बोले, दो लाख बर्बाद!"),
       (S4,S4+4.61,"बहू ने लाल डायरी खोली। सरकारी सर्कल रेट था, पूरे एक करोड़!"),
       (S5,S5+6.31,"नियम ये है, सरकारी रेट से दस प्रतिशत से ज़्यादा नीचे रजिस्ट्री हुई, तो फर्क पर टैक्स लगेगा।"),
       (S6,S6+6.0,"नवासी पर रजिस्ट्री होती, तो ग्यारह लाख का फर्क, और टैक्स करीब साढ़े तीन लाख!"),
       (S7,S7+5.25,"इक्यानवे लाख पर फर्क दस प्रतिशत के अंदर रहा। टैक्स बच गया!"),
       (S8,DUR,"दो लाख ज़्यादा दिए, साढ़े तीन लाख बचाए। जुगाड़ से दुकान चलती है, नियम से दुकान बचती है। कहानी काल्पनिक, नियम असली।")]

def limb(d,x,y,length,angle,width,color,hand=None):
    ex,ey=x+math.sin(angle)*length,y+math.cos(angle)*length
    d.line([x,y,ex,ey],fill=color,width=int(width))
    d.ellipse([ex-width*0.55,ey-width*0.55,ex+width*0.55,ey+width*0.55],fill=hand or color)
    return ex,ey

KINDS={
 "seth": dict(skin=(196,138,96),kurta=(250,246,235),pant=(245,240,228),must=105),
 "beta": dict(skin=(222,164,116),kurta=(66,150,190),pant=(52,64,110),must=62),
 "bahu": dict(skin=(232,176,132),kurta=(214,64,92),pant=(160,40,70),must=0),
 "munim":dict(skin=(210,152,108),kurta=(238,222,188),pant=(120,100,80),must=70),
 "babu": dict(skin=(204,146,102),kurta=(170,200,225),pant=(80,85,100),must=66),
}

def character(d,cx,ground,s,kind,t,pose):
    K=KINDS[kind]; skin=K["skin"]; kurta=K["kurta"]
    bob=abs(math.sin(t*10))*10 if pose.get("walk") is not None else math.sin(t*2.2)*4
    jump=pose.get("jump",0); gy=ground-jump
    hip_y=gy-300*s-bob*0.4
    d.ellipse([cx-150*s,ground-28,cx+150*s,ground+28],fill=(160,122,84))
    if pose.get("walk") is not None:
        ph=pose["walk"]*math.pi*6; la,ra=math.sin(ph)*0.55,math.sin(ph+math.pi)*0.55
    else: la,ra=-0.14,0.14
    limb(d,cx-45*s,hip_y,290*s,la,52*s,K["pant"],(90,55,35))
    limb(d,cx+45*s,hip_y,290*s,ra,52*s,K["pant"],(90,55,35))
    torso_top=hip_y-300*s-bob*0.6
    d.rounded_rectangle([cx-125*s,torso_top,cx+125*s,hip_y+40*s],radius=45*s,fill=kurta,outline=(60,45,35),width=int(6*s))
    if kind=="seth":
        d.polygon([(cx-125*s,torso_top+10*s),(cx-30*s,torso_top+10*s),(cx-55*s,hip_y+40*s),(cx-125*s,hip_y+40*s)],fill=(150,60,50))
        d.polygon([(cx+125*s,torso_top+10*s),(cx+30*s,torso_top+10*s),(cx+55*s,hip_y+40*s),(cx+125*s,hip_y+40*s)],fill=(150,60,50))
    if kind=="bahu":  # sari drape + gold border
        d.polygon([(cx-125*s,torso_top+30*s),(cx+125*s,torso_top+150*s),(cx+125*s,hip_y+40*s),(cx-125*s,hip_y+40*s)],fill=(178,38,72))
        d.line([cx-125*s,torso_top+30*s,cx+125*s,torso_top+150*s],fill=(245,190,70),width=int(14*s))
    if kind=="munim":  # pen in pocket
        d.rectangle([cx+52*s,torso_top+90*s,cx+108*s,torso_top+150*s],outline=(120,95,70),width=int(4*s))
        d.line([cx+88*s,torso_top+70*s,cx+88*s,torso_top+120*s],fill=(40,60,160),width=int(9*s))
    for i in range(3):
        d.ellipse([cx-9*s,torso_top+(70+i*75)*s,cx+9*s,torso_top+(88+i*75)*s],fill=(70,55,40))
    sh_y=torso_top+55*s
    limb(d,cx-115*s,sh_y,250*s,pose["armL"],58*s,(60,45,35),skin)
    limb(d,cx+115*s,sh_y,250*s,pose["armR"],58*s,(60,45,35),skin)
    ex,ey=limb(d,cx-115*s,sh_y,250*s,pose["armL"],44*s,kurta,skin)
    ex2,ey2=limb(d,cx+115*s,sh_y,250*s,pose["armR"],44*s,kurta,skin)
    if pose.get("finger"):
        d.line([ex2,ey2,ex2+6*s,ey2-72*s],fill=skin,width=int(20*s))
    if pose.get("diary"):  # laal diary in left hand
        d.rounded_rectangle([ex-95*s,ey-130*s,ex+95*s,ey+40*s],radius=14*s,fill=(196,36,36),outline=(120,20,20),width=int(6*s))
        d.rectangle([ex-95*s,ey-130*s,ex-70*s,ey+40*s],fill=(150,26,26))
        d.text((ex+12*s,ey-45*s),"डायरी",font=font(44*s),fill=(255,230,180),anchor="mm")
    if pose.get("calc"):
        d.rounded_rectangle([ex-80*s,ey-120*s,ex+80*s,ey+30*s],radius=12*s,fill=(60,62,72),outline=(30,30,38),width=int(5*s))
        d.rectangle([ex-62*s,ey-104*s,ex+62*s,ey-58*s],fill=(190,230,190))
        for r in range(3):
            for c in range(3):
                d.ellipse([ex-52*s+c*42*s,ey-44*s+r*36*s,ex-24*s+c*42*s,ey-16*s+r*36*s],fill=(235,235,235))
    shake=math.sin(t*14)*14*s if pose.get("head_shake") else 0
    nod=math.sin(t*5)*10*s if pose.get("nod") else 0
    hx=cx+shake+pose.get("head_tilt",0)*40*s
    hy=torso_top-165*s-bob*0.8+nod; r=165*s
    d.ellipse([hx-r,hy-r,hx+r,hy+r],fill=skin,outline=(60,45,35),width=int(7*s))
    d.ellipse([hx-r-24*s,hy-30*s,hx-r+22*s,hy+42*s],fill=skin,outline=(60,45,35),width=int(5*s))
    d.ellipse([hx+r-22*s,hy-30*s,hx+r+24*s,hy+42*s],fill=skin,outline=(60,45,35),width=int(5*s))
    expr=pose["expr"]
    if kind=="seth":
        d.pieslice([hx-r-8*s,hy-r-58*s,hx+r+8*s,hy+r*0.55],180,360,fill=(238,120,40),outline=(160,70,20),width=int(6*s))
        for i in range(-2,3):
            d.arc([hx-r+i*28*s,hy-r-52*s,hx+r+i*28*s,hy+r*0.5],185,355,fill=(200,85,25),width=int(9*s))
        d.ellipse([hx-42*s,hy-r-78*s,hx+42*s,hy-r-6*s],fill=(250,150,55),outline=(160,70,20),width=int(5*s))
    elif kind=="bahu":
        d.pieslice([hx-r,hy-r-20*s,hx+r,hy+r*0.75],180,360,fill=(38,28,26))
        d.rectangle([hx-r,hy-r*0.45,hx-r+34*s,hy+r*0.8],fill=(38,28,26))
        d.rectangle([hx+r-34*s,hy-r*0.45,hx+r,hy+r*0.8],fill=(38,28,26))
        d.ellipse([hx-46*s,hy-r-64*s,hx+46*s,hy-r+10*s],fill=(38,28,26))  # bun
        d.ellipse([hx-13*s,hy-84*s,hx+13*s,hy-58*s],fill=(220,40,50))  # bindi
        for sgn in (-1,1):
            d.ellipse([hx+sgn*(r+2*s)-14*s,hy+36*s,hx+sgn*(r+2*s)+14*s,hy+72*s],fill=(245,190,70))
    elif kind=="munim":
        d.pieslice([hx-r,hy-r-10*s,hx+r,hy+r*0.5],180,360,fill=(90,85,80))
        d.ellipse([hx-95*s,hy-r-26*s,hx+95*s,hy-r+64*s],fill=skin)  # bald top
    else:
        d.pieslice([hx-r,hy-r-16*s,hx+r,hy+r*0.62],180,360,fill=(35,30,28))
        d.rectangle([hx-r,hy-r*0.42,hx+r,hy-r*0.30],fill=(35,30,28))
    brow_y=hy-52*s
    if expr=="shock":
        d.arc([hx-105*s,brow_y-42*s,hx-30*s,brow_y+18*s],200,340,fill=(40,30,25),width=int(11*s))
        d.arc([hx+30*s,brow_y-42*s,hx+105*s,brow_y+18*s],200,340,fill=(40,30,25),width=int(11*s))
    elif expr=="stern":
        d.line([hx-105*s,brow_y-18*s,hx-32*s,brow_y+12*s],fill=(40,30,25),width=int(13*s))
        d.line([hx+105*s,brow_y-18*s,hx+32*s,brow_y+12*s],fill=(40,30,25),width=int(13*s))
    else:
        d.arc([hx-105*s,brow_y-30*s,hx-30*s,brow_y+22*s],200,340,fill=(40,30,25),width=int(10*s))
        d.arc([hx+30*s,brow_y-30*s,hx+105*s,brow_y+22*s],200,340,fill=(40,30,25),width=int(10*s))
    blink=1 if (t%3.1)<0.12 else 0
    for sgn in (-1,1):
        exx=hx+sgn*68*s; eyy=hy-8*s
        if blink:
            d.line([exx-34*s,eyy,exx+34*s,eyy],fill=(40,30,25),width=int(9*s))
        else:
            er=42*s if expr=="shock" else 36*s
            d.ellipse([exx-er,eyy-er*1.15,exx+er,eyy+er*1.15],fill=(255,255,255),outline=(60,45,35),width=int(5*s))
            look=pose.get("look",0)*14*s
            d.ellipse([exx-15*s+look,eyy-15*s,exx+15*s+look,eyy+15*s],fill=(30,25,22))
            d.ellipse([exx-5*s+look,eyy-11*s,exx+6*s+look,eyy],fill=(255,255,255))
    if kind in ("munim","babu"):  # glasses
        for sgn in (-1,1):
            exx=hx+sgn*68*s; eyy=hy-8*s
            d.ellipse([exx-52*s,eyy-52*s,exx+52*s,eyy+52*s],outline=(50,45,45),width=int(7*s))
        d.line([hx-16*s,hy-14*s,hx+16*s,hy-14*s],fill=(50,45,45),width=int(7*s))
    d.arc([hx-20*s,hy+18*s,hx+24*s,hy+66*s],300,110,fill=(150,95,60),width=int(7*s))
    d.ellipse([hx-132*s,hy+42*s,hx-82*s,hy+78*s],fill=(240,150,130))
    d.ellipse([hx+82*s,hy+42*s,hx+132*s,hy+78*s],fill=(240,150,130))
    mw=K["must"]*s
    if mw:
        d.pieslice([hx-mw,hy+52*s,hx,hy+118*s],0,180,fill=(45,35,30))
        d.pieslice([hx,hy+52*s,hx+mw,hy+118*s],0,180,fill=(45,35,30))
    m=pose["mouth"]; my=hy+112*s
    if expr=="shock" and m>0.08:
        d.ellipse([hx-30*s,my-6*s,hx+30*s,my+58*s],fill=(120,45,40),outline=(70,35,30),width=int(5*s))
    elif expr=="shock":
        d.line([hx-30*s,my+22*s,hx+30*s,my+22*s],fill=(90,45,35),width=int(10*s))
    elif m>0.08:
        mh=14*s+m*52*s
        d.rounded_rectangle([int(hx-46*s),int(my),int(hx+46*s),int(my+mh)],radius=int(min(22*s,mh/2)),fill=(130,50,45),outline=(70,35,30),width=int(5*s))
        d.rectangle([hx-40*s,my+3*s,hx+40*s,my+16*s],fill=(255,255,255))
    else:
        d.arc([hx-52*s,my-26*s,hx+52*s,my+42*s],15,165,fill=(90,45,35),width=int(9*s))
    if expr=="shock":
        sx2=hx+r*0.92; sy2=hy-40*s+((t*160)%70)*s
        d.polygon([(sx2,sy2-34*s),(sx2-20*s,sy2+16*s),(sx2+20*s,sy2+16*s)],fill=(110,190,240))
        d.ellipse([sx2-20*s,sy2,sx2+20*s,sy2+34*s],fill=(110,190,240))

def card(d,cx,cy,scale,lines):
    if scale<=0: return
    w,h=680*scale,220*scale
    d.rounded_rectangle([cx-w/2+10,cy-h/2+14,cx+w/2+10,cy+h/2+14],radius=28*scale,fill=(0,0,0))
    d.rounded_rectangle([cx-w/2,cy-h/2,cx+w/2,cy+h/2],radius=28*scale,fill=(255,252,240),outline=(178,52,44),width=max(2,int(7*scale)))
    d.text((cx,cy-52*scale),lines[0],font=font(46*scale,False),fill=(90,70,55),anchor="mm")
    d.text((cx,cy+44*scale),lines[1],font=font(72*scale),fill=(198,40,36),anchor="mm")

def pop(t,start): 
    p=clamp((t-start)/0.35); return ease(p)*(1+0.18*math.sin(p*math.pi))

def captions(d,t):
    for a,b,text in LINES:
        if a<=t<b:
            words=text.split(); frac=clamp((t-a)/(b-a)); cur=min(len(words)-1,int(frac*len(words)))
            rows=[words[i:i+6] for i in range(0,len(words),6)]
            idx=0
            for ri,row in enumerate(rows):
                widths=[d.textbbox((0,0),wd,font=font(58))[2] for wd in row]
                total=sum(widths)+22*(len(row)-1); x=(W-total)/2; y=1660+ri*82
                for wd,wdw in zip(row,widths):
                    col=(255,214,40) if idx==cur else (255,255,255)
                    for dx,dy in [(-3,0),(3,0),(0,-3),(0,3)]:
                        d.text((x+dx,y+dy),wd,font=font(58),fill=(20,16,12))
                    d.text((x,y),wd,font=font(58),fill=col)
                    x+=wdw+22; idx+=1
            return

for f in range(FRAMES):
    t=f/FPS; a=amp[f]
    scene=Image.new("RGB",(W,H),(135,190,235)); d=ImageDraw.Draw(scene)
    if t<S4:  # scenes 1-3 street, same as approved v2
        angle=0 if t<6.3 else 1
        cam_x=clamp(t/6.3) if angle==0 else clamp((t-6.3)/8.4)
        draw_street(d,t,cam_x,angle)
        if t<1.4:
            p=ease(t/1.4); bx=lerp(-180,320,p)
            bpose=dict(walk=t/1.4,armL=math.sin(t*13)*0.5,armR=math.sin(t*13+3.1)*0.5,expr="smile",mouth=0,look=0.6)
        elif t<6.0:
            bx=320; bpose=dict(walk=None,armL=0.35,armR=2.35+math.sin(t*6)*0.12,expr="happy",mouth=0,look=0.8,jump=abs(math.sin(t*5))*14)
        elif t<10.0:
            bx=320; bpose=dict(walk=None,armL=-2.7-math.sin(t*7)*0.2,armR=2.7+math.sin(t*7)*0.2,expr="happy",mouth=a,jump=abs(math.sin(t*6.5))*46,look=0.3)
        else:
            bx=320; bpose=dict(walk=None,armL=-1.2,armR=1.2,expr="shock",mouth=0,look=1.0,head_tilt=0.25)
        character(d,bx,1580,0.92,"beta",t,bpose)
        if t<10.0:
            spose=dict(walk=None,armL=0.55,armR=-0.55,expr="smile",mouth=0,look=-0.5,head_tilt=math.sin(t*1.6)*0.12)
        else:
            spose=dict(walk=None,armL=0.4,armR=2.95,expr="stern",mouth=a,look=-0.8,head_shake=(t<12.2),finger=True)
        character(d,745,1600,1.0,"seth",t+0.7,spose)
        if 0.9<t<10.0: card(d,540,385,pop(t,0.9),("प्लॉट मिला","सिर्फ ₹89 लाख"))
        elif t>=10.15: card(d,540,385,pop(t,10.15),("सेठ जी का फैसला","रजिस्ट्री ₹91 लाख"))
    elif t<S5:  # scene 4 bahu diary, shop interior
        lt=t-S4; draw_shop_interior(d,t,clamp(lt/4.6))
        speaking = lt>1.9
        if lt<1.2:
            p=ease(lt/1.2); bx=lerp(-180,340,p)
            bpose=dict(walk=lt/1.2,armL=-0.9,armR=0.4,expr="smile",mouth=0,diary=True,look=0.6)
        else:
            bx=340; bpose=dict(walk=None,armL=-1.15,armR=2.2+math.sin(t*5)*0.1,expr="stern" if speaking else "smile",
                               mouth=a if speaking else 0,diary=True,look=0.7)
        character(d,bx,1600,0.95,"bahu",t,bpose)
        character(d,760,1600,1.0,"seth",t+0.7,dict(walk=None,armL=0.55,armR=-0.55,expr="smile",mouth=0,look=-0.7,nod=speaking))
        if lt>2.0: card(d,540,360,pop(t,S4+2.0),("सरकारी सर्कल रेट","पूरे ₹1 करोड़"))
    elif t<S6:  # scene 5 office, babu explains
        lt=t-S5; draw_office(d,t,clamp(lt/6.3))
        character(d,330,1600,0.92,"beta",t,dict(walk=None,armL=0.3,armR=-0.3,expr="shock" if lt>3.4 else "smile",mouth=0,look=0.9,head_tilt=0.2))
        # babu stamp slam at start, then palm explain speaking
        slam = 2.6 if lt<0.9 else 1.9+math.sin(t*4)*0.15
        character(d,750,1600,1.0,"babu",t+0.5,dict(walk=None,armL=0.5,armR=slam,expr="stern",mouth=a if lt>0.7 else 0,look=-0.7))
        if lt>0.8: card(d,540,350,pop(t,S5+0.8),("सरकारी नियम","10% का नियम"))
    elif t<S7:  # scene 6 munim hisaab, shop interior
        lt=t-S6; draw_shop_interior(d,t,0.4+0.4*clamp(lt/6))
        character(d,320,1600,0.92,"beta",t,dict(walk=None,armL=-1.1,armR=1.1,expr="shock",mouth=0,look=0.9))
        count=math.sin(t*11)*0.25
        character(d,745,1600,0.98,"munim",t+0.4,dict(walk=None,armL=-1.05,armR=1.6+count,expr="stern",mouth=a,look=-0.4,calc=True,head_tilt=math.sin(t*3)*0.15))
        if lt>1.2: card(d,540,355,pop(t,S6+1.2),("फर्क ₹11 लाख","टैक्स ₹3.5 लाख"))
    elif t<S8:  # scene 7 twist celebrate, street closer
        lt=t-S7; draw_street(d,t,clamp(lt/5.25),1)
        character(d,270,1580,0.9,"beta",t,dict(walk=None,armL=-2.7-math.sin(t*7)*0.2,armR=2.7+math.sin(t*7)*0.2,
                    expr="happy",mouth=0,jump=abs(math.sin(t*6.5))*42,look=0.5))
        character(d,560,1600,1.0,"seth",t+0.7,dict(walk=None,armL=0.6,armR=2.6,expr="happy",mouth=a,look=-0.3,finger=True))
        character(d,850,1580,0.9,"bahu",t+1.2,dict(walk=None,armL=-0.5,armR=0.5,expr="happy",mouth=0,look=-0.6,nod=True))
        if lt>0.6: card(d,540,370,pop(t,S7+0.6),("₹91 लाख पर रजिस्ट्री","टैक्स बच गया!"))
    else:  # scene 8 seekh, full family street
        lt=t-S8; draw_street(d,t,1-clamp(lt/8.4)*0.7,0)
        character(d,215,1580,0.86,"beta",t,dict(walk=None,armL=0.4,armR=-0.4,expr="smile",mouth=0,look=0.6,nod=lt>3))
        character(d,540,1610,1.02,"seth",t+0.7,dict(walk=None,armL=-1.5+math.sin(t*3)*0.12,armR=1.5-math.sin(t*3)*0.12,
                    expr="happy",mouth=a if lt<7.2 else 0,look=0))
        character(d,855,1580,0.86,"bahu",t+1.2,dict(walk=None,armL=-0.45,armR=0.45,expr="smile",mouth=0,look=-0.6,nod=lt>3))
        if lt>3.4: card(d,540,360,pop(t,S8+3.4),("जुगाड़ से दुकान चलती है","नियम से दुकान बचती है"))
    zoom=1+0.05*ease(clamp((t%7)/7))
    cw,ch=int(W/zoom),int(H/zoom); x0=(W-cw)//2; y0=int((H-ch)*0.35)
    frame=scene.crop((x0,y0,x0+cw,y0+ch)).resize((W,H),Image.LANCZOS)
    captions(ImageDraw.Draw(frame),t)
    frame.save(f"{OUTDIR}/f{f:04d}.jpg",quality=90)
    if f%150==0: print(f,FRAMES)

subprocess.run(["ffmpeg","-y","-v","error",
 "-f","lavfi","-i",f"sine=frequency=196:duration={DUR+1}",
 "-f","lavfi","-i",f"sine=frequency=294:duration={DUR+1}",
 "-f","lavfi","-i",f"sine=frequency=392:duration={DUR+1}",
 "-filter_complex",f"[0][1][2]amix=inputs=3,volume=0.035,tremolo=f=2:d=0.4,afade=t=in:d=1,afade=t=out:st={DUR-1.2}:d=1[bgm]",
 "-map","[bgm]","/tmp/bgm_full.wav"],check=True)
out=os.path.expanduser("~/workspace/content/sethji-sample1/collector-rate-full-v2.mp4")
subprocess.run(["ffmpeg","-y","-v","error","-framerate","30","-i",f"{OUTDIR}/f%04d.jpg",
 "-i",AUDIO,"-i","/tmp/bgm_full.wav",
 "-filter_complex","[1:a][2:a]amix=inputs=2:duration=first:weights=1 0.7[a]",
 "-map","0:v","-map","[a]","-c:v","libx264","-pix_fmt","yuv420p","-r","30",
 "-c:a","aac","-shortest",out],check=True)
print("DONE",out)
