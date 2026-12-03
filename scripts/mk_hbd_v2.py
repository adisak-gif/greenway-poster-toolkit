#!/usr/bin/env python3
"""RE/MAX GreenWay HAPPY BIRTHDAY poster v2 (1080x1080) - Principal rules 2026-10-20.
 - Styles A (white) and B (navy) kept.
 - Blessing by age at the 2026 birthday: <40 career/work, >=40 health (text per person in JSON: bless_hi + bless[]).
 - Palette by gender from Contacts 'เพศ' (fldrMWucEmPbVt7Nf) / title: ชาย -> strong/bright, หญิง -> sweet pastel, else neutral brand.
 - Birth date (Thai day + month) in handwritten Sriracha directly under 'HAPPY BIRTHDAY'.
 - NEW logo only (/workspace/brand/logo_new_hi.png via mk_welcome.paste_logo).
CLI: python3 mk_hbd_v2.py agents.json out_dir
"""
import os, sys, json, math, random, datetime
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mk_hbd as H
from mk_hbd import (party_balloon, confetti, deco_layer, flatten, ring_photo, name_lines, contact_sheet,
                    nick_label, TH_MONTH, K, P, tw, fit, spaced, paste_logo, balloon, pill, SZ, WHITE, RED, BLUE, NAVY, DEEP)

import toolkit_paths as TP
HAND = os.path.join(TP.FONTS, 'Sriracha', 'Sriracha-Regular.ttf')
def HF(s): return ImageFont.truetype(HAND, s, layout_engine=ImageFont.Layout.RAQM)
GOLD = (255, 190, 60)

PAL = {
  'male': dict(   # strong, deep but bright: navy / royal / cyan / gold + brand red
    a_bg=(232, 242, 255), a_head=NAVY, a_happy=RED, a_date=(0, 102, 230), a_ring=(0, 61, 165), a_hi=RED, a_txt=NAVY,
    a_foot=(0, 40, 120), a_foot2=RED, a_nick=(130, 205, 255), a_conf=[RED, BLUE, GOLD, (0, 170, 230)], a_ball=[RED, BLUE, GOLD],
    a_disc=((110, 180, 255), (0, 61, 165)),
    b_top=(0, 78, 200), b_bot=(0, 18, 64), b_glow=(70, 160, 255), b_date=GOLD, b_ring=WHITE, b_gap=RED, b_txt=(225, 236, 255),
    b_conf=[WHITE, RED, GOLD, (0, 200, 255)], b_ball=[RED, WHITE, GOLD, (0, 190, 240), RED], b_foot=RED, b_pill=RED,
    b_disc=((130, 190, 255), (10, 70, 180))),
  'female': dict( # sweet pastel pinks + brand red/blue still present
    a_bg=(255, 236, 244), a_head=(0, 40, 120), a_happy=(232, 70, 130), a_date=(236, 72, 153), a_ring=(244, 114, 182), a_hi=(220, 28, 90), a_txt=(70, 40, 90),
    a_foot=(236, 96, 160), a_foot2=BLUE, a_nick=(255, 236, 246), a_conf=[(255, 150, 190), (200, 170, 255), (255, 205, 120), RED, (120, 170, 255)], a_ball=[(255, 140, 185), (200, 170, 255), (255, 205, 120)],
    a_disc=((255, 205, 225), (240, 120, 170)),
    b_top=(40, 70, 170), b_bot=(20, 22, 80), b_glow=(255, 140, 200), b_date=(255, 170, 210), b_ring=(255, 200, 225), b_gap=(236, 72, 153), b_txt=(255, 232, 244),
    b_conf=[(255, 170, 210), WHITE, (200, 175, 255), GOLD, RED], b_ball=[(255, 140, 185), WHITE, (200, 175, 255), (255, 205, 120), (255, 110, 160)], b_foot=(232, 70, 130), b_pill=(236, 72, 153),
    b_disc=((255, 205, 230), (200, 90, 160))),
  'neutral': dict( # brand default
    a_bg=(243, 248, 255), a_head=NAVY, a_happy=RED, a_date=RED, a_ring=RED, a_hi=RED, a_txt=NAVY,
    a_foot=BLUE, a_foot2=RED, a_nick=(255, 214, 220), a_conf=[RED, BLUE, GOLD, (90, 160, 255)], a_ball=[RED, BLUE, GOLD],
    a_disc=((120, 175, 245), BLUE),
    b_top=BLUE, b_bot=DEEP, b_glow=(90, 150, 255), b_date=WHITE, b_ring=WHITE, b_gap=RED, b_txt=(225, 235, 255),
    b_conf=[WHITE, RED, GOLD, (120, 180, 255)], b_ball=[RED, WHITE, GOLD, WHITE, RED], b_foot=RED, b_pill=RED,
    b_disc=((130, 185, 255), (20, 80, 190))),
}
def pal_key(g):
    g = (g or '').strip()
    return {'ชาย': 'male', 'หญิง': 'female'}.get(g, 'neutral')

def date_th(iso):
    d = datetime.date.fromisoformat(str(iso)[:10]); return f'{d.day} {TH_MONTH[d.month]}'
def age_at_bday(iso, year=2026):
    return year - datetime.date.fromisoformat(str(iso)[:10]).year
def theme(age): return 'health' if age >= 40 else 'career'

def hand_text(img, xy, text, size, fill, anchor='ls', shadow=None):
    dr = ImageDraw.Draw(img); f = HF(size)
    if shadow:
        dr.text((xy[0] + 3, xy[1] + 3), text, font=f, fill=shadow, anchor=anchor)
    dr.text(xy, text, font=f, fill=fill, anchor=anchor); return f

def swash(dr, x0, x1, y, col, w=5):
    pts = [(x0 + (x1 - x0) * t / 40, y + math.sin(t / 40 * math.pi) * -6 + (t / 40) * 4) for t in range(41)]
    dr.line(pts, fill=col, width=w, joint='curve')

def make(d, out, style='A'):
    dark = style.upper() == 'B'; C = PAL[pal_key(d.get('gender'))]
    rng = random.Random(f"{d.get('record_id')}{style}v2")
    g = Image.linear_gradient('L').resize((SZ, SZ))
    dt = date_th(d['dob']); nk = nick_label(d.get('nickname'))
    hi, lines = d['bless_hi'], d['bless']
    if not dark:
        img = Image.composite(Image.new('RGB', (SZ, SZ), C['a_bg']), Image.new('RGB', (SZ, SZ), WHITE), g)
        dr = ImageDraw.Draw(img)
        dr.rectangle((0, 0, SZ // 2, 12), fill=RED); dr.rectangle((SZ // 2, 0, SZ, 12), fill=BLUE)
        cx, cy, r = 770, 600, 200
        lay, ld = deco_layer()
        confetti(ld, rng, 70, (20, 20, SZ - 20, 860), C['a_conf'],
                 avoid=[(40, 30, 1040, 345), (40, 345, 545, 860), (cx - r - 40, cy - r - 40, cx + r + 40, cy + r + 40)])
        b = C['a_ball']
        party_balloon(ld, 1005, 400, 36, b[0], tilt=1); party_balloon(ld, 955, 330, 28, b[1], tilt=2); party_balloon(ld, 1035, 318, 22, b[2], tilt=3)
        flatten(img, lay)
        paste_logo(img, 64, 44, 172)
        dr = ImageDraw.Draw(img)
        spaced(dr, (262, 100), 'HAPPY', P('SemiBold', 48), C['a_happy'], 16)
        f, _ = fit(dr, 'BIRTHDAY', lambda s: P('ExtraBold', s), 124, SZ - 60 - 254, 80)
        dr.text((254, 212), 'BIRTHDAY', font=f, fill=C['a_head'], anchor='ls')
        # handwritten birth date directly under the headline
        hf = hand_text(img, (266, 300), dt, 72, C['a_date'])
        dr = ImageDraw.Draw(img); wdt = tw(dr, dt, hf)
        swash(dr, 270, 270 + wdt, 322, C['a_date'] + (0,) if False else C['a_date'], 4)
        ring_photo(img, d, cx, cy, r, C['a_ring'], WHITE, *C['a_disc'])
        dr = ImageDraw.Draw(img)
        X = 64; y = 440
        f, _ = fit(dr, hi, lambda s: K('SemiBold', s), 54, 470, 30)
        dr.text((X, y), hi, font=f, fill=C['a_hi'], anchor='ls'); y += 76
        for ln in lines:
            f, _ = fit(dr, ln, lambda s: K('Regular', s), 38, 470, 26)
            dr.text((X, y), ln, font=f, fill=C['a_txt'], anchor='ls'); y += 62
        dr.rectangle((X, y - 22, X + 80, y - 16), fill=C['a_ring'])
        fh = 196; ft = SZ - fh
        foot = Image.composite(Image.new('RGB', (SZ, fh), tuple(max(0, c - 40) for c in C['a_foot'])), Image.new('RGB', (SZ, fh), C['a_foot']), Image.linear_gradient('L').rotate(90).resize((SZ, fh)))
        img.paste(foot, (0, ft)); dr = ImageDraw.Draw(img); dr.rectangle((0, ft, SZ, ft + 8), fill=C['a_foot2'])
        lay, ld = deco_layer(); confetti(ld, rng, 14, (20, ft + 20, SZ - 20, SZ - 10), [WHITE, C['a_nick']], avoid=[(150, ft, 930, SZ)]); flatten(img, lay)
        dr = ImageDraw.Draw(img)
        f, full = name_lines(dr, d, SZ - 140, 60, 38)
        dr.text((SZ / 2, ft + 92), full, font=f, fill=WHITE, anchor='ms')
        if nk: dr.text((SZ / 2, SZ - 40), nk, font=K('Medium', 44), fill=C['a_nick'], anchor='ms')
    else:
        img = Image.composite(Image.new('RGB', (SZ, SZ), C['b_bot']), Image.new('RGB', (SZ, SZ), C['b_top']), g)
        cx, cy, r = 540, 578, 152
        glow = Image.new('L', (SZ, SZ), 0); ImageDraw.Draw(glow).ellipse((cx - 320, cy - 320, cx + 320, cy + 320), fill=80)
        img.paste(Image.new('RGB', (SZ, SZ), C['b_glow']), (0, 0), glow.filter(ImageFilter.GaussianBlur(90)))
        balloon(img, 140, 360, 300, WHITE, 14); balloon(img, 960, 560, 230, WHITE, 12)
        lay, ld = deco_layer()
        confetti(ld, rng, 80, (20, 20, SZ - 20, 990), C['b_conf'],
                 avoid=[(40, 30, 280, 230), (40, 215, 1040, 410), (cx - r - 60, cy - r - 40, cx + r + 60, cy + r + 40), (40, 745, 1040, 1000)])
        b = C['b_ball']
        party_balloon(ld, 255, 520, 42, b[0], tilt=1); party_balloon(ld, 190, 585, 32, b[1], tilt=2); party_balloon(ld, 300, 620, 26, b[2], tilt=4)
        party_balloon(ld, 830, 505, 38, b[3], tilt=3); party_balloon(ld, 890, 585, 30, b[4], tilt=5)
        flatten(img, lay)
        paste_logo(img, 70, 52, 140, card=True)
        dr = ImageDraw.Draw(img)
        f, _ = fit(dr, 'HAPPY BIRTHDAY', lambda s: P('ExtraBold', s), 100, SZ - 120, 70)
        dr.text((SZ / 2, 300), 'HAPPY BIRTHDAY', font=f, fill=WHITE, anchor='ms')
        hf = hand_text(img, (SZ / 2, 368), dt, 66, C['b_date'], anchor='ms', shadow=(0, 10, 40))
        dr = ImageDraw.Draw(img); wdt = tw(dr, dt, hf)
        swash(dr, SZ / 2 - wdt / 2 + 6, SZ / 2 + wdt / 2 - 6, 386, C['b_date'], 4)
        ring_photo(img, d, cx, cy, r, C['b_ring'], C['b_gap'], *C['b_disc'], shadow=120)
        dr = ImageDraw.Draw(img)
        f, full = name_lines(dr, d, SZ - 140, 56, 38)
        dr.text((SZ / 2, 800), full, font=f, fill=WHITE, anchor='ms')
        if nk: pill(img, dr, SZ / 2, 846, nk, K('Medium', 32), C['b_pill'], WHITE, h=54)
        l1 = f"{hi} {lines[0]}"; l2 = ' '.join(lines[1:])
        f1, s1 = fit(dr, l1, lambda s: K('Regular', s), 34, SZ - 120, 24)
        f2, s2 = fit(dr, l2, lambda s: K('Regular', s), 34, SZ - 120, 24)
        fs = K('Regular', min(s1, s2))
        dr.text((SZ / 2, 918), l1, font=fs, fill=C['b_txt'], anchor='ms')
        dr.text((SZ / 2, 962), l2, font=fs, fill=C['b_txt'], anchor='ms')
        fh = 76; dr.rectangle((0, SZ - fh, SZ, SZ), fill=C['b_foot'])
        spaced(dr, (SZ / 2, SZ - 28), 'WITH LOVE FROM RE/MAX GREENWAY', P('SemiBold', 24), WHITE, 5, 'm')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out, optimize=True); return out

if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] in ('-h', '--help'):
        print('Usage: python3 mk_hbd_v2.py agents.json out_dir');
        sys.exit(0)
    data = json.load(open(sys.argv[1])); od = sys.argv[2]
    outs = []
    for d in data:
        a = age_at_bday(d['dob'])
        print(d['nickname'], date_th(d['dob']), a, theme(a), pal_key(d.get('gender')))
        for s in 'AB':
            outs.append(make(d, os.path.join(od, f"hbd_{d['nickname']}_{s}_1080x1080.png"), s))
    print(contact_sheet(outs, os.path.join(od, 'preview.png')))
