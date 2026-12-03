#!/usr/bin/env python3
"""ตัดพื้นหลังรูปตัวแทนด้วย rembg — วิธีเดียวกับที่ mk_welcome.cutout ใช้ตอนทำป้าย JL/JS/HBD

Usage:
  python3 scripts/cut_agent.py <photo.jpg|png> [out.png]
  ถ้าไม่ระบุไฟล์ออก จะเขียน <ชื่อต้นทาง>_cutout.png
ผลลัพธ์ถูกแคชใน cache/ (หรือโฟลเดอร์ใน POSTER_CACHE)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mk_welcome import cutout

if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
    print('Usage: python3 scripts/cut_agent.py <photo.jpg|png> [out.png]')
    sys.exit(0)
src = sys.argv[1]
if not os.path.isfile(src):
    sys.exit(f'file not found: {src}')
im = cutout(src)
if im is None:
    sys.exit('cutout failed — ตรวจว่าติดตั้ง rembg และอ่านรูปได้ หรือไฟล์ต้นทางเป็น PNG โปร่งใสอยู่แล้ว')
out = sys.argv[2] if len(sys.argv) > 2 else (os.path.splitext(src)[0] + '_cutout.png')
os.makedirs(os.path.dirname(os.path.abspath(out)) or '.', exist_ok=True)
im.save(out)
print(out)
