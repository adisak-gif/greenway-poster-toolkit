#!/usr/bin/env python3
"""RE/MAX GreenWay "WELCOME TO THE TEAM" new-agent poster (prototype for the Welcome New Agent automation).

Usage (module):
    from mk_welcome import make_welcome
    make_welcome({
        'name': 'นายศุภกฤต สถิตธำมรงค์',          # Contacts ชื่อ-นามสกุล (fld3NJVUSkenyUADR); titles stripped, 'คุณ' added
        'nickname': 'เจเจ',                        # NickName (fldfUes5ersLlrtCv)
        'name_en': 'Supakrit Satittommarong',      # optional, Name-Surname (fldW4tuYBnH0kBCKu)
        'team': 'คุณณัฐธนิน โยธินอุปไมย (เน็ท)',   # Team Member (fldCI9Jq3RP3gdmqI) -> shown as 'ทีมคุณณัฐธนิน (เน็ท)'
        'position': 'Trainee',                     # Levels (fldd7Hd3von1lJrHX) -> 'Agent Trainee'
        'photo': '/path/agent.jpg',                # any photo; PNG with alpha used as-is, else rembg cut-out, else circle crop
        'start_date': '2026-10-14',                # optional AgentStartDate (fldGaLDq6YptXNyyP)
        'photo_crop': 0.56,                        # optional: fraction of cut-out height to keep (from head down)
    }, out='/workspace/welcome/sample.png', style='A', size='square')

CLI:  python3 mk_welcome.py agent.json [out_dir] [A|B|all] [square|portrait|all]
      -> <out_dir>/welcome_<nickname>_<style>_<1080x1080|1080x1350>.png

Styles:  A = white / premium (navy + red accents, blue disc)    B = RE/MAX blue (white text, balloon watermark)
Brand:   NEW stacked RE/MAX Greenway logo /workspace/brand/logo_new_hi.png (from 20 Oct 2026; the old logos are retired),
         white card behind it on dark backgrounds; Kanit (Thai) + Poppins (Latin).
Paths resolve via toolkit_paths (POSTER_TOOLKIT_DIR / this package).
"""
import os, re, sys, json, datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
import toolkit_paths as TP
POSTER = TP.FONTS
KDIR = TP.KANIT
PDIR = TP.POPPINS
LOGO = TP.LOGO                # NEW stacked RE/MAX Greenway logo (RGBA, ~900x1045), never recoloured
RED = (220, 28, 46); BLUE = (0, 61, 165); NAVY = (0, 22, 70); DEEP = (0, 30, 92)
WHITE = (255, 255, 255); GREY = (96, 106, 130); LIGHT = (244, 247, 252); SKY = (225, 234, 250)
CACHE = os.environ.get('POSTER_CACHE', TP.CACHE)

# ---------------- fonts / text ----------------
def _font(paths, size):
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, int(size), layout_engine=ImageFont.Layout.RAQM)
    raise FileNotFoundError(paths)
def K(w, s): return _font([os.path.join(POSTER, f'Kanit-{w}.ttf'), os.path.join(KDIR, f'Kanit-{w}.ttf')], s)
def P(w, s): return _font([os.path.join(PDIR, f'Poppins-{w}.ttf'), os.path.join(KDIR, f'Kanit-{w}.ttf')], s)
def tw(dr, t, f): return dr.textlength(t, font=f)
def fit(dr, text, maker, size, maxw, minsize):
    while size > minsize and tw(dr, text, maker(size)) > maxw: size -= 1
    return maker(size), size

TITLES = ('นางสาว', 'นาง', 'นาย', 'น.ส.', 'คุณ', 'ว่าที่ร้อยตรี', 'ดร.')
def clean_name(n):
    n = re.sub(r'\s+', ' ', (n or '')).strip(); n = re.sub(r'-\d+$', '', n).strip()
    ch = True
    while ch:
        ch = False
        for t in TITLES:
            if n.startswith(t): n = n[len(t):].strip(); ch = True
    return n

def team_label(t):
    """'คุณณัฐธนิน โยธินอุปไมย (เน็ท)' / 'ทีมคุณประสงค์ เหมือนบิดา (โบ้)' -> 'ทีมคุณณัฐธนิน (เน็ท)'"""
    if not t: return ''
    if isinstance(t, list): t = t[0] if t else ''
    t = t.strip()
    if re.match(r'^(team|ทีม)', t, re.I) and '(' not in t: return t
    t = re.sub(r'^ทีม', '', t).strip()
    nick = re.search(r'\(([^)]+)\)', t)
    first = clean_name(re.sub(r'\(.*?\)', '', t)).split(' ')[0]
    return 'ทีมคุณ' + first + (f' ({nick.group(1)})' if nick else '')

def position_label(p):
    p = (p or '').strip()
    if not p: return 'Agent'
    return p if 'agent' in p.lower() else f'Agent {p}'

TH_MONTH = ['', 'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']
def date_label(iso):
    try: d = datetime.date.fromisoformat(str(iso)[:10])
    except Exception: return ''
    return f"Joined {d.strftime('%d %b %Y').lstrip('0')}"

def spaced(dr, xy, text, f, fill, track, anchor='l'):
    x, y = xy
    total = sum(tw(dr, c, f) for c in text) + track * (len(text) - 1)
    if anchor == 'r': x -= total
    elif anchor == 'm': x -= total / 2
    for c in text:
        dr.text((x, y), c, font=f, fill=fill, anchor='ls'); x += tw(dr, c, f) + track
    return total

# ---------------- photo ----------------
def cutout(path):
    """RGBA cut-out of the person, cropped to bbox. Cached per source file."""
    os.makedirs(CACHE, exist_ok=True)
    key = os.path.join(CACHE, re.sub(r'[^\w.-]', '_', os.path.basename(path)) + f'_{int(os.path.getmtime(path))}.png')
    if os.path.exists(key): return Image.open(key)
    im = Image.open(path)
    out = None
    if im.mode in ('RGBA', 'LA') or 'transparency' in im.info:
        im = im.convert('RGBA')
        if im.getextrema()[3][0] < 10: out = im
    if out is None:
        try:
            from rembg import remove
            src = im.convert('RGB'); src.thumbnail((2000, 2000), Image.LANCZOS)
            out = remove(src, session=TP.rembg_session())
        except Exception:
            return None
    a = out.split()[3]
    out.putalpha(a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.6)))
    out = out.crop(a.point(lambda v: 255 if v > 40 else 0).getbbox())
    out.save(key); return out

def person_layer(d, cx, cy, r, canvas):
    """Return RGBA layer (canvas size) with the agent: cut-out scaled so shoulders fill the disc,
    head allowed to rise above the disc top; bottom clipped by the disc."""
    W, H = canvas
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cut = cutout(d['photo']) if d.get('photo') and os.path.exists(d['photo']) else None
    if cut is None:
        if d.get('photo') and os.path.exists(d['photo']):          # fallback: plain circle crop
            im = Image.open(d['photo']).convert('RGB'); s = min(im.size)
            fy = d.get('photo_focus_y', 0.25)
            y0 = int((im.height - s) * fy); x0 = (im.width - s) // 2
            im = im.crop((x0, y0, x0 + s, y0 + s)).resize((2 * r, 2 * r), Image.LANCZOS)
            m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
            lay.paste(im, (cx - r, cy - r), m)
        return lay
    if cut.height / cut.width > 1.6:                               # standing / 3/4 body -> keep head..waist
        cut = cut.crop((0, 0, cut.width, int(cut.height * d.get('photo_crop', 0.56))))
    # head top sits a little above the disc, bottom of cut-out on the disc bottom
    target_h = int(r * d.get('photo_scale', 2.25))
    s = target_h / cut.height
    cut = cut.resize((max(1, int(cut.width * s)), target_h), Image.LANCZOS)
    if cut.width > 2.6 * r:                                        # very wide (bust shot) -> limit width
        s2 = 2.6 * r / cut.width; cut = cut.resize((int(cut.width * s2), int(cut.height * s2)), Image.LANCZOS)
    x = cx - cut.width // 2 + int(d.get('photo_dx', 0)); y = cy + r - cut.height
    lay.paste(cut, (x, y), cut)
    # clip: inside disc OR above disc centre line (head/shoulders pop out of the top)
    m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m)
    md.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    md.rectangle((cx - int(r * 0.8), 0, cx + int(r * 0.8), cy), fill=255)
    lay.putalpha(ImageChops.multiply(lay.split()[3], m))
    return lay

def soft_shadow(img, shape_fn, blur=24, alpha=80, off=(0, 14), col=(10, 25, 70)):
    m = Image.new('L', img.size, 0); shape_fn(ImageDraw.Draw(m), off, alpha)
    img.paste(Image.new('RGB', img.size, col), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)))

def paste_logo(img, x, y, h, card=False):
    logo = Image.open(LOGO).convert('RGBA')
    h = min(h, logo.height)                                         # never upscale -> stays crisp
    w = round(logo.width * h / logo.height)
    logo = logo.resize((w, h), Image.LANCZOS)
    if card:
        pad = 18; dr = ImageDraw.Draw(img)                         # white card keeps black 'RE/MAX' readable on blue
        soft_shadow(img, lambda d, o, a: d.rounded_rectangle((x - pad + o[0], y - pad + o[1], x + w + pad + o[0], y + h + pad + o[1]), 24, fill=a), blur=16, alpha=90, off=(0, 8), col=(0, 0, 20))
        dr.rounded_rectangle((x - pad, y - pad, x + w + pad, y + h + pad), 24, fill=WHITE)
    img.paste(logo, (x, y), logo)
    return w, h

def balloon(img, cx, top, h, fill, alpha):
    """Hot-air-balloon silhouette watermark (RE/MAX motif): envelope, ropes, basket."""
    lay = Image.new('L', img.size, 0); d = ImageDraw.Draw(lay)
    r = h * 0.36; cy = top + r; neck = top + h * 0.80
    d.ellipse((cx - r, top, cx + r, top + 2 * r), fill=alpha)
    d.polygon([(cx - r * 0.985, cy + r * 0.17), (cx + r * 0.985, cy + r * 0.17), (cx + r * 0.16, neck), (cx - r * 0.16, neck)], fill=alpha)
    lw = max(2, int(h * 0.006)); by = top + h * 0.885
    d.line((cx - r * 0.15, neck, cx - r * 0.12, by), fill=alpha, width=lw)
    d.line((cx + r * 0.15, neck, cx + r * 0.12, by), fill=alpha, width=lw)
    d.rounded_rectangle((cx - r * 0.14, by, cx + r * 0.14, top + h * 0.975), max(2, int(h * 0.01)), fill=alpha)
    img.paste(Image.new('RGB', img.size, fill), (0, 0), lay)

def pill(img, dr, cx, cy, text, f, bg, fg, padx=34, h=64, anchor='m', outline=None):
    w = tw(dr, text, f) + 2 * padx
    x0 = cx - w / 2 if anchor == 'm' else cx
    dr.rounded_rectangle((x0, cy - h / 2, x0 + w, cy + h / 2), h / 2, fill=bg, outline=outline, width=3 if outline else 0)
    dr.text((x0 + w / 2, cy + 2), text, font=f, fill=fg, anchor='mm')
    return w

# ---------------- poster ----------------
def make_welcome(d, out, style='A', size='square'):
    W, H = (1080, 1080) if size == 'square' else (1080, 1350)
    dark = style.upper() == 'B'
    name = 'คุณ' + clean_name(d.get('name'))
    nick = (d.get('nickname') or '').strip()
    team = team_label(d.get('team')); pos = position_label(d.get('position')); jd = date_label(d.get('start_date'))
    TXT = WHITE if dark else NAVY; ACC = RED

    # background
    if dark:
        img = Image.new('RGB', (W, H), BLUE)
        g = Image.linear_gradient('L').resize((W, H))               # top->bottom
        img = Image.composite(Image.new('RGB', (W, H), DEEP), img, g)
        balloon(img, int(W * 0.80), int(H * 0.05), int(H * 0.62), WHITE, 16)
        balloon(img, int(W * 0.10), int(H * 0.45), int(H * 0.28), WHITE, 10)
    else:
        img = Image.new('RGB', (W, H), WHITE)
        g = Image.linear_gradient('L').resize((W, H))
        img = Image.composite(Image.new('RGB', (W, H), LIGHT), img, g)
        balloon(img, int(W * 0.86), int(H * 0.04), int(H * 0.40), SKY, 120)
    dr = ImageDraw.Draw(img)

    # top brand stripe (RE/MAX red | blue)
    dr.rectangle((0, 0, W // 2, 12), fill=RED); dr.rectangle((W // 2, 0, W, 12), fill=WHITE if dark else BLUE)

    # footer band
    fh = 112
    if dark:
        dr.rectangle((0, H - fh, W, H), fill=WHITE)
        dr.rectangle((0, H - fh, W, H - fh + 8), fill=RED)
        fcol, fsub = BLUE, GREY
    else:
        dr.rectangle((0, H - fh, W, H), fill=BLUE)
        dr.rectangle((0, H - fh, W, H - fh + 8), fill=RED)
        fcol, fsub = WHITE, (190, 205, 235)
    spaced(dr, (W / 2, H - fh + 58), "WE'RE HAPPY TO HAVE YOU HERE!", P('SemiBold', 30), fcol, 3, 'm')
    spaced(dr, (W / 2, H - fh + 94), "WE'RE SO GLAD YOU'VE JOINED US", P('Medium', 19), fsub, 6, 'm')

    if size == 'square':
        paste_logo(img, 66, 38, 136, card=dark)                      # stacked logo: pin / RE/MAX / Greenway
        dr = ImageDraw.Draw(img)
        spaced(dr, (W - 60, 114), 'NEW AGENT ANNOUNCEMENT', P('SemiBold', 21), ACC if not dark else WHITE, 6, 'r')
        X = 60
        dr.text((X - 4, 318), 'WELCOME', font=P('ExtraBold', 128), fill=TXT, anchor='ls')
        spaced(dr, (X, 380), 'TO THE TEAM', P('SemiBold', 38), ACC if not dark else WHITE, 11)
        cx, cy, r = 800, 650, 205
        colw = 520
    else:
        paste_logo(img, 66, 46, 168, card=dark)
        dr = ImageDraw.Draw(img)
        spaced(dr, (W - 60, 138), 'NEW AGENT ANNOUNCEMENT', P('SemiBold', 22), ACC if not dark else WHITE, 6, 'r')
        dr.text((W / 2, 362), 'WELCOME', font=P('ExtraBold', 150), fill=TXT, anchor='ms')
        spaced(dr, (W / 2, 428), 'TO THE TEAM', P('SemiBold', 44), ACC if not dark else WHITE, 14, 'm')
        cx, cy, r = W // 2, 742, 238

    # disc + ring
    ring = 14
    soft_shadow(img, lambda m, o, a: m.ellipse((cx - r - ring + o[0], cy - r - ring + o[1], cx + r + ring + o[0], cy + r + ring + o[1]), fill=a), blur=26, alpha=70 if not dark else 110)
    dr = ImageDraw.Draw(img)
    dr.ellipse((cx - r - ring, cy - r - ring, cx + r + ring, cy + r + ring), fill=RED)
    dr.ellipse((cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5), fill=WHITE)
    disc = Image.new('RGB', (2 * r, 2 * r), BLUE)
    gg = Image.radial_gradient('L').resize((2 * r, 2 * r))
    disc = Image.composite(Image.new('RGB', (2 * r, 2 * r), DEEP if not dark else (10, 60, 170)), Image.new('RGB', (2 * r, 2 * r), (40, 110, 225)) if not dark else Image.new('RGB', (2 * r, 2 * r), (95, 160, 255)), gg)
    m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    img.paste(disc, (cx - r, cy - r), m)
    # small red accent dot (balloon-like) on ring
    lay = person_layer(d, cx, cy, r, (W, H))
    img.paste(lay, (0, 0), lay)
    dr = ImageDraw.Draw(img)

    # name block
    if size == 'square':
        y = 470
        dr.rectangle((X, y, X + 90, y + 6), fill=ACC); y += 82
        body = clean_name(d.get('name'))
        f, sz = fit(dr, name, lambda s: K('SemiBold', s), 58, colw, 40)
        lines = [name]
        if sz < 50 and ' ' in body:                                  # long name -> first name / surname on 2 lines
            lines = ['คุณ' + body.split(' ', 1)[0], body.split(' ', 1)[1]]
            f, sz = fit(dr, max(lines, key=lambda t: tw(dr, t, K('SemiBold', 58))), lambda s: K('SemiBold', s), 58, colw, 36)
        for i, ln in enumerate(lines):
            dr.text((X, y), ln, font=f, fill=TXT, anchor='ls'); y += int(sz * 1.3)
        if nick:
            dr.text((X, y + 4), f'({nick})', font=K('Medium', 44), fill=ACC if not dark else (255, 205, 210), anchor='ls'); y += 74
        y += 14
        fp = K('Medium', 29)
        if team:
            pill(img, dr, X, y, team, fp, BLUE if not dark else WHITE, WHITE if not dark else BLUE, h=60, anchor='l'); y += 76
        pill(img, dr, X, y, pos, P('SemiBold', 27), RED, WHITE, h=60, anchor='l'); y += 62
        if jd: dr.text((X + 4, y + 22), jd, font=P('Medium', 23), fill=GREY if not dark else (200, 212, 240), anchor='ls')
    else:
        y = cy + r + ring + 74
        full = name + (f' ({nick})' if nick else '')
        f, sz = fit(dr, full, lambda s: K('SemiBold', s), 62, W - 120, 40)
        dr.text((W / 2, y), full, font=f, fill=TXT, anchor='ms')
        y += 56
        fp = K('Medium', 30); fq = P('SemiBold', 28)
        gap = 18
        w1 = tw(dr, team, fp) + 68 if team else 0; w2 = tw(dr, pos, fq) + 68
        x0 = W / 2 - (w1 + w2 + (gap if team else 0)) / 2
        if team: pill(img, dr, x0, y, team, fp, BLUE if not dark else WHITE, WHITE if not dark else BLUE, anchor='l')
        pill(img, dr, x0 + w1 + (gap if team else 0), y, pos, fq, RED, WHITE, anchor='l')
        if jd: dr.text((W / 2, y + 70), jd, font=P('Medium', 24), fill=GREY if not dark else (200, 212, 240), anchor='ms')

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out, optimize=True)
    return out

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print('Usage: python3 mk_welcome.py agent.json [out_dir] [A|B|all] [square|portrait|all]'); sys.exit(0)
    src = sys.argv[1]; od = sys.argv[2] if len(sys.argv) > 2 else HERE
    styles = (sys.argv[3] if len(sys.argv) > 3 else 'all'); sizes = (sys.argv[4] if len(sys.argv) > 4 else 'all')
    styles = ['A', 'B'] if styles == 'all' else [styles]
    sizes = ['square', 'portrait'] if sizes == 'all' else [sizes]
    data = json.load(open(src)); data = data if isinstance(data, list) else [data]
    for d in data:
        for st in styles:
            for sz in sizes:
                tag = '1080x1080' if sz == 'square' else '1080x1350'
                print(make_welcome(d, os.path.join(od, f"welcome_{d.get('nickname','agent')}_{st}_{tag}.png"), st, sz))
