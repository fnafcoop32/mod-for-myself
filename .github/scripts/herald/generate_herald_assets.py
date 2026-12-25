from pathlib import Path
import math, shutil, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import imageio_ffmpeg

root = Path('mdk/src/main/resources/assets/riftlord')
tex_dir = root / 'textures/entity/herald'
snd_dir = root / 'sounds/herald'
tex_dir.mkdir(parents=True, exist_ok=True)
snd_dir.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(42)

# 256x256 UV atlas: four-by-four material tiles aligned with the model's texOffs.
base = Image.new('RGBA', (256, 256), (7, 5, 11, 255))
emissive = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
materials = {
    1: ((18, 12, 20), (67, 16, 31), (135, 25, 49)),
    2: ((13, 9, 15), (78, 13, 28), (194, 31, 57)),
    3: ((24, 19, 25), (82, 25, 39), (120, 35, 54)),
    4: ((19, 13, 19), (54, 16, 28), (112, 30, 48)),
    5: ((33, 18, 23), (111, 32, 45), (183, 70, 61)),
    6: ((10, 8, 14), (47, 13, 28), (95, 17, 40)),
    7: ((16, 7, 14), (61, 10, 30), (124, 19, 48)),
    8: ((12, 7, 13), (43, 9, 26), (92, 15, 42)),
    12: ((14, 8, 15), (101, 15, 34), (255, 43, 75)),
    13: ((11, 7, 13), (116, 17, 35), (255, 55, 74)),
    14: ((28, 12, 18), (130, 26, 40), (255, 95, 89)),
    15: ((10, 7, 13), (92, 17, 35), (230, 34, 69)),
}
for mat, (dark, mid, light) in materials.items():
    x0, y0 = (mat % 4) * 64, (mat // 4) * 64
    tile = Image.new('RGBA', (64, 64), (*dark, 255))
    pix = np.array(tile).astype(np.int16)
    noise = rng.normal(0, 3.0, (64, 64, 1))
    yy, xx = np.mgrid[0:64, 0:64]
    vignette = (1 - 0.22 * np.abs(xx - 31.5) / 32 - 0.18 * np.abs(yy - 31.5) / 32)[..., None]
    mid_arr = np.array(mid)[None, None, :]
    pix[:, :, :3] = np.clip(np.array(dark)[None, None, :] * (1-vignette) + mid_arr * vignette + noise, 0, 255)
    tile = Image.fromarray(pix.astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(tile)
    d.rectangle((3, 3, 60, 60), outline=(*mid, 255), width=2)
    d.line((6, 8, 57, 8), fill=(*light, 170), width=1)
    d.line((7, 56, 57, 56), fill=(*dark, 255), width=2)
    d.polygon([(32, 11), (46, 22), (40, 43), (32, 53), (24, 43), (18, 22)], outline=(*mid, 240))
    for k in range(4):
        y = 17 + k * 11
        d.line((10, y, 19, y + 3, 25, y + 3), fill=(*light, 190), width=1)
        d.line((39, y + 3, 45, y + 3, 54, y), fill=(*light, 190), width=1)
    d.ellipse((29, 28, 35, 34), fill=(*light, 255), outline=(*mid, 255))
    d.point((11, 11), fill=(*light, 255)); d.point((52, 11), fill=(*light, 255))
    base.alpha_composite(tile, (x0, y0))
    if mat in (2, 5, 12, 13, 14, 15):
        gd = ImageDraw.Draw(emissive)
        col = (255, 35 if mat not in (14, 15) else 70, 72 if mat not in (14, 15) else 82, 230)
        gd.line((x0+31, y0+12, x0+31, y0+51), fill=col, width=2)
        gd.line((x0+19, y0+22, x0+31, y0+29, x0+43, y0+22), fill=col, width=2)
        gd.ellipse((x0+27, y0+27, x0+36, y0+36), fill=(255, 74, 91, 250))
        gd.line((x0+9, y0+49, x0+21, y0+44), fill=(218, 26, 59, 200), width=2)
        gd.line((x0+42, y0+44, x0+55, y0+49), fill=(218, 26, 59, 200), width=2)

d = ImageDraw.Draw(base)
g = ImageDraw.Draw(emissive)
for x0, y0 in [(64, 0), (128, 0), (0, 192), (192, 192)]:
    d.polygon([(x0+32, y0+7), (x0+45, y0+28), (x0+32, y0+56), (x0+19, y0+28)], fill=(12, 7, 14, 255), outline=(161, 29, 55, 255))
    d.line((x0+32, y0+15, x0+32, y0+48), fill=(202, 37, 64, 255), width=2)
    g.line((x0+32, y0+13, x0+32, y0+49), fill=(255, 49, 80, 255), width=3)
    g.ellipse((x0+27, y0+25, x0+37, y0+35), fill=(255, 108, 116, 255))
bloom = emissive.filter(ImageFilter.GaussianBlur(2.2))
emissive = Image.alpha_composite(bloom, emissive)
base.save(tex_dir / 'armor.png', optimize=True)
emissive.save(tex_dir / 'emissive.png', optimize=True)

# Original one-shot audio layers encoded in OGG/Vorbis for the boss events.
sr = 22050
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

def smooth_attack(t, length, attack=0.035, release=0.22):
    return np.minimum(1.0, t / max(attack, 1e-3)) * np.minimum(1.0, np.maximum(0.0, (length-t) / max(release, 1e-3)))

def synth(name, duration):
    n = int(sr * duration)
    t = np.arange(n, dtype=np.float64) / sr
    env = smooth_attack(t, duration, 0.06, 0.45 if duration > 1.5 else 0.13)
    noise = rng.normal(0, 1, n)
    if name == 'arrival':
        f = 42 + 32 * (t/duration) ** 1.6
        phase = 2*np.pi*np.cumsum(f)/sr
        y = .48*np.sin(phase) + .21*np.sin(phase*2.03) + .13*np.sin(2*np.pi*(170+140*t/duration)*t)
        y += .055*noise*np.exp(-t*1.35)
        y += .28*np.sin(2*np.pi*54*t)*np.exp(-((t-.18)/.19)**2)
    elif name == 'collapse':
        f = 95 - 56*(t/duration)
        phase = 2*np.pi*np.cumsum(f)/sr
        y = .50*np.sin(phase) + .20*np.sin(phase*.51) + .12*np.sin(2*np.pi*(340-220*t/duration)*t)
        y += .10*noise*np.exp(-t*1.9)
        y += .24*np.sin(2*np.pi*38*t)*np.exp(-((t-.12)/.28)**2)
    elif name == 'shear':
        f = 1200 - 720*(t/duration)
        phase = 2*np.pi*np.cumsum(f)/sr
        y = .23*np.sin(phase) + .12*np.sin(phase*1.47) + .12*noise
        y += .20*np.sin(2*np.pi*(220+140*t/duration)*t)
    else:
        f = 90 + 560*(t/duration)**1.4
        phase = 2*np.pi*np.cumsum(f)/sr
        pulse = .60 + .40*np.sin(2*np.pi*(2.5+3*t/duration)*t)**2
        y = (.27*np.sin(phase) + .16*np.sin(phase*0.5) + .08*np.sin(phase*2.02)) * pulse
        y += .035*noise
    y = np.tanh(y * env * 2.8)
    y *= .84 / max(1e-9, np.max(np.abs(y)))
    pcm = (y * 32767).astype('<i2')
    wav_path = Path('/tmp') / f'rift_herald_{name}.wav'
    with wave.open(str(wav_path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
    out = snd_dir / f'{name}.ogg'
    subprocess.run([ffmpeg, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(wav_path), '-c:a', 'libvorbis', '-q:a', '4', str(out)], check=True)
    if out.stat().st_size < 500:
        raise SystemExit(f'Generated audio file too small: {out}')

for name, duration in [('arrival', 3.0), ('collapse', 2.5), ('shear', .82), ('windup', 1.9)]:
    synth(name, duration)

for path in [tex_dir/'armor.png', tex_dir/'emissive.png', *(snd_dir/f'{x}.ogg' for x in ('arrival','collapse','shear','windup'))]:
    if not path.is_file() or path.stat().st_size < 500:
        raise SystemExit(f'Generated resource is missing or empty: {path}')
print('Rift Herald textures and four Vorbis audio resources generated.')
