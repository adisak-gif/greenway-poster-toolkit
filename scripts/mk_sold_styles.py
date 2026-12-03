#!/usr/bin/env python3
"""RE/MAX Greenway JUST SOLD poster styles JS1-JS4 (1080x1080), our own layouts inspired by Photofy RE/MAX
references (no Photofy artwork/wordmarks used). NEVER shows commission or invented claims - only real facts:
property type, location, sale date (sold_date = B1 วันโอนกรรมสิทธิ์), agent.
Input: same deals.json as /workspace/poster/mk_sold.py (cc, property_type, location, agent_name, nickname,
phone, agent_photo, property_photo, sold_date; optional photo_trim=[l,t,r,b] fractions to cut listing watermarks).
  JS1 full-bleed photo, off-white JUST SOLD box + address bar, blue band   (ref photofy_1792849821333)
  JS2 cream/red geometric, navy JUST SOLD tab, inset photo                 (ref photofy_1792849950294)
  JS3 giant red brush-script SOLD!                                         (ref photofy_1792850063972)
  JS4 dark-red hanging ribbon + red arrow address banner                   (ref photofy_1792850181983)
CLI: python3 mk_sold_styles.py deals.json [out_dir] [JS1,JS2,...]"""
import os, re, sys, json, math
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

S = 1080
DEF_TRIM = (0.0, 0.08, 0.0, 0.13)    # listing photos carry a RE/MAX wordmark top-right + agent tag/AI note at the bottom

FORBIDDEN = re.compile(r'commission|คอม|ค่านายหน้า|net_comm|SOLD IN', re.I)

def loc(d): return re.sub(r'\s*:\s*', ' · ', re.sub(r'\s+', ' ', d.get('location') or '')).strip()
def ptype(d): return (d.get('property_type') or '').strip()
def sdate(d): return thai_date(d.get('sold_date'))
def pphoto(d, w, h, fy=0.5, zoom=1.0):
    pp = d.get('property_photo')
    if pp and os.path.exists(pp): return photo(pp, w, h, d.get('photo_focus_y', fy), zoom, trim=tuple(d.get('photo_trim', DEF_TRIM)))
    im = Image.new('RGB', (w, h), SKY); ImageDraw.Draw(im).text((w / 2, h / 2), 'รูปทรัพย์', font=K('Light', 40), fill=GREY, anchor='mm'); return im

def name_block(dr, x, y, d, maxw, cname, cnick, size=36, anchor='l', label=None, label_col=GREY):
    a = 'ms' if anchor == 'm' else ('rs' if anchor == 'r' else 'ls')
    if label: dr.text((x, y + 24), label, font=K('Light', 24), fill=label_col, anchor=a); y += 36
    nm = agent_full(d); nick = agent_nick(d)
    f = fitf(dr, nm, lambda s: K('SemiBold', s), size, maxw, 22)
    if tw(dr, nm + ' ' + nick, f) <= maxw:
        dr.text((x, y + f.size * 1.05), nm + ' ' + nick, font=f, fill=cname, anchor=a); y += int(f.size * 1.4)
    else:
        dr.text((x, y + f.size * 1.05), nm, font=f, fill=cname, anchor=a); y += int(f.size * 1.3)
        fn = K('Regular', int(f.size * 0.9)); dr.text((x, y + fn.size * 1.05), nick, font=fn, fill=cnick, anchor=a); y += int(fn.size * 1.4)
    return y

def phone_pill(dr, x, y, d, bg, fg, size=30, anchor='l'):
    pn = phone_txt(d)
    if not pn: return y
    fp = P('SemiBold', size); t = 'Tel. ' + pn; w = tw(dr, t, fp) + 44; h = int(size * 1.75)
    px = x - w / 2 if anchor == 'm' else (x - w if anchor == 'r' else x)
    dr.rounded_rectangle((px, y, px + w, y + h), h // 2, fill=bg); dr.text((px + w / 2, y + h / 2 + 1), t, font=fp, fill=fg, anchor='mm')
    return y + h

def date_txt(dr, x, y, d, col_lab, col_val, size=28, anchor='l', dot=RED):
    t = sdate(d)
    if not t: return 0
    f1 = K('Regular', size); f2 = K('SemiBold', size); lab = 'ขายแล้ว'
    w = 12 + 12 + tw(dr, lab, f1) + 10 + tw(dr, t, f2)
    if anchor == 'm': x -= w / 2
    elif anchor == 'r': x -= w
    cy = y - size * 0.36; dr.ellipse((x, cy - 6, x + 12, cy + 6), fill=dot); x += 24
    dr.text((x, y), lab, font=f1, fill=col_lab, anchor='ls'); x += tw(dr, lab, f1) + 10
    dr.text((x, y), t, font=f2, fill=col_val, anchor='ls'); return w

# ---------------- JS1 ----------------
def js1(d):
    img = Image.new('RGB', (S, S), BLUE); PB = 790
    img.paste(pphoto(d, S, PB), (0, 0)); dr = ImageDraw.Draw(img)
    logo(img, 36, 32, 122, card=WHITE, pad=12)
    # JUST SOLD box + address bar
    bx0, by0 = 0, 420; f = P('Medium', 96); t = 'JUST SOLD'
    bw = tw(dr, t, f) + 120
    soft_shadow(img, (bx0, by0, bx0 + bw, by0 + 150), 0, alpha=90); dr = ImageDraw.Draw(img)
    dr.rectangle((bx0, by0, bx0 + bw, by0 + 150), fill=OFF)
    dr.rectangle((bx0, by0, bx0 + 14, by0 + 150), fill=RED)
    dr.text((bx0 + 64, by0 + 112), t, font=f, fill=NAVY, anchor='ls')
    addr = ' · '.join(x for x in (ptype(d), loc(d)) if x)
    fa = fitf(dr, addr, lambda s: K('Regular', s), 30, 700, 20); aw = tw(dr, addr, fa) + 90
    dr.rectangle((bx0, by0 + 150, bx0 + aw, by0 + 210), fill=NAVY)
    dr.text((bx0 + 64, by0 + 192), addr, font=fa, fill=WHITE, anchor='ls')
    # band
    dr.rectangle((0, PB, S, PB + 8), fill=RED)
    paste_agent(img, d.get('agent_photo'), S - 200, S, 600, keep=1.25, maxw=380)
    dr = ImageDraw.Draw(img)
    spaced(dr, (46, PB + 56), 'CONGRATULATIONS', P('SemiBold', 22), (190, 208, 255), 5)
    y = name_block(dr, 46, PB + 70, d, 620, WHITE, (215, 225, 255), size=38)
    y = phone_pill(dr, 46, y + 6, d, WHITE, BLUE, 28)
    date_txt(dr, 46, S - 26, d, (200, 214, 255), WHITE, 27, dot=WHITE) if False else None
    if sdate(d):
        date_txt(dr, 440, y - 14, d, (200, 214, 255), WHITE, 27, dot=RED)
    dr.text((46, S - 24), TAGLINE, font=P('MediumItalic', 22), fill=(190, 208, 255), anchor='ls')
    return img

# ---------------- JS2 ----------------
def js2(d):
    img = Image.new('RGB', (S, S), CREAM); dr = ImageDraw.Draw(img)
    dr.polygon([(0, 0), (520, 0), (0, 470)], fill=RED)
    dr.polygon([(0, 0), (300, 0), (0, 270)], fill=DARKRED)
    for i in range(6):   # thin diagonal lines (own pattern)
        o = 560 + i * 26; dr.line((o, 0, 0, o * 0.9), fill=(232, 210, 205), width=3) if False else None
    logo(img, 36, 30, 120, card=WHITE, pad=12)
    # tab
    f = P('ExtraBold', 70); t = 'JUST SOLD'; w = tw(dr, t, f) + 80
    dr.rectangle((S - w, 64, S, 164), fill=NAVY); dr.rectangle((S - w, 164, S, 172), fill=RED)
    dr.text((S - w + 40, 140), t, font=f, fill=WHITE, anchor='ls')
    # inset photo with offset block
    px0, py0, px1, py1 = 60, 236, 760, 700
    dr.rectangle((px0 + 26, py0 + 26, px1 + 26, py1 + 26), fill=RED)
    img.paste(pphoto(d, px1 - px0, py1 - py0), (px0, py0)); dr = ImageDraw.Draw(img)
    dr.rectangle((px0, py0, px1, py1), outline=WHITE, width=8)
    # agent large right
    paste_agent(img, d.get('agent_photo'), 880, S, 760, keep=1.45, maxw=420)
    dr = ImageDraw.Draw(img)
    # details bottom-left
    y = 760
    if ptype(d): w_, h_ = pill(dr, 60, y, ptype(d), K('Medium', 28), RED, WHITE, padx=22); 
    if sdate(d): date_txt(dr, 60 + (w_ if ptype(d) else 0) + 24, y + 34, d, GREY, NAVY, 27)
    y += 62
    fl = fitf(dr, loc(d), lambda s: K('Regular', s), 32, 640, 22); dr.text((60, y + 36), loc(d), font=fl, fill=NAVY, anchor='ls'); y += 56
    dr.rectangle((60, y, 130, y + 5), fill=RED); dr.rectangle((130, y, 200, y + 5), fill=BLUE); y += 16
    y = name_block(dr, 60, y, d, 640, NAVY, GREY, size=34)
    y = phone_pill(dr, 60, y + 2, d, BLUE, WHITE, 28)
    if y < S - 50: dr.text((62, S - 34), 'REMAX GREENWAY · ' + TAGLINE, font=P('MediumItalic', 22), fill=GREY, anchor='ls')
    return img

# ---------------- JS3 ----------------
def js3(d):
    img = Image.new('RGB', (S, S), WHITE); PB = 800
    img.paste(pphoto(d, S, PB, 0.45), (0, 0)); dr = ImageDraw.Draw(img)
    gradient(img, (0, 0, S, 220), (0, 0, 0), 120, 0)
    logo(img, 36, 30, 122, card=WHITE, pad=12)
    # giant brush SOLD!
    lay = Image.new('RGBA', (1000, 420), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    fb = BRUSH(250)
    ld.text((500, 300), 'SOLD!', font=fb, fill=(255, 255, 255, 255), anchor='ms', stroke_width=14, stroke_fill=(255, 255, 255, 255))
    ld.text((500, 300), 'SOLD!', font=fb, fill=RED + (255,), anchor='ms')
    lay = lay.rotate(8, expand=True, resample=Image.BICUBIC)
    sh = lay.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * 0.45)
    ox, oy = 40, 170
    img.paste(Image.new('RGB', lay.size, (0, 0, 0)), (ox + 8, oy + 12), sh); img.paste(lay, (ox, oy), lay)
    dr = ImageDraw.Draw(img)
    # bottom bar
    dr.rectangle((0, PB, S, S), fill=WHITE); dr.rectangle((0, PB, S * 0.5, PB + 10), fill=RED); dr.rectangle((S * 0.5, PB, S, PB + 10), fill=BLUE)
    paste_agent(img, d.get('agent_photo'), S - 190, S, 640, keep=1.25, maxw=360)
    dr = ImageDraw.Draw(img)
    addr = ' '.join(x for x in (ptype(d), loc(d).split(' · ')[-1]) if x)
    fa = fitf(dr, 'ปิดการขาย ' + addr, lambda s: K('SemiBold', s), 34, 680, 22)
    dr.text((44, PB + 62), 'ปิดการขาย ' + addr, font=fa, fill=NAVY, anchor='ls')
    date_txt(dr, 46, PB + 104, d, GREY, NAVY, 26)
    y = name_block(dr, 44, PB + 116, d, 520, RED, GREY, size=32)
    phone_pill(dr, 44, y, d, BLUE, WHITE, 26) if y < S - 40 else None
    return img

# ---------------- JS4 ----------------
def js4(d):
    img = Image.new('RGB', (S, S), WHITE); PB = 850
    img.paste(pphoto(d, S, PB, 0.5), (0, 0)); dr = ImageDraw.Draw(img)
    # hanging ribbon
    rx0, rx1, ry1 = 70, 330, 380
    soft_shadow(img, (rx0, 0, rx1, ry1), 0, blur=16, alpha=120, off=(6, 8)); dr = ImageDraw.Draw(img)
    dr.polygon([(rx0, 0), (rx1, 0), (rx1, ry1), ((rx0 + rx1) / 2, ry1 - 56), (rx0, ry1)], fill=DARKRED)
    dr.line((rx0 + 14, 0, rx0 + 14, ry1 - 14), fill=(200, 60, 70), width=2); dr.line((rx1 - 14, 0, rx1 - 14, ry1 - 14), fill=(200, 60, 70), width=2)
    cx = (rx0 + rx1) / 2
    dr.text((cx, 72), 'JUST', font=P('SemiBold', 40), fill=WHITE, anchor='ms')
    dr.text((cx, 168), 'SOLD', font=P('ExtraBold', 86), fill=WHITE, anchor='ms')
    dr.line((cx - 70, 192, cx + 70, 192), fill=WHITE, width=3)
    if sdate(d):
        dr.text((cx, 236), 'ขายแล้ว', font=K('Light', 28), fill=(255, 220, 220), anchor='ms')
        dr.text((cx, 278), sdate(d), font=K('SemiBold', 32), fill=WHITE, anchor='ms')
    # red arrow banner bottom-right (location)
    addr = ' · '.join(x for x in (ptype(d), loc(d)) if x)
    fa = fitf(dr, addr, lambda s: K('Medium', s), 30, 640, 20); aw = tw(dr, addr, fa) + 80
    ay0, ay1 = PB - 120, PB - 40
    dr.polygon([(S - aw - 40, ay0), (S, ay0), (S, ay1), (S - aw - 40, ay1), (S - aw, (ay0 + ay1) / 2)], fill=RED)
    dr.text((S - 36, ay1 - 26), addr, font=fa, fill=WHITE, anchor='rs')
    # bottom strip
    dr.rectangle((0, PB, S, S), fill=WHITE); dr.rectangle((0, PB, S, PB + 8), fill=DARKRED)
    paste_agent(img, d.get('agent_photo'), 190, S, 560, keep=1.25, maxw=340)
    dr = ImageDraw.Draw(img)
    X = 390
    y = name_block(dr, X, PB + 20, d, 470, NAVY, GREY, size=34, label='ยินดีด้วยกับตัวแทนผู้ปิดการขาย')
    phone_pill(dr, X, y + 2, d, DARKRED, WHITE, 26)
    logo(img, S - 130, PB + 30, 104)
    return img

STYLES = {'JS1': js1, 'JS2': js2, 'JS3': js3, 'JS4': js4}

def make(d, style, out):
    for k, v in d.items():   # safety: never render commission fields
        if FORBIDDEN.search(str(k)): raise RuntimeError(f'commission-like field {k!r} passed to SOLD poster')
    img = STYLES[style](d); return save(img, out)

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print('Usage: python3 mk_sold_styles.py deals.json [out_dir] [JS1,JS2,JS3,JS4]'); sys.exit(0)
    deals = json.load(open(sys.argv[1])); deals = deals if isinstance(deals, list) else [deals]
    od = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
    sts = sys.argv[3].split(',') if len(sys.argv) > 3 else list(STYLES)
    for dd in deals:
        for st in sts: print(make(dd, st, os.path.join(od, f"{st}_{dd['cc']}.png")), flush=True)
