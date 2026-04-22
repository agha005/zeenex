#!/usr/bin/env python3
"""Zeenex Draft Reel — fast low-res preview"""

from moviepy import (VideoFileClip, CompositeVideoClip, ImageClip,
                     concatenate_videoclips, ColorClip)
from moviepy.video.fx import FadeIn, FadeOut
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import os

FOLDER = "/home/anonymus_beta/selected_videos/selected vids/"
OUTPUT = "/home/anonymus_beta/zeenex_draft.mp4"
W, H   = 540, 960
FPS    = 24
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def grade(frame):
    img = Image.fromarray(frame).convert('L').convert('RGB')
    img = ImageEnhance.Contrast(img).enhance(1.5)
    return np.array(img)

def font(size):
    return ImageFont.truetype(FONT_BOLD, size)

def text_img(lines, sizes, y_fracs, colors):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for text, size, y_f, color in zip(lines, sizes, y_fracs, colors):
        f = font(size)
        bb = d.textbbox((0, 0), text, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x = (W - tw) // 2
        y = int(H * y_f) - th // 2
        d.text((x + 3, y + 3), text, font=f, fill=(0, 0, 0, 160))
        d.text((x, y), text, font=f, fill=(*color, 255))
    return np.array(img)

def txt_clip(lines, sizes, y_fracs, colors, start, dur, fi=0.15, fo=0.15):
    arr = text_img(lines, sizes, y_fracs, colors)
    return (ImageClip(arr).with_duration(dur).with_start(start)
            .with_effects([FadeIn(fi), FadeOut(fo)]))

def rule_clip(y_frac, start, dur):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lw = int(W * 0.55)
    x0 = (W - lw) // 2
    y  = int(H * y_frac)
    ImageDraw.Draw(img).rectangle([x0, y, x0 + lw, y + 2], fill=(255, 255, 255, 220))
    return (ImageClip(np.array(img)).with_duration(dur).with_start(start)
            .with_effects([FadeIn(0.2), FadeOut(0.1)]))

def bar_clip(y_frac, bar_h, alpha, start, dur):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    y = int(H * y_frac) - bar_h // 2
    img.paste(Image.new('RGBA', (W, bar_h), (0, 0, 0, alpha)), (0, y))
    return (ImageClip(np.array(img)).with_duration(dur).with_start(start)
            .with_effects([FadeIn(0.1)]))

def load(filename, start=0, dur=None):
    path = os.path.join(FOLDER, filename)
    print(f"  Loading {filename}...")
    clip = VideoFileClip(path)
    end  = min((start + dur) if dur else clip.duration, clip.duration)
    clip = clip.subclipped(start, end).resized((W, H))
    clip = clip.image_transform(grade)
    return clip

def flash(dur=0.06):
    return ColorClip((W, H), color=[255, 255, 255]).with_duration(dur)

print("\n ZEENEX DRAFT REEL — Loading clips...\n")

hook  = load("20260418_193847.mp4", 0,   4.0)
c2    = load("20260418_194032.mp4", 0,   3.0)
c3    = load("20260418_194747.mp4", 0,   3.0)
c4    = load("20260418_194658.mp4", 0.5, 3.0)
c5    = load("20260418_194822.mp4", 0,   3.0)
c6    = load("20260418_194643.mp4", 0,   3.0)
c7    = load("20260418_194025.mp4", 0,   3.0)
c8    = load("20260418_194018.mp4", 0,   3.0)
hero  = load("20260418_193847.mp4", 4.5, 3.0)
outro_bg = ColorClip((W, H), color=[0, 0, 0]).with_duration(3.5)

F = 0.06
raw = concatenate_videoclips([
    hook, flash(), c2, flash(), c3, flash(), c4, flash(), c5,
    flash(), c6, flash(), c7, flash(), c8, flash(), hero, outro_bg
], method="compose")

total_dur = raw.duration
print(f"   Duration: {total_dur:.1f}s")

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

s = 88  # scale factor for text sizes at half resolution

overlays = []

overlays.append(bar_clip(0.46, 120, 150, t_hook + 0.25, 3.5))
overlays.append(txt_clip(["ZEENEX"], [s], [0.43], [(255,255,255)], t_hook+0.3, 3.4, 0.08, 0.15))
overlays.append(rule_clip(0.505, t_hook+0.55, 3.0))
overlays.append(txt_clip(["NEW COLLECTION"], [23], [0.535], [(220,220,220)], t_hook+0.7, 3.0))

overlays.append(txt_clip(["ZEENEX"], [26], [0.08], [(255,255,255)], t_c3, c3.duration, 0.2, 0.2))

overlays.append(bar_clip(0.5, 80, 140, t_c5+0.3, 2.5))
overlays.append(txt_clip(["WEAR THE STATEMENT"], [28], [0.50], [(255,255,255)], t_c5+0.4, 2.4))

overlays.append(bar_clip(0.45, 130, 160, t_hero+0.15, 2.7))
overlays.append(txt_clip(["ZEENEX"], [s], [0.42], [(255,255,255)], t_hero+0.18, 2.7, 0.07, 0.15))
overlays.append(rule_clip(0.497, t_hero+0.4, 2.3))
overlays.append(txt_clip(["SS '25"], [25], [0.53], [(200,200,200)], t_hero+0.5, 2.2))

overlays.append(txt_clip(["ZEENEX"], [98], [0.40], [(255,255,255)], t_outro+0.4, 3.0, 0.25, 0.3))
overlays.append(rule_clip(0.512, t_outro+0.7, 2.7))
overlays.append(txt_clip(["@zeenex.official"], [21], [0.535], [(180,180,180)], t_outro+0.85, 2.5))
overlays.append(bar_clip(0.88, 55, 200, t_outro+0.9, 2.4))
overlays.append(txt_clip(["SHOP NOW"], [29], [0.88], [(255,255,255)], t_outro+1.0, 2.3))

print(" Compositing...")
final = CompositeVideoClip([raw] + overlays, size=(W, H)).with_duration(total_dur)

print(f"\n Rendering to {OUTPUT}...\n")
final.write_videofile(
    OUTPUT, fps=FPS, codec="libx264", audio=False,
    preset="ultrafast",
    ffmpeg_params=["-crf", "28", "-pix_fmt", "yuv420p"],
    logger="bar"
)
print(f"\n Done! {OUTPUT}")
