#!/usr/bin/env python3
"""
Muse Animation Film Studio - Procedural 2D Manga/Anime Impact VFX Engine
"""

import math
import random
from typing import Tuple
import numpy as np
from PIL import Image, ImageDraw


def generate_manga_impact_frame(
    width: int = 1280,
    height: int = 720,
    focal_point: Tuple[float, float] = (0.32, 0.48),
    palette: str = "blue_violet",
    output_path: str = "impact_frame.png",
    seed: int = 42
) -> str:
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)

    y_grid, x_grid = np.mgrid[0:height, 0:width].astype(np.float32)
    fx, fy = focal_point[0] * width, focal_point[1] * height
    dist = np.sqrt((x_grid - fx) ** 2 + (y_grid - fy) ** 2)
    max_dist = math.sqrt(width ** 2 + height ** 2)
    norm_dist = np.clip(dist / (max_dist * 0.75), 0.0, 1.0)

    if palette == "blue_violet":
        r = np.clip(210 * (1 - norm_dist) ** 2.2 + 24 * norm_dist, 0, 255)
        g = np.clip(235 * (1 - norm_dist) ** 1.8 + 18 * norm_dist, 0, 255)
        b = np.clip(255 * (1 - norm_dist * 0.45) + 75 * norm_dist, 0, 255)
    else:
        r = np.clip(240 * (1 - norm_dist), 0, 255)
        g = np.clip(240 * (1 - norm_dist), 0, 255)
        b = np.clip(245 * (1 - norm_dist), 0, 255)

    grain = np_rng.normal(0, 6.5, (height, width, 1))
    rgb = np.clip(np.stack([r, g, b], axis=-1) + grain, 0, 255).astype(np.uint8)
    canvas = Image.fromarray(rgb, mode="RGB").convert("RGBA")

    hatch_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    h_draw = ImageDraw.Draw(hatch_layer)

    for _ in range(1600):
        px = rng.uniform(0, width)
        py = rng.uniform(0, height)
        d_ratio = math.hypot(px - fx, py - fy) / max_dist
        if d_ratio < 0.22:
            continue
        stroke_len = rng.uniform(25, 85) * d_ratio
        angle = math.radians(-38 + rng.uniform(-6, 6))
        ex = px + math.cos(angle) * stroke_len
        ey = py + math.sin(angle) * stroke_len
        alpha = int(min(185, 45 + 180 * d_ratio))
        h_draw.line([(px, py), (ex, ey)], fill=(12, 16, 42, alpha), width=rng.choice([1, 1, 2]))

    for _ in range(850):
        px = rng.uniform(0, width)
        py = rng.uniform(0, height)
        d_ratio = math.hypot(px - fx, py - fy) / max_dist
        if d_ratio < 0.36:
            continue
        stroke_len = rng.uniform(20, 65) * d_ratio
        angle = math.radians(48 + rng.uniform(-5, 5))
        ex = px + math.cos(angle) * stroke_len
        ey = py + math.sin(angle) * stroke_len
        alpha = int(min(160, 35 + 150 * d_ratio))
        h_draw.line([(px, py), (ex, ey)], fill=(10, 12, 34, alpha), width=1)

    canvas = Image.alpha_composite(canvas, hatch_layer)

    speed_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(speed_layer)

    num_rays = 260
    for i in range(num_rays):
        theta = (2 * math.pi * i / num_rays) + rng.uniform(-0.012, 0.012)
        inner_r = rng.uniform(min(width, height) * 0.16, min(width, height) * 0.34)
        outer_r = max_dist * 1.15
        spread = rng.uniform(0.0025, 0.0095)

        p1 = (fx + math.cos(theta) * inner_r, fy + math.sin(theta) * inner_r)
        p2 = (fx + math.cos(theta - spread) * outer_r, fy + math.sin(theta - spread) * outer_r)
        p3 = (fx + math.cos(theta + spread) * outer_r, fy + math.sin(theta + spread) * outer_r)

        is_highlight = (i % 7 == 0)
        color = (235, 248, 255, rng.randint(120, 210)) if is_highlight else (8, 12, 36, rng.randint(150, 235))
        s_draw.polygon([p1, p2, p3], fill=color)

    canvas = Image.alpha_composite(canvas, speed_layer)

    fx_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    f_draw = ImageDraw.Draw(fx_layer)
    for ring_r, w, col in [
        (int(min(width, height) * 0.19), 3, (255, 255, 255, 210)),
        (int(min(width, height) * 0.24), 2, (130, 210, 255, 160)),
    ]:
        f_draw.ellipse([fx - ring_r, fy - ring_r, fx + ring_r, fy + ring_r], outline=col, width=w)

    margin = 14
    f_draw.rectangle([margin, margin, width - margin, height - margin], outline=(15, 20, 48, 240), width=6)

    canvas = Image.alpha_composite(canvas, fx_layer)
    canvas.convert("RGB").save(output_path, quality=95)
    return output_path
