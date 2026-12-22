#!/usr/bin/env python3
"""Copy the shared analysis modules from analyst-studio into this plugin.

Installed plugins can't reach files outside their own folder, so the plugin carries
a copy. Edit analyst-studio/quantkit, then run this. `--check` fails if they differ.
"""
import pathlib
import sys

PLUGIN = pathlib.Path(__file__).resolve().parent.parent
SOURCE = PLUGIN.parent.parent / "analyst-studio" / "quantkit"
TARGET = PLUGIN / "scripts" / "quantkit"
MODULES = ["__init__.py", "data.py", "fundamentals.py", "valuation.py"]
NOTE = "# Copied from analyst-studio/quantkit by sync_quantkit.py. Edit the original, not this file.\n"


def main():
    stale = [m for m in MODULES if not (TARGET / m).exists() or (TARGET / m).read_text(encoding="utf-8") != NOTE + (SOURCE / m).read_text(encoding="utf-8")]
    if "--check" in sys.argv:
        sys.exit(f"Out of date: {', '.join(stale)}. Run {pathlib.Path(__file__).name}." if stale else 0)
    TARGET.mkdir(exist_ok=True)
    for m in stale:
        (TARGET / m).write_text(NOTE + (SOURCE / m).read_text(encoding="utf-8"), encoding="utf-8")
    print(f"Updated {len(stale)} file(s)")


if __name__ == "__main__":
    main()
