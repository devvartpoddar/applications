from kit import keys

import logging
import os

SECRET = "s3cr3t-value"


def test_parse_reads_key_value_quotes_export_and_skips_comments():
    text = f"# c\n\nA=1\nexport B='two words'\nC=\"{SECRET}\"\n"
    assert keys.parse(text) == {"A": "1", "B": "two words", "C": SECRET}


def test_spaced_line_is_skipped_loudly_with_the_name_never_the_value(caplog):
    with caplog.at_level(logging.WARNING, logger="kit.keys"):
        found = keys.parse(f"GOOD=1\nBAD_KEY = {SECRET}\n")
    assert found == {"GOOD": "1"}
    assert "BAD_KEY" in caplog.text
    assert SECRET not in caplog.text


def test_bare_word_line_is_reported_by_number_only(caplog):
    with caplog.at_level(logging.WARNING, logger="kit.keys"):
        keys.parse(f"A=1\n{SECRET}\n")
    assert "line 2" in caplog.text
    assert SECRET not in caplog.text


def test_load_sets_new_names_and_leaves_the_environment_alone(tmp_path, monkeypatch):
    f = tmp_path / "env"
    f.write_text("KIT_T_NEW=1\nKIT_T_OLD=file\n")
    monkeypatch.delenv("KIT_T_NEW", raising=False)
    monkeypatch.setenv("KIT_T_OLD", "mine")
    assert keys.load(f) == ["KIT_T_NEW"]
    assert os.environ["KIT_T_NEW"] == "1" and os.environ["KIT_T_OLD"] == "mine"
    monkeypatch.delenv("KIT_T_NEW")


def test_missing_file_is_quiet(tmp_path, caplog):
    with caplog.at_level(logging.WARNING, logger="kit.keys"):
        assert keys.load(tmp_path / "none") == []
    assert not caplog.records


def test_unreadable_file_is_logged(tmp_path, caplog):
    f = tmp_path / "env"
    f.write_bytes(b"\xff\xfe\x00bad")           # not UTF-8: the same loud path as a permission error
    with caplog.at_level(logging.WARNING, logger="kit.keys"):
        assert keys.load(f) == []
    assert "could not be read" in caplog.text


def test_a_link_is_not_followed_and_says_so(tmp_path, caplog):
    real = tmp_path / "real"
    real.write_text("KIT_T_LINK=1\n")
    link = tmp_path / "env"
    link.symlink_to(real)
    with caplog.at_level(logging.WARNING, logger="kit.keys"):
        assert keys.load(link) == []
    assert "link" in caplog.text
