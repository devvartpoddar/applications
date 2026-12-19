from kit import look

import importlib

theme = importlib.import_module("kit.theme")     # kit.theme the name is the function


def test_body_font_comes_from_the_brand_file_and_sizes_from_look():
    family = theme.brand()["typography"]["base"]["family"]
    assert look.look()["font"].startswith(family)
    assert "size" not in theme.brand()["typography"]["base"]
    assert f"--k-fs-b: {look._DEFAULT['type']['b'][0]}px" in look.css()


def test_ramp_runs_light_to_dark_and_clamps():
    assert look.ramp(-1) == look.ramp(0) != look.ramp(1) == look.ramp(2)
