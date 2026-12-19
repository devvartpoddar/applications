"""A small time-limited cache shared by every session of an app. Shiny
Express runs app.py again for each visitor, so a dict in app.py is new every
time; this one lives in the kit module and is filled once per process."""
from __future__ import annotations

import threading
import time

SECONDS = 600       # how long cached() keeps a value unless the caller says otherwise

_store: dict = {}
_epoch = 0          # forget() moves it on: a fill that began before cannot store its older result
_fills: dict = {}   # one lock per key being filled: two visitors asking at once run fn once, not twice
_fills_lock = threading.Lock()


def _fresh(key, seconds):
    hit = _store.get(key)
    return hit if hit and (seconds is None or time.time() - hit[0] < seconds) else None


def cached(key, fn, *, seconds: int | None = SECONDS):
    """fn()'s value, computed at most once per `seconds` for this key (any
    hashable; start a tuple with the app's name so two apps never share one; forget() drops only tuple keys).
    seconds=None keeps it until forget() or put() replaces it: for a read
    that changes only when the data does. Safe for threads: a second caller
    for the same key waits for the first fill and takes its value."""
    if hit := _fresh(key, seconds):
        return hit[1]
    with _fills_lock:
        lock = _fills.setdefault(key, threading.Lock())
    with lock:
        if hit := _fresh(key, seconds):
            return hit[1]
        began = _epoch
        value = fn()
        if began == _epoch:
            _store[key] = (time.time(), value)
        return value


def put(key, value):
    """Set key's value now, kept until it is forgotten or replaced."""
    _store[key] = (time.time(), value)


def peek(key, default=None):
    """key's value as it is now, or default when nothing is kept under it."""
    hit = _store.get(key)
    return hit[1] if hit else default


def forget(prefix: tuple):
    """Drop every key whose first items are prefix (a tuple): one app's reads of one data version.
    A cached() fill still running is not stored when it ends (its caller still gets the value)."""
    global _epoch
    _epoch += 1
    for key in [k for k in list(_store) if isinstance(k, tuple) and k[:len(prefix)] == prefix]:
        _store.pop(key, None)
