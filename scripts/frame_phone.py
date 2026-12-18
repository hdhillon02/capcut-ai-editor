from PIL import Image, ImageDraw, ImageFilter
import sys, os, glob
W,H=1700,3248
def framed(src,out):
    shot=Image.open(src).convert("RGB")
    bw,bh=1520,3248-60           # phone body
    bez=46
    sw=bw-2*bez; sh=int(sw*shot.height/shot.width)
    bh=sh+2*bez
    S=2  # supersample for smooth edges
    canvas=Image.new("RGBA",(W*S,H*S),(0,0,0,0))
    d=ImageDraw.Draw(canvas)
    bx=(W-bw)//2; by=(H-bh)//2
    # side buttons
    for (x0,y0,x1,y1) in [(bx-10,by+520,bx+4,by+640),(bx-10,by+760,bx+4,by+990),(bx-10,by+1040,bx+4,by+1270),(bx+bw-4,by+860,bx+bw+10,by+1240)]:
        d.rounded_rectangle([x0*S,y0*S,x1*S,y1*S],radius=6*S,fill=(40,40,42,255))
    d.rounded_rectangle([bx*S,by*S,(bx+bw)*S,(by+bh)*S],radius=230*S,fill=(18,18,20,255))
    d.rounded_rectangle([(bx+6)*S,(by+6)*S,(bx+bw-6)*S,(by+bh-6)*S],radius=224*S,outline=(70,70,74,255),width=4*S)
    scr=shot.resize((sw*S,sh*S),Image.LANCZOS).convert("RGBA")
    m=Image.new("L",scr.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,scr.width-1,scr.height-1],radius=186*S,fill=255)
    canvas.paste(scr,((bx+bez)*S,(by+bez)*S),m)
    # dynamic island
    iw,ih=360,104; ix=bx+bw//2-iw//2; iy=by+bez+34
    d.rounded_rectangle([ix*S,iy*S,(ix+iw)*S,(iy+ih)*S],radius=ih//2*S,fill=(0,0,0,255))
    canvas.resize((W,H),Image.LANCZOS).save(out)
if __name__=="__main__":
    src,out=sys.argv[1],sys.argv[2]; framed(src,out)
# Usage: python3 scripts/frame_phone.py screenshot.png out_iphone.png   (1700x3248 transparent PNG, Part 1 look)
