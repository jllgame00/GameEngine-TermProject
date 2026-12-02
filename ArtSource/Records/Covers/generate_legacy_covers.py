"""Generate the original RS001–RS003 vector sleeve and PNG sources."""

import hashlib
from io import BytesIO
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from generate_covers import line, paper, path, poly, render
import matplotlib
from matplotlib.patches import Circle, Ellipse
import numpy as np
from PIL import Image
import PIL


OUT = Path(__file__).resolve().parent


def imprint(ax, color):
    for x in (92, 114, 136):
        line(ax, [(x, 938), (x + 12, 938)], color, 1.8)


def rain(ax):
    # Sunlight breaks through rain-streaked window panes above the sill.
    poly(ax, [(111, 105), (871, 105), (871, 762), (111, 762)], "#182d2b")
    poly(ax, [(136, 129), (841, 129), (841, 721), (136, 721)], "#6d9790")
    poly(ax, [(136, 347), (841, 230), (841, 500), (136, 591)], "#a8aaa0")
    poly(ax, [(136, 405), (841, 309), (841, 433), (136, 535)], "#d4bb8a")
    ax.add_patch(Circle((644, 309), 133, facecolor="#ecc18a"))
    poly(ax, [(136, 568), (300, 483), (490, 494), (653, 442), (841, 468),
              (841, 721), (136, 721)], "#477167")
    poly(ax, [(136, 660), (315, 539), (476, 576), (635, 527), (841, 536),
              (841, 721), (136, 721)], "#36574e")
    for i in range(9):
        y = 566 + i * 19
        length = 252 - i * 14
        x = 504 + (i % 3) * 27
        path(ax, [(x, y), (x + 43, y - 8), (x + length - 50, y + 3), (x + length, y - 6)],
             "#eac797", 2.2, .67)
    for x, width in ((336, 14), (523, 11), (724, 18)):
        poly(ax, [(x, 129), (x + width, 129), (x + width, 721), (x, 721)], "#1c3530")
        line(ax, [(x + width + 2, 139), (x + width + 2, 712)], "#d5bf95", .85, .55)
    for x, y, length in ((171, 183, 118), (245, 264, 74), (290, 163, 151),
                         (387, 253, 95), (449, 178, 148), (569, 193, 40),
                         (686, 345, 93), (784, 174, 112), (802, 403, 102)):
        path(ax, [(x, y), (x - 5, y + length * .25), (x - 2, y + length * .75),
                  (x - 4, y + length)], "#e2dbb8", 1.2, .63)
        ax.add_patch(Circle((x - 4, y + length), 3.1, facecolor="#eee2c0", alpha=.8))
    poly(ax, [(88, 724), (889, 724), (935, 771), (73, 771)], "#986e4d")
    poly(ax, [(73, 771), (935, 771), (924, 795), (84, 795)], "#21332b")
    line(ax, [(94, 752), (872, 752)], "#dcab78", 1.4, .8)
    path(ax, [(116, 854), (310, 833), (598, 896), (900, 841)], "#d4bb8a", 1.25, .65)
    imprint(ax, "#dabe90")
    paper(ax, 1, "#eee0b5", .085)


def teahouse(ax):
    # A rim-lit cup and the angled window light of an otherwise dark table.
    poly(ax, [(120, 90), (527, 90), (872, 855), (478, 855)], "#784541")
    poly(ax, [(211, 90), (389, 90), (770, 855), (592, 855)], "#985a4e", .58)
    for i in range(6):
        path(ax, [(116, 754 + i * 15), (340, 682 + i * 19), (658, 900 - i * 8),
                  (893, 797 + i * 12)], "#c99472", 1.15, .47)
    ax.add_patch(Ellipse((536, 599), 648, 406, angle=-10, facecolor="#412b35", alpha=.7))
    ax.add_patch(Circle((473, 529), 271, facecolor="#77473d"))
    ax.add_patch(Circle((473, 510), 271, facecolor="#d29b73"))
    ax.add_patch(Circle((473, 510), 247, facecolor="#e9c59a"))
    ax.add_patch(Circle((473, 510), 209, facecolor="#bd8b69"))
    for radius in (222, 232, 240):
        ax.add_patch(Circle((473, 510), radius, facecolor="none", edgecolor="#a36958",
                            linewidth=.9, alpha=.7))
    ax.add_patch(Ellipse((522, 553), 419, 312, angle=18, facecolor="#8e5d50", alpha=.64))
    ax.add_patch(Ellipse((638, 505), 178, 118, angle=23, facecolor="#f2d6ab"))
    ax.add_patch(Ellipse((648, 506), 128, 71, angle=23, facecolor="#ac735d"))
    ax.add_patch(Circle((463, 503), 167, facecolor="#f5dbaf"))
    ax.add_patch(Circle((464, 500), 148, facecolor="#9d503b"))
    ax.add_patch(Circle((467, 514), 136, facecolor="#b96942"))
    ax.add_patch(Ellipse((427, 535), 168, 59, angle=-22, facecolor="#dc9256", alpha=.64))
    path(ax, [(341, 520), (372, 545), (455, 521), (502, 488)], "#efad69", 2.0, .8)
    for i in range(3):
        x = 428 + i * 25
        path(ax, [(x, 454), (x - 128, 394), (x + 102, 329), (x + 43, 265),
                  (x - 12, 207), (x + 34, 174), (x + 100, 147)],
             "#f5d3a4", 2.4 - .43 * i, .74 - .16 * i)
    imprint(ax, "#e2b686")
    paper(ax, 2, "#ffd4a0", .072)


def neon(ax):
    # A slanted road, a row of starting lights, and accelerating traces.
    poly(ax, [(107, 761), (567, 221), (886, 221), (411, 853), (107, 853)], "#40304e")
    poly(ax, [(474, 740), (818, 310), (895, 310), (585, 740)], "#65334d")
    poly(ax, [(140, 723), (545, 226), (609, 226), (257, 723)], "#834452")
    poly(ax, [(136, 848), (680, 221), (729, 221), (296, 848)], "#e27659")
    poly(ax, [(285, 848), (730, 221), (749, 221), (338, 848)], "#ffb373")
    poly(ax, [(384, 848), (776, 235), (797, 235), (466, 848)], "#b74456")
    poly(ax, [(532, 848), (859, 278), (876, 278), (577, 848)], "#518486")
    poly(ax, [(166, 797), (192, 797), (705, 221), (691, 221)], "#ffd48c", .77)
    poly(ax, [(550, 832), (572, 832), (875, 278), (868, 278)], "#94d0bd", .82)
    for x, y, length in ((115, 806, 79), (184, 668, 88), (671, 739, 84),
                         (687, 651, 88), (756, 617, 62), (787, 535, 52), (813, 451, 36)):
        line(ax, [(x, y), (x + length, y - length * 1.18)], "#eeaf81", 1.4, .68)
    poly(ax, [(520, 114), (856, 114), (895, 184), (553, 184)], "#5c475a")
    poly(ax, [(550, 126), (838, 126), (860, 168), (572, 168)], "#221d31")
    for x, color in ((597, "#c95768"), (657, "#f08b68"), (717, "#ffd28d"), (777, "#8bc4aa")):
        ax.add_patch(Ellipse((x, 147), 41, 34, facecolor=color, alpha=.25))
        ax.add_patch(Ellipse((x, 146), 30, 22, facecolor=color))
    for x, y, color in ((207, 200, "#cf667a"), (225, 232, "#f0a173"), (172, 267, "#6b9297")):
        line(ax, [(x, y), (x + 221, y), (x + 283, y - 68)], color, 2.1, .76)
    imprint(ax, "#ffc38f")
    paper(ax, 3, "#fbc890", .09)


DESIGNS = [
    ("RS001", "#30483d", rain, "비 갠 오후", "창가의 세 사람",
     "피아노 화음 사이로 브러시와 베이스가 느긋하게 흐릅니다."),
    ("RS002", "#56363a", teahouse, "새벽의 찻집", "유월의 등불",
     "전기 피아노와 베이스가 가볍게 박자를 주고받습니다."),
    ("RS003", "#31263b", neon, "네온 질주", "신호등 오락실",
     "짧게 끊기는 전자음과 드럼이 빠르게 몰아칩니다."),
]


def main():
    records = []
    for record, background, draw, title, artist, impression in DESIGNS:
        files = render(background, draw)
        assert files == render(background, draw), f"Non-deterministic render of {record}"
        with Image.open(BytesIO(files["png"])) as image:
            assert image.size == (1024, 1024) and image.mode == "RGBA"
            assert image.getchannel("A").getextrema() == (255, 255)
            assert np.asarray(image.convert("RGB")).std() > 20
        elements = ET.fromstring(files["svg"]).iter()
        assert all(element.tag.rsplit("}", 1)[-1] not in {"image", "text"} for element in elements)

        outputs = {}
        for suffix, data in files.items():
            name = f"T_{record}_Cover.{suffix}"
            (OUT / name).write_bytes(data)
            outputs[suffix] = {"file": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        records.append({"record_id": record, "title": title, "artist": artist,
                        "listening_impression_ko": impression, "outputs": outputs})

    manifest = {
        "method": "Original RecordShop code-authored vectors. No external art, fonts or generated bitmaps.",
        "generator": Path(__file__).name,
        "renderer": "generate_covers.py",
        "music_source": "ArtSource/Audio/Music/compose_music.py",
        "versions": {"matplotlib": matplotlib.__version__, "numpy": np.__version__, "pillow": PIL.__version__},
        "records": records,
    }
    manifest_path = OUT / "provenance_rs001_rs003.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
