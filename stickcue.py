"""Render a text cue sheet as a looping GIF."""
import argparse
from math import pi, sin, cos, isfinite
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

INK = "#162943"
ORANGE = "#ff572f"
PAPER = "#fff8ea"
ACTIONS = ("wave", "walk", "jump", "idle")


def parse(source):
    cues = []
    for number, line in enumerate(source.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        try:
            seconds, action, caption = line.strip().split(maxsplit=2)
            seconds = float(seconds)
            if not isfinite(seconds) or not 0.25 <= seconds <= 30:
                raise ValueError
            if action not in ACTIONS or not caption.isascii() or len(caption) > 36:
                raise ValueError
        except ValueError:
            raise ValueError(f"Line {number}: expected 0.25-30 seconds, "
                             f"one of {ACTIONS}, and 1-36 ASCII characters") from None
        cues.append((seconds, action, caption))
    if not cues or sum(c[0] for c in cues) > 30:
        raise ValueError("Provide a nonempty script of at most 30 seconds")
    return cues


def frame(action, caption, t, x, progress):
    image = Image.new("RGB", (1280, 720), PAPER)
    pen = ImageDraw.Draw(image)

    def line(points, width=6, color=INK):
        pen.line([(round(2*a), round(2*b)) for a, b in points],
                 fill=color, width=2*width, joint="curve")
        for a, b in points:
            pen.ellipse((2*a-width, 2*b-width, 2*a+width, 2*b+width), fill=color)

    def disc(a, b, r, color):
        pen.ellipse((2*(a-r), 2*(b-r), 2*(a+r), 2*(b+r)), fill=color)

    disc(544, 65, 30, "#ffc144")
    for i in range(3):
        line([(65+i*20, 84), (79+i*20, 66)], 3, "#78bfb1")
    line([(38, 265), (602, 265)], 2)
    pen.ellipse((2*x-94, 518, 2*x+94, 542), fill="#d3cdbc")
    stride = sin(6*pi*t) if action == "walk" else 0
    lift = 4*t*(1-t) if action == "jump" else 0
    hip = 196 - 68*lift - 4*abs(stride)
    shoulder = hip - 52 + 2*sin(2*pi*t)
    for side in (-1, 1):
        foot = x + side*(17+16*lift+28*stride)
        floor = 262 - 68*lift - (max(0, side*cos(6*pi*t))*15 if action == "walk" else 0)
        line([(x, hip), ((x+foot)/2+7, (hip+floor)/2-3), (foot, floor),
              (foot+10, floor)], 7)
    line([(x, hip), (x, shoulder)], 9)
    for side in (-1, 1):
        if side == 1 and action == "wave":
            angle = .55*sin(6*pi*t)
            elbow = (x+36, shoulder-8)
            hand = (x+36+31*sin(angle), shoulder-8-31*cos(angle))
        else:
            elbow = (x+side*(22+13*lift-12*stride), shoulder+22-43*lift)
            hand = (x+side*(30+22*lift-27*stride), shoulder+49-94*lift)
        line([(x, shoulder), elbow, hand])
        disc(*hand, 5, INK)
    disc(x, shoulder-35, 30, INK)
    disc(x, shoulder-35, 25, PAPER)
    for offset in (-6, 10):
        disc(x+offset, shoulder-38, 3, INK)
    line([(x-4, shoulder-26), (x+2, shoulder-23), (x+9, shoulder-27)], 2)
    line([(x-10, shoulder), (x+10, shoulder)], 9, ORANGE)
    line([(x-6, shoulder), (x-21, shoulder+15)], 7, ORANGE)
    size = 54
    while pen.textlength(caption, font=ImageFont.load_default(size=size)) > 1160:
        size -= 2
    pen.text((640, 614), caption, font=ImageFont.load_default(size=size),
             fill=INK, anchor="mm")
    pen.rectangle((0, 708, int(progress*1279), 719), fill=ORANGE)
    return image.resize((640, 360), Image.Resampling.LANCZOS).quantize(128)


def render(source, output):
    cues = parse(source)
    counts = [round(s*12.5) for s, _, _ in cues]
    total = sum(counts)
    x = 180 if any(a == "walk" for _, a, _ in cues) else 320
    frames = []
    for (_, action, caption), count in zip(cues, counts):
        end = 640-x if action == "walk" else x
        for i in range(count):
            t = i/(count-1)
            frames.append(frame(action, caption, t, x+(end-x)*t, (len(frames)+1)/total))
        x = end
    frames[0].save(output, format="GIF", save_all=True, append_images=frames[1:],
                   loop=0, duration=80, optimize=False)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("script", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    try:
        if args.output.suffix.lower() != ".gif" or args.output.exists():
            cli.error("Choose a new .gif file")
        render(args.script.read_text(encoding="utf8"), args.output)
    except (OSError, ValueError) as exc:
        cli.error(str(exc))
