#!/usr/bin/env python3
"""Lakeside ASCII animation — recreation of the @dwcminh.ascii TikTok
('summer, autumn & winter') for Nabil's GitHub profile README.

Fixed composition: big tree + canopy (right), rope swing, lake with far
shore + glitter path, grassy/snowy bank. Seasons crossfade
summer -> autumn -> winter -> summer; swing rocks +/-4 deg; leaves fall
in autumn; sparkles twinkle on the water; snow drifts in winter.

Renders a dense coloured-ASCII grid (coloured glyphs on black) and
exports an animated GIF. Also saves frame 0 as PNG for a quick check.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.expanduser("~/workspace/github-profile")
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 96, 72          # ASCII grid (cols, rows)
CELL = 8               # px per cell
IMG_W, IMG_H = W * CELL, H * CELL
FRAMES = 48            # 48 frames @ 8 fps = 6 s loop
FPS_MS = 125
FRAMES_PER_SEASON = 16

CHARS = " .:-=+*#%@"

# ---------------- palettes (per season) ----------------
PAL = {
    "summer": dict(
        sky=(232, 244, 228), canopy1=(150, 205, 70), canopy2=(70, 145, 55),
        canopy3=(190, 220, 90), trunk=(64, 44, 30), shore=(60, 90, 60),
        lake=(45, 175, 175), lake_deep=(25, 140, 145),
        grass=(155, 212, 72), grass_shadow=(110, 160, 60),
        rope=(205, 175, 125), seat=(150, 105, 60),
    ),
    "autumn": dict(
        sky=(246, 232, 200), canopy1=(238, 130, 35), canopy2=(205, 75, 25),
        canopy3=(242, 185, 45), trunk=(66, 44, 30), shore=(75, 62, 42),
        lake=(30, 145, 155), lake_deep=(20, 115, 130),
        grass=(232, 182, 62), grass_shadow=(190, 140, 50),
        rope=(205, 175, 125), seat=(150, 105, 60),
    ),
    "winter": dict(
        sky=(228, 232, 236), canopy1=(228, 232, 236), canopy2=(220, 226, 232),
        canopy3=(228, 232, 236), trunk=(45, 36, 30), shore=(70, 80, 95),
        lake=(95, 115, 145), lake_deep=(80, 100, 130),
        grass=(244, 246, 250), grass_shadow=(210, 220, 235),
        rope=(225, 215, 195), seat=(230, 225, 210),
    ),
}
SEASONS = ["summer", "autumn", "winter"]
LEAF_COLORS = [(235, 120, 30), (215, 70, 25), (240, 180, 45)]


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def season_palette(frame):
    """Return (palette dict, season_name, season_weight, next_weight)."""
    s = (frame / FRAMES_PER_SEASON) % 3
    i = int(math.floor(s))
    frac = s - i
    cur = SEASONS[i]
    nxt = SEASONS[(i + 1) % 3]
    # last 5/16 of a segment crossfades to the next season
    if frac > 0.6875:
        x = (frac - 0.6875) / 0.3125
        x = x * x * (3 - 2 * x)  # smoothstep
        pal = {k: lerp(PAL[cur][k], PAL[nxt][k], x) for k in PAL[cur]}
        return pal, cur, 1 - x, x
    pal = dict(PAL[cur])
    return pal, cur, 1.0, 0.0


# ---------------- static masks ----------------
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:H, 0:W].astype(float)
XN = xx / W
YN = yy / H


def smooth_noise(rows, cols, seed):
    r = np.random.default_rng(seed)
    small = r.random((rows, cols)).astype(float)
    img = Image.fromarray((small * 255).astype(np.uint8)).resize(
        (W, H), Image.BICUBIC)
    return np.asarray(img).astype(float) / 255.0


canopy_field = smooth_noise(18, 24, 11)
frond_field = smooth_noise(10, 48, 23)
canopy_jitter = rng.random((H, W))  # fixed per-frame-stable canopy mask
glitter_field = rng.random((H, W))
sparkle_pos = [(rng.random() * W, 34 + rng.random() * 22,
                rng.random() * 6.28) for _ in range(34)]
leaf_seed = [(rng.random() * W, rng.random() * 0.7,
              0.25 + rng.random() * 0.45, rng.random() * 6.28,
              LEAF_COLORS[i % 3]) for i in range(26)]
snow_seed = [(rng.random() * W, rng.random() * 0.8,
              0.15 + rng.random() * 0.25, rng.random() * 6.28)
             for _ in range(22)]


def dist_to_segment(px, py, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy
    t = np.clip(((px - x0) * dx + (py - y0) * dy) / max(L2, 1e-9), 0, 1)
    cx, cy = x0 + t * dx, y0 + t * dy
    return np.sqrt((px - cx) ** 2 + (py - cy) ** 2)


branch1 = dist_to_segment(xx, yy, 86, 4, 28, 12)
branch2 = dist_to_segment(xx, yy, 86, 10, 46, 20)
twigs = np.full((H, W), 1e9)
for (x0, y0, x1, y1) in [(60, 8, 52, 20), (40, 12, 34, 24), (70, 6, 66, 16),
                         (30, 12, 26, 22), (50, 18, 44, 28), (78, 8, 74, 18)]:
    twigs = np.minimum(twigs, dist_to_segment(xx, yy, x0, y0, x1, y1))

trunk_edge = 89 - (yy / H) * 3.0
trunk_mask = xx >= trunk_edge

# far shore band rows 33-36 with a wobbly edge
shore_mask = (yy >= 33) & (yy <= 35) & (canopy_field > 0.25)


def draw_line(grid, x0, y0, x1, y1, color):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        t = i / max(n, 1)
        x = int(round(x0 + (x1 - x0) * t))
        y = int(round(y0 + (y1 - y0) * t))
        if 0 <= x < W and 0 <= y < H:
            grid[y, x] = color


def build_frame(frame):
    pal, season, w_cur, w_nxt = season_palette(frame)
    # winter weight: how much of the winter palette is active
    winter_w = 0.0
    if season == "winter":
        winter_w = w_cur
    elif season == "autumn":
        winter_w = w_nxt  # crossfading autumn -> winter
    autumn_w = 0.0
    if season == "autumn":
        autumn_w = w_cur
    elif season == "summer":
        autumn_w = w_nxt  # crossfading summer -> autumn

    grid = np.zeros((H, W, 3), dtype=np.uint8)
    # sky
    grid[:, :] = pal["sky"]
    # canopy: dense hanging fronds, denser on the left, top 45%
    canopy = (YN < 0.45) & (canopy_field > (0.16 + 0.28 * XN))
    fronds = (YN < 0.32) & (frond_field > 0.55)
    canopy = canopy | fronds
    canopy_strength = 1.0 - winter_w  # bare branches in winter
    cmask = canopy & (canopy_jitter < canopy_strength + 1e-9)
    # three canopy tones by field value
    c1 = cmask & (canopy_field > 0.62)
    c2 = cmask & (canopy_field <= 0.62) & (canopy_field > 0.45)
    c3 = cmask & (canopy_field <= 0.45)
    grid[c1] = pal["canopy1"]
    grid[c2] = pal["canopy2"]
    grid[c3] = pal["canopy3"]
    # branches + twigs (dark, stay in every season)
    grid[branch1 < 1.4] = pal["trunk"]
    grid[branch2 < 1.2] = pal["trunk"]
    grid[twigs < 0.7] = pal["trunk"]
    # trunk (right edge, wider at base)
    grid[trunk_mask] = pal["trunk"]
    # lake
    lake_mask = (yy >= 36) & (yy <= 57)
    grid[lake_mask] = pal["lake"]
    deep = lake_mask & (yy >= 48)
    grid[deep] = pal["lake_deep"]
    # far shore
    grid[shore_mask] = pal["shore"]
    # ripples: slow horizontal brightness waves on the water
    ripple = 1.0 + 0.08 * np.sin(2 * np.pi * (yy * 0.5 + frame * 0.12))
    grid[lake_mask] = np.clip(
        grid[lake_mask].astype(float) * ripple[lake_mask][:, None], 0, 255
    ).astype(np.uint8)
    # sun glitter path on the left-centre of the lake
    glitter = lake_mask & (xx >= 26) & (xx <= 42) & (glitter_field > 0.86)
    tw = 0.5 + 0.5 * np.sin(frame * 0.7 + glitter_field * 12)
    grid[glitter & (tw > 0.55)] = (255, 255, 240)
    # foreground bank
    bank_mask = yy >= 58
    grid[bank_mask] = pal["grass"]
    shadow = ((XN - 0.5) / 0.26) ** 2 + ((YN - 0.92) / 0.10) ** 2 < 1
    grid[bank_mask & shadow] = pal["grass_shadow"]
    # sparkles on water + air
    for (sx, sy, ph) in sparkle_pos:
        b = 0.5 + 0.5 * math.sin(frame * 0.5 + ph)
        if b > 0.72:
            x, y = int(sx), int(sy)
            grid[y, x] = (255, 255, 255)
    # falling leaves in autumn
    if autumn_w > 0.05:
        for (lx, ly, sp, ph, col) in leaf_seed:
            y = (ly + sp * frame / FRAMES) % 0.75
            x = lx + 0.03 * math.sin(frame * 0.3 + ph) * W / W
            xi, yi = int(x) % W, int(y * H)
            if yi < 58:
                grid[yi, xi] = tuple(
                    int(c * (0.35 + 0.65 * autumn_w)) for c in col)
    # snow specks in winter
    if winter_w > 0.05:
        for (sx, sy, sp, ph) in snow_seed:
            y = (sy + sp * frame / FRAMES) % 0.95
            x = (sx + 0.01 * math.sin(frame * 0.2 + ph)) % 1.0
            xi, yi = int(x * W), int(y * H)
            grid[yi, xi] = (250, 250, 252)
    # swing: anchor on lower branch, rocks +/-4 deg
    theta = math.radians(4.0) * math.sin(2 * math.pi * frame / FRAMES)
    ax, ay = 58.0, 26.0
    L = 20.0
    sx = ax + L * math.sin(theta)
    sy = ay + L * math.cos(theta)
    draw_line(grid, ax, ay, sx - 4, sy, pal["rope"])
    draw_line(grid, ax, ay, sx + 4, sy, pal["rope"])
    draw_line(grid, sx - 4, sy, sx + 4, sy, pal["seat"])
    return grid, season, theta


# ---------------- font ----------------
def load_font(size):
    for path in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


FONT = load_font(8)
HUD_FONT = load_font(11)


def render_ascii(grid):
    """Dense coloured-ASCII look like the video: each cell is a filled
    coloured square (thin black grid between cells) with the ASCII glyph
    drawn on top in the full cell colour."""
    img = Image.new("RGB", (IMG_W, IMG_H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    bright = grid.mean(axis=2)
    for r in range(H):
        for c in range(W):
            col = tuple(int(v) for v in grid[r, c])
            b = bright[r, c] / 255.0
            idx = min(int(b * (len(CHARS) - 1)), len(CHARS) - 1)
            ch = CHARS[idx]
            x0, y0 = c * CELL, r * CELL
            # filled cell, 7x7 so a 1px black grid stays visible
            d.rectangle([x0, y0, x0 + CELL - 2, y0 + CELL - 2],
                        fill=tuple(int(v * 0.82) for v in col))
            if ch == " ":
                # darkest cells (trunk / branches): lifted glyph so the
                # shape reads as dark brown instead of vanishing
                d.text((x0, y0), ":", font=FONT,
                       fill=tuple(min(255, int(v * 1.6) + 30) for v in col))
            else:
                d.text((x0, y0), ch, font=FONT, fill=col)
    return img


def main():
    frames = []
    for f in range(FRAMES):
        grid, season, theta = build_frame(f)
        img = render_ascii(grid)
        # HUD: clock top-right, season readout bottom-left.
        # Black shadow first so the white text reads on any season
        # (white sky in winter, green grass in summer).
        d = ImageDraw.Draw(img)
        d.text((IMG_W - 111, 9), f"t {f * FPS_MS / 1000:.2f}s",
               font=HUD_FONT, fill=(0, 0, 0))
        d.text((IMG_W - 112, 8), f"t {f * FPS_MS / 1000:.2f}s",
               font=HUD_FONT, fill=(235, 235, 235))
        spark = 281 if season == "summer" else (320 if season == "autumn" else 0)
        leaves = 5 if season == "summer" else (48 if season == "autumn" else 76)
        hud = (f"{season} sparkles {spark} leaves {leaves} "
               f"swing {math.degrees(theta):+.1f} deg")
        d.text((11, IMG_H - 23), hud, font=HUD_FONT, fill=(0, 0, 0))
        d.text((10, IMG_H - 24), hud, font=HUD_FONT, fill=(225, 225, 225))
        frames.append(img)
        if f == 0:
            img.save(os.path.join(OUT_DIR, "lakeside-frame0.png"))
    gif_path = os.path.join(OUT_DIR, "lakeside.gif")
    frames[0].save(gif_path, save_all=True, append_images=frames[1:],
                   duration=FPS_MS, loop=0, optimize=True)
    print("saved", gif_path, os.path.getsize(gif_path), "bytes,",
          len(frames), "frames", IMG_W, "x", IMG_H)


if __name__ == "__main__":
    main()
