#!/usr/bin/env python3
"""RE/MAX Greenway JUST LISTED poster styles JL1-JL4 (1080x1080), our own layouts inspired by
Photofy RE/MAX references (no Photofy artwork/wordmarks used).
Input: same dict as /workspace/justlisted/mk_justlisted.py (code, title, subtitle, highlight, property_type,
property_for, location, price_sale/price_rent, beds, baths, area_sqm, land_sqw, floor, parking,
agent_name, nickname, phone, agent_photo, photos[main, t1, t2], url).
  JL1 blue right panel      (ref photofy_1792849067138)
  JL2 black banner + footer (ref photofy_1792849376181)
  JL3 cream luxury split    (ref photofy_1792849526584)
  JL4 cream banner, red italic + photo collage (refs photofy_1792849690225 / _1792849611377)
CLI: python3 mk_justlisted_styles.py listing.json [out_dir] [JL1,JL2,...] [--no-http]
Every poster: QR decoded from the saved PNG at 100/50/35 % (OpenCV + pyzbar) must equal the URL."""
import os, sys, json
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

S = 1080

def ph(d, i):
    p = d.get('photos') or []
    return p[i] if len(p) > i and os.path.exists(p[i]) else (p[0] if p else None)

def spec_text(d, sep=' · '): return sep.join(specs(d))

def tag_text(d):
    return ' · '.join(x for x in ((d.get('property_type') or '').strip(), (d.get('property_for') or '').strip()) if x)

def draw_price(dr, x, y, d, col_lab, col_num, size=50, anchor='l'):
    """'ขาย 1,690,000 บาท' baseline y. Returns width."""
    pl = price_line(d)
    if not pl: return 0
    lab, n, u = pl[0]
    fl = K('Regular', size * 0.5); fn = P('Bold', size); fu = K('Regular', size * 0.5)
    w = tw(dr, lab, fl) + 10 + tw(dr, n, fn) + 10 + tw(dr, u, fu)
    if anchor == 'm': x -= w / 2
    elif anchor == 'r': x -= w
    dr.text((x, y), lab, font=fl, fill=col_lab, anchor='ls'); x += tw(dr, lab, fl) + 10
    dr.text((x, y), n, font=fn, fill=col_num, anchor='ls'); x += tw(dr, n, fn) + 10
    dr.text((x, y), u, font=fu, fill=col_lab, anchor='ls')
    return w

def agent_text(dr, x, y, d, maxw, cname, cnick, cphone_bg, cphone_fg, label_col=None, size=34, anchor='l'):
    """'ติดต่อตัวแทน' / full name / (nick) + phone pill. y = top. Returns bottom y."""
    if label_col:
        dr.text((x, y + 24), 'ติดต่อตัวแทน', font=K('Light', 23), fill=label_col, anchor='ms' if anchor == 'm' else 'ls'); y += 34
    nm = agent_full(d); nick = agent_nick(d)
    f = fitf(dr, nm, lambda s: K('SemiBold', s), size, maxw, 22)
    one = nm + ' ' + nick
    if tw(dr, one, f) <= maxw:
        dr.text((x, y + f.size * 1.05), one, font=f, fill=cname, anchor='ms' if anchor == 'm' else 'ls'); y += int(f.size * 1.4)
    else:
        dr.text((x, y + f.size * 1.05), nm, font=f, fill=cname, anchor='ms' if anchor == 'm' else 'ls'); y += int(f.size * 1.32)
        fn = K('Regular', int(f.size * 0.9))
        dr.text((x, y + fn.size * 1.05), nick, font=fn, fill=cnick, anchor='ms' if anchor == 'm' else 'ls'); y += int(fn.size * 1.38)
    pn = phone_txt(d)
    if pn:
        fp = P('SemiBold', 30); s_ = '☎ ' if False else ''
        w = tw(dr, 'Tel. ' + pn, fp) + 44; px = x - w / 2 if anchor == 'm' else x
        dr.rounded_rectangle((px, y + 6, px + w, y + 58), 26, fill=cphone_bg)
        dr.text((px + w / 2, y + 33), 'Tel. ' + pn, font=fp, fill=cphone_fg, anchor='mm'); y += 64
    return y

# ---------------- JL1: blue right panel ----------------
def jl1(d):
    img = Image.new('RGB', (S, S), BLUE); dr = ImageDraw.Draw(img)
    PW = 640
    img.paste(photo(ph(d, 0), PW, S, 0.5, d.get('photo_zoom', 1.0)), (0, 0))
    gradient(img, (0, 700, PW, S), NAVY, 0, 150)
    dr = ImageDraw.Draw(img)
    dr.rectangle((PW, 0, PW + 10, S), fill=RED)
    X0, X1 = PW + 46, S - 40
    logo(img, X0, 36, 118, card=WHITE, pad=14); dr = ImageDraw.Draw(img)
    code = d.get('code')
    if code:
        pill(dr, X0 + 160, 60, f'รหัส {code}', K('Medium', 24), WHITE, BLUE, padx=16)
        spaced(dr, (X0 + 162, 150), 'NEW LISTING', P('SemiBold', 20), (190, 210, 255), 4)
    dr.text((X0 - 4, 272), 'JUST', font=P('ExtraBold', 88), fill=WHITE, anchor='ls')
    dr.text((X0 - 4, 358), 'LISTED', font=P('ExtraBold', 88), fill=WHITE, anchor='ls')
    dr.rectangle((X0, 380, X0 + 90, 388), fill=RED)
    y = 400
    t = tag_text(d)
    if t: dr.text((X0, y + 26), t + ('  |  ' + d['location'] if d.get('location') else ''), font=fitf(dr, t + '  |  ' + (d.get('location') or ''), lambda s: K('Light', s), 24, X1 - X0, 16), fill=(205, 220, 255), anchor='ls'); y += 40
    f, sz, ls = fit_lines(dr, d.get('title') or d.get('headline') or '', lambda s: K('SemiBold', s), 36, X1 - X0, 2, 26)
    for ln in ls: dr.text((X0, y + sz * 1.08), ln, font=f, fill=WHITE, anchor='ls'); y += int(sz * 1.35)
    y += 6
    draw_price(dr, X0, y + 50, d, (205, 220, 255), WHITE, 50); y += 70
    for s_ in specs(d)[:4]:
        pass
    sp = specs(d)
    rows = [' · '.join(sp[:3]), ' · '.join(sp[3:])]
    for r_ in rows:
        if r_: dr.text((X0, y + 24), r_, font=fitf(dr, r_, lambda s: K('Regular', s), 23, X1 - X0, 16), fill=WHITE, anchor='ls'); y += 34
    text_bottom = y
    box, QS = qr_card(img, url_of(d), X1, S - 28, module=d.get('qr_module', 6), pad=12, anchor='br')
    if box[1] < text_bottom + 10: raise RuntimeError(f'JL1 overflow text {text_bottom} vs QR {box[1]}')
    dr = ImageDraw.Draw(img)
    # agent: white card on photo bottom + big cut-out
    cx0, cy0, cx1, cy1 = 30, 846, PW - 30, S - 34
    soft_shadow(img, (cx0, cy0, cx1, cy1), 22, alpha=110); dr = ImageDraw.Draw(img)
    dr.rounded_rectangle((cx0, cy0, cx1, cy1), 22, fill=WHITE)
    dr.rectangle((cx0 + 22, cy1 - 8, cx1 - 22, cy1), fill=RED)
    paste_agent(img, d.get('agent_photo'), 150, cy1 - 8, 430, keep=1.25, maxw=250)
    dr = ImageDraw.Draw(img)
    agent_text(dr, 290, cy0 + 12, d, cx1 - 290 - 20, NAVY, GREY, RED, WHITE, label_col=GREY, size=31)
    return img, QS, text_bottom

# ---------------- JL2: black banner + black footer ----------------
def jl2(d):
    img = Image.new('RGB', (S, S), BLACK); dr = ImageDraw.Draw(img)
    TB, PB = 176, 690
    img.paste(photo(ph(d, 0), S, PB - TB, 0.55, d.get('photo_zoom', 1.0)), (0, TB))
    gradient(img, (0, PB - 230, S, PB), BLACK, 0, 210)
    dr = ImageDraw.Draw(img)
    dr.rectangle((0, TB - 6, S * 0.5, TB), fill=RED); dr.rectangle((S * 0.5, TB - 6, S, TB), fill=BLUE)
    logo(img, 34, 14, 118, card=WHITE, pad=10, shadow=False); dr = ImageDraw.Draw(img)
    fT = P('ExtraBold', 104); cx = (190 + S - 30) / 2
    dr.text((cx, 128), 'JUST LISTED', font=fitf(dr, 'JUST LISTED', lambda s: P('ExtraBold', s), 104, S - 230), fill=WHITE, anchor='ms')
    spaced(dr, (cx, 160), 'ประกาศใหม่  ·  NEW ON THE MARKET'.upper(), K('Regular', 20), (190, 196, 210), 2, anchor='m')
    # price tag + code on photo
    pl = price_line(d)
    if pl:
        lab, n, u = pl[0]; f1 = K('Regular', 26); f2 = P('Bold', 46)
        w = tw(dr, lab, f1) + tw(dr, n, f2) + tw(dr, u, f1) + 30 + 50
        dr.rectangle((0, TB + 34, w, TB + 112), fill=RED)
        x = 26; dr.text((x, TB + 91), lab, font=f1, fill=WHITE, anchor='ls'); x += tw(dr, lab, f1) + 12
        dr.text((x, TB + 93), n, font=f2, fill=WHITE, anchor='ls'); x += tw(dr, n, f2) + 12
        dr.text((x, TB + 91), u, font=f1, fill=WHITE, anchor='ls')
    if d.get('code'): pill(dr, S - 210, TB + 40, f"รหัส {d['code']}", K('Medium', 24), WHITE, NAVY, padx=18)
    X0 = 360; X1 = 706
    y = PB - 160
    f, sz, ls = fit_lines(dr, d.get('title') or '', lambda s: K('SemiBold', s), 44, S - X0 - 40, 1, 28)
    dr.text((X0, y + 40), ls[0], font=f, fill=WHITE, anchor='ls')
    sub = ' · '.join(x for x in (tag_text(d), d.get('location')) if x)
    dr.text((X0, y + 82), sub, font=fitf(dr, sub, lambda s: K('Light', s), 26, S - X0 - 40, 16), fill=(220, 224, 235), anchor='ls')
    sp = spec_text(d, '  |  ')
    dr.text((X0, y + 122), sp, font=fitf(dr, sp, lambda s: K('Regular', s), 24, S - X0 - 40, 15), fill=WHITE, anchor='ls')
    # footer: agent big left, details middle, QR right
    disc_person(img, d.get('agent_photo'), 178, S - 200, 150, bg=(40, 44, 56))
    dr = ImageDraw.Draw(img)
    dr.rectangle((0, S - 10, S * 0.5, S), fill=RED); dr.rectangle((S * 0.5, S - 10, S, S), fill=BLUE)
    agent_text(dr, X0, PB + 50, d, X1 - X0 - 10, WHITE, (200, 205, 220), RED, WHITE, label_col=(170, 176, 192), size=32)
    dr.text((X0, S - 52), TAGLINE, font=P('MediumItalic', 24), fill=(170, 176, 192), anchor='ls')
    box, QS = qr_card(img, url_of(d), S - 30, S - 26, module=d.get('qr_module', 6), pad=10, anchor='br', shadow=False)
    return img, QS, PB

# ---------------- JL3: cream luxury split ----------------
def jl3(d):
    img = Image.new('RGB', (S, S), CREAM); dr = ImageDraw.Draw(img)
    LW = 470
    px0, py0, px1, py1 = LW + 10, 30, S - 30, S - 30
    img.paste(photo(ph(d, 0), px1 - px0, py1 - py0, 0.5, d.get('photo_zoom', 1.0)), (px0, py0))
    dr = ImageDraw.Draw(img)
    dr.rectangle((px0 - 14, py0 - 14, px1 + 14, py1 + 14), outline=GOLD, width=2)
    cx = LW / 2 + 6
    logo(img, int(cx - 50), 34, 100); dr = ImageDraw.Draw(img)
    dr.text((cx, 228), 'Just Listed', font=SERIF(80), fill=NAVY, anchor='ms')
    dr.line((cx - 120, 252, cx - 20, 252), fill=GOLD, width=2); dr.line((cx + 20, 252, cx + 120, 252), fill=GOLD, width=2)
    dr.ellipse((cx - 5, 247, cx + 5, 257), fill=RED)
    t = 'ประกาศใหม่ · ' + tag_text(d)
    dr.text((cx, 292), t, font=K('Light', 24), fill=GREY, anchor='ms')
    y = 306
    f, sz, ls = fit_lines(dr, d.get('title') or '', lambda s: K('Medium', s), 34, LW - 70, 2, 24)
    for ln in ls: dr.text((cx, y + sz * 1.1), ln, font=f, fill=NAVY, anchor='ms'); y += int(sz * 1.35)
    if d.get('location'):
        dr.text((cx, y + 26), d['location'], font=K('Light', 22), fill=GREY, anchor='ms'); y += 34
    draw_price(dr, cx, y + 54, d, GREY, RED, 46, anchor='m'); y += 66
    sp = specs(d)
    for ln in (' · '.join(sp[:3]), ' · '.join(sp[3:])):
        if ln: dr.text((cx, y + 24), ln, font=fitf(dr, ln, lambda s: K('Regular', s), 23, LW - 60, 16), fill=NAVY, anchor='ms'); y += 33
    text_bottom = y
    D = 236; ay = 640
    if ay < text_bottom + 14: raise RuntimeError(f'JL3 overflow {text_bottom}')
    disc, m = headshot_circle(d.get('agent_photo'), D, bg=(232, 224, 210))
    dr.ellipse((cx - D / 2 - 8, ay - 8, cx + D / 2 + 8, ay + D + 8), outline=GOLD, width=3)
    img.paste(disc, (int(cx - D / 2), ay), m); dr = ImageDraw.Draw(img)
    agent_text(dr, cx, ay + D + 16, d, LW - 50, NAVY, GREY, NAVY, WHITE, size=30, anchor='m')
    dr.text((cx, S - 22), 'RE/MAX GREENWAY · ' + TAGLINE, font=P('Medium', 17), fill=GOLD, anchor='ms')
    box, QS = qr_card(img, url_of(d), px1 - 22, py1 - 22, module=d.get('qr_module', 6), pad=12, anchor='br', card=CREAM, label_col=NAVY)
    return img, QS, text_bottom

# ---------------- JL4: cream banner, big red italic, collage ----------------
def jl4(d):
    img = Image.new('RGB', (S, S), WHITE); dr = ImageDraw.Draw(img)
    BH = 178
    dr.rectangle((0, 0, S, BH), fill=CREAM)
    dr.text((40, 122), 'JUST LISTED', font=P('ExtraBoldItalic', 108), fill=RED, anchor='ls')
    spaced(dr, (46, 158), 'ประกาศใหม่ จาก RE/MAX GREENWAY', K('Medium', 22), BLUE, 2)
    logo(img, S - 160, 18, 142); dr = ImageDraw.Draw(img)
    dr.rectangle((0, BH, S, BH + 8), fill=BLUE)
    # collage
    y0, y1 = BH + 8, 704; MW_ = 700; g = 8
    img.paste(photo(ph(d, 0), MW_, y1 - y0, 0.5, d.get('photo_zoom', 1.0)), (0, y0))
    th = (y1 - y0 - g) // 2
    img.paste(photo(ph(d, 1), S - MW_ - g, th, 0.5), (MW_ + g, y0))
    img.paste(photo(ph(d, 2), S - MW_ - g, y1 - y0 - th - g, 0.5), (MW_ + g, y0 + th + g))
    dr = ImageDraw.Draw(img)
    dr.rectangle((MW_, y0, MW_ + g, y1), fill=WHITE); dr.rectangle((MW_ + g, y0 + th, S, y0 + th + g), fill=WHITE)
    # title band on main photo
    gradient(img, (0, y1 - 170, MW_, y1), NAVY, 0, 225); dr = ImageDraw.Draw(img)
    f, sz, ls = fit_lines(dr, d.get('title') or '', lambda s: K('SemiBold', s), 40, MW_ - 60, 1, 26)
    dr.text((30, y1 - 64), ls[0], font=f, fill=WHITE, anchor='ls')
    sub = ' · '.join(x for x in (tag_text(d), d.get('location')) if x)
    dr.text((30, y1 - 24), sub, font=fitf(dr, sub, lambda s: K('Light', s), 24, MW_ - 60, 16), fill=(225, 232, 248), anchor='ls')
    pl = price_line(d)
    if pl:
        lab, n, u = pl[0]; f1 = K('Regular', 24); f2 = P('Bold', 42)
        w = tw(dr, lab, f1) + tw(dr, n, f2) + tw(dr, u, f1) + 24 + 44
        dr.rounded_rectangle((24, y0 + 24, 24 + w, y0 + 96), 14, fill=RED)
        x = 46; dr.text((x, y0 + 75), lab, font=f1, fill=WHITE, anchor='ls'); x += tw(dr, lab, f1) + 12
        dr.text((x, y0 + 77), n, font=f2, fill=WHITE, anchor='ls'); x += tw(dr, n, f2) + 12
        dr.text((x, y0 + 75), u, font=f1, fill=WHITE, anchor='ls')
    # bottom: agent left on red disc, text middle, QR right
    disc_person(img, d.get('agent_photo'), 172, S - 180, 145)
    dr = ImageDraw.Draw(img)
    X0 = 350; X1 = 745
    sp = specs(d)
    fS = K('Medium', 21); x = X0; y = y1 + 24
    for s_ in sp:
        w = tw(dr, s_, fS) + 22
        if x + w > X1: x = X0; y += 42
        dr.rounded_rectangle((x, y, x + w, y + 34), 10, fill=LIGHT, outline=SKY, width=2)
        dr.text((x + w / 2, y + 18), s_, font=fS, fill=NAVY, anchor='mm'); x += w + 8
    y += 50
    y = agent_text(dr, X0, y, d, X1 - X0, NAVY, GREY, BLUE, WHITE, label_col=None, size=30)
    spaced(dr, (X0, S - 70), 'REMAX GREENWAY', P('SemiBold', 18), GREY, 3)
    dr.text((X0, S - 36), TAGLINE, font=P('MediumItalic', 22), fill=BLUE, anchor='ls')
    dr.rectangle((0, S - 12, S * 0.5, S), fill=RED); dr.rectangle((S * 0.5, S - 12, S, S), fill=BLUE)
    box, QS = qr_card(img, url_of(d), S - 30, S - 30, module=d.get('qr_module', 6), pad=10, anchor='br', label_col=RED)
    return img, QS, y

STYLES = {'JL1': jl1, 'JL2': jl2, 'JL3': jl3, 'JL4': jl4}

def make(d, style, out, check=True, check_http=False):
    img, QS, tb = STYLES[style](d)
    save(img, out); url = url_of(d)
    info = {'style': style, 'out': out, 'url': url, 'qr_px': QS}
    if check: info['qr_decode'] = {str(k): v for k, v in verify_qr(out, url).items()}
    if check_http: info['http'] = check_url(url)
    return info

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print('Usage: python3 mk_justlisted_styles.py listing.json [out_dir] [JL1,JL2,JL3,JL4] [--no-http] [--no-check]'); sys.exit(0)
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    data = json.load(open(args[0])); data = data if isinstance(data, list) else [data]
    od = args[1] if len(args) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'samples')
    sts = args[2].split(',') if len(args) > 2 else list(STYLES)
    for dd in data:
        for st in sts:
            print(json.dumps(make(dd, st, os.path.join(od, f"{st}_{dd['code']}.png"), check_http='--http' in sys.argv), ensure_ascii=False), flush=True)
