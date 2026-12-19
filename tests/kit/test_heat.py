from kit import heat, heat_table

import numpy as np


def grid(**kw):
    return heat_table(["r1", "r2"], ["c1", "c2"], [[1, None], [0, 4]], **kw)


def test_a_count_is_a_cell_and_none_or_zero_is_left_blank():
    html = str(grid())
    assert html.count('class="h"') == 2 and html.count('class="h e"') == 2


def test_totals_and_clicks_are_added_when_given():
    html = str(grid(row_tot=[1, 4], col_tot=[1, 4], grand=5, keys=[[{"a": 1}, None], [None, {"a": 2}]], input_id="pick"))
    assert "All" in html and html.count("setInputValue") == 2


def test_a_numpy_count_key_does_not_stop_the_page():
    assert "7" in str(grid(keys=[[{"n": np.int64(7)}, None], [None, None]]))


def test_empty_rows_or_columns_say_nothing_to_show():
    assert "Nothing to show." in str(heat_table([], ["c"], []))
    assert "Nothing to show." in str(heat_table(["r"], [], [[]]))


def test_a_phone_gets_44px_cells_and_name_links_and_narrower_names():
    phone = heat.CSS.split("@media (max-width: 576px)")[1]
    assert "max(var(--kh-h), 44px)" in phone and ".kit-heat .lnk { min-height: 44px" in phone
    assert "min(var(--kh-lw), 120px)" in phone


def test_layout_numbers_reach_the_css_as_variables():
    style = str(grid(label_w=100))
    assert f"--kh-h:{heat.CELL_H}px" in style and "--kh-lw:100px" in style and f"--kh-div:{heat.DIV_W}px" in style


def test_a_long_column_word_widens_the_least_width():
    wide = str(heat_table(["r"], ["extraordinarily"], [[1]]))
    narrow = str(heat_table(["r"], ["ab"], [[1]]))
    num = lambda h: int(h.split("calc(var(--kh-label) + ")[1].split("px")[0])
    assert num(wide) > num(narrow)


def test_a_nan_cell_is_blank_like_none():
    nan = float("nan")
    html = str(heat_table(["r"], ["a", "b"], [[nan, 3]]))
    assert html.count('class="h e"') == 1 and ">3<" in html
