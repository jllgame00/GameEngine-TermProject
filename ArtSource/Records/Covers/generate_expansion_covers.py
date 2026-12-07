"""Generate the original RS007–RS012 sleeve PNGs and their provenance."""

import hashlib
from io import BytesIO
import json
from pathlib import Path

from generate_covers import line, paper, path, poly, render
import matplotlib
from matplotlib.patches import Circle
import numpy as np
from PIL import Image


def imprint(ax, color):
    for x in (92, 114, 136):
        line(ax, [(x, 938), (x + 12, 938)], color, 1.8)


def swing(ax):
    poly(ax, [(105, 153), (774, 153), (922, 782), (105, 782)], "#9f4f3f")
    poly(ax, [(105, 296), (810, 296), (845, 443), (105, 443)], "#ad5d45")
    poly(ax, [(105, 623), (886, 623), (922, 782), (105, 782)], "#853f36")
    for x in (250, 410, 570, 730):
        line(ax, [(x, 154), (x + 81, 780)], "#e39c68", 1, .37)
    for i in range(6):
        y = 550 + i * 14
        path(ax, [(118, y), (338, y + 143), (604, y - 204), (903, y - 123)],
             "#f2ba7b", 1.2, .69)

    # The repeated shoe cutout marks a pair of steps across the floor.
    for x, y, degrees, color in ((318, 604, -22, "#304745"), (650, 385, -31, "#263a3b")):
        angle = np.deg2rad(degrees)
        cos, sin = np.cos(angle), np.sin(angle)

        def place(points):
            return [(x + px * cos - py * sin, y + px * sin + py * cos) for px, py in points]

        path(ax, place([(-156, 45), (-172, 26), (-155, -51), (-130, -83),
                        (-98, -86), (-71, -51), (-37, -38), (5, -17), (69, -29), (111, -24),
                        (164, -21), (202, 5), (191, 28), (176, 59), (-99, 69), (-156, 45)]),
             color, fill=True)
        path(ax, place([(-148, 42), (-69, 66), (145, 54), (181, 35)]), "#efc486", 3)
        path(ax, place([(-82, -54), (-61, -4), (-27, 14), (30, 18)]), "#e2a16d", 1.75, .84)
        for i in range(3):
            line(ax, place([(-47 + i * 15, -25 + i * 6), (-55 + i * 15, -7 + i * 5)]),
                 "#e2a16d", 1.85, .9)
    ax.add_patch(Circle((280, 266), 54, facecolor="#e5a35f"))
    ax.add_patch(Circle((802, 637), 21, facecolor="#e5a35f"))
    imprint(ax, "#f1b87d")
    paper(ax, 7, "#f4bd8d", .09)


def midnight(ax):
    poly(ax, [(107, 131), (746, 131), (746, 682), (107, 682)], "#344c6b")
    poly(ax, [(746, 131), (905, 221), (905, 831), (746, 682)], "#28364e")
    poly(ax, [(107, 682), (746, 682), (905, 831), (107, 831)], "#45617a")
    poly(ax, [(196, 203), (629, 203), (629, 544), (196, 544)], "#27364e")
    poly(ax, [(219, 226), (601, 226), (601, 516), (219, 516)], "#466880")
    ax.add_patch(Circle((487, 334), 67, facecolor="#c3d2c7"))
    poly(ax, [(219, 466), (293, 426), (390, 456), (473, 408), (601, 444), (601, 516), (219, 516)],
         "#627d8c")
    line(ax, [(382, 226), (382, 516)], "#27364e", 6)
    line(ax, [(146, 681), (725, 681)], "#8ba3ac", 1.1, .64)
    for i in range(7):
        x = 255 + 67 * i
        line(ax, [(x, 696), (x + 75 * (i - 3), 827)], "#9cb0b4", .95, .28)
        y = 555 + i * 9
        path(ax, [(152, y), (398, y - 119), (573, y + 139), (855, y - 21)], "#adc0bf", 1.05, .5)
    poly(ax, [(625, 510), (777, 498), (756, 614), (629, 629)], "#202b3d")
    poly(ax, [(629, 629), (756, 614), (796, 655), (669, 675)], "#222f44")
    for x, y, dx, dy in ((631, 610, -15, 138), (672, 674, 5, 118), (792, 658, 16, 106)):
        line(ax, [(x, y), (x + dx, y + dy)], "#263448", 7)
    line(ax, [(636, 519), (768, 508)], "#7e95a1", 1.1, .76)
    imprint(ax, "#a9babc")
    paper(ax, 8, "#b2c6ce", .085)


def synth(ax):
    poly(ax, [(112, 101), (882, 101), (882, 520), (112, 520)], "#3a3254")
    poly(ax, [(112, 101), (882, 101), (882, 269), (112, 365)], "#474060")
    ax.add_patch(Circle((535, 326), 175, facecolor="#e7a275"))
    for i in range(6):
        y = 345 + i * 23
        half_chord = (175**2 - (y - 326)**2)**.5
        line(ax, [(535 - half_chord, y), (535 + half_chord, y)], "#663954", 1 + i * .43, .75)
    poly(ax, [(112, 483), (882, 483), (932, 840), (92, 840)], "#503852")
    for i in range(10):
        x = 163 + 70 * i
        line(ax, [(x, 489), (x + (i - 4.5) * 22, 838)], "#ca7390", 1.13, .58)
    for y in (497, 515, 542, 582, 640, 722, 838):
        line(ax, [(107, y), (905, y)], "#d18196", 1.2, .58)
    poly(ax, [(151, 615), (270, 688), (419, 694), (390, 821), (546, 871), (697, 871),
              (715, 744), (887, 744), (849, 702), (663, 702), (637, 827), (467, 827),
              (494, 662), (291, 649), (160, 575)], "#538d96")
    line(ax, [(156, 590), (284, 659), (463, 672), (432, 829), (546, 850), (677, 850),
              (688, 725), (870, 726)], "#b3d0b6", 1.5, .85)
    for x, y in ((284, 659), (463, 672), (677, 850), (688, 725)):
        ax.add_patch(Circle((x, y), 9, facecolor="#e9b687"))
    line(ax, [(138, 123), (251, 123)], "#b89aab", 1.05, .75)
    imprint(ax, "#ebb085")
    paper(ax, 9, "#e3b2a2", .08)


def wind(ax):
    poly(ax, [(105, 124), (919, 124), (919, 780), (105, 780)], "#c3ccb2")
    ax.add_patch(Circle((304, 328), 121, facecolor="#edc277"))
    path(ax, [(105, 630), (275, 545), (445, 480), (617, 532), (735, 563), (843, 531), (919, 471),
              (919, 566), (919, 685), (919, 780), (671, 780), (353, 780), (105, 780),
              (105, 737), (105, 687), (105, 630)], "#96a483", fill=True)
    path(ax, [(105, 690), (281, 624), (320, 734), (505, 675), (682, 619), (784, 602), (919, 641),
              (919, 692), (919, 743), (919, 780), (671, 780), (353, 780), (105, 780),
              (105, 751), (105, 724), (105, 690)], "#597e6a", fill=True)
    for i in range(5):
        y = 391 + 15 * i
        path(ax, [(142, y), (367, y + 85), (500, y - 100), (863, y - 58)], "#f3e2b7", 1.4, .79)
    path(ax, [(714, 375), (685, 479), (491, 443), (467, 522), (456, 577), (534, 625), (429, 705)],
         "#6d684a", 1.9, .91)
    poly(ax, [(636, 262), (814, 197), (714, 375), (620, 340)], "#c06849")
    poly(ax, [(636, 262), (814, 197), (665, 304), (620, 340)], "#e19d60")
    line(ax, [(636, 262), (714, 375)], "#f4cf91", 1.4)
    line(ax, [(814, 197), (620, 340)], "#f4cf91", 1.4)
    for x, y in ((645, 446), (532, 473), (469, 544), (473, 638)):
        poly(ax, [(x - 21, y - 7), (x + 18, y - 14), (x + 17, y + 12), (x, y + 3),
                  (x - 17, y + 14)], "#bb694d")
    path(ax, [(109, 827), (378, 791), (669, 873), (918, 813)], "#9b895c", 1.4, .75)
    imprint(ax, "#a0875d")
    paper(ax, 10, "#766747", .09)


def letter(ax):
    poly(ax, [(119, 168), (865, 130), (908, 767), (165, 812)], "#d8bdb1")
    poly(ax, [(119, 168), (865, 130), (888, 421), (139, 452)], "#e5ccbe")
    for i in range(6):
        y = 559 + i * 23
        path(ax, [(117, y + 109), (379, y - 154), (615, y + 138), (925, y - 47)],
             "#96675c", 1.2, .66)

    poly(ax, [(248, 456), (724, 359), (787, 657), (313, 766)], "#885a56", .34)
    poly(ax, [(228, 436), (701, 335), (744, 545), (272, 649)], "#996455")
    poly(ax, [(308, 528), (267, 230), (662, 202), (704, 475), (497, 583)], "#f3e1c5")
    poly(ax, [(542, 210), (662, 202), (679, 325)], "#debea0")
    for i in range(5):
        x = 332 + i * 3
        y = 296 + i * 32
        line(ax, [(x, y), (x + 152 - i * 13, y - 10)], "#ac826c", 1.35, .74)
    poly(ax, [(228, 436), (500, 523), (701, 335), (770, 633), (291, 740)], "#af7561")
    poly(ax, [(291, 740), (461, 534), (522, 519), (770, 633)], "#c68b74")
    line(ax, [(228, 436), (500, 523), (701, 335)], "#f1c3a0", 1.4, .91)
    ax.add_patch(Circle((502, 525), 33, facecolor="#8e4e45"))
    ax.add_patch(Circle((501, 521), 23, facecolor="none", edgecolor="#d59174", linewidth=1.1))
    path(ax, [(489, 528), (492, 511), (510, 512), (514, 521)], "#d59174", 1.25)
    imprint(ax, "#9d6559")
    paper(ax, 11, "#7a5449", .1)


def chamber(ax):
    poly(ax, [(106, 121), (915, 121), (915, 789), (106, 789)], "#e5c794")
    poly(ax, [(106, 121), (434, 121), (775, 789), (508, 789)], "#eed7a8")
    poly(ax, [(106, 536), (915, 397), (915, 588), (106, 732)], "#dabc80")
    for i in range(6):
        y = 283 + i * 17
        path(ax, [(137, y), (320, y + 47), (584, y - 116), (873, y + 1)], "#9c704d", 1.15, .74)

    # The paired cutouts follow a violin's upper and lower bouts.
    for x, y, scale, degrees, color in ((397, 540, 1.0, 28, "#a85e42"),
                                        (650, 526, .80, -22, "#44655b")):
        angle = np.deg2rad(degrees)
        cos, sin = np.cos(angle) * scale, np.sin(angle) * scale

        def place(points):
            return [(x + px * cos - py * sin, y + px * sin + py * cos) for px, py in points]

        outline = [(-7, -139), (-81, -151), (-125, -104), (-91, -59), (-70, -15), (-111, 11),
                   (-122, 43), (-148, 116), (-101, 166), (-1, 169), (105, 167), (148, 116),
                   (122, 43), (109, 10), (70, -15), (91, -59), (124, -105), (81, -151), (-7, -139)]
        path(ax, place(outline), color, fill=True)
        poly(ax, place([(-17, -83), (-11, -259), (11, -259), (17, -83)]), color)
        path(ax, place([(-11, -252), (-38, -290), (-9, -312), (19, -288), (34, -270),
                        (15, -248), (11, -248)]), color, fill=True)
        for i in range(4):
            offset = 4.5 * (i - 1.5)
            line(ax, place([(offset, -253), (offset, 112)]), "#ecd6a6", .95, .87)
        line(ax, place([(-28, 39), (28, 39)]), "#efdbad", 2.2)
        poly(ax, place([(-15, 89), (15, 89), (8, 133), (-8, 133)]), "#754d37")
        for direction in (-1, 1):
            path(ax, place([(56 * direction, 11), (39 * direction, 15), (53 * direction, 51),
                            (44 * direction, 60)]), "#efdbad", 1.5, .84)
    for x, y, size, color in ((199, 446, 18, "#a85e42"), (822, 366, 23, "#44655b"),
                             (795, 628, 13, "#a85e42"), (198, 662, 11, "#44655b")):
        ax.add_patch(Circle((x, y), size, facecolor=color))
    path(ax, [(138, 825), (353, 884), (648, 806), (875, 831)], "#ab8255", 1.45, .8)
    imprint(ax, "#a27a50")
    paper(ax, 12, "#8d6a46", .09)


DESIGNS = [
    ("RS007", "토요일의 발걸음", "Swing Jazz", "#743d37", swing, "Two dance shoes above rhythmic floorboards"),
    ("RS008", "자정의 푸른 방", "Modern Jazz", "#252f44", midnight, "An empty blue room with moonlight and an offset chair"),
    ("RS009", "오래된 미래", "Retro Synth-pop Instrumental", "#302940", synth, "A banded sun and a sequencer trace in perspective"),
    ("RS010", "바람이 부는 쪽으로", "Bright Indie Folk", "#eee1be", wind, "A paper kite above sunlit rolling hills"),
    ("RS011", "보내지 못한 편지", "Fingerpicked Acoustic Guitar", "#ead7ca", letter, "An open envelope and six bent string lines"),
    ("RS012", "작은 축제", "Lively Chamber Classical", "#efe0b8", chamber, "A dancing pair of bowed string instruments"),
]


def main():
    out = Path(__file__).resolve().parent
    records = []
    for record, title, genre, background, draw, motif in DESIGNS:
        png = render(background, draw)["png"]
        assert png == render(background, draw)["png"], f"Non-deterministic render: {record}"
        with Image.open(BytesIO(png)) as cover:
            assert cover.size == (1024, 1024) and cover.mode == "RGBA", record
            assert cover.getchannel("A").getextrema() == (255, 255), record
            assert np.asarray(cover.convert("RGB")).std() > 20, record
        filename = f"T_{record}_Cover.png"
        (out / filename).write_bytes(png)
        records.append({"record_id": record, "title": title, "genre": genre, "motif": motif,
                        "file": filename, "bytes": len(png), "sha256": hashlib.sha256(png).hexdigest()})

    manifest = {
        "author": "OpenAI Codex for RecordShop",
        "origin": "Original code-authored geometric artwork using the RecordShop sleeve imprint and paper stippling. No external images, fonts, or AI-generated bitmaps.",
        "intended_use": "Original album cover art created for use in RecordShop and its packaged builds, with no third-party art dependencies.",
        "generator": Path(__file__).name,
        "renderer": "generate_covers.py",
        "format": "1024 x 1024 opaque RGBA PNG",
        "versions": {"matplotlib": matplotlib.__version__, "numpy": np.__version__, "pillow": Image.__version__},
        "records": records,
    }
    (out / "provenance_rs007_rs012.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


if __name__ == "__main__":
    main()
