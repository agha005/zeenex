#!/usr/bin/env python3
"""Zeenex Pro Reel — 1080x1920 HD, Full Color, Pro SFX, Engaging"""

from moviepy import (VideoFileClip, CompositeVideoClip, ImageClip, VideoClip,
                     concatenate_videoclips, ColorClip, AudioFileClip,
                     CompositeAudioClip, ImageSequenceClip)
from moviepy.video.fx import FadeIn, FadeOut
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import os, wave

FOLDER = "/home/anonymus_beta/selected_videos/selected vids/"
OUTPUT = "/home/anonymus_beta/zeenex_pro.mp4"
W, H   = 1080, 1920
FPS    = 30
SR     = 44100

FONT_HEAVY = "/usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf"
FONT_BOLD  = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Brand palette
WHITE   = (255, 255, 255)
GOLD    = (212, 175, 55)
CREAM   = (245, 235, 210)
BLACK   = (0,   0,   0)
RED     = (220, 30,  30)

# ─────────────────────────────────────────────────────────────────────────────
# PROFESSIONAL SOUND FX
# ─────────────────────────────────────────────────────────────────────────────
def _wav(path, sig):
    sig = np.clip(sig, -1, 1)
    with wave.open(path, 'w') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((sig * 32767).astype(np.int16).tobytes())

def sfx_khachak(path):
    """Sharp camera-shutter snap — the 'khachak' hit."""
    n = int(0.10 * SR); t = np.linspace(0, 0.10, n)
    click = np.random.uniform(-1, 1, n) * np.exp(-90 * t)
    ring  = 0.50 * np.sin(2 * np.pi * 3800 * t) * np.exp(-38 * t)
    body  = 0.45 * np.sin(2 * np.pi * 1100 * t) * np.exp(-55 * t)
    tail  = 0.15 * np.sin(2 * np.pi * 7000 * t) * np.exp(-80 * t)
    _wav(path, (click * 0.5 + ring + body + tail) * 0.88)

def sfx_cinematic_whoosh(path):
    """Deep sub + rising hi sweep — cinematic transition."""
    n = int(0.22 * SR); t = np.linspace(0, 0.22, n)
    sub_f = 55 + 35 * (t / 0.22)
    sub   = 0.55 * np.sin(2*np.pi * np.cumsum(sub_f)/SR) * np.exp(-6*t)
    hi_f  = 400 + 3500 * (t/0.22)**1.8
    hi    = 0.28 * np.sin(2*np.pi * np.cumsum(hi_f)/SR) * (1 - t/0.22)**1.5
    noise = 0.18 * np.random.uniform(-1,1,n) * (1 - t/0.22)**2
    _wav(path, (sub + hi + noise) * 0.9)

def sfx_sub_hit(path):
    """Low-end cinematic boom for hero shots."""
    n = int(0.30 * SR); t = np.linspace(0, 0.30, n)
    freq = 80 * np.exp(-12 * t)
    phase = 2*np.pi * np.cumsum(freq)/SR
    tone  = 0.7 * np.sin(phase) * np.exp(-8 * t)
    punch = 0.4 * np.random.uniform(-1,1,n) * np.exp(-30*t)
    _wav(path, (tone + punch) * 0.92)

def sfx_riser(path):
    """Tension riser building into the outro logo card."""
    n = int(0.60 * SR); t = np.linspace(0, 0.60, n)
    freq = 90 + 500 * (t/0.60)**2.2
    phase = 2*np.pi * np.cumsum(freq)/SR
    tone  = 0.4 * np.sin(phase) * (t/0.60)**0.6
    noise = 0.18 * np.random.uniform(-1,1,n) * (t/0.60)**0.5
    # harmonic layer
    phase2 = 2*np.pi * np.cumsum(freq*2)/SR
    h2 = 0.15 * np.sin(phase2) * (t/0.60)
    _wav(path, (tone + noise + h2) * 0.88)

def sfx_deep_swipe(path):
    """Smooth bass swipe for mid-section cuts."""
    n = int(0.16 * SR); t = np.linspace(0, 0.16, n)
    freq = 250 + 1200 * (t/0.16)
    phase = 2*np.pi * np.cumsum(freq)/SR
    tone  = 0.35 * np.sin(phase) * (1 - t/0.16)**1.2
    noise = 0.22 * np.random.uniform(-1,1,n) * (1 - t/0.16)**2
    _wav(path, (tone + noise) * 0.85)

# ─────────────────────────────────────────────────────────────────────────────
# COLOR GRADE — Full vivid color, no grain, clean & sharp
# ─────────────────────────────────────────────────────────────────────────────
_vig = None
def _vignette(h, w):
    global _vig
    if _vig is None or _vig.shape[:2] != (h, w):
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
        dist = np.sqrt(((xs-w/2)/(w/2))**2 + ((ys-h/2)/(h/2))**2)
        _vig = np.clip(1 - 0.28 * dist**2, 0.32, 1.0)
    return _vig

def grade(frame):
    img = Image.fromarray(frame)
    img = ImageEnhance.Color(img).enhance(1.55)       # vivid product colors
    img = ImageEnhance.Contrast(img).enhance(1.28)    # punchy contrast
    img = ImageEnhance.Brightness(img).enhance(1.04)
    img = ImageEnhance.Sharpness(img).enhance(1.6)    # crisp, no grain
    img = img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=80, threshold=2))
    arr = np.array(img, dtype=np.float32)
    arr *= _vignette(frame.shape[0], frame.shape[1])[:, :, np.newaxis]
    return np.clip(arr, 0, 255).astype(np.uint8)

def load(filename, start=0, dur=None, zoom=1.0):
    path = os.path.join(FOLDER, filename)
    print(f"  {filename} [{start}s +{dur}s]")
    clip = VideoFileClip(path)
    end  = min((start + dur) if dur else clip.duration, clip.duration)
    clip = clip.subclipped(start, end).resized((W, H))
    if zoom > 1.0:
        zh, zw = int(H/zoom), int(W/zoom)
        def zoom_grade(frame):
            h, w = frame.shape[:2]
            y0, x0 = (h-zh)//2, (w-zw)//2
            cropped = frame[y0:y0+zh, x0:x0+zw]
            zoomed = np.array(Image.fromarray(cropped).resize((W, H), Image.LANCZOS))
            return grade(zoomed)
        return clip.image_transform(zoom_grade)
    return clip.image_transform(grade)

def flash(dur=0.05):
    return ColorClip((W, H), color=[255,255,255]).with_duration(dur)

# ─────────────────────────────────────────────────────────────────────────────
# FONT
# ─────────────────────────────────────────────────────────────────────────────
def fnt(size):
    try:    return ImageFont.truetype(FONT_HEAVY, size)
    except: return ImageFont.truetype(FONT_BOLD,  size)

# ─────────────────────────────────────────────────────────────────────────────
# TEXT RENDERING
# ─────────────────────────────────────────────────────────────────────────────
def render_text(text, size, color, y_center, alpha=255,
                stroke_col=None, stroke_w=3, spacing=6):
    img = Image.new('RGBA', (W, H), (0,0,0,0))
    d   = ImageDraw.Draw(img)
    f   = fnt(size)
    chars  = list(text)
    bbs    = [d.textbbox((0,0), c, font=f) for c in chars]
    widths = [b[2]-b[0] for b in bbs]
    height = max(b[3]-b[1] for b in bbs)
    total_w = sum(widths) + spacing * (len(chars)-1)
    x = (W - total_w) // 2
    y = y_center - height // 2
    for c, cw in zip(chars, widths):
        # deep shadow
        d.text((x+6, y+6), c, font=f, fill=(0,0,0,120))
        # stroke
        if stroke_col:
            for dx in range(-stroke_w, stroke_w+1):
                for dy in range(-stroke_w, stroke_w+1):
                    if dx==0 and dy==0: continue
                    d.text((x+dx, y+dy), c, font=f, fill=(*stroke_col, 255))
        d.text((x, y), c, font=f, fill=(*color, alpha))
        x += cw + spacing
    return np.array(img)

# ─────────────────────────────────────────────────────────────────────────────
# ANIMATED CLIPS
# ─────────────────────────────────────────────────────────────────────────────
def _bake(frames_list, dur):
    """Turn a list of numpy RGBA frames into an ImageSequenceClip."""
    clip = ImageSequenceClip(frames_list, fps=FPS)
    return clip.with_duration(dur)

def slam_clip(text, size, color, y_frac, start, dur,
              stroke_col=None, slam_dur=0.10):
    """Pre-baked scale-punch slam: 145%→100%."""
    yc = int(H * y_frac)
    n  = max(1, int(dur * FPS))
    frames = []
    for i in range(n):
        t = i / FPS
        sc    = max(1.0, 1.45 - 0.45*(t/slam_dur)) if t < slam_dur else 1.0
        alpha = max(0, min(255, int(255*(1-(t-(dur-0.12))/0.12)))) if t > dur-0.12 else 255
        frames.append(render_text(text, int(size*sc), color, yc,
                                  alpha=alpha, stroke_col=stroke_col, stroke_w=4))
    return _bake(frames, dur).with_start(start)

def slide_clip(text, size, color, y_frac, start, dur,
               stroke_col=None, slide_dur=0.20, slide_px=80):
    """Pre-baked slide-up with ease-out cubic."""
    yc = int(H * y_frac)
    n  = max(1, int(dur * FPS))
    frames = []
    for i in range(n):
        t = i / FPS
        if t < slide_dur:
            p = t/slide_dur; ease = 1-(1-p)**3
            yoff = int(slide_px*(1-ease)); alpha = int(255*ease)
        elif t > dur-0.12:
            yoff = 0; alpha = int(255*(1-(t-(dur-0.12))/0.12))
        else:
            yoff = 0; alpha = 255
        frames.append(render_text(text, size, color, yc+yoff,
                                  alpha=max(0,min(255,alpha)), stroke_col=stroke_col))
    return _bake(frames, dur).with_start(start)

def glitch_slam_clip(text, size, color, y_frac, start, dur, stroke_col=None):
    """Pre-baked slam + chromatic-aberration glitch on impact frames."""
    yc       = int(H * y_frac)
    slam_dur = 0.08
    n        = max(1, int(dur * FPS))
    frames   = []
    for i in range(n):
        t  = i / FPS
        sc = max(1.0, 1.5-0.5*(t/slam_dur)) if t < slam_dur else 1.0
        alpha = max(0, min(255, int(255*(1-(t-(dur-0.12))/0.12)))) if t > dur-0.12 else 255
        frame = render_text(text, int(size*sc), color, yc,
                            alpha=alpha, stroke_col=stroke_col, stroke_w=5)
        if t < slam_dur:
            shift = max(1, int(14*(1-t/slam_dur)))
            frame = frame.copy()
            frame[:,:,0] = np.roll(frame[:,:,0], -shift, axis=1)
            frame[:,:,2] = np.roll(frame[:,:,2],  shift, axis=1)
        frames.append(frame)
    return _bake(frames, dur).with_start(start)

# ─────────────────────────────────────────────────────────────────────────────
# STATIC OVERLAYS
# ─────────────────────────────────────────────────────────────────────────────
def static_txt(text, size, color, y_frac, start, dur,
               stroke_col=None, fi=0.12, fo=0.10):
    arr = render_text(text, size, color, int(H*y_frac), stroke_col=stroke_col)
    return (ImageClip(arr).with_duration(dur).with_start(start)
            .with_effects([FadeIn(fi), FadeOut(fo)]))

def gold_rule(y_frac, start, dur, w_frac=0.50, thickness=4):
    img = Image.new('RGBA', (W,H), (0,0,0,0))
    lw  = int(W*w_frac); x0=(W-lw)//2; y=int(H*y_frac)
    ImageDraw.Draw(img).rectangle([x0,y,x0+lw,y+thickness], fill=(*GOLD,220))
    return (ImageClip(np.array(img)).with_duration(dur).with_start(start)
            .with_effects([FadeIn(0.15), FadeOut(0.10)]))

def grad_bar(y_frac, bar_h, start, dur, alpha_max=210):
    img = Image.new('RGBA', (W,H), (0,0,0,0))
    y0  = int(H*y_frac) - bar_h//2
    bar = Image.new('RGBA', (W,bar_h), (0,0,0,0))
    for row in range(bar_h):
        t = row/bar_h
        a = int(alpha_max * (1 - abs(2*t-1)**2))
        ImageDraw.Draw(bar).line([(0,row),(W,row)], fill=(0,0,0,a))
    img.paste(bar, (0, max(0,y0)))
    return (ImageClip(np.array(img)).with_duration(dur).with_start(start)
            .with_effects([FadeIn(0.08)]))

def corner_tag(text, start, dur, corner='TR', bg=RED):
    img = Image.new('RGBA', (W,H), (0,0,0,0))
    d   = ImageDraw.Draw(img)
    f   = fnt(36)
    bb  = d.textbbox((0,0), text, font=f)
    tw,th = bb[2]-bb[0], bb[3]-bb[1]
    pad = 18
    if corner=='TR': rx0=W-tw-pad*2-30; ry0=60
    else:            rx0=30;            ry0=60
    d.rounded_rectangle([rx0,ry0,rx0+tw+pad*2,ry0+th+pad], radius=6,
                         fill=(*bg, 235))
    d.text((rx0+pad, ry0+pad//2), text, font=f, fill=(255,255,255,255))
    return (ImageClip(np.array(img)).with_duration(dur).with_start(start)
            .with_effects([FadeIn(0.10), FadeOut(0.15)]))

def bottom_cta_bar(text, y_frac, start, dur):
    """Bold CTA bar at the bottom — draws attention for mobile scroll."""
    img = Image.new('RGBA', (W,H), (0,0,0,0))
    d   = ImageDraw.Draw(img)
    f   = fnt(52)
    bar_h = 110
    y0  = int(H*y_frac) - bar_h//2
    # gold gradient bar
    bar = Image.new('RGBA', (W, bar_h), (0,0,0,0))
    for col in range(W):
        t = col/W
        g = int(GOLD[1] * 0.6 + GOLD[1] * 0.4 * t)
        r = int(GOLD[0] * 0.8 + 30*t)
        ImageDraw.Draw(bar).line([(col,0),(col,bar_h)], fill=(r,g,GOLD[2],230))
    img.paste(bar, (0, max(0,y0)))
    bb = d.textbbox((0,0), text, font=f)
    tw,th = bb[2]-bb[0], bb[3]-bb[1]
    d.text(((W-tw)//2+3, y0+(bar_h-th)//2+3), text, font=f, fill=(0,0,0,130))
    d.text(((W-tw)//2,   y0+(bar_h-th)//2),   text, font=f, fill=(0,0,0,255))
    return (ImageClip(np.array(img)).with_duration(dur).with_start(start)
            .with_effects([FadeIn(0.12), FadeOut(0.15)]))

# ─────────────────────────────────────────────────────────────────────────────
# LOAD CLIPS
# ─────────────────────────────────────────────────────────────────────────────
print("\n ZEENEX PRO REEL — 1080x1920 HD\n")
print(" Generating pro SFX...")
SFX = "/tmp/zeenex_sfx2"
os.makedirs(SFX, exist_ok=True)
sfx_khachak(f"{SFX}/khachak.wav")
sfx_cinematic_whoosh(f"{SFX}/whoosh.wav")
sfx_sub_hit(f"{SFX}/hit.wav")
sfx_riser(f"{SFX}/riser.wav")
sfx_deep_swipe(f"{SFX}/swipe.wav")
print(" SFX ready.\n")

print(" Loading & grading clips...")
hook  = load("20260418_193847.mp4", 0,   4.0)
c2    = load("20260418_194032.mp4", 0,   3.0)
c3    = load("20260418_194747.mp4", 0,   3.0)
c4    = load("20260418_194658.mp4", 0.5, 3.0)
c5    = load("20260418_194822.mp4", 0,   3.0)
c6    = load("20260418_194643.mp4", 0,   3.0)
c7    = load("20260418_194025.mp4", 0,   3.0)
c8    = load("20260418_194018.mp4", 0,   3.0)
hero  = load("20260418_193847.mp4", 4.5, 3.0, zoom=1.18)
outro = ColorClip((W,H), color=BLACK).with_duration(3.5)

F   = 0.05
raw = concatenate_videoclips([
    hook,  flash(), c2,  flash(), c3,  flash(), c4,  flash(),
    c5,    flash(), c6,  flash(), c7,  flash(), c8,  flash(),
    hero,  outro
], method="compose")

total_dur = raw.duration
print(f"   Timeline: {total_dur:.1f}s\n")

# ─────────────────────────────────────────────────────────────────────────────
# TIMELINE OFFSETS
# ─────────────────────────────────────────────────────────────────────────────
t_hook  = 0
t_c2    = t_hook + hook.duration + F
t_c3    = t_c2   + c2.duration   + F
t_c4    = t_c3   + c3.duration   + F
t_c5    = t_c4   + c4.duration   + F
t_c6    = t_c5   + c5.duration   + F
t_c7    = t_c6   + c6.duration   + F
t_c8    = t_c7   + c7.duration   + F
t_hero  = t_c8   + c8.duration   + F
t_outro = t_hero + hero.duration

cuts    = [t_c2, t_c3, t_c4, t_c5, t_c6, t_c7, t_c8, t_hero]

# ─────────────────────────────────────────────────────────────────────────────
# OVERLAYS
# ─────────────────────────────────────────────────────────────────────────────
print(" Building overlays...")
ov = []

# ── HOOK (0–4s): Glitch-slam ZEENEX + "NEW COLLECTION" ────────────────────
ov.append(grad_bar(0.45, 230, t_hook+0.20, 3.6))
ov.append(glitch_slam_clip("ZEENEX", 175, WHITE, 0.42,
                            t_hook+0.25, 3.5, stroke_col=GOLD))
ov.append(gold_rule(0.505, t_hook+0.50, 3.1))
ov.append(slide_clip("NEW COLLECTION", 46, CREAM, 0.535,
                      t_hook+0.55, 3.0))
ov.append(corner_tag("SS '25", t_hook+0.28, 3.4, bg=RED))

# ── C2: "LIMITED EDITION" tag ──────────────────────────────────────────────
ov.append(corner_tag("LIMITED EDITION", t_c2+0.08, c2.duration-0.1))

# ── C3: top brand mark ────────────────────────────────────────────────────
ov.append(slide_clip("ZEENEX", 52, WHITE, 0.07, t_c3, c3.duration))

# ── C4: bottom "CRAFTED FOR IMPACT" ──────────────────────────────────────
ov.append(grad_bar(0.905, 140, t_c4+0.20, 2.6))
ov.append(slam_clip("CRAFTED FOR IMPACT", 46, GOLD, 0.905,
                     t_c4+0.22, 2.5))

# ── C5: center "WEAR THE STATEMENT" ──────────────────────────────────────
ov.append(grad_bar(0.50, 160, t_c5+0.20, 2.6))
ov.append(glitch_slam_clip("WEAR THE STATEMENT", 58, WHITE, 0.50,
                             t_c5+0.22, 2.5))

# ── C6: "SHOP THE LOOK" CTA bar ───────────────────────────────────────────
ov.append(bottom_cta_bar("SHOP THE LOOK →", 0.92, t_c6+0.20, 2.5))

# ── C7: brand handle bottom ───────────────────────────────────────────────
ov.append(grad_bar(0.915, 130, t_c7+0.18, 2.5))
ov.append(slide_clip("@zeenex.official", 42, GOLD, 0.915,
                      t_c7+0.22, 2.3))

# ── C8: "FEEL THE DIFFERENCE" ─────────────────────────────────────────────
ov.append(grad_bar(0.50, 160, t_c8+0.20, 2.6))
ov.append(slam_clip("FEEL THE DIFFERENCE", 50, WHITE, 0.50,
                     t_c8+0.22, 2.4))

# ── HERO (zoom punch re-slam) ─────────────────────────────────────────────
ov.append(grad_bar(0.44, 240, t_hero+0.12, 2.8))
ov.append(glitch_slam_clip("ZEENEX", 175, WHITE, 0.41,
                             t_hero+0.15, 2.8, stroke_col=GOLD))
ov.append(gold_rule(0.495, t_hero+0.38, 2.4))
ov.append(slide_clip("SS '25 COLLECTION", 46, CREAM, 0.527,
                      t_hero+0.42, 2.2))

# ── OUTRO: logo card + CTA ────────────────────────────────────────────────
ov.append(glitch_slam_clip("ZEENEX", 195, WHITE, 0.375,
                             t_outro+0.35, 3.0, stroke_col=GOLD))
ov.append(gold_rule(0.508, t_outro+0.62, 2.7))
ov.append(slide_clip("@zeenex.official", 44, GOLD, 0.537,
                      t_outro+0.72, 2.5))
ov.append(bottom_cta_bar("SHOP NOW  zeenex.official", 0.88,
                          t_outro+0.90, 2.3))

# ─────────────────────────────────────────────────────────────────────────────
# PROFESSIONAL SFX TRACK
# ─────────────────────────────────────────────────────────────────────────────
print(" Building SFX audio track...")
audio = []

# Khachak snap on EVERY cut
for t in cuts:
    audio.append(AudioFileClip(f"{SFX}/khachak.wav").with_start(max(0, t-0.02)))

# Cinematic whoosh on first 4 cuts (hook → c5)
for t in cuts[:4]:
    audio.append(AudioFileClip(f"{SFX}/whoosh.wav").with_start(max(0, t-0.04)))

# Deep swipe on mid cuts (c5→c8)
for t in cuts[4:]:
    audio.append(AudioFileClip(f"{SFX}/swipe.wav").with_start(max(0, t-0.03)))

# Sub boom on hero slam
audio.append(AudioFileClip(f"{SFX}/hit.wav").with_start(t_hero+0.15))

# Riser into outro logo
audio.append(AudioFileClip(f"{SFX}/riser.wav").with_start(t_outro+0.28))

# Khachak on outro brand slam
audio.append(AudioFileClip(f"{SFX}/khachak.wav").with_start(t_outro+0.35))

sfx_track = CompositeAudioClip(audio)

# ─────────────────────────────────────────────────────────────────────────────
# COMPOSITE + RENDER
# ─────────────────────────────────────────────────────────────────────────────
print(" Compositing final reel...")
final = (CompositeVideoClip([raw] + ov, size=(W,H))
         .with_duration(total_dur)
         .with_audio(sfx_track))

print(f"\n Rendering → {OUTPUT}")
print(f"   {W}x{H} | {FPS}fps | ~{total_dur:.0f}s\n")

final.write_videofile(
    OUTPUT,
    fps=FPS,
    codec="libx264",
    audio_codec="aac",
    audio_bitrate="192k",
    preset="fast",
    ffmpeg_params=["-crf", "16", "-pix_fmt", "yuv420p",
                   "-profile:v", "high", "-level", "4.2"],
    logger="bar"
)

print(f"\n DONE — {OUTPUT}")
print(f"   {total_dur:.1f}s | {W}x{H} | {FPS}fps | Pro SFX | No grain | Instagram/TikTok/Facebook ready")
