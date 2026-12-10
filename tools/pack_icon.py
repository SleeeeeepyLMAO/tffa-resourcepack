import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '.')
import ui_icons as U
def make(pack):
  S=256
  im=Image.new('RGBA',(S,S))
  d=ImageDraw.Draw(im)
  for y in range(S):
      k=y/S
      d.line((0,y,S,y),fill=(int(90+80*k),int(180+50*k),255,255))
  # checker ground with a lane
  for gy in range(150,S,16):
      for gx in range(0,S,16):
          c=(96,214,70) if ((gx//16+gy//16)%2==0) else (120,232,88)
          d.rectangle((gx,gy,gx+15,gy+15),fill=c+(255,))
  d.polygon([(108,150),(148,150),(196,S),(60,S)],fill=(214,170,96,255))
  d.line((128,150,128,S),fill=(255,255,255,255),width=3)
  # arc of a throw
  d.arc((30,40,236,300),200,330,fill=(255,236,120,255),width=6)
  def paste(img,x,y,s):
      im.alpha_composite(img.resize((s,s),Image.LANCZOS),(x,y))
  paste(U.paw(),150,150,96)
  paste(U.clover(),12,150,80)
  paste(U.coin(),196,40,52)
  f=ImageFont.truetype(U.FONT,64)
  txt=Image.new('RGBA',(S,S)); td=ImageDraw.Draw(txt)
  td.text((128,74),"TFFA",font=f,fill=(255,214,40,255),anchor='mm',stroke_width=7,stroke_fill=(30,24,40,255))
  im.alpha_composite(txt)
  im.convert('RGB').save(os.path.join(pack,'pack.png'))
  im.save('/home/claude/pack_icon_preview.png')

if __name__=='__main__':
  make('/home/claude/tffa-resourcepack/pack')
