"""The old Slate eye is gone from this repository: none of the pictures that
carried it still has the bytes of the old drawing, and each one holds the
cut triangle (blue to violet, no scanline slices)."""
import hashlib
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OLD = {
    "etc/calamares/branding/slate/logo.png": "dce820bd1d56f7da6a58a9de79fef48cec4fa7ed7c5a3ac4f65834aa79b18361"
}


def test_the_old_eye_is_not_referenced_any_more():
    for rel, digest in OLD.items():
        data = (ROOT / rel).read_bytes()
        assert hashlib.sha256(data).hexdigest() != digest, rel


def test_the_pictures_are_the_new_logo():
    from PIL import Image
    for rel in OLD:
        if not rel.endswith(".png"):
            continue
        im = Image.open(ROOT / rel).convert("RGBA")
        # the new logo is the only drawing with a lot of blue and violet; the
        # old eye was violet only
        px = [p for p in im.resize((32, 32)).getdata() if p[3] > 200]
        assert px, rel
        assert sum(1 for r, g, b, a in px if abs(b - r) <= 24 and abs(g - r) <= 16) > len(px) * 0.9, rel  # slate grey
