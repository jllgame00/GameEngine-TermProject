"""Build a seamless lengthwise walnut veneer for the original Phase 8C floor mesh."""
import math
from pathlib import Path

import numpy as np
from PIL import Image


def octave(rng, rows, columns, shape):
    grid = rng.normal(0, 1, (rows, columns)).astype(np.float32)
    tiled = np.pad(grid, ((0, 1), (0, 1)), mode="wrap")
    image = Image.fromarray(tiled)
    yy, xx = shape
    image = image.resize((xx + xx // columns, yy + yy // rows), Image.Resampling.BICUBIC)
    return np.asarray(image)[:yy, :xx]


def main(output):
    output.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(82145)
    shape = (1024, 2048)
    yy, xx = np.mgrid[0:1:complex(shape[0]), 0:1:complex(shape[1])]
    broad = octave(rng, 15, 4, shape)
    drift = octave(rng, 8, 6, shape)
    fibers = octave(rng, 130, 16, shape)
    pores = octave(rng, 410, 95, shape)
    rings = np.cos(2 * math.pi * (yy * 54 + .63 * drift + .31 * np.sin(2 * math.pi * xx)))
    strand = np.clip(rings, 0, 1) ** 5
    values = np.clip(1 + broad * .105 + fibers * .045 - strand * .09 + pores * .025, .72, 1.25)
    color = values[..., None] * np.array([111, 77, 54])[None,None,:]
    Image.fromarray(np.uint8(np.clip(color, 0, 255)), "RGB").save(output / "T_8C_FloorWood_Base.png")
    roughness = np.clip(145 + broad * 8 + strand * 17 + pores * 3, 121, 182)
    Image.fromarray(np.uint8(roughness), "L").save(output / "T_8C_FloorWood_Rough.png")
    height = (fibers * .19 + strand * .18 + pores * .05)
    dy, dx = np.gradient(height)
    n = np.stack([-dx * .23, dy * .23, np.ones_like(height)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray(np.uint8((n * .5 + .5) * 255), "RGB").save(output / "T_8C_FloorWood_Normal.png")


if __name__ == "__main__":
    main(Path(__file__).resolve().parent / "Export")

