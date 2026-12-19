from kit import frame


def test_the_page_carries_every_part_of_the_kit_and_the_apps_own():
    sheet, js = frame.assets("/*mine*/", "//mine")
    for rule in (".kit-tile", ".kit-tiles", ".kit-card", ".kit-tag", ".kit-heat", ".kb-row", ".kit-tip", "--k-fs-b", "/*mine*/"):
        assert rule in sheet
    for word in ("kitPlot", "Plotly.purge", "kit-tip", "//mine"):
        assert word in js


def test_tiles_go_two_to_a_row_on_a_phone():
    phone = frame.CSS.split("@media (max-width: 576px)")[1]
    assert ".kit-tiles { grid-template-columns: 1fr 1fr" in phone


def test_a_tile_with_a_value_is_labelled_and_a_note_is_optional():
    html = str(frame.tile("Rows", "1,200", "in work"))
    assert "Rows" in html and "1,200" in html and "in work" in html
    assert "kit-tile-note" not in str(frame.tile("Rows", "1"))


def test_base_line_says_what_the_figure_counts():
    assert "Base: 1,200 projects read" in str(frame.base_line(1200, "projects read"))
