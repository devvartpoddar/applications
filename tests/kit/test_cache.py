import kit
from kit import cache

import threading


def test_cached_computes_once_and_none_seconds_keeps_it():
    calls = []
    for _ in range(3):
        kit.cached(("t", "once"), lambda: calls.append(1) or 7, seconds=None)
    assert calls == [1]
    assert kit.peek(("t", "once")) == 7


def test_expired_value_is_computed_again():
    calls = []
    kit.cached(("t", "ttl"), lambda: calls.append(1), seconds=0)
    kit.cached(("t", "ttl"), lambda: calls.append(1), seconds=0)
    assert len(calls) == 2


def test_put_peek_forget_by_prefix():
    kit.put(("t", "a", 1), "x")
    kit.put(("t", "b", 1), "y")
    kit.forget(("t", "a"))
    assert kit.peek(("t", "a", 1), "gone") == "gone"
    assert kit.peek(("t", "b", 1)) == "y"


def test_a_fill_started_before_forget_does_not_store_its_older_result():
    key = ("t", "race")
    started, release = threading.Event(), threading.Event()

    def slow():
        started.set()
        release.wait(5)
        return "old"

    out = []
    th = threading.Thread(target=lambda: out.append(kit.cached(key, slow, seconds=None)))
    th.start()
    assert started.wait(5)
    kit.forget(("t",))          # the data moved on while the fill was running
    release.set()
    th.join(5)
    assert out == ["old"]       # its caller still gets what it asked for
    assert key not in cache._store


def test_two_visitors_asking_at_once_fill_a_key_once():
    calls, go = [], threading.Event()

    def slow():
        calls.append(1)
        go.wait(0.3)
        return 5

    out = []
    ts = [threading.Thread(target=lambda: out.append(kit.cached(("t", "twice"), slow))) for _ in range(4)]
    for t in ts:
        t.start()
    for t in ts:
        t.join(5)
    assert calls == [1] and out == [5] * 4
