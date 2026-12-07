"""The sRGB palette and simple surfaces shared by the authored Phase 8B widgets."""
import unreal

PAPER = "E6D9C2"
WALNUT = "29231E"
INK = "302F2C"
BRASS = "A38A59"
AMBER = "C28C49"
TEAL = "496762"
DEEP_TEAL = "314E49"


def rgb(value):
    channels = [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)


def slate(value, opacity=1):
    return unreal.SlateColor(specified_color=unreal.LinearColor(*rgb(value), opacity))


def rounded_brush(fill, radius, line=None, opacity=1, width=1):
    item = unreal.SlateBrush()
    item.set_editor_property("draw_as", unreal.SlateBrushDrawType.ROUNDED_BOX)
    item.set_editor_property("tint_color", slate(fill, opacity))
    outline = unreal.SlateBrushOutlineSettings()
    outline.set_editor_property("rounding_type", unreal.SlateBrushRoundingType.FIXED_RADIUS)
    outline.set_editor_property("corner_radii", unreal.Vector4(radius, radius, radius, radius))
    if line is not None:
        outline.set_editor_property("width", width)
        outline.set_editor_property("color", slate(line))
    item.set_editor_property("outline_settings", outline)
    return item

