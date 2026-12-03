"""Build clean assets of the NEW RE/MAX Greenway stacked logo from logo_new_src.jpg (222px JPG).
Method: bicubic upscale -> blur -> per-pixel nearest flat brand colour (region-constrained) ->
pin silhouette from convex hull (keeps the white band opaque) -> supersampled antialias.
Outputs: logo_new.png (transparent, ~444px) and logo_new_hi.png (~1000px tall)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toolkit_paths as TP
import numpy as np, cv2
from PIL import Image
SRC = os.path.join(TP.BRAND, 'logo_new_src.jpg')
PAL = {  # flat colours sampled from the source
    'dr':   (101, 1, 1),    'red': (253, 18, 3),   'band': (248, 245, 237),
    'navy': (0, 14, 53),    'blue': (0, 69, 252),
    'blk':  (0, 0, 0),      'gr':  (219, 36, 24),
}
PIN_Y1, TXT_Y0 = 127, 129            # pin rows 5..123, text rows 133..213 (src px)

def trace(mask, S):
    """Vectorise a binary mask: contour -> light smoothing -> polygon simplification -> refill.
    Removes JPEG wobble, keeps straight stems straight."""
    m = mask.astype(np.uint8)
    cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = np.zeros_like(m); holes = []
    k = max(3, int(S * 0.5)) | 1
    for i, c in enumerate(cs):
        p = c[:, 0, :].astype(np.float32)
        if len(p) > k * 2:
            pad = np.concatenate([p[-k:], p, p[:k]])
            ker = np.ones(k) / k
            p = np.stack([np.convolve(pad[:, j], ker, 'same')[k:-k] for j in (0, 1)], 1)
        p = cv2.approxPolyDP(np.ascontiguousarray(p, np.float32).reshape(-1, 1, 2), S * 0.12, True).astype(np.int32)
        if hier[0][i][3] != -1: holes.append(p)
        else: cv2.fillPoly(out, [p], 1)
    for p in holes: cv2.fillPoly(out, [p], 0)
    return out.astype(bool)

def build(scale, ss=2):
    a = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
    S = scale * ss
    H, W = a.shape[0] * S, a.shape[1] * S
    up = cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
    upt = cv2.GaussianBlur(up, (0, 0), S * 0.62)   # text: a bit more smoothing -> no JPEG wobble
    up = cv2.GaussianBlur(up, (0, 0), S * 0.45)
    yy = np.arange(H)[:, None] / S
    # --- pin silhouette: convex hull of clearly-coloured pin pixels (the shape is convex) ---
    sat = (255 - up.min(2)) > 128            # clearly not white (band excluded, min ch 237)
    pinsel = sat & (yy < PIN_Y1)
    pts = cv2.findNonZero(pinsel.astype(np.uint8))
    hull = cv2.convexHull(pts)
    pinmask = np.zeros((H, W), np.uint8); cv2.fillPoly(pinmask, [hull], 1)
    # pin classes
    def nearest(names, src=None):
        src = up if src is None else src
        cols = np.array([PAL[n] for n in names], np.float32)
        d = ((src[:, :, None, :] - cols[None, None]) ** 2).sum(-1)
        idx = np.argmin(d, -1)
        # edge pixels (blend with the white background) are unreliable -> take the class of the
        # nearest confident interior pixel, so outlines carry no lighter fringe
        bad = np.sqrt(d.min(-1)) > 45
        from scipy.ndimage import distance_transform_edt
        _, (iy, ix) = distance_transform_edt(bad, return_indices=True)
        return idx[iy, ix]
    out = np.zeros((H, W, 4), np.float32)
    pn = ['dr', 'red', 'band', 'navy', 'blue']
    idx = nearest(pn)
    # band only in band rows; outside band rows, band-like edge pixels go to nearest saturated class
    idx2 = nearest(['dr', 'red', 'navy', 'blue'])
    map2 = np.array([0, 1, 3, 4])[idx2]
    inband = (yy > 30) & (yy < 75)
    idx = np.where((idx == 2) & ~inband, map2, idx)
    cols = np.array([PAL[n] for n in pn], np.float32)
    m = pinmask.astype(bool)
    out[m, :3] = cols[idx[m]]; out[m, 3] = 255
    # --- text: coverage from distance-to-white, colour black vs red ---
    tr = yy >= TXT_Y0
    cov = np.clip((255 - upt.min(2)) / 255.0, 0, 1)        # black & red both have a ~0 channel
    cov = np.clip((cov - 0.5) * 6 + 0.5, 0, 1) >= 0.5      # hard threshold at 50% -> crisp edge
    isred = (upt[:, :, 0] - upt[:, :, 1]) > 90
    tm = trace(tr[:, :1].repeat(W, 1) & cov, S)
    out[tm & ~isred, :3] = PAL['blk']; out[tm & isred, :3] = PAL['gr']; out[tm, 3] = 255
    # red text pixels near black (anti-alias spill) – rows of Greenway are all red, RE/MAX all black
    gw = (yy >= 178)[:, :1].repeat(W, 1) & tm
    out[gw, :3] = PAL['gr']
    rm = ((yy >= TXT_Y0) & (yy < 178))[:, :1].repeat(W, 1) & tm
    out[rm, :3] = PAL['blk']
    # supersample down (premultiplied)
    pm = out.copy(); pm[:, :, :3] *= pm[:, :, 3:4] / 255
    pm = cv2.resize(pm, (W // ss, H // ss), interpolation=cv2.INTER_AREA)
    al = pm[:, :, 3:4]; rgb = np.where(al > 0, pm[:, :, :3] * 255 / np.maximum(al, 1e-3), 0)
    res = np.dstack([rgb, al]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(res, 'RGBA')
    return im.crop(im.getbbox())

if __name__ == '__main__':
    lo = build(2, 4); lo.save(os.path.join(TP.BRAND, 'logo_new.png')); print('logo_new', lo.size)
    hi = build(5, 2); hi.save(os.path.join(TP.BRAND, 'logo_new_hi.png')); print('logo_new_hi', hi.size)

    # pin icon only (for watermarks / photo backdrops)
    import numpy as np
    a = np.asarray(hi)[:, :, 3]; rows = a.max(1) > 0
    gap = next(y for y in range(1, len(a)) if not rows[y] and rows[y - 1])
    pin = hi.crop((0, 0, hi.width, gap)); pin = pin.crop(pin.getbbox()); pin.save(os.path.join(TP.BRAND, 'pin_new_hi.png')); print('pin_new_hi', pin.size)
