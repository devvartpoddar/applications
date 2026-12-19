import kit
from kit.charts import wrap

import logging


def test_wrap_breaks_at_spaces_and_ends_long_names_with_an_ellipsis():
    assert wrap("one two three four", 9) == "one two<br>three<br>four"
    out = wrap("aaa bbb ccc ddd eee fff", 3, lines=2)
    assert out == "aaa<br>bbb…"


def test_bar_shows_values_and_wraps_horizontal_names():
    fig = kit.bar(["a long name here", "b"], [1234, 5], horizontal=True, wrap_at=6)
    assert list(fig.data[0].text) == ["1,234", "5"]
    assert any("<br>" in t for t in fig.layout.yaxis.ticktext)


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
