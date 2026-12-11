"""Deterministic still -> explainer video renderer for PrismForge v1.0.7.

Rules locked for v1.0.7:
- NO turning of the image at all: no crop turning, no tilt, no warp, no blur.
  The still image stays upright and untouched in orientation.
- 3D viewing: slow push-in toward the part being explained + gentle side
  sway (few pixels) + depth-layer motion. Overlays (wind arrows, power dots,
  glow sweep) travel at a different speed from the camera, so foreground
  and background feel layered. The highlight ring has a drop shadow for depth.
- Zoom lands ON the part: every scene zooms so the target bbox is fully
  visible, centred, with margin, and clear of the caption bar.
- Caption-text sync (exclusive): only the current scene caption is drawn,
  only during that scene. It starts with its exact label. The next text
  appears only when its own scene starts. Ring + motion sit exactly on the
  zoom-transformed bbox of that same part.
"""

from __future__ import annotations

import math
import subprocess
from pathlib import Path

W, H = 1920, 1080
FPS = 30
MAX_DRIFT_X = 10
MAX_DRIFT_Y = 4
MARGIN_X = 60
MARGIN_TOP = 40
CAPTION_BAR = 150
MARGIN_BOTTOM = CAPTION_BAR + 30
MAX_ZOOM = 2.2

_IMG = None


def _pil():
    global _IMG
    if _IMG is None:
        from PIL import Image, ImageDraw, ImageFont, ImageFilter

        _IMG = (Image, ImageDraw, ImageFont, ImageFilter)
    return _IMG


def _font(size):
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]:
        try:
            return _pil()[2].truetype(p, size)
        except Exception:
            continue
    return _pil()[2].load_default()


def _to_16x9(im):
    w, h = im.size
    target = 16 / 9
    cur = w / h
    if cur > target:
        nw = int(h * target)
        x0 = (w - nw) // 2
        im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w / target)
        y0 = (h - nh) // 2
        im = im.crop((0, y0, w, y0 + nh))
    return im.resize((W, H), _pil()[0].LANCZOS)


def validate_scenes(scenes):
    """Strict caption-text sync + no-turning validation.

    Each scene needs an exact label; its caption must start with that label.
    Labels/captions unique -> exactly one explanation visible at a time.
    rotor_spin is rejected: turning the image is forbidden in v1.0.7.
    """
    if not scenes or len(scenes) > 8:
        raise ValueError("provide 1 to 8 scenes")
    labels = []
    captions = []
    for s in scenes:
        label = str(s.get("label", "")).strip()
        if not label:
            raise ValueError("each scene needs an exact label (caption-text sync)")
        caption = str(s.get("caption", "")).strip()
        if not caption:
            raise ValueError("each scene needs a caption")
        if not caption.startswith(label):
            raise ValueError(f"caption must start with its exact label {label!r} (caption-text sync)")
        if len(caption) > 160:
            raise ValueError("each caption must be 160 characters or fewer")
        if label in labels:
            raise ValueError(f"duplicate label {label!r}: one explanation at a time")
        if caption in captions:
            raise ValueError(f"duplicate caption {caption!r}: one explanation at a time")
        labels.append(label)
        captions.append(caption)
        if s.get("motion") == "rotor_spin":
            raise ValueError("rotor_spin removed in v1.0.7: no-turning rule, use hub_glow")
        b = s.get("bbox")
        if not b or len(b) != 4:
            raise ValueError("each scene needs bbox [x0,y0,x1,y1] in 0-1000 coords")
        if not (0 <= b[0] < b[2] <= 1000 and 0 <= b[1] < b[3] <= 1000):
            raise ValueError("bbox must be within 0-1000 and x0<x1, y0<y1")
    return scenes


def _bbox_px(bbox):
    x0, y0, x1, y1 = bbox
    return (int(x0 / 1000 * W), int(y0 / 1000 * H), int(x1 / 1000 * W), int(y1 / 1000 * H))


def _zoom_target(bbox):
    """Zoom that makes this bbox fully visible with margin, capped."""
    bw = max(1, bbox[2] - bbox[0])
    bh = max(1, bbox[3] - bbox[1])
    avail_w = W - 2 * MARGIN_X
    avail_h = H - MARGIN_TOP - MARGIN_BOTTOM
    return max(1.0, min(MAX_ZOOM, avail_w / bw, avail_h / bh))


def _camera(bbox, t01):
    """Push-in camera for one frame. Returns (zoom, x0, y0, cw, ch).

    Pushes from 85% of the target zoom to the full target zoom, with a
    gentle lateral sway of at most MAX_DRIFT_X / MAX_DRIFT_Y pixels.
    The crop is clamped so the target bbox stays fully inside the frame
    with margin and above the caption bar.
    """
    cx = (bbox[0] + bbox[2]) // 2
    cy = (bbox[1] + bbox[3]) // 2
    target = _zoom_target(bbox)
    zoom = target * (0.85 + 0.15 * t01)
    drift_x = int(-MAX_DRIFT_X + 2 * MAX_DRIFT_X * t01)
    drift_y = int(MAX_DRIFT_Y * math.sin(t01 * math.pi))
    cw, ch = int(W / zoom), int(H / zoom)
    x0 = int(cx + drift_x - cw / 2)
    y0 = int(cy + drift_y - ch / 2)
    x0 = max(0, min(W - cw, x0))
    y0 = max(0, min(H - ch, y0))
    # Guarantee the target stays fully visible: shift crop if needed.
    # Left/top: target left edge must map >= MARGIN_X
    need_x0 = bbox[0] - MARGIN_X / zoom
    need_x1 = bbox[2] + MARGIN_X / zoom
    if x0 > need_x0:
        x0 = int(max(0, need_x0))
    if x0 + cw < need_x1:
        x0 = int(min(W - cw, need_x1 - cw))
    need_y0 = bbox[1] - MARGIN_TOP / zoom
    need_y1 = bbox[3] + MARGIN_BOTTOM / zoom
    if y0 > need_y0:
        y0 = int(max(0, need_y0))
    if y0 + ch < need_y1:
        y0 = int(min(H - ch, need_y1 - ch))
    x0 = max(0, min(W - cw, x0))
    y0 = max(0, min(H - ch, y0))
    return zoom, x0, y0, cw, ch


def _frame_bbox(bbox, x0, y0, cw, ch):
    """Map bbox through the crop, clipped to the frame."""
    fx0 = int((bbox[0] - x0) * W / cw)
    fy0 = int((bbox[1] - y0) * H / ch)
    fx1 = int((bbox[2] - x0) * W / cw)
    fy1 = int((bbox[3] - y0) * H / ch)
    return (
        max(0, min(W, fx0)),
        max(0, min(H, fy0)),
        max(0, min(W, fx1)),
        max(0, min(H, fy1)),
    )


def render_animation(image_path, output_path, scenes, per_scene_s=3.6, fps=FPS):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter

    validate_scenes(scenes)
    src = Image.open(image_path).convert("RGB")
    base = _to_16x9(src)
    per = int(round(per_scene_s * fps))
    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
        "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps),
        "-movflags", "+faststart", str(output_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    elec_path = [(1350, 925), (1620, 905), (1900, 885)]
    try:
        for si, scene in enumerate(scenes):
            bbox = _bbox_px(scene["bbox"])
            motion = scene.get("motion", "pulse")
            caption = scene["caption"]
            for fi in range(per):
                t01 = fi / max(1, per - 1)
                zoom, x0, y0, cw, ch = _camera(bbox, t01)

                def mpt(px, py):
                    return (int((px - x0) * W / cw), int((py - y0) * H / ch))

                frame = base.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)
                fb = _frame_bbox(bbox, x0, y0, cw, ch)

                # Spotlight: dim everything except the explained part.
                dim = Image.new("RGBA", (W, H), (0, 0, 0, 120))
                dd = ImageDraw.Draw(dim, "RGBA")
                dd.rectangle(fb, fill=(0, 0, 0, 0))
                frame_rgba = frame.convert("RGBA")
                frame_rgba.alpha_composite(dim)
                frame_rgba.paste(frame.crop(fb), (fb[0], fb[1]))
                frame = frame_rgba.convert("RGB")
                draw = ImageDraw.Draw(frame, "RGBA")

                pulse = 0.5 + 0.5 * math.sin(t01 * math.pi * 6)
                lw = int(6 + 4 * pulse)
                pad = int(10 + 8 * pulse)
                hx0, hy0, hx1, hy1 = fb
                # 3D depth: shadow copy offset down-right, then the gold ring.
                draw.rounded_rectangle((hx0 - pad + 5, hy0 - pad + 6, hx1 + pad + 5, hy1 + pad + 6), radius=18, outline=(0, 0, 0, 160), width=lw)
                draw.rounded_rectangle((hx0 - pad, hy0 - pad, hx1 + pad, hy1 + pad), radius=18, outline=(255, 215, 0, 255), width=lw)
                draw.rounded_rectangle((hx0 - pad - 6, hy0 - pad - 6, hx1 + pad + 6, hy1 + pad + 6), radius=22, outline=(255, 255, 255, 140), width=2)

                if motion == "wind":
                    # Foreground air layer: arrows slide left->right inside the
                    # highlight only, faster than the camera sway (parallax).
                    wx0, wy0, wx1, wy1 = fb
                    span_x = max(240, wx1 - wx0)
                    span_y = max(120, wy1 - wy0)
                    for k in range(7):
                        yy = int(wy0 + 40 + (span_y - 80) * (k / 6) if span_y > 80 else wy0 + 20)
                        usable = max(1, span_x - 160)
                        off = int(wx0 + (fi * 18 + k * (usable // 3)) % usable)
                        draw.line([(off, yy), (off + 160, yy - 8)], fill=(120, 200, 255, 160), width=10)
                        draw.polygon([(off + 160, yy - 8), (off + 132, yy - 20), (off + 132, yy + 4)], fill=(120, 200, 255, 180))
                elif motion == "electricity":
                    pts = [mpt(px, py) for px, py in elec_path]
                    for k in range(14):
                        p = ((fi * 0.018 + k / 14) % 1.0)
                        seg = p * (len(pts) - 1)
                        i = min(int(seg), len(pts) - 2)
                        f = seg - i
                        px = int(pts[i][0] + f * (pts[i + 1][0] - pts[i][0]))
                        py = int(pts[i][1] + f * (pts[i + 1][1] - pts[i][1]) + math.sin(p * 6 + fi * 0.1) * 4)
                        r = 7
                        draw.ellipse((px - r, py - r, px + r, py + r), fill=(255, 220, 60, 255))
                        draw.ellipse((px - r * 2, py - r * 2, px + r * 2, py + r * 2), outline=(255, 220, 60, 90), width=2)
                elif motion == "hub_glow":
                    # Rotor without turning the image: a light sweep travels
                    # across the part (translation) and the hub glow sways a
                    # few px in x/y (parallax). Nothing in the still moves.
                    sx = int(hx0 + t01 * max(1, hx1 - hx0) - 20)
                    draw.rectangle((sx, hy0, sx + 40, hy1), fill=(255, 240, 180, 36))
                    if scene.get("hub"):
                        hx = int(scene["hub"][0] / 1000 * W)
                        hy = int(scene["hub"][1] / 1000 * H)
                        hx, hy = mpt(hx, hy)
                        sway_x = int(6 * math.sin(t01 * math.pi * 2))
                        sway_y = int(4 * math.cos(t01 * math.pi * 2))
                        rr = int(34 + 14 * pulse)
                        draw.ellipse((hx + sway_x - rr, hy + sway_y - rr, hx + sway_x + rr, hy + sway_y + rr), outline=(255, 215, 0, 200), width=5)
                        draw.ellipse((hx + sway_x - 10, hy + sway_y - 10, hx + sway_x + 10, hy + sway_y + 10), fill=(255, 240, 180, 255))
                elif motion == "pulse":
                    ccx, ccy = (hx0 + hx1) // 2, (hy0 + hy1) // 2
                    rr = int(30 + 20 * pulse)
                    draw.ellipse((ccx - rr, ccy - rr, ccx + rr, ccy + rr), outline=(255, 140, 40, 120), width=6)

                # Caption bar: exactly this scene caption, nothing else.
                bar_h = CAPTION_BAR
                draw.rectangle((0, H - bar_h, W, H), fill=(0, 0, 0, 190))
                prog = (si + t01) / len(scenes)
                draw.rectangle((0, H - bar_h, W, H - bar_h + 8), fill=(255, 255, 255, 60))
                draw.rectangle((0, H - bar_h, int(W * prog), H - bar_h + 8), fill=(255, 215, 0, 255))
                draw.text((W // 2, H - bar_h + 22), caption, anchor="mt", font=_font(44), fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
                for di in range(len(scenes)):
                    dx = W // 2 + (di - (len(scenes) - 1) / 2) * 40
                    col = (255, 215, 0, 255) if di <= si else (160, 160, 160, 255)
                    draw.ellipse((dx - 8, H - 48, dx + 8, H - 32), fill=col)
                proc.stdin.write(frame.tobytes())
    finally:
        if proc.stdin:
            proc.stdin.close()
        err = proc.stderr.read() if proc.stderr else b""
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed rc={rc}: {err.decode()[-2000:]}")
    return Path(output_path)


WIND_TURBINE_SCENES = [
    {"label": "Wind In", "caption": "Wind In \u2014 air pushes the blades", "bbox": [0, 120, 210, 560], "motion": "wind"},
    {"label": "Rotor Blades", "caption": "Rotor Blades \u2014 hub turns the shaft", "bbox": [30, 0, 360, 640], "motion": "hub_glow", "hub": [175, 230]},
    {"label": "Gearbox", "caption": "Gearbox \u2014 converts slow spin to fast spin", "bbox": [380, 150, 600, 420], "motion": "pulse"},
    {"label": "Generator", "caption": "Generator \u2014 turns rotation into electricity", "bbox": [610, 190, 820, 430], "motion": "pulse"},
    {"label": "Electricity Output to Grid", "caption": "Electricity Output to Grid \u2014 lines carry power to homes", "bbox": [690, 630, 1000, 860], "motion": "electricity"},
]
