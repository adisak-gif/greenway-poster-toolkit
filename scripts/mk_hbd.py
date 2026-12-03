#!/usr/bin/env python3
"""RE/MAX GreenWay HAPPY BIRTHDAY agent poster (1080x1080, LINE-friendly).

Usage (module):
    from mk_hbd import make_hbd
    make_hbd({'name': 'นายชัยรัตน์ กุลวรกันต์',   # Contacts ชื่อ-นามสกุล (fld3NJVUSkenyUADR); titles stripped, 'คุณ' added
              'nickname': 'เจมส์',                # NickName (fldfUes5ersLlrtCv) -> '(คุณเจมส์)'
              'dob': '1994-11-05',                # Date of Birth (fldJTk7v3uMBbSQ2m) -> 'วันเกิด 5 พฤศจิกายน' (year never shown)
              'photo': '/path/agent.jpg'},        # Picture (fldGKQvhkSG9itTC2); rembg cut-out, face-framed in a circle
             out='/workspace/hbd/x.png', style='A')
CLI:  python3 mk_hbd.py agents.json [out_dir] [A|B|all]  -> <out_dir>/hbd_<nickname>_<A|B>_1080x1080.png

Styles: A = bright white (navy/red type, sky disc, colourful balloons)
        B = RE/MAX blue celebration (white type, logo on white card, red footer)
Brand:  NEW stacked logo /workspace/brand/logo_new_hi.png only (old logos retired). Kanit (Thai) + Poppins (Latin).
"""
import os, sys, json, math, random, datetime
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import toolkit_paths as TP
import mk_welcome as W_
from mk_welcome import K, P, tw, fit, clean_name, spaced, soft_shadow, paste_logo, balloon, pill
W_.CACHE = os.environ.get('POSTER_CACHE', TP.CACHE)                     # cut-outs cached here, not in welcome/
RED = (220, 28, 46); BLUE = (0, 61, 165); NAVY = (0, 22, 70); DEEP = (0, 30, 92)
WHITE = (255, 255, 255); SKY = (214, 230, 252); LIGHT = (243, 248, 255); GOLD = (255, 190, 60); PINK = (255, 214, 220)
SZ = 1080
TH_MONTH = ['', 'มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน', 'พฤษภาคม', 'มิถุนายน', 'กรกฎาคม', 'สิงหาคม',
            'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม']
BLESS = ['ขออวยพรให้มีสุขภาพแข็งแรง', 'ปราศจากโรคภัย', 'ยอดขายเฮงๆ รวยๆ', 'ประสบแต่สิ่งดีๆ', 'สมหวังทุกประการ']

def bday_label(iso):
    d = datetime.date.fromisoformat(str(iso)[:10]); return f'วันเกิด {d.day} {TH_MONTH[d.month]}'

def nick_label(n):
    n = (n or '').strip()
    if not n: return ''
    return f'(คุณ{n})' if not n.startswith(('คุณ', 'พี่', 'น้อง')) else f'({n})'

# ---------------- decorations (drawn 2x, downsampled) ----------------
def party_balloon(d, cx, cy, rx, col, s=2, string=True, tilt=0):
    cx, cy, rx = cx * s, cy * s, rx * s; ry = rx * 1.2
    if string:
        pts = []; y0 = cy + ry + 10 * s
        for i in range(40):
            t = i / 39; pts.append((cx + math.sin(t * 9 + tilt) * 9 * s, y0 + t * ry * 1.9))
        d.line(pts, fill=(150, 160, 185, 200), width=2 * s)
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col + (255,))
    d.polygon([(cx, cy + ry - 4 * s), (cx - 9 * s, cy + ry + 11 * s), (cx + 9 * s, cy + ry + 11 * s)], fill=col + (255,))
    hx, hy = cx - rx * 0.42, cy - ry * 0.45                    # gloss highlight
    d.ellipse((hx - rx * 0.16, hy - ry * 0.24, hx + rx * 0.16, hy + ry * 0.24), fill=(255, 255, 255, 120))

def confetti(d, rng, n, box, cols, avoid=(), s=2):
    x0, y0, x1, y1 = box
    for _ in range(n * 4):
        if n <= 0: break
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if any(ax0 <= x <= ax1 and ay0 <= y <= ay1 for ax0, ay0, ax1, ay1 in avoid): continue
        n -= 1; c = rng.choice(cols) + (rng.randint(170, 255),); k = rng.random()
        if k < 0.4:
            r = rng.uniform(4, 8); d.ellipse(((x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s), fill=c)
        else:
            L, w, a = rng.uniform(10, 20), rng.uniform(4, 7), rng.uniform(0, math.pi)
            ca, sa = math.cos(a), math.sin(a)
            pts = [((x + ca * px - sa * py) * s, (y + sa * px + ca * py) * s) for px, py in ((-L/2, -w/2), (L/2, -w/2), (L/2, w/2), (-L/2, w/2))]
            d.polygon(pts, fill=c)

def deco_layer():
    lay = Image.new('RGBA', (SZ * 2, SZ * 2), (0, 0, 0, 0)); return lay, ImageDraw.Draw(lay)
def flatten(img, lay):
    lay = lay.resize((SZ, SZ), Image.LANCZOS); img.paste(lay, (0, 0), lay)

# ---------------- photo: face-framed circle ----------------
def face_box(rgb):
    try:
        import cv2, numpy as np
        g = cv2.cvtColor(np.array(rgb), cv2.COLOR_RGB2GRAY)
        cc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        f = cc.detectMultiScale(g, 1.1, 6, minSize=(max(30, g.shape[1] // 20),) * 2)
        if len(f): return max(f, key=lambda b: b[2] * b[3])
    except Exception: pass
    return None

def photo_disc(d, r, bg_in, bg_out):
    """2r x 2r RGB disc + mask: gradient backdrop, agent cut-out framed on the face (head ~ upper-middle)."""
    D = 2 * r
    disc = Image.composite(Image.new('RGB', (D, D), bg_out), Image.new('RGB', (D, D), bg_in), Image.radial_gradient('L').resize((D, D)))
    mask = Image.new('L', (D, D), 0); ImageDraw.Draw(mask).ellipse((0, 0, D - 1, D - 1), fill=255)
    src = d.get('photo')
    if not src or not os.path.exists(src): return disc, mask, False
    cut = W_.cutout(src)
    if cut is None:                                            # no rembg -> plain photo
        cut = Image.open(src).convert('RGBA')
    rgb = Image.new('RGB', cut.size, WHITE); rgb.paste(cut, (0, 0), cut)
    fb = face_box(rgb)
    if fb is not None:
        fx, fy, fw, fh = fb; fcx, fcy = fx + fw / 2, fy + fh / 2
        s = D / (fw * d.get('zoom', 3.3))                      # face width ~ 1/3.3 of disc
        tx, ty = r - fcx * s, D * 0.40 - fcy * s               # face centre at 40% from disc top
    else:                                                      # fallback: top of cut-out, full width
        s = D / cut.width; tx, ty = 0, D * 0.08
    cs = cut.resize((max(1, round(cut.width * s)), max(1, round(cut.height * s))), Image.LANCZOS)
    disc.paste(cs, (round(tx), round(ty)), cs)
    return disc, mask, fb is not None

def ring_photo(img, d, cx, cy, r, ring_col, gap_col, bg_in, bg_out, shadow=70):
    ring = 14
    soft_shadow(img, lambda m, o, a: m.ellipse((cx - r - ring + o[0], cy - r - ring + o[1], cx + r + ring + o[0], cy + r + ring + o[1]), fill=a), blur=26, alpha=shadow)
    dr = ImageDraw.Draw(img)
    dr.ellipse((cx - r - ring, cy - r - ring, cx + r + ring, cy + r + ring), fill=ring_col)
    dr.ellipse((cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5), fill=gap_col)
    disc, mask, ok = photo_disc(d, r, bg_in, bg_out)
    img.paste(disc, (cx - r, cy - r), mask)
    return ok

# ---------------- poster ----------------
def name_lines(dr, d, maxw, size, minsize, weight='SemiBold'):
    body = clean_name(d.get('name')); full = 'คุณ' + body
    f, sz = fit(dr, full, lambda s: K(weight, s), size, maxw, minsize)
    return f, full

def make_hbd(d, out, style='A'):
    dark = style.upper() == 'B'
    rng = random.Random(f"{d.get('record_id', d.get('name'))}{style}")
    img = Image.new('RGB', (SZ, SZ), WHITE)
    g = Image.linear_gradient('L').resize((SZ, SZ))
    bl = bday_label(d['dob']); nk = nick_label(d.get('nickname'))
    if not dark:
        img = Image.composite(Image.new('RGB', (SZ, SZ), LIGHT), img, g)
        dr = ImageDraw.Draw(img)
        dr.rectangle((0, 0, SZ // 2, 12), fill=RED); dr.rectangle((SZ // 2, 0, SZ, 12), fill=BLUE)
        cx, cy, r = 770, 590, 205
        lay, ld = deco_layer()
        confetti(ld, rng, 70, (20, 20, SZ - 20, 860), [RED, BLUE, GOLD, (90, 160, 255)],
                 avoid=[(40, 30, 1040, 270), (40, 300, 520, 860), (cx - r - 40, cy - r - 40, cx + r + 40, cy + r + 40)])
        party_balloon(ld, 1000, 380, 38, RED, tilt=1)
        party_balloon(ld, 950, 300, 30, BLUE, tilt=2)
        party_balloon(ld, 1030, 290, 24, GOLD, tilt=3)
        flatten(img, lay)
        paste_logo(img, 64, 44, 172)
        dr = ImageDraw.Draw(img)
        spaced(dr, (262, 112), 'HAPPY', P('SemiBold', 50), RED, 16)
        f, _ = fit(dr, 'BIRTHDAY', lambda s: P('ExtraBold', s), 128, SZ - 60 - 254, 80)
        dr.text((254, 230), 'BIRTHDAY', font=f, fill=NAVY, anchor='ls')
        ring_photo(img, d, cx, cy, r, RED, WHITE, (120, 175, 245), BLUE)
        dr = ImageDraw.Draw(img)
        X = 64
        pill(img, dr, X, 340, bl, K('Medium', 32), RED, WHITE, h=66, anchor='l')
        y = 456
        for i, ln in enumerate(BLESS):
            hi = i == 2
            f, _ = fit(dr, ln, lambda s: K('SemiBold' if hi else 'Regular', s), 52 if hi else 40, 470, 26)
            dr.text((X, y), ln, font=f, fill=RED if hi else NAVY, anchor='ls'); y += 78 if hi or i == 1 else 64
        dr.rectangle((X, y - 18, X + 80, y - 12), fill=BLUE)
        # footer
        fh = 196; dr.rectangle((0, SZ - fh, SZ, SZ), fill=BLUE); dr.rectangle((0, SZ - fh, SZ, SZ - fh + 8), fill=RED)
        lay, ld = deco_layer(); confetti(ld, rng, 14, (20, SZ - fh + 20, SZ - 20, SZ - 10), [WHITE, (120, 175, 245)], avoid=[(150, SZ - fh, 930, SZ)]); flatten(img, lay)
        dr = ImageDraw.Draw(img)
        f, full = name_lines(dr, d, SZ - 140, 60, 38)
        dr.text((SZ / 2, SZ - fh + 92), full, font=f, fill=WHITE, anchor='ms')
        if nk: dr.text((SZ / 2, SZ - 40), nk, font=K('Medium', 44), fill=PINK, anchor='ms')
    else:
        img = Image.composite(Image.new('RGB', (SZ, SZ), DEEP), Image.new('RGB', (SZ, SZ), BLUE), g)
        cx, cy, r = 540, 520, 175
        glow = Image.new('L', (SZ, SZ), 0); ImageDraw.Draw(glow).ellipse((cx - 330, cy - 330, cx + 330, cy + 330), fill=70)
        img.paste(Image.new('RGB', (SZ, SZ), (90, 150, 255)), (0, 0), glow.filter(ImageFilter.GaussianBlur(90)))
        balloon(img, 140, 330, 300, WHITE, 14); balloon(img, 960, 560, 230, WHITE, 12)
        lay, ld = deco_layer()
        confetti(ld, rng, 80, (20, 20, SZ - 20, 980), [WHITE, RED, GOLD, (120, 180, 255)],
                 avoid=[(40, 30, 280, 230), (60, 230, 1020, 330), (cx - r - 60, cy - r - 60, cx + r + 60, cy + r + 40), (60, 730, 1020, 960)])
        party_balloon(ld, 255, 470, 44, RED, tilt=1); party_balloon(ld, 190, 540, 34, WHITE, tilt=2); party_balloon(ld, 300, 580, 28, GOLD, tilt=4)
        party_balloon(ld, 830, 460, 40, WHITE, tilt=3); party_balloon(ld, 890, 540, 32, RED, tilt=5)
        flatten(img, lay)
        paste_logo(img, 70, 52, 140, card=True)
        dr = ImageDraw.Draw(img)
        pill(img, dr, SZ - 64 - (tw(dr, bl, K('Medium', 30)) + 68), 116, bl, K('Medium', 30), WHITE, BLUE, h=64, anchor='l')
        f, _ = fit(dr, 'HAPPY BIRTHDAY', lambda s: P('ExtraBold', s), 104, SZ - 120, 70)
        dr.text((SZ / 2, 318), 'HAPPY BIRTHDAY', font=f, fill=WHITE, anchor='ms')
        ring_photo(img, d, cx, cy, r, WHITE, RED, (130, 185, 255), (20, 80, 190), shadow=120)
        dr = ImageDraw.Draw(img)
        f, full = name_lines(dr, d, SZ - 140, 58, 38)
        dr.text((SZ / 2, 790), full, font=f, fill=WHITE, anchor='ms')
        if nk: pill(img, dr, SZ / 2, 840, nk, K('Medium', 34), RED, WHITE, h=58)
        l1 = 'ขออวยพรให้มีสุขภาพแข็งแรง ปราศจากโรคภัย ยอดขายเฮงๆ รวยๆ'
        l2 = 'ประสบแต่สิ่งดีๆ มีความสุขสมหวังในทุกสิ่งทุกประการ'
        f, _ = fit(dr, l1, lambda s: K('Regular', s), 34, SZ - 120, 24)
        dr.text((SZ / 2, 918), l1, font=f, fill=(225, 235, 255), anchor='ms')
        dr.text((SZ / 2, 962), l2, font=f, fill=(225, 235, 255), anchor='ms')
        fh = 76; dr.rectangle((0, SZ - fh, SZ, SZ), fill=RED)
        spaced(dr, (SZ / 2, SZ - 28), 'WITH LOVE FROM RE/MAX GREENWAY', P('SemiBold', 24), WHITE, 5, 'm')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out, optimize=True); return out

def contact_sheet(paths, out, cols=2, tw_=520):
    ims = [Image.open(p).convert('RGB').resize((tw_, tw_), Image.LANCZOS) for p in paths]
    rows = math.ceil(len(ims) / cols); pad = 20
    sh = Image.new('RGB', (cols * (tw_ + pad) + pad, rows * (tw_ + pad + 40) + pad), (235, 238, 245)); dr = ImageDraw.Draw(sh)
    for i, (im, p) in enumerate(zip(ims, paths)):
        x = pad + (i % cols) * (tw_ + pad); y = pad + (i // cols) * (tw_ + pad + 40)
        sh.paste(im, (x, y + 40)); dr.text((x, y + 30), os.path.basename(p), font=K('Regular', 24), fill=NAVY, anchor='ls')
    sh.save(out); return out

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print('Usage: python3 mk_hbd.py agents.json [out_dir] [A|B|all]'); sys.exit(0)
    data = json.load(open(sys.argv[1])); data = data if isinstance(data, list) else [data]
    od = sys.argv[2] if len(sys.argv) > 2 else os.path.join(TP.ROOT, 'out')
    st = sys.argv[3] if len(sys.argv) > 3 else 'all'
    styles = ['A', 'B'] if st == 'all' else [st]
    outs = []
    for d in data:
        for s in styles:
            outs.append(make_hbd(d, os.path.join(od, f"hbd_{d.get('nickname', 'agent')}_{s}_1080x1080.png"), s)); print(outs[-1])
    if len(outs) > 1: print(contact_sheet(outs, os.path.join(od, 'preview.png')))
