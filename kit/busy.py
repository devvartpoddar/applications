"""kit.busy — tell the box a long or paid run is going, so `ygg apps sync`
does not restart the app under it.

The sync restarts an app whose code moved. A restart ends the app's process,
and with it any run the process holds (a model call, an embedding search):
the money is spent and the answer is lost. While a run lasts, `running()`
keeps a file in the box's busy folder (`/ygg/apps/shiny/busy`, yggdrasil's
lib.sh YGG_APPS_BUSY), named `<app>.<run>` and touched every few minutes;
the sync refuses, moving nothing, while any file there is under 15 minutes
old. The file goes when the run ends, failed or not; one a killed process
leaves behind stops counting after 15 minutes.

    from kit.busy import running

    with running("carbon") as run:
        result = the_paid_step()
    print(f"took {run.seconds:.0f} s")

This module uses the standard library only, so a project's own app (carbon
is one) can import it where kit is installed and do without it elsewhere
(`try: from kit.busy import running`). Off the box, or where the
folder is not writable, nothing is marked and the run goes ahead; the
timing still works. KIT_BUSY_DIR names another folder (for tests).
"""
from __future__ import annotations

import itertools
import os
import re
import sys
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

DIR = Path(os.environ.get("KIT_BUSY_DIR", "/ygg/apps/shiny/busy"))
BEAT_SECONDS = 300          # the box stops counting a mark after 15 minutes: three beats inside that
APP = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
_seq = itertools.count(1)


@dataclass
class Run:
    """What `running()` yields: `seconds` is the time so far, and the whole
    run's once the block has ended; `marked` says whether the box was told."""
    started: float = field(default_factory=time.monotonic)
    ended: float | None = None
    marked: bool = False

    @property
    def seconds(self) -> float:
        return (self.ended or time.monotonic()) - self.started


def _touch(path: Path) -> bool:
    try:
        path.touch()
        return True
    except OSError:
        return False


@contextmanager
def running(app: str, *, beat: float = BEAT_SECONDS):
    """Mark `app` busy for the length of the block, and time it."""
    if not APP.fullmatch(app):
        raise ValueError(f"app: the folder name under apps/ (letters, digits, - _), not {app!r}")
    mark = DIR / f"{app}.{os.getpid()}-{next(_seq)}"
    run = Run()
    run.marked = DIR.is_dir() and _touch(mark)
    if not run.marked and DIR.is_dir():
        print(f"kit.busy: could not mark {mark}; a sync may restart {app} during this run",
              file=sys.stderr, flush=True)
    stop = threading.Event()
    beater = None
    if run.marked:
        def keep_fresh():
            while not stop.wait(beat):
                _touch(mark)
        beater = threading.Thread(target=keep_fresh, name=f"kit-busy-{app}", daemon=True)
        beater.start()
    try:
        yield run
    finally:
        run.ended = time.monotonic()
        stop.set()
        if beater is not None:
            beater.join(timeout=2)
        if run.marked:
            try:
                mark.unlink()
            except FileNotFoundError:
                pass
