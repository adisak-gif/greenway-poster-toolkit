#!/usr/bin/env python3
"""RE/MAX GreenWay "JUST SOLD" congratulation poster, v2 (bright, international look).

Usage (module):
    from mk_sold import make_sold
    make_sold({
        'cc': 'CC00110',
        'property_type': 'ทาวน์เฮ้าส์',
        'location': 'หมู่บ้านขวัญมงคล : ซอยเอกชัย 40/1',
        'agent_name': 'นางสาวปวิณี  โกยสันติสุข',   # titles (นาย/นาง/นางสาว/คุณ) are stripped
        'nickname': 'ฮุ้ง',
        'phone': '(095) 961-9787',                  # normalised to 095-961-9787
        'agent_photo': '/path/agent.png',            # transparent cutout preferred
        'property_photo': '/path/house.jpg',         # None -> light placeholder
        'sold_date': '2026-10-12',                   # ISO; B1 วันโอนกรรมสิทธิ์ (fldjhPbuoRH284XCY), fallback วันที่บริษัทรับเงิน (fld20XjmKxn7bIFXR); missing -> no date line
        # optional: 'style': 'classic' | 'split'   (default 'classic')
    }, out='/workspace/sold/CC00110.png')

CLI:  python3 mk_sold.py deals.json [out_dir] [style]

Design: white background, RE/MAX red/blue accent bars, NEW stacked logo top-left,
"JUST SOLD" headline, rounded property photo with red SOLD ribbon, agent cut-out on a
soft-blue disc, details in dark blue, blue footer with tagline.
Brand colours: Red #FF1200, Blue #0043FF, Dark Blue #000E35 (text accent only).
Output 1080x1350 (4:5, Facebook feed).  Old dark design: mk_sold_dark.py
"""
import os, re, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import toolkit_paths as TP
KDIR = TP.KANIT
PDIR = TP.POPPINS
W, H = 1080, 1350
NAVY = (0, 14, 53); RED = (255, 18, 0); BLUE = (0, 67, 255); WHITE = (255, 255, 255)
LIGHT = (243, 246, 252); SKY = (226, 234, 255); GREY = (92, 102, 128)
LOGO = TP.LOGO               # NEW stacked RE/MAX Greenway logo (from 20 Oct 2026; old logos retired)
TAGLINE = 'Helping, not Selling'

def F(name, size):
    for p in (os.path.join(HERE, name), os.path.join(KDIR, name)):
        if os.path.exists(p):
            return ImageFont.truetype(p, int(size), layout_engine=ImageFont.Layout.RAQM)
    raise FileNotFoundError(name)

def K(weight, size): return F(f'Kanit-{weight}.ttf', size)

# ---------------- text helpers ----------------
TITLES = ('นางสาว', 'นาง', 'นาย', 'น.ส.', 'คุณ', 'ว่าที่ร้อยตรี', 'ดร.')
def clean_name(n):
    n = re.sub(r'\s+', ' ', (n or '')).strip()
    n = re.sub(r'-\d+$', '', n).strip()              # บุษบง ...-1 -> บุษบง ...
    changed = True
    while changed:
        changed = False
        for t in TITLES:
            if n.startswith(t):
                n = n[len(t):].strip(); changed = True
    return n

def fmt_phone(p):
    if not p: return ''
    first = re.split(r'[,/]', p)[0]
    d = re.sub(r'\D', '', first)
    if len(d) == 10: return f'{d[:3]}-{d[3:6]}-{d[6:]}'
    if len(d) == 9: return f'{d[:2]}-{d[2:5]}-{d[5:]}'
    return first.strip()

def tw(dr, t, f): return dr.textlength(t, font=f)

def fit_font(dr, text, maker, size, maxw, minsize):
    while size > minsize and tw(dr, text, maker(size)) > maxw: size -= 1
    return maker(size)

def wrap(dr, text, f, maxw):
    """Wrap on spaces (Thai words are space-separated in addresses); hard-split very long tokens."""
    words = text.split(' '); lines = []; cur = ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if tw(dr, trial, f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    out = []
    for ln in lines:                      # a single token still too long: split by characters
        while tw(dr, ln, f) > maxw and len(ln) > 1:
            i = len(ln)
            while i > 1 and tw(dr, ln[:i], f) > maxw: i -= 1
            # don't break before Thai combining marks
            while i > 1 and re.match(r'[\u0E31\u0E34-\u0E3A\u0E47-\u0E4E]', ln[i]): i -= 1
            out.append(ln[:i]); ln = ln[i:]
        out.append(ln)
    return out

# ---------------- image helpers ----------------
def cover(im, w, h, focus_y=0.5, zoom=1.0):
    im = im.convert('RGB'); r = max(w / im.width, h / im.height) * zoom
    im = im.resize((max(w, round(im.width * r)), max(h, round(im.height * r))), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * focus_y)
    return im.crop((x, y, x + w, y + h))

def rounded(size, r):
    m = Image.new('L', size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=255); return m

def agent_cutout(path):
    """Return an RGBA cut-out cropped to the person. Uses alpha if present, else rembg if
    installed, else None (caller falls back to a rounded framed photo)."""
    im = Image.open(path)
    if im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info):
        im = im.convert('RGBA')
        if im.getextrema()[3][0] < 10:
            a = im.split()[3].point(lambda v: 255 if v > 40 else 0)
            # trim faint halo / white fringe
            alpha = im.split()[3].filter(ImageFilter.MinFilter(3))
            im.putalpha(alpha)
            return im.crop(a.getbbox())
    try:
        from rembg import remove
        src = im.convert('RGB'); src.thumbnail((2000, 2000), Image.LANCZOS)
        out = remove(src, session=TP.rembg_session())
        return out.crop(out.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox())
    except Exception:
        return None

def P(weight, size):
    for p in (os.path.join(PDIR, f'Poppins-{weight}.ttf'), os.path.join(KDIR, f'Kanit-{weight}.ttf')):
        if os.path.exists(p):
            return ImageFont.truetype(p, int(size), layout_engine=ImageFont.Layout.RAQM)
    return K('SemiBold', size)

def spaced(dr, xy, text, f, fill, track, anchor='l'):
    """Letter-spaced Latin text. anchor 'l' (left) or 'r' (right) or 'm', baseline at y."""
    x, y = xy
    total = sum(tw(dr, c, f) for c in text) + track * (len(text) - 1)
    if anchor == 'r': x -= total
    elif anchor == 'm': x -= total / 2
    for c in text:
        dr.text((x, y), c, font=f, fill=fill, anchor='ls'); x += tw(dr, c, f) + track
    return total

def paste_logo(img, box):
    """NEW stacked logo (transparent PNG) fitted into a square box, centred, never recoloured/distorted.
    Always sits on white here (white header / white logo card)."""
    x0, y0, s = box
    logo = Image.open(LOGO).convert('RGBA')
    r = s / max(logo.size)
    logo = logo.resize((round(logo.width * r), round(logo.height * r)), Image.LANCZOS)
    img.paste(logo, (x0 + (s - logo.width) // 2, y0 + (s - logo.height) // 2), logo)

def shadow(img, box, r, blur=18, alpha=70, off=(0, 10)):
    m = Image.new('L', img.size, 0)
    x0, y0, x1, y1 = box
    ImageDraw.Draw(m).rounded_rectangle((x0 + off[0], y0 + off[1], x1 + off[0], y1 + off[1]), r, fill=alpha)
    img.paste(Image.new('RGB', img.size, (20, 30, 70)), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)))

def photo_block(img, d, box, r=28, ribbon=True):
    x0, y0, x1, y1 = box; pw, ph = x1 - x0, y1 - y0
    shadow(img, box, r)
    pp = d.get('property_photo')
    if pp and os.path.exists(pp):
        im = cover(Image.open(pp), pw, ph, d.get('photo_focus_y', 0.5), d.get('photo_zoom', 1.22))  # zoom/crop hides listing watermarks (top-right logo, bottom-right agent tag)
    else:
        im = Image.new('RGB', (pw, ph), SKY)
        ImageDraw.Draw(im).text((pw / 2, ph / 2), 'รูปทรัพย์', font=K('Light', 40), fill=GREY, anchor='mm')
    if ribbon:   # diagonal red SOLD ribbon across the top-right corner
        rib = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); rd = ImageDraw.Draw(rib)
        L = 230; band = 74
        poly = [(pw - L - band * 1.414, 0), (pw - L, 0), (pw, L), (pw, L + band * 1.414)]
        rd.polygon(poly, fill=RED + (255,))
        lay = Image.new('RGBA', (420, band), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.text((210, band / 2 + 2), 'SOLD', font=P('Bold', 46), fill=WHITE, anchor='mm')
        lay = lay.rotate(-45, expand=True, resample=Image.BICUBIC)
        mid = ((pw - L - band * 0.707 + pw) / 2, (0 + L + band * 0.707) / 2)
        rib.paste(lay, (int(mid[0] - lay.width / 2), int(mid[1] - lay.height / 2)), lay)
        im = Image.alpha_composite(im.convert('RGBA'), rib).convert('RGB')
    img.paste(im, (x0, y0), rounded((pw, ph), r))

def place_agent(img, d, box, disc=True):
    """Agent cut-out standing on bottom edge of box (x0, top, x1, bottom). Returns bbox."""
    x0, top, x1, bot = box
    ap = d.get('agent_photo'); cut = agent_cutout(ap) if ap and os.path.exists(ap) else None
    dr = ImageDraw.Draw(img)
    if disc:
        cx = (x0 + x1) // 2; rr = (x1 - x0) // 2 - 6; cy = bot - rr + 30
        dr.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=SKY)
        dr.arc((cx - rr - 14, cy - rr - 14, cx + rr + 14, cy + rr + 14), 200, 300, fill=RED, width=8)
        dr.arc((cx - rr - 14, cy - rr - 14, cx + rr + 14, cy + rr + 14), 300, 345, fill=BLUE, width=8)
    if cut is not None:
        if cut.height / cut.width > 1.8:
            cut = cut.crop((0, 0, cut.width, int(cut.width * 1.75)))
        maxw, maxh = x1 - x0, bot - top
        r = min(maxw / cut.width, maxh / cut.height)
        cut = cut.resize((round(cut.width * r), round(cut.height * r)), Image.LANCZOS)
        x = x0 + (maxw - cut.width) // 2; y = bot - cut.height
        a = cut.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 0.16)
        img.paste(Image.new('RGB', cut.size, (20, 30, 70)), (x + 3, y + 2), a)
        img.paste(cut, (x, y), cut)
        return (x, y, x + cut.width, bot)
    elif ap and os.path.exists(ap):
        sz = (x1 - x0 - 60, bot - top - 60); ph_ = cover(Image.open(ap), *sz, 0.2)
        x, y = x0 + 30, bot - sz[1] - 20
        dr.rounded_rectangle((x - 6, y - 6, x + sz[0] + 6, y + sz[1] + 6), 26, fill=WHITE)
        img.paste(ph_, (x, y), rounded(sz, 22))
        return (x, y, x + sz[0], y + sz[1])
    return (x0, bot, x0, bot)

def details(img, d, X0, X1, y, center=False):
    """Type pill, location, divider, name, phone. Returns y after block."""
    dr = ImageDraw.Draw(img); tmax = X1 - X0
    ax = (X0 + X1) / 2 if center else X0
    # property type pill (red)
    ptype = (d.get('property_type') or '').strip()
    if ptype:
        f = K('Medium', 30); w = tw(dr, ptype, f) + 44
        px = ax - w / 2 if center else X0
        dr.rounded_rectangle((px, y, px + w, y + 52), 26, fill=RED)
        dr.text((px + w / 2, y + 27), ptype, font=f, fill=WHITE, anchor='mm')
        y += 70
    loc = re.sub(r'\s+', ' ', d.get('location', '')).strip()
    size = 34
    while True:
        f2 = K('Regular', size); lines = wrap(dr, loc, f2, tmax)
        if len(lines) <= 2 or size <= 24: break
        size -= 1
    lh = int(size * 1.5)
    for ln in lines[:3]:
        dr.text((ax, y + size * 1.1), ln, font=f2, fill=NAVY, anchor='ms' if center else 'ls'); y += lh
    y += 14
    bx = ax - 70 if center else X0
    dr.rectangle((bx, y, bx + 70, y + 5), fill=RED); dr.rectangle((bx + 70, y, bx + 140, y + 5), fill=BLUE)
    y += 26
    # agent
    f = K('Light', 24)
    dr.text((ax, y + 24), 'ตัวแทนผู้ปิดการขาย', font=f, fill=GREY, anchor='ms' if center else 'ls'); y += 40
    nm = clean_name(d.get('agent_name')); nick = (d.get('nickname') or '').strip()
    name = f'คุณ{nm}' + (f' ({nick})' if nick else '')
    size = 40
    while size > 30 and tw(dr, name, K('SemiBold', size)) > tmax: size -= 1
    f3 = K('SemiBold', size)
    parts = [name] if tw(dr, name, f3) <= tmax else [f'คุณ{nm}', f'({nick})']
    for part in parts:
        dr.text((ax, y + size * 1.1), part, font=f3, fill=NAVY, anchor='ms' if center else 'ls'); y += int(size * 1.45)
    ph = fmt_phone(d.get('phone'))
    if ph:
        f4 = P('Medium', 32)
        if center:
            dr.text((ax, y + 34), 'Tel. ' + ph, font=f4, fill=BLUE, anchor='ms')
        else:
            dr.text((X0, y + 34), 'Tel. ' + ph, font=f4, fill=BLUE, anchor='ls')
        y += 50
    return y

def footer(img, h=64):
    dr = ImageDraw.Draw(img)
    dr.rectangle((0, H - h, W, H), fill=BLUE)
    dr.rectangle((0, H - h, W * 0.32, H - h + 6), fill=RED)
    spaced(dr, (60, H - h / 2 + 11), 'REMAX GREENWAY', P('SemiBold', 26), WHITE, 3)
    dr.text((W - 60, H - h / 2 + 11), TAGLINE, font=P('MediumItalic', 28), fill=WHITE, anchor='rs')

TH_MONTHS = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']
def thai_date(iso):
    """'2026-10-12' -> '12 ต.ค. 2569' (Buddhist era). None/invalid -> ''."""
    m = re.match(r'(\d{4})-(\d{1,2})-(\d{1,2})', str(iso or '').strip())
    if not m: return ''
    y, mo, da = map(int, m.groups())
    if not 1 <= mo <= 12: return ''
    return f'{da} {TH_MONTHS[mo - 1]} {y + 543}'

def date_line(dr, xy, d, anchor='r', size=31):
    """'● ขายแล้ว  12 ต.ค. 2569' at baseline y. Returns True if drawn."""
    t = thai_date(d.get('sold_date'))
    if not t: return False
    x, y = xy
    f1 = K('Regular', size); f2 = K('SemiBold', size)
    lab = 'ขายแล้ว'; gap = 12; dot = 12
    w = dot + 14 + tw(dr, lab, f1) + gap + tw(dr, t, f2)
    if anchor == 'r': x -= w
    elif anchor == 'm': x -= w / 2
    cy = y - size * 0.36
    dr.ellipse((x, cy - dot / 2, x + dot, cy + dot / 2), fill=RED)
    x += dot + 14
    dr.text((x, y), lab, font=f1, fill=GREY, anchor='ls'); x += tw(dr, lab, f1) + gap
    dr.text((x, y), t, font=f2, fill=NAVY, anchor='ls')
    return True

# ---------------- design A: classic (white, photo top, agent bottom-left) ----------------
def make_classic(d, out):
    img = Image.new('RGB', (W, H), WHITE); dr = ImageDraw.Draw(img)
    dr.rectangle((0, 0, W * 0.5, 12), fill=RED); dr.rectangle((W * 0.5, 0, W, 12), fill=BLUE)
    # header: logo left, headline right
    paste_logo(img, (52, 40, 190))
    dr = ImageDraw.Draw(img)
    has_date = bool(thai_date(d.get('sold_date')))
    yC, yT, PY0 = (80, 196, 276) if has_date else (92, 212, 256)
    spaced(dr, (W - 60, yC), 'CONGRATULATIONS', P('SemiBold', 26), BLUE, 6, anchor='r')
    title = d.get('title', 'JUST SOLD')
    fT = P('ExtraBold', 112)
    while tw(dr, title, fT) > 720: fT = P('ExtraBold', fT.size - 2)
    if title.upper().startswith('JUST '):
        w2 = tw(dr, 'SOLD', fT); w1 = tw(dr, 'JUST ', fT)
        dr.text((W - 60 - w2, yT), 'SOLD', font=fT, fill=RED, anchor='ls')
        dr.text((W - 60 - w2 - w1, yT), 'JUST ', font=fT, fill=NAVY, anchor='ls')
    else:
        dr.text((W - 60, yT), title, font=fT, fill=RED, anchor='rs')
    if has_date:
        date_line(dr, (W - 62, yT + 52), d, anchor='r')
    # photo
    photo_block(img, d, (52, PY0, W - 52, PY0 + 570))
    # agent (left) overlapping photo bottom
    AX0, AX1 = 40, 470
    place_agent(img, d, (AX0, PY0 + 444, AX1, H - 64))
    # details (right)
    details(img, d, 500, W - 52, PY0 + 600)
    footer(img)
    return img

# ---------------- design B: split (full-bleed photo, white card, round headshot) ----------------
def make_split(d, out):
    img = Image.new('RGB', (W, H), WHITE); dr = ImageDraw.Draw(img)
    PH = 700
    pp = d.get('property_photo')
    if pp and os.path.exists(pp):
        img.paste(cover(Image.open(pp), W, PH, d.get('photo_focus_y', 0.5), d.get('photo_zoom', 1.30)), (0, 0))
    else:
        dr.rectangle((0, 0, W, PH), fill=SKY)
    # white diagonal cut into the photo
    dr.polygon([(0, PH - 40), (W, PH - 150), (W, H), (0, H)], fill=WHITE)
    dr.line([(0, PH - 40), (W * 0.45, PH - 40 - 110 * 0.45)], fill=RED, width=10)
    dr.line([(W * 0.45, PH - 40 - 110 * 0.45), (W, PH - 150)], fill=BLUE, width=10)
    # logo card top-left
    shadow(img, (40, 40, 240, 240), 24, alpha=90)
    dr = ImageDraw.Draw(img)
    dr.rounded_rectangle((40, 40, 240, 240), 24, fill=WHITE)
    paste_logo(img, (50, 50, 180))
    # red SOLD tag top-right
    dr = ImageDraw.Draw(img)
    f = P('ExtraBold', 96); t = 'SOLD'; w = tw(dr, t, f)
    tx1 = W; tx0 = W - w - 110
    shadow(img, (tx0, 70, tx1 + 30, 210), 0, alpha=90)
    dr = ImageDraw.Draw(img)
    dr.rectangle((tx0, 70, tx1, 210), fill=RED)
    dr.polygon([(tx0, 70), (tx0 - 34, 140), (tx0, 210)], fill=RED)
    dr.text((tx0 + 40, 176), t, font=f, fill=WHITE, anchor='ls')
    # round headshot overlapping the cut
    R = 175; cx, cy = 260, PH + 30
    ap = d.get('agent_photo'); cut = agent_cutout(ap) if ap and os.path.exists(ap) else None
    disc = Image.new('RGB', (2 * R, 2 * R), SKY)
    if cut is not None:
        head = cut.crop((0, 0, cut.width, min(cut.height, int(cut.width * 0.95))))
        r = (2 * R * 1.0) / head.width
        head = head.resize((round(head.width * r), round(head.height * r)), Image.LANCZOS)
        disc.paste(head, ((2 * R - head.width) // 2, int(2 * R - head.height) + 0 if head.height < 2 * R else 18), head)
    elif ap and os.path.exists(ap):
        disc = cover(Image.open(ap), 2 * R, 2 * R, 0.2)
    m = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
    dr.ellipse((cx - R - 16, cy - R - 16, cx + R + 16, cy + R + 16), fill=WHITE)
    dr.arc((cx - R - 12, cy - R - 12, cx + R + 12, cy + R + 12), 90, 270, fill=RED, width=10)
    dr.arc((cx - R - 12, cy - R - 12, cx + R + 12, cy + R + 12), 270, 450, fill=BLUE, width=10)
    img.paste(disc, (cx - R, cy - R), m)
    # headline under photo, right of headshot
    dr = ImageDraw.Draw(img)
    spaced(dr, (480, PH + 20), 'CONGRATULATIONS', P('SemiBold', 26), BLUE, 6)
    dr.text((480, PH + 110), 'JUST SOLD', font=P('ExtraBold', 84), fill=NAVY, anchor='ls')
    date_line(dr, (484, PH + 158), d, anchor='l', size=28)
    # details centred below
    details(img, d, 70, W - 70, cy + R + 40, center=True)
    footer(img)
    return img

def make_sold(d, out, style=None):
    style = style or d.get('style', 'classic')
    img = (make_split if style == 'split' else make_classic)(d, out)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out, optimize=True)
    return out

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print('Usage: python3 mk_sold.py deals.json [out_dir] [classic|split]'); sys.exit(0)
    deals = json.load(open(sys.argv[1]))
    od = sys.argv[2] if len(sys.argv) > 2 else os.path.join(TP.ROOT, 'out')
    st = sys.argv[3] if len(sys.argv) > 3 else None
    for dd in deals:
        print(make_sold(dd, os.path.join(od, f"{dd['cc']}.png"), st))
