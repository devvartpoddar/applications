from kit import tip


def test_the_tip_opens_on_hover_tap_and_focus_and_closes_on_escape():
    for word in ("mouseover", "'click'", "'focusin'", "Escape"):
        assert word in tip.JS
    assert ".kit-tip" in tip.CSS
