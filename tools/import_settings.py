"""Tells Godot how to store the pictures of the models: compressed for the graphics card, with
smaller versions for the distance. Run it after the Blender scripts have made new models:

    python tools/import_settings.py

Then open the project, or run Godot with --import. Pictures that have settings keep them."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEXT = """[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="res://%s"

[params]

compress/mode=2
compress/high_quality=%s
compress/normal_map=%d
mipmaps/generate=true
process/fix_alpha_border=false
detect_3d/compress_to=0
"""


def main():
    new = 0
    for picture in sorted((ROOT / "scr/model").rglob("*.webp")):
        settings = picture.with_name(picture.name + ".import")
        if settings.exists():
            continue
        shape = picture.stem.endswith("_normal")
        settings.write_text(TEXT % (picture.relative_to(ROOT).as_posix(), "false" if shape else "true", shape), encoding="utf-8", newline="\n")
        new += 1
    print("%d pictures have new settings" % new)


if __name__ == "__main__":
    main()
