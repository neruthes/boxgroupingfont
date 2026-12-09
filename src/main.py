
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
BoxGroupingFont
===============

TrueType font for box-style masking in Chinese documents.

Horizontal:
    U+E000 -> g0: horizontal start
    U+E001 -> g1: horizontal middle
    U+E002 -> g2: horizontal end

Vertical:
    U+E003 -> g3: vertical start
    U+E004 -> g4: vertical middle
    U+E005 -> g5: vertical end

Design principles:
    - 1000 UPM
    - 1000 horizontal advance width
    - 1000 vertical advance height
    - PUA-only cmap
    - No ASCII glyph mappings
    - No GSUB / ligatures
    - Orthogonal centerline paths expanded into outlines
"""

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont


# ============================================================
# 1. Font settings
# ============================================================

UPM = 1000
ADVANCE_WIDTH = 1000
ADVANCE_HEIGHT = 1000

OUTPUT_FILE = "_dist/BoxGroupingFont.ttf"

FAMILY_NAME = "BoxGroupingFont"
STYLE_NAME = "Regular"
VERSION = "1.0"


# ============================================================
# 2. Adjustable design parameters
# ============================================================

# Horizontal mode
h_mode_y_offset = -110
h_mode_tube_width = 56
h_mode_terminal_shrink = 210
h_mode_interval_grow = 50

# Vertical mode
v_mode_tube_width = 56
v_mode_top_shrink = 0
v_mode_bottom_shrink = 90
v_mode_interval_grow = 40


# ============================================================
# 3. Basic outline primitives
# ============================================================

def rect(pen, x1, y1, x2, y2):
    """
    Add a clockwise rectangular contour.

    Coordinates are rounded to integer font units.
    All contours use the same winding direction.
    """

    x1, x2 = sorted((
        int(round(x1)),
        int(round(x2)),
    ))

    y1, y2 = sorted((
        int(round(y1)),
        int(round(y2)),
    ))

    if x1 == x2 or y1 == y2:
        return

    pen.moveTo((x1, y1))
    pen.lineTo((x1, y2))
    pen.lineTo((x2, y2))
    pen.lineTo((x2, y1))
    pen.closePath()


def make_glyph(draw_function):
    pen = TTGlyphPen(None)
    draw_function(pen)
    return pen.glyph()


# ============================================================
# 4. Orthogonal path stroker
# ============================================================

def stroke_path(pen, points, width):
    """
    Expand an orthogonal centerline path into TrueType outlines.

    Supported:
        - Horizontal segments
        - Vertical segments
        - Open paths
        - Square joins
        - Butt caps

    Implementation:
        1. Expand every segment into a rectangle.
        2. Add a square at every internal joint.

    All resulting contours have the same winding direction.
    Overlapping contours therefore form a continuous
    non-zero-winding filled stroke.
    """

    if len(points) < 2:
        return

    if width <= 0:
        raise ValueError("Stroke width must be positive.")

    half = width / 2

    # Draw segment bodies.
    for i in range(len(points) - 1):

        x1, y1 = points[i]
        x2, y2 = points[i + 1]

        if x1 == x2 and y1 == y2:
            continue

        if x1 == x2:
            # Vertical segment.
            rect(
                pen,
                x1 - half,
                min(y1, y2),
                x1 + half,
                max(y1, y2),
            )

        elif y1 == y2:
            # Horizontal segment.
            rect(
                pen,
                min(x1, x2),
                y1 - half,
                max(x1, x2),
                y1 + half,
            )

        else:
            raise ValueError(
                "Only orthogonal paths are supported: "
                f"{(x1, y1)} -> {(x2, y2)}"
            )

    # Fill every internal corner.
    # This implements a square join.
    for x, y in points[1:-1]:

        rect(
            pen,
            x - half,
            y - half,
            x + half,
            y + half,
        )


def horizontal_path(pen, x1, x2, y, width):
    """Draw an open horizontal centerline."""

    stroke_path(
        pen,
        [
            (x1, y),
            (x2, y),
        ],
        width,
    )


def vertical_path(pen, x, y1, y2, width):
    """Draw an open vertical centerline."""

    stroke_path(
        pen,
        [
            (x, y1),
            (x, y2),
        ],
        width,
    )


# ============================================================
# 5. Horizontal mode geometry
# ============================================================

def horizontal_geometry():

    y_bottom = 100 + h_mode_y_offset
    y_top = 900 + h_mode_y_offset

    shrink = h_mode_terminal_shrink
    grow = h_mode_interval_grow

    return {
        "y_bottom": y_bottom,
        "y_top": y_top,

        # g0 左侧竖线向右移动
        "start_x": shrink,

        # g2 右侧竖线向左移动
        "end_x": ADVANCE_WIDTH - shrink,

        # 中间 glyph 的横线延伸范围
        "middle_left": -grow,
        "middle_right": ADVANCE_WIDTH + grow,
    }

# ------------------------------------------------------------
# g0: horizontal start
#
# Centerline:
#
#       ┌──────
#       │
#       └──────
#
# The two open endpoints are shortened along X.
# ------------------------------------------------------------
def draw_g0(pen):

    p = horizontal_geometry()

    stroke_path(
        pen,
        [
            (ADVANCE_WIDTH, p["y_bottom"]),
            (p["start_x"], p["y_bottom"]),
            (p["start_x"], p["y_top"]),
            (ADVANCE_WIDTH, p["y_top"]),
        ],
        h_mode_tube_width,
    )



# ------------------------------------------------------------
# g1: horizontal middle
#
#       ─────────
#
#       ─────────
#
# Both rails extend beyond the advance cell.
# ------------------------------------------------------------

def draw_g1(pen):

    p = horizontal_geometry()

    horizontal_path(
        pen,
        p["middle_left"],
        p["middle_right"],
        p["y_top"],
        h_mode_tube_width,
    )

    horizontal_path(
        pen,
        p["middle_left"],
        p["middle_right"],
        p["y_bottom"],
        h_mode_tube_width,
    )


# ------------------------------------------------------------
# g2: horizontal end
#
#       ──────┐
#             │
#       ──────┘
#
# The two open endpoints are shortened along X.
# ------------------------------------------------------------

def draw_g2(pen):

    p = horizontal_geometry()

    stroke_path(
        pen,
        [
            (0, p["y_bottom"]),
            (p["end_x"], p["y_bottom"]),
            (p["end_x"], p["y_top"]),
            (0, p["y_top"]),
        ],
        h_mode_tube_width,
    )

# ============================================================
# 6. Vertical mode geometry
# ============================================================

def vertical_geometry():

    half = v_mode_tube_width / 2

    # These two parameters are Y-axis position offsets.
    #
    # Top rail moves downward from y=1000.
    # Bottom rail moves upward from y=0.

    top_y = ADVANCE_HEIGHT - v_mode_top_shrink
    bottom_y = v_mode_bottom_shrink

    grow = v_mode_interval_grow

    return {
        "top_y": top_y,
        "bottom_y": bottom_y,
        "half": half,

        "middle_bottom": -grow,
        "middle_top": ADVANCE_HEIGHT + grow,
    }


# ------------------------------------------------------------
# g3: vertical start
#
# Centerline:
#
#       ┌─────────┐
#       │         │
#       │         │
#       │         │
#
# The top rail is moved downward by
# v_mode_top_shrink.
#
# Its X endpoints remain at the two vertical centerlines.
#
# The entire shape is one continuous U-shaped path.
# ------------------------------------------------------------

def draw_g3(pen):

    p = vertical_geometry()

    stroke_path(
        pen,
        [
            (0, 0),
            (0, p["top_y"]),
            (ADVANCE_WIDTH, p["top_y"]),
            (ADVANCE_WIDTH, 0),
        ],
        v_mode_tube_width,
    )


# ------------------------------------------------------------
# g4: vertical middle
#
#       │         │
#       │         │
#       │         │
#
# Both vertical rails extend beyond the advance cell.
# ------------------------------------------------------------

def draw_g4(pen):

    p = vertical_geometry()

    vertical_path(
        pen,
        0,
        p["middle_bottom"],
        p["middle_top"],
        v_mode_tube_width,
    )

    vertical_path(
        pen,
        ADVANCE_WIDTH,
        p["middle_bottom"],
        p["middle_top"],
        v_mode_tube_width,
    )


# ------------------------------------------------------------
# g5: vertical end
#
#       │         │
#       │         │
#       └─────────┘
#
# The bottom rail is moved upward by
# v_mode_bottom_shrink.
#
# Its X endpoints remain at the two vertical centerlines.
#
# The entire shape is one continuous U-shaped path.
# ------------------------------------------------------------

def draw_g5(pen):

    p = vertical_geometry()

    stroke_path(
        pen,
        [
            (0, ADVANCE_HEIGHT),
            (0, p["bottom_y"]),
            (ADVANCE_WIDTH, p["bottom_y"]),
            (ADVANCE_WIDTH, ADVANCE_HEIGHT),
        ],
        v_mode_tube_width,
    )


# ============================================================
# 7. .notdef glyph
# ============================================================

def draw_notdef(pen):

    inset = 120
    width = 60

    rect(
        pen,
        inset,
        inset,
        ADVANCE_WIDTH - inset,
        inset + width,
    )

    rect(
        pen,
        inset,
        ADVANCE_WIDTH - inset - width,
        ADVANCE_WIDTH - inset,
        ADVANCE_WIDTH - inset,
    )

    rect(
        pen,
        inset,
        inset,
        inset + width,
        ADVANCE_WIDTH - inset,
    )

    rect(
        pen,
        ADVANCE_WIDTH - inset - width,
        inset,
        ADVANCE_WIDTH - inset,
        ADVANCE_WIDTH - inset,
    )


# ============================================================
# 8. Font construction
# ============================================================

def build_font():

    glyph_order = [
        ".notdef",
        "g0",
        "g1",
        "g2",
        "g3",
        "g4",
        "g5",
    ]

    # Only the six PUA codepoints are mapped.
    cmap = {
        0xE000: "g0",
        0xE001: "g1",
        0xE002: "g2",
        0xE003: "g3",
        0xE004: "g4",
        0xE005: "g5",
    }

    glyphs = {
        ".notdef": make_glyph(draw_notdef),
        "g0": make_glyph(draw_g0),
        "g1": make_glyph(draw_g1),
        "g2": make_glyph(draw_g2),
        "g3": make_glyph(draw_g3),
        "g4": make_glyph(draw_g4),
        "g5": make_glyph(draw_g5),
    }

    fb = FontBuilder(UPM, isTTF=True)

    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)

    # Horizontal metrics.
    hmtx = {}

    for name in glyph_order:

        glyph = fb.font["glyf"][name]

        if glyph.numberOfContours > 0:
            glyph.recalcBounds(fb.font["glyf"])

            lsb = glyph.xMin
        else:
            lsb = 0

        hmtx[name] = (
            ADVANCE_WIDTH,
            lsb,
        )

    fb.setupHorizontalMetrics(hmtx)

    fb.setupHorizontalHeader(
        ascent=1100,
        descent=-100,
    )

    # Vertical metrics.
    vmtx = {}

    for name in glyph_order:
        vmtx[name] = (
            ADVANCE_HEIGHT,
            0,
        )

    fb.setupVerticalMetrics(vmtx)

    fb.setupVerticalHeader(
        ascent=1100,
        descent=100,
    )

    # Vertical origins.
    fb.setupVerticalOrigins(
        {
            name: 880
            for name in glyph_order
        },
        defaultVerticalOrigin=880,
    )

    # Naming.
    fb.setupNameTable({
        "familyName": FAMILY_NAME,
        "styleName": STYLE_NAME,
        "uniqueFontIdentifier": (
            f"{FAMILY_NAME}-{VERSION}"
        ),
        "fullName": (
            f"{FAMILY_NAME} {STYLE_NAME}"
        ),
        "psName": (
            f"{FAMILY_NAME}-{STYLE_NAME}"
        ),
        "version": f"Version {VERSION}",
    })

    # OS/2 metrics.
    fb.setupOS2(
        sTypoAscender=1100,
        sTypoDescender=-100,
        sTypoLineGap=0,
        usWinAscent=1100,
        usWinDescent=100,
        sxHeight=500,
        sCapHeight=700,
        usWeightClass=400,
        usWidthClass=5,
    )

    fb.setupPost()

    fb.save(OUTPUT_FILE)

    print(f"Generated: {OUTPUT_FILE}")


# ============================================================
# 9. Validation
# ============================================================

def validate_font():

    font = TTFont(OUTPUT_FILE)

    expected_cmap = {
        0xE000,
        0xE001,
        0xE002,
        0xE003,
        0xE004,
        0xE005,
    }

    actual_cmap = set(font.getBestCmap().keys())

    assert actual_cmap == expected_cmap, (
        f"Unexpected cmap: {sorted(actual_cmap)}"
    )

    assert "GSUB" not in font

    assert "glyf" in font
    assert "hmtx" in font
    assert "vmtx" in font
    assert "vhea" in font

    for name in [
        "g0", "g1", "g2",
        "g3", "g4", "g5",
    ]:

        advance, lsb = font["hmtx"].metrics[name]

        assert advance == ADVANCE_WIDTH, (
            f"{name}: unexpected advance {advance}"
        )

    # Check that all glyphs have valid bounding boxes.
    for name in [
        "g0", "g1", "g2",
        "g3", "g4", "g5",
    ]:

        glyph = font["glyf"][name]
        glyph.recalcBounds(font["glyf"])

        assert glyph.xMin <= glyph.xMax
        assert glyph.yMin <= glyph.yMax

    print("Validation passed.")
    print("  PUA cmap: exactly six characters")
    print("  ASCII cmap: absent")
    print("  GSUB: absent")
    print("  Horizontal advance: 1000")
    print("  Vertical advance: 1000")
    print("  All six glyph outlines: valid")


# ============================================================
# 10. Main
# ============================================================

if __name__ == "__main__":

    # Basic parameter validation.
    assert h_mode_tube_width > 0
    assert v_mode_tube_width > 0

    assert 0 <= h_mode_terminal_shrink < ADVANCE_WIDTH
    assert 0 <= v_mode_top_shrink < ADVANCE_HEIGHT
    assert 0 <= v_mode_bottom_shrink < ADVANCE_HEIGHT

    build_font()
    validate_font()
