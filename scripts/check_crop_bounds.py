"""Check crop geometry using only the project's two needed definitions."""

import ast
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[1] / "ai-clips-maker" / "resize"


def load_definition(filename, name, namespace, owner=None):
    path = SOURCE / filename
    nodes = ast.parse(path.read_text()).body
    if owner:
        nodes = next(node.body for node in nodes if isinstance(node, ast.ClassDef) and node.name == owner)
    definition = next(node for node in nodes if getattr(node, "name", None) == name)
    exec(compile(ast.Module(body=[definition], type_ignores=[]), str(path), "exec"), namespace)


def main():
    namespace = {}
    load_definition("rect.py", "Rect", namespace)
    load_definition("resizer.py", "_calc_crop", namespace, owner="Resizer")
    rect, crop = namespace["Rect"], namespace["_calc_crop"]

    for center, expected in [(384, 81), (1536, 1233), (1810, 1313), (96, 0)]:
        box = crop(None, rect(center - 100, 300, 200, 240), 607, 1080,
                   frame_width=1920, frame_height=1080)
        if (box.x, box.y, box.x + box.width, box.y + box.height) != (expected, 0, expected + 607, 1080):
            raise AssertionError(f"Unexpected portrait crop at x={center}: {box}")

    for y, expected in [(0, 0), (950, 473)]:
        box = crop(None, rect(300, y, 200, 120), 1080, 607,
                   frame_width=1920, frame_height=1080)
        if box.y != expected or box.y + box.height > 1080:
            raise AssertionError(f"Unexpected crop at y={y}: {box}")

    try:
        crop(None, rect(0, 0, 200, 120), 1921, 1080,
             frame_width=1920, frame_height=1080)
    except ValueError:
        pass
    else:
        raise AssertionError("Oversized crop was accepted.")

    print("7 crop geometry checks passed.")


if __name__ == "__main__":
    main()
