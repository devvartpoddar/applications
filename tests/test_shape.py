from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = (ROOT / "CODEMAP.md").read_text()


def _files_by_folder() -> dict[str, str]:
    """Folder (as written in the Folder column) -> the Files cell of its row."""
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in MAP.splitlines() if line.startswith("| `")]
    return {r[0].strip("`"): r[2] for r in rows}


def test_every_kit_and_apps_file_is_in_the_row_of_its_own_folder():
    by_folder = _files_by_folder()
    files = [p for d in ("kit", "apps") for p in (ROOT / d).rglob("*")
             if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc" and p.name != "py.typed"]
    assert files
    missing = [str(p.relative_to(ROOT)) for p in sorted(files)
               if f"`{p.name}`" not in by_folder.get(f"{p.parent.relative_to(ROOT)}/", "")]
    assert missing == []


def test_every_kit_file_has_its_test_file():
    names = [p.stem for p in (ROOT / "kit").glob("*.py") if p.stem != "__init__"]
    assert [n for n in names if not (ROOT / "tests" / "kit" / f"test_{n}.py").is_file()] == []
