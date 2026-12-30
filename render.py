#!/usr/bin/env python3
"""Render a storyboard to a delivery-ready vertical short."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps
from mix_audio import mix

W, H, FPS = 1080, 1920, 30

#: Where an Inter family file may live, in the order it is looked for. E_REELS_FONT names one
#: explicitly; the rest are the paths this workflow has found it at (Arch's inter package, then
#: the usual Debian/Fedora locations). A variable font takes the weight axis this renderer uses;
#: a static fallback renders at its own weight, which is stated in the log rather than hidden.
FONT_CANDIDATES = (
    "/usr/share/fonts/inter/InterVariable.ttf",
    "/usr/share/fonts/inter/Inter.ttc",
    "/usr/share/fonts/truetype/inter/InterVariable.ttf",
    "/usr/share/fonts/truetype/inter/Inter-Regular.ttf",
    "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
)
FONT = None
VARIABLE = False


def font_path():
    """The font file this renderer draws with, or SystemExit naming what to install."""
    global FONT, VARIABLE
    if FONT:
        return FONT
    wanted = [os.environ.get("E_REELS_FONT") or ""] + list(FONT_CANDIDATES)
    for candidate in wanted:
        if candidate and Path(candidate).is_file():
            FONT = candidate
            try:
                probe = ImageFont.truetype(candidate, 24)
                probe.set_variation_by_axes([14, 500])
                VARIABLE = True
            except (OSError, AttributeError, ValueError):
                VARIABLE = False
                print(f"e-reels: {candidate} is not variable; text renders at its own weight",
                      file=sys.stderr)
            return FONT
    raise SystemExit(
        "e-reels: no Inter font found. Install the inter package, or point E_REELS_FONT at an "
        "Inter family file. Looked in: " + ", ".join(c for c in wanted if c))


def require_tools():
    """ffmpeg and ffprobe do the encoding; say which one is missing instead of failing mid-run."""
    missing = [tool for tool in ("ffmpeg", "ffprobe") if not shutil.which(tool)]
    if missing:
        raise SystemExit("e-reels: missing " + ", ".join(missing) +
                         ". Install ffmpeg (which provides both).")


def font(size, weight=500):
    path = font_path()
    face = ImageFont.truetype(path, size)
    if VARIABLE:
        face.set_variation_by_axes([14, weight])
    return face


def run(*args):
    subprocess.run(args, check=True)


def fitted(draw, text, size, width, weight):
    while size > 20:
        face = font(size, weight)
        if max(draw.textlength(line, font=face) for line in text.splitlines()) <= width:
            return face
        size -= 2
    raise ValueError(f"Text too wide: {text}")


def frame(scene, t, asset):
    layout = scene["layout"]
    canvas = Image.new("RGB", (W, H), "#081724")
    if layout == "hero" and asset:
        zoom = 1 + .055 * t / scene["seconds"]
        canvas = ImageOps.fit(asset, (int(W * zoom), int(H * zoom)))
        canvas = ImageOps.fit(canvas, (W, H)) if zoom == 1 else canvas.crop(
            ((canvas.width-W)//2, (canvas.height-H)//2,
             (canvas.width+W)//2, (canvas.height+H)//2))
        shade = Image.new("RGBA", (W,H))
        d = ImageDraw.Draw(shade)
        for y in range(H):
            opacity = int(190 * max(0, 1-y/1250) + 90 * max(0,(y-1250)/670))
            d.line((0,y,W,y), fill=(5,15,24,opacity))
        canvas = Image.alpha_composite(canvas.convert("RGBA"), shade).convert("RGB")
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((84, 236, 136, 244), radius=4, fill="#63efcf")
    draw.text((156, 218), "EASTER COMPANY", font=font(30,650), fill="#c8f5ec")
    headline = scene["headline"]
    y = 360 if layout != "end" else 640
    face = fitted(draw, headline, 112, 810, 760)
    draw.multiline_text((84,y), headline, font=face, fill="white", spacing=8)
    h = draw.multiline_textbbox((84,y), headline, font=face, spacing=8)[3]
    sub = scene.get("sub", "")
    draw.text((87,h+45), sub, font=fitted(draw,sub,43,810,450), fill="#c5d9e4")
    if layout == "card" and asset:
        card = ImageOps.contain(asset, (810,650))
        cy = 975 + int(24*(1-min(t/.65,1))**2)
        draw.rounded_rectangle((74,cy-12,906,cy+card.height+12), 24, fill="#234052")
        canvas.paste(card,(85,cy))
    if scene.get("cta"):
        draw.rounded_rectangle((84,1100,790,1232), 40, fill="#63efcf")
        draw.text((120,1132), scene["cta"], font=font(52,700), fill="#081724")
    return canvas


def render(project):
    require_tools()
    font_path()
    spec = json.loads(project.read_text())
    root = project.parent
    output = root / "output"
    output.mkdir(exist_ok=True)
    scenes = spec["scenes"]
    durations = [float(s["seconds"]) for s in scenes]
    if not scenes or any(d <= 0 or abs(d * FPS-round(d*FPS)) > 1e-6 for d in durations) or sum(durations) > 30:
        raise ValueError("Scenes must be positive frame multiples, total <= 30 seconds")
    movie = output / "master.mp4"
    silent = output / "picture.mp4"
    with subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
                           "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264",
                           "-threads","2","-preset","fast","-crf","19","-pix_fmt","yuv420p",str(silent)],
                          stdin=subprocess.PIPE) as encoder:
        for scene in scenes:
            asset = Image.open(root/scene["asset"]).convert("RGB") if scene.get("asset") else None
            for index in range(round(scene["seconds"]*FPS)):
                encoder.stdin.write(frame(scene,index/FPS,asset).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Video encoder failed")
    mix(project, silent, movie)
    metadata = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams",
                 "-show_format","-of","json",str(movie)]))
    video = next(s for s in metadata["streams"] if s["codec_type"]=="video")
    assert (video["width"],video["height"],video["codec_name"],video["pix_fmt"]) == (W,H,"h264","yuv420p")
    assert abs(float(metadata["format"]["duration"])-sum(durations)) < .1
    run("ffmpeg","-v","error","-i",str(movie),"-f","null","-")
    (output/"validation.json").write_text(json.dumps(metadata,indent=2))
    elapsed = 0
    for idx, duration in enumerate(durations):
        run("ffmpeg","-v","error","-y","-ss",str(elapsed+duration/2),"-i",str(movie),
            "-frames:v","1","-vf","scale=270:480",str(output/f"scene-{idx+1}.png"))
        elapsed += duration
    print(movie)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("story", type=Path)
    render(parser.parse_args().story.resolve())
