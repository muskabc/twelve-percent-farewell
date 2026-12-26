#!/usr/bin/env python3
"""Emit the single-line excuse for a phone battery sitting at 12 percent.

Contract: exactly one line of 1-140 characters lands in ``entry.txt``
inside the directory named by ``MAKEFUN_OUTPUT_DIR`` (falling back to
``/output`` when the variable is unset or blank). Standard library only,
fully deterministic, and nothing is written beside this file or into the
caller's working directory.
"""

import os
from pathlib import Path

# The joke is assembled from fragments so its exact wording stays obvious
# while the length gate below guards against accidental edits.
_FRAGMENTS = (
    "I'm not dying at 12%; ",
    "I'm quitting after you used me as a flashlight ",
    "to find my own charger.",
)
LINE = "".join(_FRAGMENTS)


def _checked_payload() -> bytes:
    """Return the entry as UTF-8 bytes after enforcing the format gate."""
    if "\n" in LINE or "\r" in LINE:
        raise ValueError("entry must be a single line")
    if not 1 <= len(LINE) <= 140:
        raise ValueError(f"entry length {len(LINE)} outside 1-140")
    return (LINE + "\n").encode("utf-8")


def _resolve_output_dir() -> Path:
    """Pick the scorer's directory, tolerating a blank environment value."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return Path(configured) if configured else Path("/output")


def main() -> None:
    destination_dir = _resolve_output_dir()
    try:
        destination_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        # The scorer normally pre-creates this directory; if creation is
        # refused we still attempt the write so a usable dir is not wasted.
        pass
    payload = _checked_payload()
    target = destination_dir / "entry.txt"
    # os.open pins the creation mode to 0644 instead of inheriting whatever
    # default a plain open() would have used; briefly narrowing the umask
    # stops a restrictive caller mask from stripping the group/other read
    # bits, and the explicit truncate keeps reruns byte-identical.
    previous_mask = os.umask(0o022)
    try:
        descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    finally:
        os.umask(previous_mask)
    try:
        view = memoryview(payload)
        while view:
            written = os.write(descriptor, view)
            view = view[written:]
    finally:
        os.close(descriptor)


if __name__ == "__main__":
    raise SystemExit(main())
