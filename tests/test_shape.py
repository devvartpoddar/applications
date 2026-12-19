from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = (ROOT / "CODEMAP.md").read_text()


def test_every_kit_and_apps_file_is_in_the_codemap():
    files = [p for d in ("kit", "apps") for p in (ROOT / d).rglob("*")
             if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc" and p.name != "py.typed"]
    assert files
    assert [str(p.relative_to(ROOT)) for p in sorted(files) if p.name not in MAP] == []
