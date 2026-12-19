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
