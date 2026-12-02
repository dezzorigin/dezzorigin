#!/usr/bin/env python3
"""Chat banner — WhatsApp-style chat animation as ASCII-textured banner
for Nabil's GitHub profile README header.

Animates step by step like a real chat:
  empty -> grey typing dots -> "Other People" types
  "Stop, you're not good at it." -> green typing dots ->
  "But if I stop, I'll never be good." types -> 12:03 + tick, tick-tick.

Banner size 960x320, 96 frames @ 8 fps = 12 s loop.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.expanduser("~/workspace/github-profile")
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 960, 320
FRAMES = 96
FPS_MS = 125

BG = (13, 17, 23)            # github dark
GREY_BUBBLE = (42, 47, 54)
GREEN_BUBBLE = (37, 211, 102)  # whatsapp green, like the reference image
LABEL_BLUE = (110, 168, 254)
TEXT = (255, 255, 255)
TIME_TEXT = (215, 245, 222)

GREY_MSG = "Stop, you're not good at it."
GREEN_MSG = "But if I stop, I'll never be good."

# grey bubble: x 32..372, y 28..116 ; green bubble: x 528..928, y 176..248
GREY_BOX = (32, 28, 372, 116)
GREEN_BOX = (528, 176, 928, 248)
GREY_TYPE_BOX = (32, 28, 128, 68)
GREEN_TYPE_BOX = (832, 176, 928, 216)


def load_font(size):
    for path in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono.ttf",
    ]:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


F_MSG = load_font(15)
F_LABEL = load_font(13)
F_TIME = load_font(11)
F_DOT = load_font(8)

rng = np.random.default_rng(5)


def make_bg():
    """Dark background with a faint ASCII dot texture."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for _ in range(2600):
        x = int(rng.random() * W)
        y = int(rng.random() * H)
        d.text((x, y), ".", font=F_DOT, fill=(28, 34, 44))
    return img


def make_bubble(box, color, tail):
    """Rounded bubble + tail + faint inner texture. Returns RGBA image."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    img = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # tail: small triangle on the left or right edge
    if tail == "left":
        d.polygon([(10, 18), (10, 34), (0, 26)], fill=color + (255,))
        d.rounded_rectangle([10, 10, w + 10, h + 10], radius=16,
                            fill=color + (255,))
    else:
        d.polygon([(w + 10, 18), (w + 10, 34), (w + 20, 26)],
                  fill=color + (255,))
        d.rounded_rectangle([10, 10, w + 10, h + 10], radius=16,
                            fill=color + (255,))
    # faint texture dots inside the bubble
    for _ in range(220):
        x = 12 + int(rng.random() * (w - 4))
        y = 12 + int(rng.random() * (h - 4))
        shade = tuple(max(0, int(c * 0.85)) for c in color)
        d.text((x, y), ".", font=F_DOT, fill=shade + (255,))
    return img


def draw_dots(d, cx, cy, frame, color):
    """Three bouncing typing dots."""
    for i in range(3):
        ph = frame * 0.9 + i * 2.1
        dy = -3 * max(0, math.sin(ph))
        x = cx + i * 16
        d.ellipse([x, cy + dy, x + 9, cy + 9 + dy], fill=color)


def draw_check(d, x, y, color):
    """One whatsapp-style tick, drawn with lines."""
    d.line([(x, y + 4), (x + 4, y + 8), (x + 10, y)], fill=color, width=2)


def build_frame(f):
    img = BG_IMG.copy()
    d = ImageDraw.Draw(img)
    # --- grey side ---
    if 8 <= f < 16:
        img.paste(GREY_TYPE, (GREY_TYPE_BOX[0] - 10, GREY_TYPE_BOX[1] - 10),
                  GREY_TYPE)
        draw_dots(d, GREY_TYPE_BOX[0] + 22, GREY_TYPE_BOX[1] + 14, f,
                  (200, 205, 210))
    elif f >= 16:
        img.paste(GREY_BUB, (GREY_BOX[0] - 10, GREY_BOX[1] - 10), GREY_BUB)
        d.text((GREY_BOX[0] + 16, GREY_BOX[1] + 12), "Other People",
               font=F_LABEL, fill=LABEL_BLUE)
        n = min(len(GREY_MSG), int((f - 16 + 1) * len(GREY_MSG) / 24))
        d.text((GREY_BOX[0] + 16, GREY_BOX[1] + 38), GREY_MSG[:n],
               font=F_MSG, fill=TEXT)
    # --- green side ---
    if 48 <= f < 56:
        img.paste(GREEN_TYPE, (GREEN_TYPE_BOX[0] - 10,
                               GREEN_TYPE_BOX[1] - 10), GREEN_TYPE)
        draw_dots(d, GREEN_TYPE_BOX[0] + 22, GREEN_TYPE_BOX[1] + 14, f,
                  (230, 255, 235))
    elif f >= 56:
        img.paste(GREEN_BUB, (GREEN_BOX[0] - 10, GREEN_BOX[1] - 10),
                  GREEN_BUB)
        n = min(len(GREEN_MSG), int((f - 56 + 1) * len(GREEN_MSG) / 24))
        d.text((GREEN_BOX[0] + 16, GREEN_BOX[1] + 14), GREEN_MSG[:n],
               font=F_MSG, fill=TEXT)
        if f >= 80:
            d.text((GREEN_BOX[2] - 92, GREEN_BOX[3] - 26), "12:03",
                   font=F_TIME, fill=TIME_TEXT)
        if f >= 84:
            draw_check(d, GREEN_BOX[2] - 44, GREEN_BOX[3] - 24,
                       (220, 245, 225))
        if f >= 88:
            draw_check(d, GREEN_BOX[2] - 34, GREEN_BOX[3] - 24,
                       (140, 200, 255))
    return img


BG_IMG = make_bg()
GREY_BUB = make_bubble(GREY_BOX, GREY_BUBBLE, "left")
GREEN_BUB = make_bubble(GREEN_BOX, GREEN_BUBBLE, "right")
GREY_TYPE = make_bubble(GREY_TYPE_BOX, GREY_BUBBLE, "left")
GREEN_TYPE = make_bubble(GREEN_TYPE_BOX, GREEN_BUBBLE, "right")


def main():
    frames = []
    for f in range(FRAMES):
        frames.append(build_frame(f))
        if f in (12, 30, 70, 92):
            frames[-1].save(os.path.join(OUT_DIR, f"chat-check-{f}.png"))
    gif_path = os.path.join(OUT_DIR, "chat-banner.gif")
    frames[0].save(gif_path, save_all=True, append_images=frames[1:],
                   duration=FPS_MS, loop=0, optimize=True)
    print("saved", gif_path, os.path.getsize(gif_path), "bytes,",
          len(frames), "frames", W, "x", H)


if __name__ == "__main__":
    main()
