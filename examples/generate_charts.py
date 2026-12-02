"""Regenerate the two illustrative README charts. Requires Pillow."""

from pathlib import Path
from statistics import mean

from PIL import Image, ImageDraw, ImageFont


IMAGE_DIR = Path(__file__).resolve().parents[1] / "images"
BACKGROUND = "#FAFCFB"
INK = "#102D29"
MUTED = "#405653"
GRID = "#DAE4E0"
TEAL = "#007567"
BLUE = "#294BAA"
AMBER = "#995011"
RED = "#AE392C"
GRAY = "#657D76"

BASELINE_MEAN_MS = (24.1, 24.0, 24.2)
CANDIDATE_MEAN_MS = (21.2, 21.0, 21.1)
BASELINE_P99_MS = (38, 39, 40)
CANDIDATE_P99_MS = (45, 46, 47)


def label(draw, position, value, *, size=20, color=INK, anchor="la", bold=False):
    font_candidates = ("Arial Bold.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else (
        "Arial.ttf",
        "arial.ttf",
        "DejaVuSans.ttf",
    )
    for name in font_candidates:
        try:
            font = ImageFont.truetype(name, size)
            break
        except OSError:
            continue
    else:
        font = ImageFont.load_default(size=size)
    draw.text(position, value, font=font, fill=color, anchor=anchor)


def canvas(title, subtitle):
    image = Image.new("RGB", (1040, 452), BACKGROUND)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, 1039, 451), radius=23, outline=GRID, width=2)
    label(draw, (40, 26), title, size=34, bold=True)
    label(draw, (40, 74), subtitle, size=21, color=MUTED)
    return image, draw


def modeled_frame_ms(baseline_ms, fraction, speedup):
    return baseline_ms * ((1 - fraction) + fraction / speedup)


def amdahl_chart():
    image, draw = canvas(
        "How much can one optimization save?",
        "Amdahl model for a 40 ms baseline with one serial bottleneck",
    )
    x0, y0, x1, y1 = 94, 139, 786, 371

    def x(speedup):
        return x0 + (speedup - 1) * (x1 - x0) / 7

    def y(frame_ms):
        return y1 - (frame_ms - 5) * (y1 - y0) / 35

    label(draw, (40, 111), "Modeled frame time (ms)", size=18, color=MUTED)
    for tick in (10, 20, 30, 40):
        draw.line((x0, y(tick), x1, y(tick)), fill=GRID, width=2)
        label(draw, (76, y(tick)), str(tick), size=18, color=MUTED, anchor="rm")
    draw.line((x0, y1, x1, y1), fill=GRAY, width=2)
    for tick in (1, 2, 3, 4, 6, 8):
        draw.line((x(tick), y1, x(tick), y1 + 5), fill=GRAY, width=2)
        label(draw, (x(tick), y1 + 9), f"{tick}×", size=18, color=MUTED, anchor="ma")
    label(draw, ((x0 + x1) / 2, 416), "Speedup of the optimized part", size=20, anchor="ma")

    limit = modeled_frame_ms(40, 0.60, float("inf"))
    for start in range(x0, x1 - 1, 13):
        draw.line((start, y(limit), min(start + 6, x1), y(limit)), fill=TEAL, width=2)

    for fraction, color in ((0.20, BLUE), (0.60, TEAL), (0.85, AMBER)):
        points = []
        for i in range(141):
            speedup = 1 + i / 20
            points.append((x(speedup), y(modeled_frame_ms(40, fraction, speedup))))
        draw.line(points, fill=color, width=5, joint="curve")
        label(
            draw, (806, points[-1][1]), f"{fraction:.0%} of baseline time",
            size=19, color=color, anchor="lm", bold=True,
        )
    label(draw, (806, y(limit)), "16 ms floor at 60%", size=18, color=TEAL, anchor="lm")
    px, py = x(3), y(modeled_frame_ms(40, 0.60, 3))
    draw.ellipse((px - 8, py - 8, px + 8, py + 8), fill=TEAL, outline=BACKGROUND, width=2)
    label(draw, (px + 14, py - 15), "3× gives 24 ms", size=20, color=TEAL, bold=True)
    return image


def benchmark_chart():
    image, draw = canvas(
        "A faster mean can hide worse frame pacing",
        "Synthetic example from three matched runs. Both panels use the same scale.",
    )
    panels = (
        (40, "Mean interframe time", BASELINE_MEAN_MS, CANDIDATE_MEAN_MS, TEAL, "passes mean gate"),
        (538, "99th-percentile interframe time", BASELINE_P99_MS, CANDIDATE_P99_MS, RED, "fails p99 gate"),
    )
    draw.line((519, 126, 519, 406), fill=GRID, width=2)
    for left, title, baseline, candidate, color, result in panels:
        x0, x1 = left + 108, left + 447
        label(draw, (left, 130), title, size=24, bold=True)
        for tick in (0, 10, 20, 30, 40, 50):
            position = x0 + tick * (x1 - x0) / 50
            draw.line((position, 171, position, 317), fill=GRID, width=2)
            label(draw, (position, 325), str(tick), size=17, color=MUTED, anchor="ma")
        label(draw, (x1, 352), "ms", size=17, color=MUTED, anchor="ra")
        for top, name, measurements, fill in (
            (185, "Baseline", baseline, GRAY),
            (254, "Candidate", candidate, color),
        ):
            value = mean(measurements)
            end = x0 + value * (x1 - x0) / 50
            draw.rounded_rectangle((x0, top, end, top + 43), radius=8, fill=fill)
            label(draw, (left, top + 22), name, size=19, anchor="lm")
            label(draw, (end - 10, top + 22), f"{value:.1f}", size=20, color="#FFFFFF", anchor="rm", bold=True)
        delta = mean(new - old for old, new in zip(baseline, candidate))
        label(draw, (left, 384), f"{delta:+.1f} ms  /  {result}", size=22, color=color, bold=True)
    return image


def main():
    IMAGE_DIR.mkdir(exist_ok=True)
    figures = {
        "amdahl-frame-budget.png": amdahl_chart(),
        "benchmark-decision.png": benchmark_chart(),
    }
    for filename, figure in figures.items():
        figure.quantize(colors=128, dither=Image.Dither.NONE).save(IMAGE_DIR / filename, optimize=True)


if __name__ == "__main__":
    main()
