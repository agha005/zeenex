#!/usr/bin/env python3
"""Zeenex Enhanced Reel — Full Color, Animated Text, Sound FX"""

from moviepy import (VideoFileClip, CompositeVideoClip, ImageClip, VideoClip,
                     concatenate_videoclips, ColorClip, AudioFileClip,
                     CompositeAudioClip)
from moviepy.video.fx import FadeIn, FadeOut
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import os, wave, struct, math, random

FOLDER = "/home/anonymus_beta/selected_videos/selected vids/"
OUTPUT = "/home/anonymus_beta/zeenex_enhanced.mp4"
W, H   = 540, 960
FPS    = 24
SR     = 44100  # audio sample rate

FONT  = "/usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# ── Brand Colors ───────────────────────────────────────────────────────────────
WHITE   = (255, 255, 255)
GOLD    = (212, 175, 55)
CREAM   = (245, 235, 210)
BLACK   = (0, 0, 0)
RED_ACC = (220, 30, 30)

# ── Color Grade: Full Color — Boosted Saturation + Contrast + Vignette ────────
_vig = None
def vignette(h, w):
    global _vig
    if _vig is None or _vig.shape[:2] != (h, w):
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
        cx, cy = w/2, h/2
        dist = np.sqrt(((xs-cx)/cx)**2 + ((ys-cy)/cy)**2)
        _vig = np.clip(1 - 0.30 * dist**2, 0.3, 1.0)
    return _vig

def grade(frame):
    img = Image.fromarray(frame)
    img = ImageEnhance.Color(img).enhance(1.45)       # vivid product colors
    img = ImageEnhance.Contrast(img).enhance(1.25)
    img = ImageEnhance.Brightness(img).enhance(1.05)
    img = ImageEnhance.Sharpness(img).enhance(1.3)
    arr = np.array(img, dtype=np.float32)
    arr *= vignette(frame.shape[0], frame.shape[1])[:, :, np.newaxis]
    return np.clip(arr, 0, 255).astype(np.uint8)

def load(filename, start=0, dur=None):
    path = os.path.join(FOLDER, filename)
    print(f"  Loading {filename}...")
    clip = VideoFileClip(path)
    end  = min((start + dur) if dur else clip.duration, clip.duration)
    return clip.subclipped(start, end).resized((W, H)).image_transform(grade)

def flash(dur=0.06):
    return ColorClip((W, H), color=[255, 255, 255]).with_duration(dur)

# ── Sound FX Generator ─────────────────────────────────────────────────────────
def _write_wav(path, samples, sr=SR):
    samples = np.clip(samples, -1, 1)
    ints = (samples * 32767).astype(np.int16)
    with wave.open(path, 'w') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr)
        f.writeframes(ints.tobytes())

def make_whoosh(path, dur=0.18):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    freq = 300 + 2200 * (t / dur)                       # sweep up
    phase = 2 * np.pi * np.cumsum(freq) / SR
    tone = 0.35 * np.sin(phase)
    noise = 0.20 * np.random.uniform(-1, 1, n)
    env = np.linspace(1, 0, n) ** 1.5
    _write_wav(path, (tone + noise) * env)

def make_impact(path, dur=0.12):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    freq = 120 * np.exp(-20 * t)                        # pitch drop
    phase = 2 * np.pi * np.cumsum(freq) / SR
    tone = 0.6 * np.sin(phase)
    noise = 0.3 * np.random.uniform(-1, 1, n)
    env = np.exp(-25 * t)
    _write_wav(path, (tone + noise) * env)

def make_riser(path, dur=0.5):
    n = int(dur * SR)
    t = np.linspace(0, dur, n)
    freq = 80 + 400 * (t / dur) ** 2
    phase = 2 * np.pi * np.cumsum(freq) / SR
    tone = 0.4 * np.sin(phase)
    noise = 0.15 * np.random.uniform(-1, 1, n)
    env = (t / dur) ** 0.5
    _write_wav(path, (tone + noise) * env)

print("\n ZEENEX ENHANCED REEL\n")
print(" Generating sound FX...")
os.makedirs("/tmp/zeenex_sfx", exist_ok=True)
whoosh_path = "/tmp/zeenex_sfx/whoosh.wav"
impact_path = "/tmp/zeenex_sfx/impact.wav"
riser_path  = "/tmp/zeenex_sfx/riser.wav"
make_whoosh(whoosh_path)
make_impact(impact_path)
make_riser(riser_path)

# ── Font helpers ───────────────────────────────────────────────────────────────
def font(size, bold=True):
    try:
        return ImageFont.truetype(FONT, size)
    except:
        return ImageFont.truetype(FONT_B, size)

# ── Animated Text (slide-in from bottom) ──────────────────────────────────────
def make_text_frame(text, size, color, y_center, alpha=255,
                    stroke_color=None, stroke_w=2, letter_spacing=4):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(size)

    # manual letter spacing
    chars = list(text)
    widths = [d.textbbox((0,0), c, font=f)[2] - d.textbbox((0,0), c, font=f)[0] for c in chars]
    total_w = sum(widths) + letter_spacing * (len(chars) - 1)
    bb = d.textbbox((0,0), text, font=f)
    th = bb[3] - bb[1]

    x = (W - total_w) // 2
    y = y_center - th // 2

    for c, cw in zip(chars, widths):
        # shadow
        d.text((x+4, y+4), c, font=f, fill=(0, 0, 0, 140))
        # stroke
        if stroke_color:
            for dx in [-stroke_w, stroke_w]:
                for dy in [-stroke_w, stroke_w]:
                    d.text((x+dx, y+dy), c, font=f, fill=(*stroke_color, 255))
        d.text((x, y), c, font=f, fill=(*color, alpha))
        x += cw + letter_spacing

    return np.array(img)

def slide_txt_clip(text, size, color, y_frac, start, dur,
                   slide_dur=0.18, stroke_color=None, stroke_w=2):
    """Slides up from below into position, fades out at end."""
    y_target = int(H * y_frac)
    slide_px  = 60  # pixels to slide

    def make_frame(t):
        if t < slide_dur:
            progress = t / slide_dur
            ease = 1 - (1 - progress) ** 3      # ease-out cubic
            y_off = int(slide_px * (1 - ease))
            alpha = int(255 * ease)
        elif t > dur - 0.15:
            fade_p = (t - (dur - 0.15)) / 0.15
            y_off  = 0
            alpha  = int(255 * (1 - fade_p))
        else:
            y_off = 0
            alpha = 255

        frame = make_text_frame(text, size, color, y_target + y_off,
                                alpha=alpha, stroke_color=stroke_color,
                                stroke_w=stroke_w)
        return frame

    clip = VideoClip(make_frame, duration=dur)
    clip.size = (W, H)
    return clip.with_start(start)

def scale_punch_txt_clip(text, size, color, y_frac, start, dur, stroke_color=None):
    """Scales from 130% down to 100% (slam effect)."""
    y_target = int(H * y_frac)
    slam_dur = 0.12

    def make_frame(t):
        if t < slam_dur:
            progress = t / slam_dur
            scale = 1.3 - 0.3 * progress
        else:
            scale = 1.0

        if t > dur - 0.15:
            fade_p = (t - (dur - 0.15)) / 0.15
            alpha = int(255 * (1 - fade_p))
        else:
            alpha = 255

        s = int(size * scale)
        return make_text_frame(text, s, color, y_target,
                               alpha=alpha, stroke_color=stroke_color, stroke_w=3)

    clip = VideoClip(make_frame, duration=dur)
    clip.size = (W, H)
    return clip.with_start(start)

# ── Decorative gold rule ───────────────────────────────────────────────────────
def rule_clip(y_frac, start, dur, color=GOLD, thickness=3, width_frac=0.5):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lw = int(W * width_frac)
    x0 = (W - lw) // 2
    y  = int(H * y_frac)
    ImageDraw.Draw(img).rectangle([x0, y, x0+lw, y+thickness], fill=(*color, 220))
    return (ImageClip(np.array(img)).with_duration(dur).with_start(start)
            .with_effects([FadeIn(0.15), FadeOut(0.1)]))

# ── Gradient black bar ─────────────────────────────────────────────────────────
def bar_clip(y_frac, bar_h, start, dur):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    y0 = int(H * y_frac) - bar_h // 2
    # gradient from transparent to solid to transparent
    bar = Image.new('RGBA', (W, bar_h), (0, 0, 0, 0))
    for row in range(bar_h):
        t = row / bar_h
        if t < 0.25:
            a = int(200 * (t / 0.25))
        elif t < 0.75:
            a = 200
        else:
            a = int(200 * (1 - (t - 0.75) / 0.25))
        for col in range(W):
            bar.putpixel((col, row), (0, 0, 0, a))
    img.paste(bar, (0, max(0, y0)))
    return (ImageClip(np.array(img)).with_duration(dur).with_start(start)
            .with_effects([FadeIn(0.08)]))

# ── Red accent flash (corner tag) ─────────────────────────────────────────────
def tag_clip(text, start, dur):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(18)
    bb = d.textbbox((0,0), text, font=f)
    tw, th = bb[2]-bb[0], bb[3]-bb[1]
    pad = 10
    rx0, ry0 = W - tw - pad*2 - 20, 30
    d.rectangle([rx0, ry0, rx0+tw+pad*2, ry0+th+pad], fill=(*RED_ACC, 230))
    d.text((rx0+pad, ry0+pad//2), text, font=f, fill=(255,255,255,255))
    return (ImageClip(np.array(img)).with_duration(dur).with_start(start)
            .with_effects([FadeIn(0.1), FadeOut(0.15)]))

# ── Load clips ─────────────────────────────────────────────────────────────────
print(" Loading video clips...")
hook     = load("20260418_193847.mp4", 0,   4.0)
c2       = load("20260418_194032.mp4", 0,   3.0)
c3       = load("20260418_194747.mp4", 0,   3.0)
c4       = load("20260418_194658.mp4", 0.5, 3.0)
c5       = load("20260418_194822.mp4", 0,   3.0)
c6       = load("20260418_194643.mp4", 0,   3.0)
c7       = load("20260418_194025.mp4", 0,   3.0)
c8       = load("20260418_194018.mp4", 0,   3.0)
hero     = load("20260418_193847.mp4", 4.5, 3.0)
outro_bg = ColorClip((W, H), color=BLACK).with_duration(3.5)

F = 0.06
raw = concatenate_videoclips([
    hook, flash(), c2, flash(), c3, flash(), c4, flash(), c5,
    flash(), c6, flash(), c7, flash(), c8, flash(), hero, outro_bg
], method="compose")

total_dur = raw.duration
print(f"   Duration: {total_dur:.1f}s")

# ── Timeline offsets ───────────────────────────────────────────────────────────
t_hook  = 0
t_c2    = t_hook + hook.duration + F
t_c3    = t_c2   + c2.duration   + F
t_c4    = t_c3   + c3.duration   + F
t_c5    = t_c4   + c4.duration   + F
t_c6    = t_c5   + c5.duration   + F
t_c7    = t_c6   + c6.duration   + F
t_c8    = t_c7   + c7.duration   + F
t_hero  = t_c8   + c8.duration   + F
t_outro = t_hero + hero.duration + F

cuts = [t_c2, t_c3, t_c4, t_c5, t_c6, t_c7, t_c8, t_hero]

print(" Building overlays...")
overlays = []

# — HOOK: ZEENEX slam + "NEW COLLECTION" + gold rule —
overlays.append(bar_clip(0.46, 110, t_hook+0.2, 3.5))
overlays.append(scale_punch_txt_clip(
    "ZEENEX", 86, WHITE, 0.43, t_hook+0.28, 3.4, stroke_color=GOLD))
overlays.append(rule_clip(0.505, t_hook+0.5, 3.0))
overlays.append(slide_txt_clip(
    "NEW COLLECTION", 22, CREAM, 0.535, t_hook+0.55, 2.9))
overlays.append(tag_clip("SS '25", t_hook+0.3, 3.3))

# — C2: "LIMITED DROP" tag —
overlays.append(tag_clip("LIMITED DROP", t_c2, c2.duration))

# — C3: small brand mark top —
overlays.append(slide_txt_clip("ZEENEX", 24, WHITE, 0.07, t_c3, c3.duration))

# — C4: "CRAFTED FOR IMPACT" —
overlays.append(bar_clip(0.89, 70, t_c4+0.2, 2.6))
overlays.append(slide_txt_clip("CRAFTED FOR IMPACT", 22, GOLD, 0.89, t_c4+0.25, 2.5))

# — C5: "WEAR THE STATEMENT" center —
overlays.append(bar_clip(0.50, 80, t_c5+0.25, 2.5))
overlays.append(scale_punch_txt_clip(
    "WEAR THE STATEMENT", 27, WHITE, 0.50, t_c5+0.3, 2.4))

# — C6: product tag —
overlays.append(tag_clip("SHOP NOW", t_c6, c6.duration))

# — C7: brand mark bottom —
overlays.append(bar_clip(0.91, 65, t_c7+0.2, 2.5))
overlays.append(slide_txt_clip("@zeenex.official", 20, GOLD, 0.91, t_c7+0.25, 2.4))

# — C8: "FEEL THE DIFFERENCE" —
overlays.append(bar_clip(0.50, 80, t_c8+0.2, 2.5))
overlays.append(slide_txt_clip("FEEL THE DIFFERENCE", 24, WHITE, 0.50, t_c8+0.25, 2.4))

# — HERO: big re-slam —
overlays.append(bar_clip(0.44, 120, t_hero+0.12, 2.7))
overlays.append(scale_punch_txt_clip(
    "ZEENEX", 86, WHITE, 0.41, t_hero+0.15, 2.7, stroke_color=GOLD))
overlays.append(rule_clip(0.495, t_hero+0.35, 2.3, color=GOLD))
overlays.append(slide_txt_clip("SS '25 COLLECTION", 22, CREAM, 0.525, t_hero+0.4, 2.2))

# — OUTRO: full logo card —
overlays.append(scale_punch_txt_clip(
    "ZEENEX", 94, WHITE, 0.38, t_outro+0.35, 3.0, stroke_color=GOLD))
overlays.append(rule_clip(0.508, t_outro+0.6, 2.7, color=GOLD, thickness=2))
overlays.append(slide_txt_clip("@zeenex.official", 21, GOLD, 0.535, t_outro+0.75, 2.5))
overlays.append(bar_clip(0.875, 65, t_outro+0.85, 2.4))
overlays.append(scale_punch_txt_clip("SHOP NOW →", 29, WHITE, 0.875, t_outro+0.9, 2.3))

# ── Sound FX Track ─────────────────────────────────────────────────────────────
print(" Building audio FX track...")
audio_clips = []

# whoosh on every cut
for cut_t in cuts:
    ac = AudioFileClip(whoosh_path).with_start(max(0, cut_t - 0.04))
    audio_clips.append(ac)

# impact on hero slam
audio_clips.append(AudioFileClip(impact_path).with_start(t_hero + 0.15))

# riser into outro
audio_clips.append(AudioFileClip(riser_path).with_start(t_outro + 0.3))

sfx_track = CompositeAudioClip(audio_clips)

# ── Composite ──────────────────────────────────────────────────────────────────
print(" Compositing...")
final = CompositeVideoClip([raw] + overlays, size=(W, H)).with_duration(total_dur)
final = final.with_audio(sfx_track)

# ── Render ─────────────────────────────────────────────────────────────────────
print(f"\n Rendering → {OUTPUT}\n")
final.write_videofile(
    OUTPUT, fps=FPS, codec="libx264",
    audio_codec="aac",
    preset="fast",
    ffmpeg_params=["-crf", "23", "-pix_fmt", "yuv420p"],
    logger="bar"
)
print(f"\n Done! {OUTPUT}")
print(f"   {total_dur:.1f}s | {W}x{H} | {FPS}fps | Full Color + SFX")
