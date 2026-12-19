import kit
from kit import marks


def test_the_four_marks_are_in_kit_and_are_the_ones_in_marks():
    for name in ("tag", "dot", "quote", "fold"):
        assert getattr(kit, name) is getattr(marks, name)


def test_tag_kind_falls_back_to_plain_and_title_is_the_tip():
    assert "kit-tag-tint" in str(kit.tag("x", "tint"))
    assert "kit-tag-plain" in str(kit.tag("x", "nonsense"))
    assert 'data-tip="why"' in str(kit.tag("x", title="why"))


def test_dot_colour_and_hollow():
    html = str(kit.dot("ok", "#123456", hollow=True))
    assert "color:#123456" in html and "hollow" in html


def test_quote_clips_long_text_at_a_word_and_keeps_all_of_it():
    text = " ".join(["word"] * 200)
    html = str(kit.quote(text, "p. 4", limit=100))
    assert "show more" in html and html.count("word") == 200 and "p. 4" in html
    assert "show more" not in str(kit.quote("short"))


def test_fold_opens_only_when_asked():
    assert "open" not in str(kit.fold("T", ["l"], "body"))
    assert "open" in str(kit.fold("T", ["l"], "body", open=True))


def test_the_page_css_carries_the_marks():
    assert ".kit-tag" in marks.CSS and ".kit-fold" in marks.CSS


def test_a_tag_with_a_tip_takes_focus_and_the_tip_script_opens_on_tap_and_focus():
    from kit import look
    assert 'tabindex="0"' in str(kit.tag("x", title="why")) and "tabindex" not in str(kit.tag("x"))
    js = look.js()
    assert "'click'" in js and "'focusin'" in js and "Escape" in js


def test_fold_and_card_are_44px_high_on_a_phone():
    import importlib
    cards = importlib.import_module("kit.cards")     # kit.cards the name is the function
    assert "min-height: 44px" in marks.CSS and "min-height: 44px" in cards.CSS
