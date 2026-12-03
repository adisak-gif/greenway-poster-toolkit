#!/usr/bin/env python3
"""RE/MAX GreenWay "JUST LISTED / ประกาศใหม่" poster, 1080x1080 (FB/LINE square).

Base: approved bright-white SOLD design A (/workspace/poster/mk_sold.py) + helpers from
/workspace/welcome/mk_welcome.py. NEW logo only (/workspace/brand/logo_new_hi.png).

Usage (module):
    from mk_justlisted import make_justlisted
    make_justlisted({
        'code': '058502',                       # codeGW (fldz0wKXAQeuli6SR)
        'title': 'ศุภาลัย พรีมา ริวา',            # short project/headline (optional; else derived from 'headline')
        'subtitle': 'Supalai Prima Riva',        # optional 2nd line (Latin/project name)
        'headline': '...',                      # หัวโฆษณา (fldGX81jU3ELo5sQa) – used for the highlight line if no 'highlight'
        'highlight': 'ชั้น 43 วิวแม่น้ำเจ้าพระยา',   # optional one-liner
        'property_type': 'คอนโด',               # ประเภททรัพย์ (fld5y4wtfsF7W0JA5)
        'property_for': 'ขาย',                  # Property for (fld01k7BdANh0wQhS): ขาย / เช่า / ขาย/เช่า
        'location': 'พระราม 3 · ยานนาวา กรุงเทพฯ',
        'price_sale': 20000000, 'price_rent': None,   # fldyiHgKAy5IWDfqr / flduTHdEbjlGbyMVG
        'beds': 3, 'baths': 3, 'area_sqm': 192, 'land_sqw': None, 'floor': 43, 'parking': 2,
        'agent_name': 'นายอนุชา โพธิปัสสา', 'nickname': 'บอย', 'phone': '(086) 341-2387',
        'agent_photo': '/path/agent.jpg',       # Contacts Picture (fldGKQvhkSG9itTC2)
        'photos': ['/path/main.jpg', '/path/t1.jpg', '/path/t2.jpg'],   # 1 main + up to 2 thumbs
        'url': 'https://www.greenwayproperty.co.th/property/058502/',
    }, out='/workspace/justlisted/058502.png')
CLI:  python3 mk_justlisted.py listing.json [out_dir]     (json = one object or a list)
Every poster is auto-checked: QR decoded from the saved PNG at 100/50/35% scale (OpenCV + pyzbar)
must equal the URL exactly, and the URL must return HTTP 200 with og:title. Any failure raises.
NEVER pass the Listings 'Name' field (seller name/phone) into this script.
"""
import os, re, sys, json
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import toolkit_paths as TP
import mk_welcome as MW
from mk_welcome import K, P, tw, clean_name, spaced, cutout
MW.CACHE = os.environ.get('POSTER_CACHE', TP.CACHE)
SZ = 1080
RED = (220, 28, 46); BLUE = (0, 61, 165); NAVY = (0, 22, 70); WHITE = (255, 255, 255)
GREY = (96, 106, 130); SKY = (225, 234, 250); LIGHT = (244, 247, 252)
LOGO = TP.LOGO

# ---------------- formatting ----------------
def baht(v):
    try: v = float(v)
    except (TypeError, ValueError): return ''
    return f'{v:,.0f}' if v == int(v) else f'{v:,.2f}'

def fmt_phone(p):
    if not p: return ''
    d = re.sub(r'\D', '', re.split(r'[,/]', p)[0])
    if len(d) == 10: return f'{d[:3]}-{d[3:6]}-{d[6:]}'
    if len(d) == 9: return f'{d[:2]}-{d[2:5]}-{d[5:]}'
    return p.strip()

def short_url(u):
    return re.sub(r'^https?://(www\.)?', '', (u or '')).rstrip('/')

def num(v):
    try:
        f = float(v); return str(int(f)) if f == int(f) else f'{f:g}'
    except (TypeError, ValueError): return ''

def specs(d):
    out = []
    if num(d.get('beds')): out.append(f"{num(d['beds'])} ห้องนอน")
    if num(d.get('baths')): out.append(f"{num(d['baths'])} ห้องน้ำ")
    if num(d.get('area_sqm')): out.append(f"{num(d['area_sqm'])} ตร.ม.")
    if num(d.get('land_sqw')): out.append(f"ที่ดิน {num(d['land_sqw'])} ตร.ว.")
    if num(d.get('floor')): out.append(f"ชั้น {num(d['floor'])}")
    if num(d.get('parking')): out.append(f"จอดรถ {num(d['parking'])} คัน")
    return out

def wrap(dr, text, f, maxw):
    words = text.split(' '); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if tw(dr, t, f) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    out = []
    for ln in lines:
        while tw(dr, ln, f) > maxw and len(ln) > 1:
            i = len(ln)
            while i > 1 and tw(dr, ln[:i], f) > maxw: i -= 1
            while i > 1 and re.match(r'[\u0E31\u0E34-\u0E3A\u0E47-\u0E4E]', ln[i]): i -= 1
            out.append(ln[:i]); ln = ln[i:]
        out.append(ln)
    return out

def fit_lines(dr, text, maker, size, maxw, maxlines, minsize):
    while True:
        f = maker(size); ls = wrap(dr, text, f, maxw)
        if len(ls) <= maxlines or size <= minsize: break
        size -= 1
    if len(ls) > maxlines:
        ls = ls[:maxlines]
        while tw(dr, ls[-1] + '…', f) > maxw and len(ls[-1]) > 1: ls[-1] = ls[-1][:-1]
        ls[-1] += '…'
    return f, size, ls

# ---------------- image helpers ----------------
def cover(im, w, h, fy=0.5, zoom=1.0):
    im = im.convert('RGB'); r = max(w / im.width, h / im.height) * zoom
    im = im.resize((max(w, round(im.width * r)), max(h, round(im.height * r))), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))

def rmask(size, r):
    m = Image.new('L', size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=255); return m

def shadow(img, box, r, blur=16, alpha=60, off=(0, 8)):
    m = Image.new('L', img.size, 0); x0, y0, x1, y1 = box
    ImageDraw.Draw(m).rounded_rectangle((x0 + off[0], y0 + off[1], x1 + off[0], y1 + off[1]), r, fill=alpha)
    img.paste(Image.new('RGB', img.size, (20, 30, 70)), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)))

def put_photo(img, path, box, r=22, fy=0.5, zoom=1.0):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    if path and os.path.exists(path): im = cover(Image.open(path), w, h, fy, zoom)
    else:
        im = Image.new('RGB', (w, h), SKY)
        ImageDraw.Draw(im).text((w / 2, h / 2), 'รูปทรัพย์', font=K('Light', 34), fill=GREY, anchor='mm')
    img.paste(im, (x0, y0), rmask((w, h), r))

def paste_logo(img, box):
    x0, y0, s = box
    logo = Image.open(LOGO).convert('RGBA'); r = s / max(logo.size)
    logo = logo.resize((round(logo.width * r), round(logo.height * r)), Image.LANCZOS)
    img.paste(logo, (x0 + (s - logo.width) // 2, y0 + (s - logo.height) // 2), logo)

def headshot(path, D, fy=0.0):
    """Round headshot D x D on SKY: rembg cut-out (head+shoulders) or plain crop."""
    disc = Image.new('RGB', (D, D), SKY)
    cut = cutout(path) if path and os.path.exists(path) else None
    if cut is not None:
        head = cut.crop((0, 0, cut.width, min(cut.height, int(cut.width * 1.0))))
        s = D * 1.05 / head.width
        head = head.resize((round(head.width * s), round(head.height * s)), Image.LANCZOS)
        disc.paste(head, ((D - head.width) // 2, max(int(D * 0.08), D - head.height)), head)
    elif path and os.path.exists(path):
        disc = cover(Image.open(path), D, D, 0.15)
    m = Image.new('L', (D, D), 0); ImageDraw.Draw(m).ellipse((0, 0, D - 1, D - 1), fill=255)
    return disc, m

def qr_img(url, module=6, border=4):
    """Crisp QR: error correction H, pure black modules on white, 4-module quiet zone,
    integer module size (no resampling), no logo overlay. ~280-300 px for a listing URL."""
    import qrcode
    q = qrcode.QRCode(border=border, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=module)
    q.add_data(url); q.make(fit=True)
    return q.make_image(fill_color=(0, 0, 0), back_color=(255, 255, 255)).convert('RGB')

def _decode_all(im):
    """Decode QR codes in a PIL image with OpenCV and (if installed) pyzbar. Returns set of strings."""
    res = set()
    try:
        import cv2, numpy as np
        arr = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)
        t, _, _ = cv2.QRCodeDetector().detectAndDecode(arr)
        if t: res.add(t)
    except Exception:
        pass
    try:
        from pyzbar import pyzbar
        for r in pyzbar.decode(im.convert('L')):
            res.add(r.data.decode('utf-8'))
    except Exception:
        pass
    try:
        import zxingcpp
        for r in zxingcpp.read_barcodes(im.convert('RGB')):
            res.add(r.text)
    except Exception:
        pass
    return res

def verify_qr(path, url, scales=(1.0, 0.5, 0.35)):
    """Decode the SAVED poster at full and reduced scale (phone simulation). Raise if any scale fails."""
    im = Image.open(path); report = {}
    for sc in scales:
        t = im if sc == 1.0 else im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
        got = _decode_all(t); report[sc] = sorted(got)
        if got != {url}:
            raise RuntimeError(f'QR CHECK FAILED for {path} at scale {sc}: decoded {sorted(got)!r}, expected {url!r}')
    return report

def check_url(url, expect_title=None, tries=3):
    """GET the listing page: must be HTTP 200 and carry an og:title (site sometimes serves a bot-check page)."""
    import urllib.request, time, html as H
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=30) as r:
                code = r.status; body = r.read().decode('utf-8', 'ignore')
            m = re.search(r'<meta property="og:title" content="([^"]*)"', body)
            title = H.unescape(m.group(1)) if m else ''
            if code == 200 and title and (not expect_title or expect_title.strip()[:30] in title):
                return code, title
            last = (code, title or 'no og:title (bot-check page?)')
        except Exception as e:
            last = (None, repr(e))
        time.sleep(6)
    raise RuntimeError(f'URL CHECK FAILED for {url}: {last}')

# ---------------- poster ----------------
def make_justlisted(d, out, check=True, check_http=True):
    img = Image.new('RGB', (SZ, SZ), WHITE); dr = ImageDraw.Draw(img)
    dr.rectangle((0, 0, SZ * 0.5, 10), fill=RED); dr.rectangle((SZ * 0.5, 0, SZ, 10), fill=BLUE)

    # header: logo left, JUST LISTED right
    paste_logo(img, (40, 22, 136)); dr = ImageDraw.Draw(img)
    spaced(dr, (SZ - 44, 58), 'NEW ON THE MARKET', P('SemiBold', 22), BLUE, 6, anchor='r')
    fT = P('ExtraBold', 90)
    wL = tw(dr, 'LISTED', fT); wJ = tw(dr, 'JUST ', fT)
    dr.text((SZ - 44 - wL, 144), 'LISTED', font=fT, fill=RED, anchor='ls')
    dr.text((SZ - 44 - wL - wJ, 144), 'JUST ', font=fT, fill=NAVY, anchor='ls')

    # photos: main (left) + 2 thumbs (right)
    PY0, PY1 = 172, 492
    ph = [p for p in (d.get('photos') or []) if p and os.path.exists(p)]
    thumbs = ph[1:3]
    MX1 = 744 if thumbs else SZ - 40
    shadow(img, (40, PY0, SZ - 40, PY1), 22)
    put_photo(img, ph[0] if ph else None, (40, PY0, MX1, PY1), 22, d.get('photo_focus_y', 0.5), d.get('photo_zoom', 1.12))
    if thumbs:
        gap = 12; th = (PY1 - PY0 - gap) // 2
        for i, t in enumerate(thumbs):
            y0 = PY0 + i * (th + gap)
            put_photo(img, t, (MX1 + 12, y0, SZ - 40, y0 + th if i == 0 else PY1), 18, 0.5, d.get('thumb_zoom', 1.1))
    dr = ImageDraw.Draw(img)
    f = K('SemiBold', 30); t = 'ประกาศใหม่'; w = tw(dr, t, f) + 44
    dr.rounded_rectangle((60, PY0 + 20, 60 + w, PY0 + 74), 27, fill=RED)
    dr.text((60 + w / 2, PY0 + 48), t, font=f, fill=WHITE, anchor='mm')
    ct = f"รหัส {d.get('code', '')}"; fcK = K('Medium', 24); wc = tw(dr, ct, fcK) + 36
    dr.rounded_rectangle((60 + w + 12, PY0 + 22, 60 + w + 12 + wc, PY0 + 72), 25, fill=WHITE)
    dr.text((60 + w + 12 + wc / 2, PY0 + 48), ct, font=fcK, fill=NAVY, anchor='mm')

    # price badge overlapping the photo bottom
    pf = (d.get('property_for') or '').strip()
    lines = []
    if d.get('price_sale') and pf != 'เช่า': lines.append(('ขาย', f"{baht(d['price_sale'])} บาท"))
    if d.get('price_rent') and pf != 'ขาย': lines.append(('เช่า', f"{baht(d['price_rent'])} บาท/เดือน"))
    by1 = PY1 + 28
    fp = P('Bold', 44) if len(lines) < 2 else P('Bold', 32)
    fl = K('Medium', 30) if len(lines) < 2 else K('Medium', 24)
    lh = 0 if len(lines) < 2 else 50
    if lines:
        def lw(a, b):
            n, u = b.split(' ', 1); return tw(dr, a, fl) + 16 + tw(dr, n, fp) + 10 + tw(dr, u, fl)
        bw = max(lw(a, b) for a, b in lines) + 60; bh = 80 + lh; by0 = by1 - bh
        shadow(img, (60, by0, 60 + bw, by1), 18, alpha=90); dr = ImageDraw.Draw(img)
        dr.rounded_rectangle((60, by0, 60 + bw, by1), 18, fill=RED)
        for i, (a, b) in enumerate(lines):
            y = by0 + 55 + i * lh - (6 if lh else 0); x = 90
            dr.text((x, y), a, font=fl, fill=WHITE, anchor='ls'); x += tw(dr, a, fl) + 16
            n, u = b.split(' ', 1)
            dr.text((x, y + 2), n, font=fp, fill=WHITE, anchor='ls'); x += tw(dr, n, fp) + 10
            dr.text((x, y), u, font=fl, fill=WHITE, anchor='ls')

    # ---- QR column (right) ----
    url = d.get('url') or f"https://www.greenwayproperty.co.th/property/{d.get('code', '')}/"
    q = qr_img(url, module=d.get('qr_module', 6))
    QS = q.width; pad = 10
    qx1 = SZ - 40; qx0 = qx1 - QS - 2 * pad
    qy0 = by1 + 34; qy1 = qy0 + QS + 2 * pad
    shadow(img, (qx0, qy0, qx1, qy1), 18, alpha=70); dr = ImageDraw.Draw(img)
    dr.rounded_rectangle((qx0, qy0, qx1, qy1), 18, fill=WHITE, outline=SKY, width=2)
    img.paste(q, (qx0 + pad, qy0 + pad))          # pasted 1:1, no resampling
    qcx = (qx0 + qx1) / 2; ly = qy1 + 44
    dr.text((qcx, ly), 'สแกนดูประกาศ', font=K('SemiBold', 30), fill=NAVY, anchor='ms')
    dr.text((qcx, ly + 34), 'รูปทั้งหมด / นัดชมทรัพย์', font=K('Light', 22), fill=GREY, anchor='ms')

    # ---- body left (text) ----
    X0, X1 = 44, qx0 - 36; y = by1 + 30
    ptype = (d.get('property_type') or '').strip()
    tag = ' · '.join(x for x in (ptype, pf) if x)
    if tag:
        f = K('Medium', 24); w = tw(dr, tag, f) + 32
        dr.rounded_rectangle((X0, y, X0 + w, y + 40), 20, fill=SKY)
        dr.text((X0 + w / 2, y + 21), tag, font=f, fill=BLUE, anchor='mm')
        loc = (d.get('location') or '').strip()
        if loc:
            fL, _, ll = fit_lines(dr, loc, lambda s: K('Regular', s), 24, X1 - X0 - w - 16, 1, 18)
            dr.text((X0 + w + 16, y + 30), ll[0], font=fL, fill=GREY, anchor='ls')
        y += 54
    title = (d.get('title') or '').strip() or (d.get('headline') or '').strip()
    fH, sH, tl = fit_lines(dr, title, lambda s: K('SemiBold', s), 42, X1 - X0, 1 if d.get('title') else 2, 28)
    for ln in tl:
        dr.text((X0, y + sH * 1.05), ln, font=fH, fill=NAVY, anchor='ls'); y += int(sH * 1.3)
    for key, mk, sz, col in (('subtitle', lambda s: K('Regular', s), 24, BLUE), ('highlight', lambda s: K('Regular', s), 23, NAVY)):
        txt = (d.get(key) or '').strip()
        if txt:
            ff, ss, ls_ = fit_lines(dr, txt, mk, sz, X1 - X0, 2, 19)
            for ln in ls_:
                dr.text((X0, y + ss * 1.05), ln, font=ff, fill=col, anchor='ls'); y += int(ss * 1.45)
    y += 4
    sp = specs(d)
    if sp:
        f = K('Medium', 22); x = X0; ch = 42
        for s_ in sp:
            w = tw(dr, s_, f) + 26
            if x + w > X1: x = X0; y += ch + 8
            dr.rounded_rectangle((x, y, x + w, y + ch), 12, fill=LIGHT, outline=SKY, width=2)
            dr.rectangle((x, y + 10, x + 4, y + ch - 10), fill=RED)
            dr.text((x + w / 2 + 2, y + ch / 2 + 1), s_, font=f, fill=NAVY, anchor='mm'); x += w + 8
        y += ch
    text_bottom = y

    # ---- agent (bottom-left, large) ----
    D = d.get('agent_size', 228)
    ay1 = SZ - 34; ay0 = ay1 - D
    if ay0 < text_bottom + 18:
        raise RuntimeError(f'LAYOUT OVERFLOW: text ends at {text_bottom}, agent starts at {ay0}; shorten title/subtitle/highlight')
    if d.get('agent_photo') or d.get('agent_name'):
        disc, m = headshot(d.get('agent_photo'), D)
        ax0 = X0 + 6; e = 8
        dr.ellipse((ax0 - e, ay0 - e, ax0 + D + e, ay1 + e), fill=WHITE)
        dr.arc((ax0 - e, ay0 - e, ax0 + D + e, ay1 + e), 90, 270, fill=RED, width=7)
        dr.arc((ax0 - e, ay0 - e, ax0 + D + e, ay1 + e), 270, 450, fill=BLUE, width=7)
        img.paste(disc, (ax0, ay0), m); dr = ImageDraw.Draw(img)
        tx = ax0 + D + 30; tmax = X1 - tx; cy = (ay0 + ay1) / 2
        dr.text((tx, cy - 50), 'ติดต่อตัวแทน', font=K('Light', 24), fill=GREY, anchor='ls')
        nm = clean_name(d.get('agent_name')).split(' ')[0]; nick = (d.get('nickname') or '').strip()
        fN, _, nl = fit_lines(dr, f'คุณ{nm}', lambda s: K('SemiBold', s), 38, tmax, 1, 24)
        dr.text((tx, cy + 0), nl[0], font=fN, fill=NAVY, anchor='ls')
        if nick:
            dr.text((tx + tw(dr, nl[0], fN) + 10, cy), f'({nick})', font=K('Regular', min(32, fN.size)), fill=NAVY, anchor='ls') \
                if tx + tw(dr, nl[0] + f' ({nick})', fN) <= X1 else None
        pn = fmt_phone(d.get('phone'))
        if pn:
            fP = P('SemiBold', 30); lab = 'Tel.'; fLb = P('Medium', 24)
            pw = tw(dr, lab, fLb) + 10 + tw(dr, pn, fP) + 48
            dr.rounded_rectangle((tx, cy + 22, tx + pw, cy + 74), 26, fill=BLUE)
            dr.text((tx + 24, cy + 59), lab, font=fLb, fill=(200, 215, 245), anchor='ls')
            dr.text((tx + 24 + tw(dr, lab, fLb) + 10, cy + 61), pn, font=fP, fill=WHITE, anchor='ls')
        spaced(dr, (tx, cy + 110), 'REMAX GREENWAY', P('SemiBold', 18), GREY, 3)

    # bottom brand bar
    dr.rectangle((0, SZ - 12, SZ * 0.5, SZ), fill=RED); dr.rectangle((SZ * 0.5, SZ - 12, SZ, SZ), fill=BLUE)

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out, optimize=True)
    info = {'out': out, 'url': url, 'qr_px': QS, 'text_bottom': text_bottom}
    if check:
        info['qr_decode'] = verify_qr(out, url)            # raises on failure
    if check_http:
        info['http'] = check_url(url, d.get('og_title'))   # raises on failure
    return info

# ---------------- Airtable mapping (read-only) ----------------
L = dict(code='fldz0wKXAQeuli6SR', headline='fldGX81jU3ELo5sQa', ptype='fld5y4wtfsF7W0JA5', pfor='fld01k7BdANh0wQhS',
         zone='fldxoqUMAlVrfUAt7', sale='fldyiHgKAy5IWDfqr', rent='flduTHdEbjlGbyMVG', agent='fld13722ryDC21m64',
         photos='fldjWun12ABuI0o9s', beds='fldYAFjKG5DZ7HkZn', baths='fld6iXZTzn0oueIgc', parking='fldztGcCmwqXww5rM',
         floor='fldOXrGOXROHdtwez', brand='fldISBD8wtJRrPE6u')     # never read 'Name' (seller name/phone)
C = dict(name='fld3NJVUSkenyUADR', nick='fldfUes5ersLlrtCv', photo='fldGKQvhkSG9itTC2')

def from_airtable(listing_cells, contact_cells=None, **over):
    g = lambda k: listing_cells.get(L[k]); sel = lambda v: v.get('name') if isinstance(v, dict) else v
    ag = (g('agent') or [{}])[0].get('name', '')
    m = re.search(r'\((\d{2,3})\)\s*([\d-]+)', ag)
    d = dict(code=g('code'), headline=g('headline'), property_type=sel(g('ptype')), property_for=sel(g('pfor')),
             location=(sel(g('zone')) or '').split(':')[-1].strip(), price_sale=g('sale'), price_rent=g('rent'),
             beds=g('beds'), baths=g('baths'), parking=g('parking'), floor=g('floor') if num(g('floor')) else None,
             phone=(m.group(1) + m.group(2)) if m else '')
    hm = re.search(r'(\d+(?:\.\d+)?)\s*ตาราง\s*เมตร|(\d+(?:\.\d+)?)\s*ตร\.?\s*ม', d['headline'] or '')
    if hm: d['area_sqm'] = hm.group(1) or hm.group(2)
    if contact_cells:
        d.update(agent_name=contact_cells.get(C['name']), nickname=contact_cells.get(C['nick']))
    d.update(over); return d

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print('Usage: python3 mk_justlisted.py listing.json [out_dir] [--no-http] [--no-check]')
        sys.exit(0)
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    no_http = '--no-http' in sys.argv
    no_check = '--no-check' in sys.argv
    data = json.load(open(args[0])); data = data if isinstance(data, list) else [data]
    od = args[1] if len(args) > 1 else os.path.join(TP.ROOT, 'out')
    for dd in data:
        print(json.dumps(make_justlisted(dd, os.path.join(od, f"{dd['code']}.png"),
                                         check=not no_check, check_http=not no_http and not no_check),
                         ensure_ascii=False))
