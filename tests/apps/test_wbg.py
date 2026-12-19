import kit

import importlib.util
import re
from pathlib import Path

import pytest

spec = importlib.util.find_spec("wbg_portfolio") if importlib.util.find_spec("wbg_portfolio") else None
pytestmark = pytest.mark.skipif(spec is None or not spec.origin, reason="wbg_portfolio is not installed")


def test_everything_the_wbg_pages_take_from_kit_is_there():
    web = Path(spec.origin).parent / "web"
    used = {m for f in web.rglob("*.py") for m in re.findall(r"\bkit\.([A-Za-z_]\w*)", f.read_text())}
    assert used, "found no use of kit in the wbg pages"
    assert not [n for n in sorted(used) if not hasattr(kit, n)]
