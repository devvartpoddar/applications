import kit

import logging

import pytest


def test_bar_shows_values_and_keeps_a_fraction():
    fig = kit.bar(["a", "b", "c"], [1234, 5, 0.4])
    assert list(fig.data[0].text) == ["1,234", "5", "0.4"]


def test_bar_lists_of_different_length_stop_loudly():
    with pytest.raises(ValueError, match="text has 1"):
        kit.bar(["a", "b"], [1, 2], text=["x"])


def test_world_lists_of_different_length_stop_loudly():
    with pytest.raises(ValueError, match="names has 1"):
        kit.world(["KE", "UG"], [1, 2], ["Kenya"])


def test_empty_says_why():
    assert kit.empty("T", "nothing").layout.annotations[0].text == "nothing"


def test_world_keeps_countries_and_counts_what_it_leaves_off(caplog):
    with caplog.at_level(logging.WARNING, logger="kit.charts"):
        fig = kit.world(["KE", "ZZ", None, "ke"], [1, 2, 3, 4], ["Kenya", "Nowhere", "Region", "Kenya2"])
    assert list(fig.data[0].locations) == ["KEN", "KEN"]
    assert fig.layout.meta["left_off"] == 2
    assert "2 of 4" in caplog.text


def test_world_with_every_code_known_leaves_off_none(caplog):
    with caplog.at_level(logging.WARNING, logger="kit.charts"):
        fig = kit.world(["KE"], [1], ["Kenya"])
    assert fig.layout.meta["left_off"] == 0 and not caplog.records


def test_bar_takes_numpy_numbers_like_plain_ones():
    import numpy as np
    fig = kit.bar(["a", "b"], np.array([1200, 5]))
    assert list(fig.data[0].text) == ["1,200", "5"]
    assert fig.layout.yaxis.range[1] > 1200


def test_bar_leaves_room_past_the_longest_bar_for_its_value():
    short, long = kit.bar(["a"], [100], text=["1"]), kit.bar(["a"], [100], text=["1,234,567 · 54%"])
    assert long.layout.yaxis.range[1] > short.layout.yaxis.range[1] > 100


def test_figure_is_the_house_layout():
    import plotly.graph_objects as go
    fig = kit.figure(go.Figure(go.Bar(x=["a"], y=[1])), title="T", height=300)
    assert fig.layout.height == 300 and fig.layout.title.text == "T" and not fig.layout.showlegend
    assert fig.layout.font.family.startswith("Inter") or fig.layout.font.family


def test_plot_shows_a_figure_with_the_click_script_and_none_as_nothing():
    import asyncio

    @kit.plot
    def some():
        return kit.empty("T")

    @kit.plot
    def none():
        return None

    shown = str(asyncio.run(some.fn()))
    assert "kitPlot(" in shown
    assert asyncio.run(none.fn()) is None
