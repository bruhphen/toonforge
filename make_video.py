"""Turn a scenes JSON file into an animated MP4. No API key needed.

Usage:
  python make_video.py scenes.example.json
  python make_video.py scenes.json --out my-video.mp4

Each scene becomes an animated clip: gradient or image background,
slow Ken Burns zoom, big wrapped caption text. Clips are concatenated
with ffmpeg; an optional audio track (music/voiceover) is muxed in.

Requires: Pillow (pip) and ffmpeg on PATH.
"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEFAULT_COLORS = ["#141e30", "#35577d"]


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def gradient(width: int, height: int, top: str, bottom: str) -> Image.Image:
    """Vertical gradient, rendered small then upscaled (fast + smooth)."""
    c1, c2 = hex_to_rgb(top), hex_to_rgb(bottom)
    strip = Image.new("RGB", (1, 256))
    for y in range(256):
        t = y / 255
        strip.putpixel((0, y), tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    return strip.resize((width, height))


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for name in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ):
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()


def scene_base(scene: dict, width: int, height: int) -> Image.Image:
    """Background image for a scene, slightly oversized for the zoom."""
    zoom_w, zoom_h = int(width * 1.15), int(height * 1.15)
    image_path = scene.get("image")
    if image_path:
        if not Path(image_path).exists():
            sys.exit(
                f"Scene image not found: {image_path}\n"
                "Check the path in your scenes JSON (it is relative to "
                "the folder you run the command from)."
            )
        img = Image.open(image_path).convert("RGB")
        scale = max(zoom_w / img.width, zoom_h / img.height)
        img = img.resize((int(img.width * scale), int(img.height * scale)))
        x = (img.width - zoom_w) // 2
        y = (img.height - zoom_h) // 2
        return img.crop((x, y, x + zoom_w, y + zoom_h))
    colors = scene.get("colors") or DEFAULT_COLORS
    return gradient(zoom_w, zoom_h, colors[0], colors[1])


def draw_caption(img: Image.Image, text: str) -> Image.Image:
    width, height = img.size
    font_size = max(36, width // 16)
    font = load_font(font_size)
    draw = ImageDraw.Draw(img, "RGBA")
    lines: list[str] = []
    for paragraph in text.split("\n"):
        lines.extend(textwrap.wrap(paragraph, width=22) or [""])
    line_h = int(font_size * 1.25)
    block_h = line_h * len(lines)
    y = (height - block_h) // 2
    pad = font_size // 2
    draw.rounded_rectangle(
        [width * 0.06, y - pad, width * 0.94, y + block_h + pad],
        radius=32,
        fill=(0, 0, 0, 120),
    )
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        x = (width - (bbox[2] - bbox[0])) // 2
        draw.text((x, y), line, font=font, fill=(255, 255, 255))
        y += line_h
    return img


def render_scene(scene: dict, width: int, height: int, fps: int, out: Path) -> None:
    """Render one scene clip with a slow zoom-in (Ken Burns)."""
    seconds = float(scene.get("seconds", 3))
    frames = max(1, int(seconds * fps))
    base = scene_base(scene, width, height)
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(frames):
            t = i / max(1, frames - 1)
            # Crop window shrinks from full oversized base to width x height.
            cw = int(base.width - (base.width - width) * t)
            ch = int(base.height - (base.height - height) * t)
            x = (base.width - cw) // 2
            y = (base.height - ch) // 2
            frame = base.crop((x, y, x + cw, y + ch)).resize((width, height))
            frame = draw_caption(frame, scene.get("text", ""))
            frame.save(Path(tmp) / f"f{i:05d}.png")
        subprocess.run(
            [
                "ffmpeg", "-y", "-framerate", str(fps),
                "-i", str(Path(tmp) / "f%05d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps),
                str(out),
            ],
            check=True, capture_output=True,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenes", help="Scenes JSON file")
    parser.add_argument("--out", default="output.mp4")
    parser.add_argument("--width", type=int, help="Override width from JSON")
    parser.add_argument("--height", type=int, help="Override height from JSON")
    parser.add_argument("--fps", type=int, help="Override fps (24 = faster draft)")
    args = parser.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found. Install it: https://ffmpeg.org/download.html")

    config = json.loads(Path(args.scenes).read_text(encoding="utf-8"))
    width = args.width or int(config.get("width", 1080))
    height = args.height or int(config.get("height", 1920))
    fps = args.fps or int(config.get("fps", 30))
    scenes = config["scenes"]
    if not scenes:
        sys.exit("No scenes in the JSON file.")

    with tempfile.TemporaryDirectory() as tmp:
        clips = []
        for i, scene in enumerate(scenes):
            clip = Path(tmp) / f"scene{i:03d}.mp4"
            print(f"Scene {i + 1}/{len(scenes)}: {scene.get('text', '')[:50]}")
            render_scene(scene, width, height, fps, clip)
            clips.append(clip)

        concat_list = Path(tmp) / "concat.txt"
        concat_list.write_text(
            "".join(f"file '{c}'\n" for c in clips), encoding="utf-8"
        )
        silent = Path(tmp) / "silent.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0",
             "-i", str(concat_list), "-c", "copy", str(silent)],
            check=True, capture_output=True,
        )

        audio = config.get("audio")
        if audio:
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(silent), "-i", audio,
                 "-c:v", "copy", "-c:a", "aac", "-shortest", args.out],
                check=True, capture_output=True,
            )
        else:
            shutil.copy(silent, args.out)

    total = sum(float(s.get("seconds", 3)) for s in scenes)
    print(f"Done: {args.out} ({width}x{height}, ~{total:.0f}s, {len(scenes)} scenes)")


if __name__ == "__main__":
    main()
