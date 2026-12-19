import json
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CATALOG = json.loads((ROOT / "apps" / "catalog.json").read_text())


@pytest.mark.parametrize("name", sorted(CATALOG))
def test_every_catalog_app_has_its_folder_and_app_py(name):
    assert (ROOT / "apps" / name / "app.py").is_file()


def test_every_app_folder_with_an_app_py_is_in_the_catalog():
    apps = {p.parent.name for p in (ROOT / "apps").glob("*/app.py")}
    assert apps <= set(CATALOG)


def test_hello_serves_its_first_page(tmp_path):
    pytest.importorskip("shiny")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    log = tmp_path / "shiny.log"
    with log.open("w") as out:
        proc = subprocess.Popen([sys.executable, "-m", "shiny", "run", str(ROOT / "apps/hello/app.py"), "--port", str(port)],
                                stdout=out, stderr=subprocess.STDOUT, cwd=ROOT)
        try:
            page = ""
            for _ in range(60):
                try:
                    page = urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=2).read().decode()
                    break
                except OSError:
                    time.sleep(1)
        finally:
            proc.terminate()
            proc.wait(10)
    assert "Hello" in page, log.read_text()[-2000:]
