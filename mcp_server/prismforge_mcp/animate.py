"""Deterministic still -> explainer video renderer for PrismForge.

Renders frame-by-frame with Pillow and pipes raw frames to ffmpeg.
Features (Professor-of-How style, NOT Ken-Burns only):
- focus crop / slow push-in per scene
- spotlight dim + pulsing highlight ring synced to caption
- part motion: rotor_spin (rotates hub crop), wind streaks, electron dots, glow pulse
- bottom-third numbered captions + progress dots
"""
from __future__ import annotations
import math, subprocess
from pathlib import Path


W, H = 1920, 1080
FPS = 30

_IMG = None

def _pil():
    global _IMG
    if _IMG is None:
        from PIL import Image, ImageDraw, ImageFont, ImageFilter
        _IMG = (Image, ImageDraw, ImageFont, ImageFilter)
    return _IMG

def _font(size):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try:
            return _pil()[2].truetype(p, size)
        except Exception:
            continue
    return _pil()[2].load_default()

def _to_16x9(im: Image.Image) -> Image.Image:
    # center-crop to 16:9 then resize
    w, h = im.size
    target = 16/9
    cur = w/h
    if cur > target:
        nw = int(h*target); x0=(w-nw)//2; im=im.crop((x0,0,x0+nw,h))
    else:
        nh = int(w/target); y0=(h-nh)//2; im=im.crop((0,y0,w,y0+nh))
    return im.resize((W,H), _pil()[0].LANCZOS)

def validate_scenes(scenes):
    if not scenes or len(scenes) > 8:
        raise ValueError("provide 1 to 8 scenes")
    for s in scenes:
        if not str(s.get("caption","")).strip():
            raise ValueError("each scene needs a caption")
        b = s.get("bbox")
        if not b or len(b)!=4:
            raise ValueError("each scene needs bbox [x0,y0,x1,y1] in 0-1000 coords")
        if not (0 <= b[0] < b[2] <= 1000 and 0 <= b[1] < b[3] <= 1000):
            raise ValueError("bbox must be within 0-1000 and x0<x1, y0<y1")
    return scenes

def _bbox_px(bbox):
    x0,y0,x1,y1 = bbox
    return (int(x0/1000*W), int(y0/1000*H), int(x1/1000*W), int(y1/1000*H))

def render_animation(image_path, output_path, scenes, per_scene_s=3.6, fps=FPS):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    validate_scenes(scenes)
    src = Image.open(image_path).convert("RGB")
    base = _to_16x9(src)
    total_frames = int(round(per_scene_s * fps)) * len(scenes)
    cmd = ["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),
           "-i","-","-c:v","libx264","-pix_fmt","yuv420p","-r",str(fps),
           "-movflags","+faststart",str(output_path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for si, scene in enumerate(scenes):
            n = int(round(per_scene_s*fps))
            bbox = _bbox_px(scene["bbox"])
            motion = scene.get("motion","pulse")
            for fi in range(n):
                t01 = fi/max(1,n-1)
                # slow push-in focused on bbox: smooth crop zoom from 1.0 to 1.10 centered on bbox
                zoom = 1.0 + 0.10*t01
                cx = (bbox[0]+bbox[2])//2; cy = (bbox[1]+bbox[3])//2
                cw, ch = int(W/zoom), int(H/zoom)
                x0 = max(0,min(W-cw, int(cx-cw/2))); y0 = max(0,min(H-ch, int(cy-ch/2)))
                frame = base.crop((x0,y0,x0+cw,y0+ch)).resize((W,H), Image.LANCZOS)

                # rotor spin: rotate only small hub disc with circular mask (no black corners)
                if motion=="rotor_spin" and scene.get("hub"):
                    hx, hy = [int(v/1000*W) for v in scene["hub"]]
                    r = 130
                    box=(max(0,hx-r),max(0,hy-r),min(W,hx+r),min(H,hy+r))
                    crop = frame.crop(box).convert("RGBA")
                    ang = -t01*360*1.5  # clockwise spin
                    rot = crop.rotate(ang, resample=Image.BICUBIC, fillcolor=(0,0,0,0))
                    mask = Image.new("L", crop.size, 0)
                    md = ImageDraw.Draw(mask)
                    md.ellipse((0,0,crop.size[0],crop.size[1]), fill=255)
                    frame_rgba_rot = frame.convert("RGBA")
                    frame_rgba_rot.paste(rot, box, mask)
                    frame = frame_rgba_rot.convert("RGB")

                # spotlight dim overlay with hole? draw translucent dark except bbox
                dim = Image.new("RGBA",(W,H),(0,0,0,120))
                dd = ImageDraw.Draw(dim, "RGBA")
                # clear bbox area
                dd.rectangle(bbox, fill=(0,0,0,0))
                # soften: draw dim as 4 rects instead of full then clear (approx)
                # simpler: composite dim then restore bbox crop on top
                frame_rgba = frame.convert("RGBA")
                frame_rgba.alpha_composite(dim)
                # restore bright bbox region: paste original frame crop
                bright = frame.crop(bbox) if False else None
                # recompute bright from zoomed view: approximate by cropping zoomed frame
                # (use current frame visible before dim is lost, so use base crop again)
                zoomed = base.crop((x0,y0,x0+cw,y0+ch)).resize((W,H), Image.LANCZOS)
                # map bbox to frame coords (approx: same bbox, slightly)
                bx0,by0,bx1,by1 = bbox
                frame_rgba.paste(zoomed.crop((bx0,by0,bx1,by1)), (bx0,by0))
                frame = frame_rgba.convert("RGB")
                draw = ImageDraw.Draw(frame, "RGBA")

                # pulsing highlight ring
                pulse = (0.5+0.5*math.sin(t01*math.pi*6))
                lw = int(6+4*pulse)
                pad = int(10+8*pulse)
                hx0,hy0,hx1,hy1 = bbox
                draw.rounded_rectangle((hx0-pad,hy0-pad,hx1+pad,hy1+pad), radius=18, outline=(255,215,0,255), width=lw)
                draw.rounded_rectangle((hx0-pad-6,hy0-pad-6,hx1+pad+6,hy1+pad+6), radius=22, outline=(255,255,255,140), width=2)

                # motion overlays
                if motion=="wind":
                    # moving blue streaks left->right
                    for k in range(9):
                        yy = 140 + k*70
                        off = int(((fi*18 + k*220) % (W+400)) - 200)
                        draw.line([(off,yy),(off+220,yy-10)], fill=(120,200,255,160), width=10)
                        # arrow head
                        draw.polygon([(off+220,yy-10),(off+190,yy-22),(off+190,yy+2)], fill=(120,200,255,180))
                elif motion=="electricity":
                    # yellow dots along power line path (diagonal to houses)
                    for k in range(14):
                        p = ((fi*0.018 + k/14) % 1.0)
                        # path from (1150,820) to (1850,700) approx along lines
                        px = int(1150 + p*660); py = int(815 - p*95 + math.sin(p*6+fi*0.1)*4)
                        r = 7
                        draw.ellipse((px-r,py-r,px+r,py+r), fill=(255,220,60,255))
                        draw.ellipse((px-r*2,py-r*2,px+r*2,py+r*2), outline=(255,220,60,90), width=2)
                    # draw thin power lines themselves
                    for dy in [0,22,44]:
                        draw.line([(1120,815+dy),(1890,715+dy)], fill=(20,20,20,200), width=3)
                elif motion=="pulse":
                    # glow at bbox center
                    ccx, ccy = (hx0+hx1)//2,(hy0+hy1)//2
                    rr = int(30+20*pulse)
                    draw.ellipse((ccx-rr,ccy-rr,ccx+rr,ccy+rr), outline=(255,140,40,120), width=6)

                # bottom caption bar
                bar_h = 150
                draw.rectangle((0,H-bar_h,W,H), fill=(0,0,0,190))
                # progress bar top of caption
                prog = (si + t01)/len(scenes)
                draw.rectangle((0,H-bar_h,W,H-bar_h+8), fill=(255,255,255,60))
                draw.rectangle((0,H-bar_h,int(W*prog),H-bar_h+8), fill=(255,215,0,255))
                step = f"'Step {si+1}/{len(scenes)}'"
                draw.text((W//2, H-bar_h+22), scene["caption"], anchor="mt", font=_font(44), fill=(255,255,255,255), stroke_width=2, stroke_fill=(0,0,0,255))
                # progress dots
                for di in range(len(scenes)):
                    dx = W//2 + (di-(len(scenes)-1)/2)*40
                    col = (255,215,0,255) if di<=si else (160,160,160,255)
                    draw.ellipse((dx-8,H-48,dx+8,H-32), fill=col)
                proc.stdin.write(frame.tobytes())
    finally:
        if proc.stdin:
            proc.stdin.close()
        err = proc.stderr.read() if proc.stderr else b""
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed rc={rc}: {err.decode()[-2000:]}")
    return Path(output_path)

# Wind Turbine defaults (matching assets/examples/Wind_Turbine_3D.webp)
WIND_TURBINE_SCENES = [
    {"caption":"Wind blows in — pulls the blades round","bbox":[0,120,210,560],"motion":"wind"},
    {"caption":"Rotor blades spin — hub turns the shaft","bbox":[60,0,380,700],"motion":"rotor_spin","hub":[230,320]},
    {"caption":"Gearbox — slow shaft, fast spin","bbox":[400,280,600,520],"motion":"pulse"},
    {"caption":"Generator — makes electricity","bbox":[590,260,790,480],"motion":"pulse"},
    {"caption":"Electricity output — lines carry power to houses","bbox":[680,620,1000,880],"motion":"electricity"},
]
