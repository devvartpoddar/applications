"""A small time-limited cache shared by every session of an app. Shiny
Express runs app.py again for each visitor, so a dict in app.py is new every
time; this one lives in the kit module and is filled once per process."""
from __future__ import annotations

import time

_store: dict = {}


def cached(key, fn, *, seconds: int | None = 600):
    """fn()'s value, computed at most once per `seconds` for this key (any
    hashable; start it with the app's name so two apps never share one).
    seconds=None keeps it until forget() or put() replaces it: for a read
    that changes only when the data does."""
    hit = _store.get(key)
    if hit and (seconds is None or time.time() - hit[0] < seconds):
        return hit[1]
    value = fn()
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
    """Drop every key whose first items are prefix (a tuple): one app's reads of one data version."""
    for key in [k for k in list(_store) if isinstance(k, tuple) and k[:len(prefix)] == prefix]:
        _store.pop(key, None)
