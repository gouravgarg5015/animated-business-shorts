#!/usr/bin/env python3
"""Reusable Chandni Chowk street background set for the animated shorts factory.
Layered parallax: sky/clouds/birds, distant skyline, mid buildings both sides
with perspective depth, shop fronts + signboards, balconies, windows, hanging
wires, street lamps, rickshaw, hand cart, crowd silhouettes, road foreground.
Usage: draw_street(draw, t, cam_x, angle) on a 1080x1920 canvas.
  cam_x: 0..1 camera pan across street (parallax layers move at diff speeds)
  angle: 0 = wide street, 1 = closer shop-front angle (mid-scene cut)
"""
import math
from PIL import ImageFont

W, H = 1080, 1920
FB = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"
def _font(s): return ImageFont.truetype(FB, s)
def _lerp(a, b, x): return a + (b - a) * x

SIGNS = [("सेठ जी की दुकान", (178,52,44)), ("मिठाई भंडार", (30,120,90)),
         ("कपड़ा बाज़ार", (40,80,160)), ("चाय वाला", (200,120,30)),
         ("सर्राफ़ा", (130,60,140)), ("किताब घर", (60,140,60))]

def _building(d, x, base, w, h, color, sign, t, detail=1.0):
    top = base - h
    # side face (perspective depth)
    d.polygon([(x+w, top+26), (x+w+52, top+64), (x+w+52, base), (x+w, base)],
              fill=tuple(max(0,c-38) for c in color), outline=(110,80,60), width=3)
    d.rectangle([x, top, x+w, base], fill=color, outline=(110,80,60), width=4)
    d.rectangle([x-8, top-16, x+w+8, top+8], fill=tuple(max(0,c-55) for c in color))  # parapet
    # windows with frames + AC units
    cols = max(2, int(w//120)); rows = max(2, int(h//230))
    for r in range(rows):
        wy = top + 46 + r*(h-320)/max(1,rows)
        for c in range(cols):
            wx = x + 26 + c*(w-90)/max(1,cols-1 if cols>1 else 1)
            d.rectangle([wx, wy, wx+62, wy+84], fill=(150,195,220), outline=(95,75,60), width=4)
            d.line([wx+31, wy, wx+31, wy+84], fill=(95,75,60), width=3)
            if (r+c) % 3 == 0:
                d.rectangle([wx+6, wy+88, wx+56, wy+112], fill=(225,225,220), outline=(140,140,140), width=2)
        # balcony rail
        by = wy + 118
        d.line([x+14, by, x+w-14, by], fill=(90,70,55), width=5)
        for bx in range(int(x+22), int(x+w-16), 26):
            d.line([bx, by, bx, by+34], fill=(90,70,55), width=3)
        # clothes drying on balcony
        for k, cc in enumerate([(220,90,80),(240,190,70),(90,160,220)]):
            cx0 = x + 40 + k*86 + ((r*37) % 40)
            if cx0 < x+w-70:
                sway = math.sin(t*2.2 + r + k)*4
                d.rectangle([cx0+sway, by+4, cx0+52+sway, by+52], fill=cc)
    # shop front: signboard + awning + shutter/door + goods
    sy = base - 300
    name, sc = sign
    d.rectangle([x+2, sy-4, x+w-2, sy+78], fill=tuple(min(255,c+55) for c in sc))  # sign glow rim
    d.rectangle([x+6, sy, x+w-6, sy+74], fill=sc, outline=(70,50,40), width=4)
    d.text((x+w/2, sy+38), name, font=_font(42), fill=(255,248,220), anchor="mm")
    # marigold garland under signboard
    for gx in range(int(x+26), int(x+w-20), 34):
        gy = sy + 88 + 16*math.sin(math.pi*(gx-x)/max(1,w))
        d.ellipse([gx-11, gy-11, gx+11, gy+11], fill=(255,150,30) if (gx//34) % 2 else (255,196,40),
                  outline=(200,110,20), width=2)
    # vertical hanging sign at building edge
    vx = x + w - 58
    d.rectangle([vx, sy-190, vx+46, sy-20], fill=sc, outline=(70,50,40), width=3)
    for vi, ch in enumerate(name.replace(" ", "")[:4]):
        d.text((vx+23, sy-158+vi*42), ch, font=_font(32), fill=(255,248,220), anchor="mm")
    for i in range(8):
        c = (214,72,58) if i % 2 == 0 else (250,240,220)
        aw = (w-24)/8
        d.polygon([(x+12+i*aw, sy+74), (x+12+(i+1)*aw, sy+74),
                   (x+12+(i+1)*aw-10, sy+132), (x+12+i*aw+10, sy+132)], fill=c)
    d.rectangle([x+w*0.36, sy+140, x+w*0.64, base], fill=(96,62,40), outline=(70,45,28), width=5)
    for gx in (x+22, x+w-150):
        d.rectangle([gx, sy+150, gx+128, base-24], fill=(175,208,222), outline=(120,85,55), width=5)
        for r in range(3):
            d.line([gx, sy+210+r*52, gx+128, sy+210+r*52], fill=(120,85,55), width=4)
            for k in range(3):
                d.rectangle([gx+12+k*40, sy+168+r*52, gx+40+k*40, sy+206+r*52],
                            fill=[(220,90,70),(240,180,60),(90,170,110),(90,130,210)][(k+r)%4])

def _rickshaw(d, x, y, s, t):
    bob = math.sin(t*7)*2
    d.ellipse([x, y+bob, x+90*s, y+90*s+bob], outline=(50,45,45), width=int(7*s))
    d.ellipse([x+190*s, y+bob, x+280*s, y+90*s+bob], outline=(50,45,45), width=int(7*s))
    d.line([x+45*s, y+45*s+bob, x+150*s, y-70*s+bob], fill=(60,60,60), width=int(7*s))
    d.line([x+235*s, y+45*s+bob, x+150*s, y-70*s+bob], fill=(60,60,60), width=int(7*s))
    d.rounded_rectangle([x+120*s, y-150*s+bob, x+300*s, y-60*s+bob], radius=18*s, fill=(240,180,50), outline=(120,80,30), width=int(5*s))
    d.pieslice([x+110*s, y-235*s+bob, x+310*s, y-95*s+bob], 180, 360, fill=(190,60,50), outline=(120,40,35), width=int(5*s))
    d.line([x+60*s, y-60*s+bob, x+120*s, y-105*s+bob], fill=(60,60,60), width=int(6*s))  # handle

def _cart(d, x, y, s):
    d.rectangle([x, y, x+300*s, y+34*s], fill=(150,100,60), outline=(100,65,40), width=int(5*s))
    for k in range(5):
        d.ellipse([x+18*s+k*56*s, y-58*s, x+72*s+k*56*s, y+2*s],
                  fill=[(240,140,50),(220,70,60),(250,200,70)][k%3], outline=(150,90,40), width=int(3*s))
    for wx in (x+45*s, x+215*s):
        d.ellipse([wx, y+34*s, wx+64*s, y+98*s], outline=(70,55,40), width=int(8*s))
        d.line([wx+32*s, y+34*s, wx+32*s, y+98*s], fill=(70,55,40), width=int(4*s))
    d.line([x+300*s, y+10*s, x+370*s, y+70*s], fill=(100,65,40), width=int(8*s))

def _crowd(d, t, pan, base):
    for i in range(9):
        x = ((i*173 + t*(14 if i % 2 else -18)) % 1250) - 90 + pan
        y = base + (i % 3)*16; s = 0.55 + (i % 3)*0.1
        col = [(90,100,130),(130,90,90),(90,130,100),(120,110,80)][i % 4]
        bob = abs(math.sin(t*6+i))*5
        d.ellipse([x-20*s, y-150*s-bob, x+20*s, y-110*s-bob], fill=(205,160,125), outline=(80,65,55), width=2)
        d.rounded_rectangle([x-26*s, y-112*s-bob, x+26*s, y-38*s], radius=12*s, fill=col)
        d.line([x-10*s, y-40*s, x-16*s+math.sin(t*6+i)*10, y], fill=(70,70,90), width=int(11*s))
        d.line([x+10*s, y-40*s, x+16*s-math.sin(t*6+i)*10, y], fill=(70,70,90), width=int(11*s))

def draw_street(d, t, cam_x=0.0, angle=0):
    """angle 0: wide street pan. angle 1: closer shop-front angle."""
    pan_far = -60*cam_x; pan_mid = -150*cam_x; pan_near = -260*cam_x
    zoom = 1.18 if angle == 1 else 1.0
    base = 1440 if angle == 0 else 1500
    # sky — golden hour (polish pass Dec 25: richer, eye-catching)
    for y in range(0, 1050, 8):
        d.rectangle([0, y, W, y+8], fill=(int(_lerp(72,255,y/1050)),
                                           int(_lerp(140,196,y/1050)),
                                           int(_lerp(225,130,y/1050))))
    for r, alpha_c in [(190,(255,226,150)),(150,(255,214,110)),(112,(255,200,80))]:
        d.ellipse([955-r, 145-r, 955+r, 145+r], fill=alpha_c)  # sun glow halo
    d.ellipse([880, 70, 1030, 220], fill=(255,226,110), outline=(245,180,60), width=6)
    for i, (cx, cy, cs) in enumerate([(180,150,1.0),(560,105,0.75),(820,250,0.6),(330,300,0.55)]):
        cx = (cx + t*9*(i+1)*0.4 + pan_far) % 1250 - 90
        for dx, dy, r in [(0,0,58),(55,10,44),(-55,12,42),(18,-24,40)]:
            d.ellipse([cx+dx*cs-r*cs, cy+dy*cs-r*0.55*cs, cx+dx*cs+r*cs, cy+dy*cs+r*0.55*cs], fill=(255,252,248))
    # birds
    for i in range(7):
        bx = ((i*190 + t*26) % 1250) - 80; by = 130 + (i % 3)*46 + math.sin(t*3+i)*7
        flap = math.sin(t*9+i*1.7)*9
        d.line([bx-20, by+flap, bx, by], fill=(60,65,80), width=4)
        d.line([bx, by, bx+20, by+flap], fill=(60,65,80), width=4)
    # distant skyline + temple dome + minaret-ish tower
    for i, (x, hh, c) in enumerate([(-60,560,(226,200,178)),(200,680,(236,212,186)),
                                    (470,600,(220,192,170)),(730,720,(238,216,190)),(980,620,(228,202,180))]):
        x += pan_far
        d.rectangle([x, 1180-hh, x+250, 1180], fill=c, outline=(165,135,110), width=3)
        for wy in range(1180-hh+44, 1120, 96):
            for wx in range(int(x)+28, int(x)+210, 64):
                d.rectangle([wx, wy, wx+38, wy+54], fill=(140,175,200), outline=(120,105,90), width=2)
    dx = 620 + pan_far
    d.rectangle([dx, 620, dx+130, 1180], fill=(242,224,196), outline=(165,135,110), width=3)
    d.pieslice([dx-24, 470, dx+154, 700], 180, 360, fill=(214,120,70), outline=(160,85,50), width=4)
    d.line([dx+65, 470, dx+65, 420], fill=(160,85,50), width=6)
    d.ellipse([dx+52, 396, dx+78, 424], fill=(240,180,60))
    # mid buildings both sides (main street wall)
    cols = [(255,214,150),(252,190,140),(255,226,170),(250,198,150),(255,220,160),(252,205,145)]
    bw = 430*zoom
    start = -140 + pan_mid - (180 if angle == 1 else 0)
    for i in range(4):
        x = start + i*(bw+36)
        hh = (860 + (i % 2)*120) * zoom
        _building(d, x, base, bw, hh, cols[i % len(cols)], SIGNS[(i + angle*2) % len(SIGNS)], t)
    # hanging wires across street
    for wy, sag in [(430,70),(520,90),(610,60)]:
        pts = [(x, wy + sag*math.sin(math.pi*x/W) + pan_mid*0.02) for x in range(0, W+1, 60)]
        d.line(pts, fill=(55,50,55), width=4)
    for i in range(6):  # wire bulbs / flags
        x = 90 + i*185 + pan_mid*0.3; y = 500 + 80*math.sin(math.pi*x/W)
        d.line([x, y, x, y+30], fill=(55,50,55), width=3)
        d.ellipse([x-13, y+30, x+13, y+60], fill=(255,190,80), outline=(190,130,50), width=3)
    # street lamps
    for lx in (70+pan_near, 990+pan_near):
        d.line([lx, base, lx, base-430], fill=(60,70,80), width=13)
        d.line([lx, base-430, lx+(70 if lx < W/2 else -70), base-462], fill=(60,70,80), width=11)
        hx = lx + (84 if lx < W/2 else -84)
        d.ellipse([hx-30, base-492, hx+30, base-432], fill=(255,214,110), outline=(150,120,60), width=4)
    # road foreground with perspective
    d.polygon([(0, base), (W, base), (W, H), (0, H)], fill=(178,142,104))
    d.polygon([(0, base), (W, base), (W, base+70), (0, base+70)], fill=(205,172,128))  # pavement
    for i in range(6):
        y = base + 120 + i*86
        d.line([0, y, W, y-46], fill=(156,122,88), width=5)
    for i in range(5):  # centre dashes receding
        y = base + 150 + i*105; wdt = 90 + i*46
        d.polygon([(W/2-wdt/2+pan_near*0.15, y), (W/2+wdt/2+pan_near*0.15, y),
                   (W/2+wdt/2+18+pan_near*0.15, y+34), (W/2-wdt/2-18+pan_near*0.15, y+34)],
                  fill=(245,238,215))
    d.ellipse([90, 1590, 990, 1705], fill=(166,130,94))  # character ground patch
    # props + crowd (behind characters)
    _crowd(d, t, pan_mid*0.5, base+58)
    _rickshaw(d, -30+pan_near, base+96, 0.92, t)
    _cart(d, 700+pan_near*0.8, base+52, 0.95)
    # hanging lanterns near shops
    for i, lx in enumerate([240, 540, 840]):
        lx += pan_near*0.6; sway = math.sin(t*2.1+i)*11
        d.line([lx, 760, lx+sway, 830], fill=(80,60,40), width=4)
        d.ellipse([lx+sway-27, 830, lx+sway+27, 898], fill=(255,172,62), outline=(180,100,30), width=4)

def draw_shop_interior(d, t, cam_x=0.0):
    """Inside Seth ji's cloth shop: shelves of fabric rolls, counter, fan, warm light."""
    pan = -90*cam_x
    for y in range(0, 1500, 8):  # warm wall
        d.rectangle([0, y, W, y+8], fill=(int(_lerp(252,240,y/1500)),
                                           int(_lerp(226,196,y/1500)),
                                           int(_lerp(180,140,y/1500))))
    # back shelves with fabric rolls
    for row in range(4):
        sy = 300 + row*210
        d.rectangle([40+pan, sy+150, W-40+pan, sy+172], fill=(130,85,50))
        for k in range(9):
            fx = 70 + k*112 + pan
            col = [(220,80,70),(240,170,50),(80,160,110),(80,120,210),(200,90,160),(250,200,90)][(k+row) % 6]
            d.rounded_rectangle([fx, sy, fx+78, sy+152], radius=20, fill=col, outline=(90,60,45), width=3)
            d.ellipse([fx+14, sy+8, fx+64, sy+40], fill=tuple(min(255,c+45) for c in col))
    # hanging bulb string
    for i in range(7):
        lx = 90 + i*150 + pan*0.5; sway = math.sin(t*2+i)*6
        d.line([lx, 120, lx+sway, 190], fill=(80,60,40), width=3)
        d.ellipse([lx+sway-16, 190, lx+sway+16, 228], fill=(255,205,95), outline=(190,130,50), width=3)
    # ceiling fan
    fx, fy = W/2+pan*0.3, 150
    d.line([fx, 0, fx, fy], fill=(90,80,70), width=8)
    for a in range(3):
        ang = t*9 + a*2.094
        d.line([fx, fy, fx+math.cos(ang)*230, fy+math.sin(ang)*46], fill=(120,105,90), width=26)
    d.ellipse([fx-34, fy-24, fx+34, fy+24], fill=(100,85,70))
    # counter
    d.rectangle([-20, 1400, W+20, 1560], fill=(150,95,55), outline=(100,62,35), width=6)
    d.rectangle([-20, 1400, W+20, 1446], fill=(185,125,75))
    d.rectangle([0, 1560, W, H], fill=(196,158,116))
    for i in range(5):
        d.line([0, 1620+i*70, W, 1590+i*70], fill=(170,132,92), width=4)
    d.ellipse([90, 1590, 990, 1705], fill=(180,144,102))

def draw_office(d, t, cam_x=0.0):
    """Registry/tehsil office: desk, file stacks, notice board, window light."""
    pan = -80*cam_x
    for y in range(0, 1500, 8):
        d.rectangle([0, y, W, y+8], fill=(int(_lerp(228,205,y/1500)),
                                           int(_lerp(232,214,y/1500)),
                                           int(_lerp(220,190,y/1500))))
    # window with light
    wx = 640+pan
    d.rectangle([wx, 240, wx+360, 760], fill=(185,220,240), outline=(110,95,80), width=8)
    d.line([wx+180, 240, wx+180, 760], fill=(110,95,80), width=6)
    d.line([wx, 500, wx+360, 500], fill=(110,95,80), width=6)
    d.polygon([(wx,760),(wx+360,760),(wx+120,1500),(wx-320,1500)], fill=(255,240,190))
    # notice board
    bx = 70+pan
    d.rectangle([bx, 280, bx+430, 820], fill=(250,246,232), outline=(120,85,55), width=8)
    d.rectangle([bx, 280, bx+430, 360], fill=(178,52,44))
    d.text((bx+215, 320), "रजिस्ट्री कार्यालय", font=_font(44), fill=(255,244,210), anchor="mm")
    for r in range(6):
        for c in range(2):
            px, py = bx+34+c*205, 396+r*70
            d.rectangle([px, py, px+170, py+54], fill=(255,255,255), outline=(170,160,145), width=2)
            for ln in range(3):
                d.line([px+14, py+14+ln*14, px+150, py+14+ln*14], fill=(150,150,150), width=3)
    # file stacks
    for sx in (90+pan, 880+pan):
        for i in range(7):
            fy = 1330 - i*44
            d.rectangle([sx+(i%2)*10, fy, sx+190+(i%2)*10, fy+40],
                        fill=[(214,180,130),(190,160,120),(226,196,150)][i % 3],
                        outline=(130,105,75), width=3)
            d.rectangle([sx+20+(i%2)*10, fy+10, sx+90+(i%2)*10, fy+30], fill=(250,246,232))
    # desk
    d.rectangle([-20, 1400, W+20, 1570], fill=(125,85,55), outline=(90,60,38), width=6)
    d.rectangle([-20, 1400, W+20, 1450], fill=(160,112,72))
    d.rectangle([0, 1570, W, H], fill=(188,160,128))
    for i in range(5):
        d.line([0, 1630+i*70, W, 1600+i*70], fill=(164,138,108), width=4)
    d.ellipse([90, 1590, 990, 1705], fill=(174,148,116))
