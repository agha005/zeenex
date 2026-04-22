#!/usr/bin/env python3
"""Zeenex Brand Reel Editor — Bold Streetwear / Clean Aesthetic / Energetic Hype"""

from moviepy import (VideoFileClip, CompositeVideoClip, ImageClip,
                     concatenate_videoclips, ColorClip)
from moviepy.video.fx import FadeIn, FadeOut
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import os, sys

FOLDER = "/home/anonymus_beta/selected_videos/selected vids/"
OUTPUT = "/home/anonymus_beta/zeenex_reel.mp4"
W, H   = 1080, 1920
FPS    = 30
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# ── Color Grade: High-Contrast B&W + Vignette ─────────────────────────────────
_vig_cache = None
def _vignette_mask(h, w):
    global _vig_cache
    if _vig_cache is None or _vig_cache.shape[:2] != (h, w):
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
        cx, cy = w / 2, h / 2
        dist = np.sqrt(((xs - cx) / cx) ** 2 + ((ys - cy) / cy) ** 2)
        _vig_cache = np.clip(1 - 0.38 * dist ** 2, 0.25, 1.0)
    return _vig_cache

def grade(frame):
    img = Image.fromarray(frame).convert('L').convert('RGB')
    img = ImageEnhance.Contrast(img).enhance(1.65)
    img = ImageEnhance.Brightness(img).enhance(1.06)
    arr = np.array(img, dtype=np.float32)
    arr *= _vignette_mask(frame.shape[0], frame.shape[1])[:, :, np.newaxis]
    return np.clip(arr, 0, 255).astype(np.uint8)

# ── Zoom Punch: crops center & upscales ────────────────────────────────────────
def zoom_punch(frame, zoom=1.15):
    h, w = frame.shape[:2]
    zh, zw = int(h / zoom), int(w / zoom)
    y0, x0 = (h - zh) // 2, (w - zw) // 2
    cropped = frame[y0:y0 + zh, x0:x0 + zw]
    return np.array(Image.fromarray(cropped).resize((w, h), Image.LANCZOS))

def grade_zoom(frame):
    return grade(zoom_punch(frame))

# ── Font helper ────────────────────────────────────────────────────────────────
def font(size):
    return ImageFont.truetype(FONT_BOLD, size)

# ── PIL text → RGBA numpy array ────────────────────────────────────────────────
def text_img(lines, sizes, y_fracs, colors, canvas_w=W, canvas_h=H,
             spacing=10, shadow=True):
    img = Image.new('RGBA', (canvas_w, canvas_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for text, size, y_f, color in zip(lines, sizes, y_fracs, colors):
        f = font(size)
        bb = d.textbbox((0, 0), text, font=f, spacing=spacing)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x = (canvas_w - tw) // 2
        y = int(canvas_h * y_f) - th // 2
        if shadow:
            d.text((x + 5, y + 5), text, font=f, fill=(0, 0, 0, 170))
        d.text((x, y), text, font=f, fill=(*color, 255))
    return np.array(img)

# ── Text overlay clip ──────────────────────────────────────────────────────────
def txt_clip(lines, sizes, y_fracs, colors, start, dur, fadein=0.15, fadeout=0.15):
    arr = text_img(lines, sizes, y_fracs, colors)
    clip = (ImageClip(arr, is_mask=False)
            .with_duration(dur)
            .with_start(start)
            .with_effects([FadeIn(fadein), FadeOut(fadeout)]))
    return clip

# ── Thin white rule (decorative line) ─────────────────────────────────────────
def rule_img(y_frac=0.58, canvas_w=W, canvas_h=H, thickness=3, width_frac=0.55):
    img = Image.new('RGBA', (canvas_w, canvas_h), (0, 0, 0, 0))
    d   = ImageDraw.Draw(img)
    lw  = int(canvas_w * width_frac)
    x0  = (canvas_w - lw) // 2
    y   = int(canvas_h * y_frac)
    d.rectangle([x0, y, x0 + lw, y + thickness], fill=(255, 255, 255, 220))
    return np.array(img)

def rule_clip(y_frac, start, dur):
    return (ImageClip(rule_img(y_frac))
            .with_duration(dur)
            .with_start(start)
            .with_effects([FadeIn(0.2), FadeOut(0.1)]))

# ── Semi-transparent black bar ─────────────────────────────────────────────────
def bar_img(y_frac=0.5, bar_h=220, alpha=160, canvas_w=W, canvas_h=H):
    img = Image.new('RGBA', (canvas_w, canvas_h), (0, 0, 0, 0))
    y   = int(canvas_h * y_frac) - bar_h // 2
    img.paste(Image.new('RGBA', (canvas_w, bar_h), (0, 0, 0, alpha)), (0, y))
    return np.array(img)

def bar_clip(y_frac, bar_h, alpha, start, dur):
    return (ImageClip(bar_img(y_frac, bar_h, alpha))
            .with_duration(dur)
            .with_start(start)
            .with_effects([FadeIn(0.1)]))

# ── Load video clip ────────────────────────────────────────────────────────────
def load(filename, start=0, dur=None, punch=False):
    path = os.path.join(FOLDER, filename)
    print(f"  Loading {filename} [{start}s +{dur}s] {'(zoom)' if punch else ''}...")
    clip = VideoFileClip(path)
    end  = min((start + dur) if dur else clip.duration, clip.duration)
    clip = clip.subclipped(start, end).resized((W, H))
    clip = clip.image_transform(grade_zoom if punch else grade)
    return clip

# ── White flash transition ─────────────────────────────────────────────────────
def flash(dur=0.07):
    return ColorClip((W, H), color=[255, 255, 255]).with_duration(dur)

# ═══════════════════════════════════════════════════════════════════════════════
print("\n🎬 ZEENEX REEL EDITOR — Loading clips...\n")

hook   = load("20260418_193847.mp4", 0,   4.0)          # Hook — most dynamic
c2     = load("20260418_194032.mp4", 0,   3.0)
c3     = load("20260418_194747.mp4", 0,   3.0)
c4     = load("20260418_194658.mp4", 0.5, 3.0)
c5     = load("20260418_194822.mp4", 0,   3.0)
c6     = load("20260418_194643.mp4", 0,   3.0)
c7     = load("20260418_194025.mp4", 0,   3.0)
c8     = load("20260418_194018.mp4", 0,   3.0)
hero   = load("20260418_193847.mp4", 4.5, 3.0, punch=True)  # Zoom punch hero shot
outro_bg = ColorClip((W, H), color=[0, 0, 0]).with_duration(3.5)

# ── Chain with flash cuts ──────────────────────────────────────────────────────
print("\n⚡ Building timeline with flash cuts...")
raw_sequence = concatenate_videoclips([
    hook,
    flash(), c2,
    flash(), c3,
    flash(), c4,
    flash(), c5,
    flash(), c6,
    flash(), c7,
    flash(), c8,
    flash(), hero,
    outro_bg,
], method="compose")

total_dur = raw_sequence.duration
print(f"   Total duration: {total_dur:.1f}s")

# ── Calculate start times ──────────────────────────────────────────────────────
F = 0.07   # flash duration

t_hook   = 0
t_c2     = t_hook + hook.duration + F
t_c3     = t_c2   + c2.duration   + F
t_c4     = t_c3   + c3.duration   + F
t_c5     = t_c4   + c4.duration   + F
t_c6     = t_c5   + c5.duration   + F
t_c7     = t_c6   + c6.duration   + F
t_c8     = t_c7   + c7.duration   + F
t_hero   = t_c8   + c8.duration   + F
t_outro  = t_hero + hero.duration + F

# ── Text Overlays ──────────────────────────────────────────────────────────────
print("✍️  Building text overlays...")

overlays = []

# — HOOK: ZEENEX slam + "NEW COLLECTION" + rule —
overlays.append(bar_clip(y_frac=0.46, bar_h=240, alpha=150,
                         start=t_hook + 0.25, dur=3.5))

overlays.append(txt_clip(
    lines=["ZEENEX"],
    sizes=[175], y_fracs=[0.43], colors=[(255, 255, 255)],
    start=t_hook + 0.3, dur=3.4, fadein=0.08, fadeout=0.15
))

overlays.append(rule_clip(y_frac=0.505, start=t_hook + 0.55, dur=3.0))

overlays.append(txt_clip(
    lines=["NEW COLLECTION"],
    sizes=[46], y_fracs=[0.535], colors=[(220, 220, 220)],
    start=t_hook + 0.7, dur=3.0, fadein=0.15, fadeout=0.15
))

# — C3 (mid section): small brand mark —
overlays.append(txt_clip(
    lines=["ZEENEX"],
    sizes=[52], y_fracs=[0.08], colors=[(255, 255, 255)],
    start=t_c3, dur=c3.duration, fadein=0.2, fadeout=0.2
))

# — C5: "WEAR THE STATEMENT" mid-copy —
overlays.append(bar_clip(y_frac=0.5, bar_h=160, alpha=140,
                         start=t_c5 + 0.3, dur=2.5))
overlays.append(txt_clip(
    lines=["WEAR THE STATEMENT"],
    sizes=[55], y_fracs=[0.50], colors=[(255, 255, 255)],
    start=t_c5 + 0.4, dur=2.4, fadein=0.2, fadeout=0.2
))

# — HERO: bold re-slam of brand + tagline —
overlays.append(bar_clip(y_frac=0.45, bar_h=260, alpha=160,
                         start=t_hero + 0.15, dur=2.7))

overlays.append(txt_clip(
    lines=["ZEENEX"],
    sizes=[175], y_fracs=[0.42], colors=[(255, 255, 255)],
    start=t_hero + 0.18, dur=2.7, fadein=0.07, fadeout=0.15
))

overlays.append(rule_clip(y_frac=0.497, start=t_hero + 0.4, dur=2.3))

overlays.append(txt_clip(
    lines=["SS '25"],
    sizes=[50], y_fracs=[0.53], colors=[(200, 200, 200)],
    start=t_hero + 0.5, dur=2.2, fadein=0.15, fadeout=0.15
))

# — OUTRO: logo card + CTA —
overlays.append(txt_clip(
    lines=["ZEENEX"],
    sizes=[195], y_fracs=[0.40], colors=[(255, 255, 255)],
    start=t_outro + 0.4, dur=3.0, fadein=0.25, fadeout=0.3
))

overlays.append(rule_clip(y_frac=0.512, start=t_outro + 0.7, dur=2.7))

overlays.append(txt_clip(
    lines=["@zeenex.official"],
    sizes=[42], y_fracs=[0.535], colors=[(180, 180, 180)],
    start=t_outro + 0.85, dur=2.5, fadein=0.2, fadeout=0.2
))

overlays.append(txt_clip(
    lines=["SHOP NOW"],
    sizes=[58], y_fracs=[0.88], colors=[(255, 255, 255)],
    start=t_outro + 1.0, dur=2.3, fadein=0.2, fadeout=0.3
))

# Bottom tagline bar
overlays.append(bar_clip(y_frac=0.88, bar_h=110, alpha=200,
                         start=t_outro + 0.9, dur=2.4))

# ── Composite ──────────────────────────────────────────────────────────────────
print("🎞️  Compositing overlays...")
final = CompositeVideoClip([raw_sequence] + overlays, size=(W, H))
final = final.with_duration(total_dur)

# ── Export ─────────────────────────────────────────────────────────────────────
print(f"\n🚀 Rendering to {OUTPUT}...")
print("   (This will take a few minutes — 4K source, 30fps processing)\n")

final.write_videofile(
    OUTPUT,
    fps=FPS,
    codec="libx264",
    audio=False,
    preset="fast",
    ffmpeg_params=["-crf", "18", "-pix_fmt", "yuv420p"],
    logger="bar"
)

print(f"\n✅ Done! Saved to: {OUTPUT}")
print(f"   Duration: {total_dur:.1f}s | Resolution: {W}x{H} | FPS: {FPS}")
