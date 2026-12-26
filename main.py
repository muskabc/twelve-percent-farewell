#!/usr/bin/env python3
"""Write one excuse from a phone battery dying at 12 percent."""

import os
from pathlib import Path

LINE = (
    "I'm not dying at 12%; I'm quitting after you used me "
    "as a flashlight to find my own charger."
)


def main() -> None:
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass
    target = output_dir / "entry.txt"
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(LINE + "\n")


if __name__ == "__main__":
    main()
