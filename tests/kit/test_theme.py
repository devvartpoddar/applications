from kit import theme


def test_the_house_brand_is_the_repo_file_and_is_read_once():
    assert theme.HOUSE.is_file()
    assert theme.brand()["color"]["palette"]["ink"] == "#1b1f24"
    assert theme.brand() == theme.brand(str(theme.HOUSE))


def test_an_apps_own_brand_file_is_used_when_named(tmp_path):
    f = tmp_path / "_brand.yml"
    f.write_text("color:\n  palette:\n    ink: '#000000'\n")
    assert theme.brand(str(f))["color"]["palette"]["ink"] == "#000000"


def test_the_palette_names_colours_and_the_theme_is_kept_per_file():
    assert theme.palette()["blue"].startswith("#")
    assert theme.theme() is theme.theme()


def test_page_brand_file_reaches_the_palette_and_the_css(tmp_path):
    f = tmp_path / "_brand.yml"
    f.write_text("color:\n  palette:\n    ink: '#123456'\n    blue: '#654321'\n")
    from kit import look
    try:
        theme.use(str(f))
        assert look.look()["blue"] == "#654321" and "--k-blue: #654321" in look.css()
    finally:
        theme.use(None)
    assert look.look()["blue"] != "#654321"
