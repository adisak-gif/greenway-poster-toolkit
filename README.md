# GreenWay Poster Toolkit (JL / JS / HBD)

ชุดไฟล์สำหรับย้ายระบบทำป้าย Just Listed, SOLD และ HBD ไปใช้ที่อื่น
ป้ายทั้งหมดสร้างด้วยสคริปต์ Python (Pillow) ไม่ใช้เทมเพลต Canva

รันทุกคำสั่งจากโฟลเดอร์นี้ (รากของ toolkit) เพื่อให้พาธในไฟล์ตัวอย่าง `config/*.json` ใช้ได้
ถ้าย้ายโฟลเดอร์ไปที่อื่น ตั้งค่า `POSTER_TOOLKIT_DIR` เป็นพาธเต็มของโฟลเดอร์นี้ได้ (ค่าเริ่มต้นคือโฟลเดอร์แม่ของ `scripts/`)

```bash
export POSTER_TOOLKIT_DIR="$(pwd)"   # ไม่บังคับ ถ้าทำงานจากราก toolkit
python3 -m pip install -r requirements.txt
```

---

## 1. สคริปต์ทำป้ายอะไร

| สคริปต์ | ผลลัพธ์ |
|---|---|
| `scripts/mk_justlisted.py` | Just Listed แบบ JL0 (ต้นฉบับ พื้นขาว แถบแดงน้ำเงิน รูปซ้าย + รูปย่อยขวา) ขนาด 1080×1080 มี QR |
| `scripts/mk_justlisted_styles.py` | Just Listed แบบ JL1–JL4 |
| `scripts/mk_sold.py` | SOLD แบบ JS0 (ต้นฉบับ / classic) ขนาด 1080×1350 ไม่มี QR ไม่พิมพ์ค่าคอม |
| `scripts/mk_sold_styles.py` | SOLD แบบ JS1–JS4 ขนาด 1080×1080 |
| `scripts/mk_hbd.py` | HBD แบบ A (พื้นสว่าง) และ B (พื้นน้ำเงิน) ขนาด 1080×1080 ไม่มี QR |
| `scripts/mk_hbd_v2.py` | HBD รุ่นที่ใช้จริงรอบหลัง — โทนสีตามเพศ คำอวยพรตามอายุ วันเกิดตัวอักษร Sriracha |
| `scripts/mk_welcome.py` | ไลบรารีร่วม (ฟอนต์ โลโก้ และฟังก์ชันตัดพื้น `cutout`) และป้าย Welcome ที่เกี่ยวข้อง |
| `scripts/common.py` | ไลบรารีร่วมของ JL1–JL4 และ JS1–JS4 |
| `scripts/cut_agent.py` | ตัดพื้นหลังรูปตัวแทนคนเดียว (เรียก `cutout` ชุดเดียวกับป้าย) |
| `scripts/toolkit_paths.py` | กำหนดพาธราก ฟอนต์ โลโก้ และแคช |
| `scripts/mk_logo_new.py` | สร้างโลโก้โปร่งใสจาก `assets/brand/logo_new_src.jpg` |
| `scripts/mk_contact_sheet.py` | แผ่นรวมตัวอย่างหลายสไตล์ |
| `scripts/mk.py` | สคริปต์เก่าป้ายเดือน (ไม่ใช่ JL/JS/HBD) รวมไว้เพราะอยู่ในชุดเดิม |
| `scripts/captions_2026-10-20.py` | ตัวอย่างแคปชัน Just Listed แบบฮาร์ดโค้ด วันที่ 20 ต.ค. 2569 ไม่ใช่ตัวสร้างทั่วไป |

ความต่างของสไตล์ดูได้จากรูปใน `samples/` และไฟล์ `config/rotation.json` (ประวัติสไตล์ที่เคยใช้กับแต่ละรหัสทรัพย์)

---

## 2. วิธีตัดพื้นหลังรูปตัวแทน

ใช้ไลบรารี **rembg** (เวอร์ชันที่ติดตั้งตอนบรรจุชุดนี้คือ 2.0.85) ผ่านฟังก์ชัน `cutout()` ใน `scripts/mk_welcome.py`

ลำดับจริงในโค้ด:

1. ถ้าไฟล์ต้นทางเป็น PNG โปร่งใสอยู่แล้ว (มีช่องแอลฟาที่โปร่ง) ใช้ตามนั้น
2. ถ้าไม่โปร่งใส เรียก `from rembg import remove` แล้วตัดพื้น ย่อรูปไม่เกิน 2000 พิกเซลก่อนตัด
3. เก็บผลในโฟลเดอร์แคช (`cache/` หรือค่าใน `POSTER_CACHE`) ชื่อไฟล์ผูกกับชื่อต้นทางและเวลาแก้ไขไฟล์ จึงไม่ตัดซ้ำ
4. ถ้า rembg ใช้ไม่ได้ จะกลับไปครอปรูปวงกลมธรรมดา

ตรวจประวัติเชลล์ (`~/.bash_history`) แล้วไม่พบไฟล์ประวัติบนเครื่องที่บรรจุชุดนี้ วิธีตัดพื้นจึงสรุปจากโค้ดที่ใช้จริง ไม่ใช่จากประวัติคำสั่ง

ตัดทีละรูป:

```bash
python3 scripts/cut_agent.py path/to/agent.jpg path/to/agent_cutout.png
```

รูปที่ตัดพื้นแล้วทั้งหมดที่พบในเครื่องต้นทาง (ผล rembg ในแคช และ PNG โปร่งใสของตัวแทน) อยู่ใน `agent_cutouts/` พร้อม `MANIFEST.csv`

---

## 3. ไลบรารีและสิ่งที่ต้องติดตั้งบนเครื่อง

ติดตั้งแพ็กเกจ Python จาก `requirements.txt`

แพ็กเกจที่สคริปต์ import โดยตรง:

- Pillow (วาดป้าย ต้องใช้ RAQM สำหรับข้อความไทย)
- qrcode (สร้าง QR ของป้าย Just Listed)
- opencv-python-headless และ numpy (ตรวจ QR และจัดเฟสรูปหน้าใน HBD)
- pyzbar (ถอด QR สำรอง)
- rembg และ onnxruntime (ตัดพื้นหลัง)
- zxing-cpp (ถอด QR สำรองอีกชุด ใน `verify_qr`)

**แพ็กเกจระบบ (นอก pip):**

- `libzbar0` — จำเป็นต่อ pyzbar ถ้ายังไม่มี ให้ติดตั้ง เช่น `sudo apt install libzbar0`
  บนเครื่องที่บรรจุชุดนี้ยังไม่มี libzbar ฟังก์ชัน `verify_qr` จึงใช้ OpenCV และ zxing-cpp เป็นตัวสำรองได้
- ไลบรารีสำหรับ Pillow RAQM เช่น `libharfbuzz0b`, `libfribidi0` (และ raqm ถ้ามีในดิสโทร) เพื่อจัดวางตัวอักษรไทยถูกต้อง

ไม่ต้องมีตัวแปรสภาพแวดล้อมที่เป็นโทเคนหรือรหัสลับ สคริปต์ชุดนี้ **ไม่ได้เรียก Airtable API** ทำงานจากไฟล์ JSON ที่เตรียมไว้แล้ว ฟังก์ชัน `from_airtable()` ใน `mk_justlisted.py` แค่แปลงเซลล์ที่ดึงมาแล้ว ไม่ได้อ่านโทเคน

ตัวแปรสภาพแวดล้อมที่รองรับ (ชื่อเท่านั้น ไม่มีค่าลับ):

- `POSTER_TOOLKIT_DIR` — พาธรากของ toolkit
- `POSTER_CACHE` — โฟลเดอร์แคชรูปตัดพื้น (ค่าเริ่มต้น `cache/` ใน toolkit)

---

## 4. คำสั่งรันแต่ละแบบ (1 บรรทัด จากราก toolkit)

ตัวอย่างใช้ไฟล์งานจริงใน `config/` และรูปใน `config/sample_media/`

```bash
# JL0
python3 scripts/mk_justlisted.py config/jl_068511.json out/jl0 --no-http

# JL1–JL4 (เลือกสไตล์หลังโฟลเดอร์ออก หรือใส่หลายสไตล์คั่นด้วย comma)
python3 scripts/mk_justlisted_styles.py config/jl_058507.json out/jl-styles JL1,JL2,JL3,JL4 --no-http

# ตัวอย่างสไตล์เดียว (JL2 ของ 018536)
python3 scripts/mk_justlisted_styles.py config/jl_018536.json out/jl2 JL2 --no-http

# JS0 (classic / ต้นฉบับ 1080×1350)
python3 scripts/mk_sold.py config/js_CC00127.json out/js0

# JS1–JS4
python3 scripts/mk_sold_styles.py config/js_CC00127.json out/js-styles JS1,JS2,JS3,JS4

# HBD แบบ A
python3 scripts/mk_hbd.py config/hbd_agents_2026-12.json out/hbd A

# HBD แบบ B
python3 scripts/mk_hbd.py config/hbd_agents_2026-12.json out/hbd B

# HBD รุ่น v2 (ทำทั้ง A และ B ตามกฎโทนสี/คำอวยพร)
python3 scripts/mk_hbd_v2.py config/hbd_agents_2026-12.json out/hbd-v2
```

ธงที่เพิ่มในชุดนี้เพื่อให้ย้ายเครื่องแล้วรันได้:

- `--no-http` ข้ามการตรวจว่า URL ประกาศเปิดได้ (JL0 และ JL1–JL4 ค่าเริ่มต้นของสไตล์คือไม่ยิง HTTP อยู่แล้ว ต้องใส่ `--http` ถ้าต้องการตรวจ)
- `--no-check` (JL0) ข้ามทั้งการถอด QR และการตรวจ URL

ดูวิธีใช้สั้น ๆ ด้วย `--help` ได้ทุกสคริปต์หลัก

---

## 5. โครงสร้างโฟลเดอร์

- `scripts/` — สคริปต์ Python ทั้งหมด (พาธถูกปรับให้อ่านฟอนต์และโลโก้จากในชุดนี้)
- `assets/fonts/` — ฟอนต์ที่ใช้จริง: Kanit, Poppins, Sriracha, DM Serif Display, Playfair Display, Permanent Marker (และ IBM Plex Serif SemiBold Italic จากโฟลเดอร์ป้ายเดิม)
- `assets/brand/` — โลโก้ใหม่ `logo_new_hi.png` (ป้ายใช้ไฟล์นี้) รวม `logo_new.png`, `logo_new_src.jpg`, `pin_new_hi.png`
- `assets/graphics/` — ไม่มีไฟล์กรอบ/ริบบิ้น/พื้นหลัง เพราะวาดในสคริปต์ อ่าน README ในโฟลเดอร์นี้
- `config/` — `rotation.json`, ไฟล์งานตัวอย่าง JL/JS/HBD, แคปชันตัวอย่าง, รูปต้นทางใน `sample_media/`
- `agent_cutouts/` — รูปตัวแทนที่ตัดพื้นแล้ว
- `samples/` — ป้ายตัวอย่างที่ทำเสร็จแล้ว (จาก `poster/spec_samples/`)
- `cache/` — แคช rembg ตอนรันใหม่

---

## 6. ไฟล์ที่ไม่มีในชุดนี้ / ข้อควรรู้

- ไม่มีเทมเพลต Canva และไม่มีไฟล์ PNG ของริบบิ้น กรอบ หรือเทกซ์เจอร์พื้นหลัง
- `scripts/mk.py` ยังอ้างรูปอ้างอิงเก่าที่ไม่อยู่ในชุดนี้ จึงใช้ทำป้ายเดือนต่อไม่ได้จนกว่าจะมีรูปนั้น — ไม่กระทบ JL/JS/HBD
- ข้อมูลเจ้าของทรัพย์หรือเบอร์ผู้ขายไม่ได้ใส่ในไฟล์งานตัวอย่าง (มีแต่ข้อมูลตัวแทนซึ่งใช้บนป้าย)
- กติกาเดิม: ห้ามพิมพ์ค่าคอมบนป้าย SOLD, QR ของ Just Listed ต้องชี้ไปที่ GW-URL ของประกาศ
