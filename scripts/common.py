"""Shared helpers for the RE/MAX Greenway multi-style poster generators (JL1-4, JS1-4).
Reuses the approved generators: /workspace/justlisted/mk_justlisted.py (fonts, QR, verify_qr, check_url,
specs, fit_lines, cutout cache) and /workspace/poster/mk_sold.py (thai_date).
NEW logo only: /workspace/brand/logo_new_hi.png. Never commission on SOLD posters."""
import os, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toolkit_paths as TP
import mk_justlisted as JL
from mk_justlisted import (K, P, tw, clean_name, spaced, cutout, cover, qr_img, verify_qr, check_url,
                           fmt_phone, specs, fit_lines, wrap, baht, num)
from mk_sold import thai_date

GF = TP.FONTS
RED = (220, 28, 46); BLUE = (0, 61, 165); BRIGHT = (0, 67, 255); NAVY = (0, 22, 70); WHITE = (255, 255, 255)
GREY = (96, 106, 130); SKY = (225, 234, 250); LIGHT = (244, 247, 252); BLACK = (14, 16, 22)
CREAM = (246, 241, 232); OFF = (250, 248, 244); DARKRED = (150, 14, 28); GOLD = (176, 141, 87)
LOGO = TP.LOGO
TAGLINE = 'Helping, not Selling'

def font(rel, size):
    return ImageFont.truetype(os.path.join(GF, rel), int(size), layout_engine=ImageFont.Layout.RAQM)
def SERIF(size, italic=False):
    return font('DM Serif Display/DMSerifDisplay-Italic.ttf' if italic else 'DM Serif Display/DMSerifDisplay-Regular.ttf', size)
def PLAY(size, w='Bold'):
    for f in (f'Playfair Display/PlayfairDisplay-{w}.ttf', 'Playfair Display/PlayfairDisplay-VariableFont_wght.ttf'):
        if os.path.exists(os.path.join(GF, f)): return font(f, size)
    return SERIF(size)
def BRUSH(size): return font('Permanent Marker/PermanentMarker-Regular.ttf', size)

# ---------- names / data ----------
def agent_full(d):
    return 'คุณ' + clean_name(d.get('agent_name'))
def agent_nick(d):
    n = (d.get('nickname') or '').strip(); return f'({n})' if n else ''
def price_line(d):
    out = []
    if d.get('price_sale'): out.append(('ขาย', baht(d['price_sale']), 'บาท'))
    if d.get('price_rent'): out.append(('เช่า', baht(d['price_rent']), 'บาท/เดือน'))
    return out
def url_of(d):
    return d.get('url') or f"https://www.greenwayproperty.co.th/property/{d.get('code', '')}/"

# ---------- images ----------
def photo(path, w, h, fy=0.5, zoom=1.0, trim=None, sharpen=True):
    """Cover-crop a property photo. trim=(l,t,r,b) fractions cut off the SOURCE first (hides listing watermarks)."""
    im = Image.open(path).convert('RGB')
    if trim:
        l, t, r, b = trim
        im = im.crop((int(im.width * l), int(im.height * t), int(im.width * (1 - r)), int(im.height * (1 - b))))
    up = max(w / im.width, h / im.height) * zoom
    im = cover(im, w, h, fy, zoom)
    if sharpen and up > 1.15:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    return im

def rmask(size, r):
    m = Image.new('L', size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=255); return m

def soft_shadow(img, box, r=0, blur=18, alpha=90, off=(0, 10), color=(10, 15, 40)):
    m = Image.new('L', img.size, 0); x0, y0, x1, y1 = box
    ImageDraw.Draw(m).rounded_rectangle((x0 + off[0], y0 + off[1], x1 + off[0], y1 + off[1]), r, fill=alpha)
    img.paste(Image.new('RGB', img.size, color), (0, 0), m.filter(ImageFilter.GaussianBlur(blur)))

def gradient(img, box, c0, a0, a1, vertical=True):
    """Alpha gradient overlay of colour c0 from alpha a0 to a1 over box."""
    x0, y0, x1, y1 = map(int, box); w, h = x1 - x0, y1 - y0
    n = h if vertical else w
    g = Image.linear_gradient('L').resize((1, 256))
    line = Image.new('L', (1, n)) if vertical else Image.new('L', (n, 1))
    for i in range(n):
        v = int(a0 + (a1 - a0) * i / max(1, n - 1))
        line.putpixel((0, i) if vertical else (i, 0), v)
    m = line.resize((w, h))
    img.paste(Image.new('RGB', (w, h), c0), (x0, y0), m)

def logo(img, x, y, s, card=None, pad=14, r=18, shadow=True):
    """NEW stacked logo fitted in s x s. card=colour -> rounded card behind it (white on dark bgs)."""
    lg = Image.open(LOGO).convert('RGBA'); k = s / max(lg.size)
    lg = lg.resize((round(lg.width * k), round(lg.height * k)), Image.LANCZOS)
    if card:
        bw, bh = lg.width + 2 * pad, lg.height + 2 * pad
        if shadow: soft_shadow(img, (x, y, x + bw, y + bh), r, blur=12, alpha=80, off=(0, 6))
        ImageDraw.Draw(img).rounded_rectangle((x, y, x + bw, y + bh), r, fill=card)
        img.paste(lg, (x + pad, y + pad), lg); return (x, y, x + bw, y + bh)
    img.paste(lg, (x, y), lg); return (x, y, x + lg.width, y + lg.height)

def agent_cut(path, keep=1.30):
    """RGBA cut-out (head to chest/waist): height limited to keep*width."""
    if not path or not os.path.exists(path): return None
    c = cutout(path)
    if c is None: return None
    if c.height > c.width * keep: c = c.crop((0, 0, c.width, int(c.width * keep)))
    return c

def paste_agent(img, path, cx, bottom, h, keep=1.30, maxw=None, shade=True, fade=0):
    """Agent cut-out of height h, centred on cx, standing on `bottom`. Returns bbox. Fallback: rounded photo."""
    c = agent_cut(path, keep)
    if c is None:
        if path and os.path.exists(path):
            w = int(h * 0.8); im = cover(Image.open(path), w, h, 0.15)
            img.paste(im, (int(cx - w / 2), bottom - h), rmask((w, h), 24)); return (int(cx - w / 2), bottom - h, int(cx + w / 2), bottom)
        return None
    k = h / c.height
    if maxw and c.width * k > maxw: k = maxw / c.width
    c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
    c = edge_fade(c)
    if fade:   # fade the cut bottom edge so the torso doesn't end in a hard line
        a = c.split()[3]; g = Image.new('L', c.size, 255); gd = ImageDraw.Draw(g)
        for i in range(fade): gd.line((0, c.height - 1 - i, c.width, c.height - 1 - i), fill=int(255 * i / fade))
        c.putalpha(Image.composite(a, Image.new('L', c.size, 0), g))
    x = int(cx - c.width / 2); y = bottom - c.height
    if shade:
        a = c.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.30)
        img.paste(Image.new('RGB', c.size, (10, 15, 40)), (x + 6, y + 4), a)
    img.paste(c, (x, y), c)
    return (x, y, x + c.width, bottom)

def headshot_circle(path, D, bg=SKY, keep=1.0):
    """Round headshot (cut-out on bg) D x D, returns (RGB, mask)."""
    disc = Image.new('RGB', (D, D), bg)
    c = agent_cut(path, keep)
    if c is not None:
        s = D * 1.02 / c.width
        c = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)
        disc.paste(c, ((D - c.width) // 2, max(int(D * 0.06), D - c.height)), c)
    elif path and os.path.exists(path):
        disc = cover(Image.open(path), D, D, 0.15)
    m = Image.new('L', (D, D), 0); ImageDraw.Draw(m).ellipse((0, 0, D - 1, D - 1), fill=255)
    return disc, m

def qr_card(img, url, x1, y1, module=7, pad=14, r=16, label='สแกนดูประกาศ', label_col=NAVY, anchor='br', shadow=True, card=WHITE):
    """QR pasted 1:1 (no resampling) on a white card, optional Thai label inside the card under the code.
    (x1,y1) = card corner per anchor ('br','bl','tl','tr')."""
    q = qr_img(url, module=module); QS = q.width; cw = QS + 2 * pad; ch = QS + 2 * pad + (40 if label else 0)
    x0 = x1 - cw if 'r' in anchor else x1; y0 = y1 - ch if 'b' in anchor else y1
    if 'l' in anchor: x1 = x0 + cw
    if 't' in anchor: y1 = y0 + ch
    if shadow: soft_shadow(img, (x0, y0, x0 + cw, y0 + ch), r, blur=14, alpha=80, off=(0, 6))
    dr = ImageDraw.Draw(img); dr.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), r, fill=card)
    if card != WHITE: dr.rectangle((x0 + pad - 4, y0 + pad - 4, x0 + pad + QS + 4, y0 + pad + QS + 4), fill=WHITE)
    img.paste(q, (x0 + pad, y0 + pad))
    if label: dr.text((x0 + cw / 2, y0 + pad + QS + 30), label, font=K('SemiBold', 26), fill=label_col, anchor='ms')
    return (x0, y0, x0 + cw, y0 + ch), QS

def text(dr, xy, s, f, fill, anchor='ls'):
    dr.text(xy, s, font=f, fill=fill, anchor=anchor); return tw(dr, s, f)

def fitf(dr, s, maker, size, maxw, minsize=14):
    while size > minsize and tw(dr, s, maker(size)) > maxw: size -= 1
    return maker(size)

def pill(dr, x, y, s, f, bg, fg, padx=18, h=None, r=None):
    h = h or int(f.size * 1.6); w = tw(dr, s, f) + 2 * padx
    dr.rounded_rectangle((x, y, x + w, y + h), r if r is not None else h // 2, fill=bg)
    dr.text((x + w / 2, y + h / 2 + 1), s, font=f, fill=fg, anchor='mm'); return w, h

def phone_txt(d): return fmt_phone(d.get('phone'))

def save(img, out):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out, optimize=True); return out

def edge_fade(c, px=46):
    """Soften cut-out sides that were clipped by the source photo frame (opaque columns at the bbox edge)."""
    a = c.split()[3]; w, h = c.size
    def opaque(x): return sum(1 for y in range(0, h, 4) if a.getpixel((x, y)) > 200) > (h / 4) * 0.10
    g = Image.new('L', c.size, 255); gd = ImageDraw.Draw(g)
    for side in ('l', 'r'):
        if opaque(0 if side == 'l' else w - 1):
            for i in range(px):
                x = i if side == 'l' else w - 1 - i
                gd.line((x, 0, x, h), fill=int(255 * i / px))
    c = c.copy(); c.putalpha(ImageChops.multiply(a, g)); return c

def disc_person(img, path, cx, cy, R, bg=SKY, ring=((RED, 180, 270), (BLUE, 270, 360)), ring_w=8, head_scale=2.15, keep=1.25):
    """Welcome-style: coloured disc, agent cut-out scaled to ~disc width; head may rise above the disc,
    body below the disc centre is clipped to the disc (hides frame-clipped shoulders)."""
    dr = ImageDraw.Draw(img)
    dr.ellipse((cx - R, cy - R, cx + R, cy + R), fill=bg)
    for col, a0, a1 in ring:
        dr.arc((cx - R - ring_w - 4, cy - R - ring_w - 4, cx + R + ring_w + 4, cy + R + ring_w + 4), a0, a1, fill=col, width=ring_w)
    c = agent_cut(path, keep)
    if c is None:
        disc, m = headshot_circle(path, 2 * R, bg); img.paste(disc, (cx - R, cy - R), m); return
    k = (2 * R * 1.0) / c.width * (head_scale / 2.15)
    c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
    x = cx - c.width // 2; y = cy + R - c.height
    if y > cy - R - 10: y = cy - R + 10 if c.height < 2 * R else y
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); lay.paste(c, (x, y), c)
    m = Image.new('L', img.size, 0); md = ImageDraw.Draw(m)
    md.ellipse((cx - R, cy - R, cx + R, cy + R), fill=255); md.rectangle((cx - R, 0, cx + R, cy), fill=255)
    a = ImageChops.multiply(lay.split()[3], m); lay.putalpha(a)
    img.paste(lay.convert('RGB'), (0, 0), a)
