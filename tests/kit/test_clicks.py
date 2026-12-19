from kit import clicks

import json

import numpy as np


def test_click_js_sets_one_input_to_the_payload_with_event_priority():
    js = clicks.click_js("pick", {"id": 3})
    assert js == 'Shiny.setInputValue("pick", {"id": 3}, {priority: \'event\'})'


def test_click_js_writes_what_json_cannot_as_text():
    js = clicks.click_js("pick", {"n": np.int64(4), "when": np.datetime64("2024-01-02")})
    payload = json.loads(js.split(", ", 1)[1].rsplit(", {priority", 1)[0])
    assert payload["n"] == "4" and payload["when"] == "2024-01-02"


def test_the_page_script_binds_plotly_clicks_to_an_input_named_after_the_output():
    assert "kitPlot" in clicks.JS and "_click" in clicks.JS and "plotly_click" in clicks.JS
