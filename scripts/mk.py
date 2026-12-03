import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toolkit_paths as TP
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageFilter
REF='/cursor/stores/store-6685be96-6bcf-44ad-bab2-719ffaab7a12/grok-bot/agents/8b341b64-3b3c-4a77-8f61-4bcd6f3dd5fe/attachments/01M51YS93F3HEPG4CHXP02DYW6.png'
def face(f,zoom=0.55,yoff=0.0):
    im=Image.open(f).convert('RGBA')
    bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);rgb=bg.convert('RGB')
    diff=ImageChops.difference(rgb,Image.new('RGB',im.size,'white')).convert('L').point(lambda v:255 if v>30 else 0)
    # head: top rows bbox
    x0,y0,x1,y1=diff.getbbox()
    top=diff.crop((0,y0,im.width,y0+int((y1-y0)*0.12))).getbbox()
    cx=(top[0]+top[2])/2; hw=top[2]-top[0]
    s=int(hw*2.0); cy=y0+s*0.42+yoff*s
    box=(int(cx-s/2),int(cy-s/2),int(cx+s/2),int(cy+s/2))
    return rgb.crop(box)
def circ(img,d,ring):
    img=img.resize((d,d),Image.LANCZOS)
    m=Image.new('L',(d*4,d*4),0);ImageDraw.Draw(m).ellipse((0,0,d*4-1,d*4-1),fill=255);m=m.resize((d,d),Image.LANCZOS)
    out=Image.new('RGBA',(d+8,d+8),(0,0,0,0));dr=ImageDraw.Draw(out);dr.ellipse((0,0,d+7,d+7),fill=ring)
    out.paste(img,(4,4),m);return out
W=[('คุณณัฐธนิน (เน็ท)','1,249,600','p1.img',(212,175,55)),
   ('คุณปุณยวีร์ (อ้อ)','389,250','p2.img',(170,170,175)),
   ('ไม่มีผู้ได้รับรางวัล','-',None,(176,110,70))]
r=Image.open(REF).convert('RGBA'); d=ImageDraw.Draw(r)
B=os.path.join(TP.KANIT,'Kanit-Bold.ttf')
# month
d.rectangle((548,18,1020,98),fill='white')
f=ImageFont.truetype(B,50);t='AUGUST 2026'
w=d.textlength(t,font=f);x=1005-w
d.text((x+2,60),t,font=f,fill=(225,190,40),anchor='lm')
d.text((x,58),t,font=f,fill=(245,215,70),anchor='lm')
trophy=r.crop((0,640,104,768)).copy()
cols=[(34,354),(368,681),(695,1010)]
pink=(255,232,233,255)
fn=ImageFont.truetype(os.path.join(TP.KANIT,'Kanit-Medium.ttf'),30);fa=ImageFont.truetype(B,46)
for (n,a,p,ring),(xa,xb) in zip(W,cols):
    d.rectangle((xa,480,xb,616),fill=pink); d.rectangle((xa,630,xb,760),fill=pink)
    cx=(xa+xb)//2
    if p:
        c=circ(face(p),84,ring); r.alpha_composite(c,(cx-c.width//2,486))
    sz=30
    while d.textlength(n,font=ImageFont.truetype(os.path.join(TP.KANIT,'Kanit-Medium.ttf'),sz))>xb-xa-16: sz-=1
    d.text((cx,595 if p else 548),n,font=ImageFont.truetype(os.path.join(TP.KANIT,'Kanit-Medium.ttf'),sz),fill=(60,60,60),anchor='mm')
    d.text((cx+(40 if xa==34 else 0),695),a,font=fa,fill=(60,60,60),anchor='mm')
r.alpha_composite(trophy,(0,640))
lg=Image.open(TP.LOGO).convert('RGBA');lg.thumbnail((110,118),Image.LANCZOS)  # NEW stacked logo
r.alpha_composite(lg,(18,118))
import sys
r.convert('RGB').save(sys.argv[1] if len(sys.argv)>1 else '/workspace/poster_aug2026.png')
