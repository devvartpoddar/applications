from kit import bar_rows

import json


def rows(n):
    return [{"label": f"r{i}", "value": float(n - i), "text": str(n - i)} for i in range(n)]


def test_every_row_shows_with_its_label_and_text():
    html = str(bar_rows(rows(3)))
    assert html.count('class="kb-row"') == 3 and "r2" in html


def test_a_long_list_shows_the_first_few_dozen_and_says_how_many_more():
    html = str(bar_rows(rows(100)))
    assert html.count('class="kb-row"') == 48
    assert "and 52 more" in html
    assert "r47" in html and "r48" not in html


def test_limit_is_the_callers_and_a_short_list_says_nothing():
    html = str(bar_rows(rows(10), limit=4))
    assert html.count('class="kb-row"') == 4 and "and 6 more" in html
    assert "more" not in str(bar_rows(rows(48)))


def test_click_payloads_become_one_input():
    r = [{"label": "a", "value": 1, "text": "1", "payload": {"k": 1}, "nav": {"n": 2}}]
    html = str(bar_rows(r, input_id="pick"))
    assert html.count("Shiny.setInputValue(&quot;pick&quot;") == 2 or html.count('Shiny.setInputValue("pick"') == 2


def test_narrow_bars_put_the_name_above_the_bar_by_container_not_by_page_width():
    from kit import bars
    assert "container-type: inline-size" in bars.CSS and "@container (max-width: 480px)" in bars.CSS
    assert "@media" not in bars.CSS and "min-height: 44px" in bars.CSS


def test_a_bar_row_can_be_reached_by_keyboard_for_its_tip():
    assert 'tabindex="0"' in str(bar_rows(rows(1)))


def test_a_numpy_number_in_a_payload_does_not_stop_the_page():
    import numpy as np
    r = [{"label": "a", "value": 1, "text": "1", "payload": {"k": np.int64(3)}}]
    assert "3" in str(bar_rows(r))
    assert json.loads(json.dumps(1))


def test_a_row_with_a_tag_for_text_and_no_tip_does_not_write_html_into_the_tooltip():
    from shiny import ui
    html = str(bar_rows([{"label": "A", "value": 1, "text": ui.tags.b("1")}]))
    assert 'data-tip="A"' in html


def test_bars_are_scaled_to_the_longest_of_all_rows_not_of_the_shown():
    rows = [{"label": "a", "value": 10, "text": "10"}, {"label": "b", "value": 5, "text": "5"}, {"label": "c", "value": 100, "text": "100"}]
    html = str(bar_rows(rows, limit=2))
    assert "* 0.1000)" in html and "* 0.0500)" in html and "and 1 more" in html
