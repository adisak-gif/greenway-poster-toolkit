import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toolkit_paths as TP
import sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import K, P, NAVY
D = os.path.join(TP.ROOT, 'samples')
names = [f'JL{i}_058507.png' for i in range(1, 5)] + [f'JS{i}_CC00116.png' for i in range(1, 5)]
T = 520; G = 20; LH = 44
sheet = Image.new('RGB', (4 * T + 5 * G, 2 * (T + LH) + 3 * G), (236, 239, 245)); dr = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    im = Image.open(os.path.join(D, n)).convert('RGB'); im.thumbnail((T, T), Image.LANCZOS)
    x = G + (i % 4) * (T + G); y = G + (i // 4) * (T + LH + G)
    dr.text((x, y + 30), n.split('_')[0] + ('  Just Listed 058507' if n.startswith('JL') else '  Just Sold CC00116'), font=P('SemiBold', 24), fill=NAVY, anchor='ls')
    sheet.paste(im, (x, y + LH))
sheet.save(os.path.join(D, 'contact_sheet.png'), optimize=True); print(sheet.size)
