from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path("src/main/resources/assets/riftlord/textures/item")
PALETTES = {
 "rift_kunai":[((48,57,75),(151,174,202),(245,250,255)),((30,20,43),(91,63,112),(174,125,190)),((75,4,25),(211,13,61),(255,104,145)),((78,43,13),(194,130,39),(255,224,135)),((57,16,75),(167,57,143),(255,194,242))],
 "rift_staff":[((43,56,76),(139,165,195),(239,248,255)),((26,19,40),(83,59,105),(164,121,190)),((67,3,25),(194,9,56),(255,94,139)),((73,40,13),(181,119,36),(255,215,125)),((49,14,72),(151,48,137),(250,181,239))],
 "rift_scythe":[((45,59,81),(153,177,208),(250,253,255)),((27,18,43),(91,61,117),(179,126,201)),((83,2,27),(220,8,63),(255,112,150)),((83,43,12),(202,130,35),(255,230,139)),((60,15,81),(173,55,151),(255,201,246))]
}
def mix(a,b,t): return tuple(round(a[i]+(b[i]-a[i])*t) for i in range(3))
def make(name,palette):
 im=Image.new("RGBA",(128,128),(20,12,27,255)); d=ImageDraw.Draw(im)
 for idx,(dark,mid,light) in enumerate(palette):
  x0=round(idx*128/5); x1=round((idx+1)*128/5)-1; cx=(x0+x1)//2
  for y in range(128):
   row=mix(dark,mid,0.22+0.70*((y%32)/31))
   for x in range(x0,x1+1):
    edge=min(x-x0,x1-x)
    c=dark if edge==0 else mid if edge==1 else mix(mid,light,0.58) if edge==2 else light if abs(x-cx)<=1 else row
    im.putpixel((x,y),c+(255,))
  if idx==0:
   d.line((x0+4,0,x0+4,127),fill=light+(255,),width=2)
   for y in range(8,128,24): d.line((x0+6,y,cx,y+5,x1-5,y),fill=light+(230,),width=2)
  elif idx==1:
   for y in range(0,128,16): d.line((x0+3,y,x1-3,y),fill=light+(220,),width=2)
   d.line((cx,0,cx,127),fill=mid+(255,),width=3)
  elif idx==2:
   d.line((cx,0,cx,127),fill=light+(255,),width=3)
   for y in range(8,128,24): d.polygon([(cx,y-5),(cx+5,y),(cx,y+5),(cx-5,y)],fill=(255,225,238,255))
  elif idx==3:
   for y in range(8,128,24): d.rectangle((x0+4,y,x1-4,y+3),fill=light+(255,))
  else:
   for y in range(0,128,16): d.polygon([(cx,y+1),(x1-4,y+8),(cx,y+15),(x0+4,y+8)],outline=(255,239,255,255),fill=mid+(255,))
 if name=="rift_kunai": d.line((65,4,78,32,69,65,86,122),fill=(255,255,255,255),width=4)
 elif name=="rift_staff":
  for y in (22,57,92): d.line((66,y,77,y-9,88,y+6),fill=(255,235,250,255),width=4)
 else:
  d.arc((78,5,125,58),start=15,end=325,fill=(255,236,249,255),width=5); d.line((82,16,104,26,123,20),fill=(255,255,255,255),width=3)
 path=OUT/(name+".png"); path.parent.mkdir(parents=True,exist_ok=True); im.save(path)
 with Image.open(path) as check:
  colors=check.convert("RGB").getcolors(1000000) or []
  if check.size!=(128,128) or check.mode!="RGBA" or len(colors)<1000 or max(max(rgb) for _,rgb in colors)<240: raise SystemExit(f"{name}: atlas validation failed")
 print(f"Generated vivid 128x128 atlas: {path}")
for name,palette in PALETTES.items(): make(name,palette)
