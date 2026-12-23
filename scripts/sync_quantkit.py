#!/usr/bin/env python3
"""Copy the shared analysis modules from analyst-studio into the plugins that use them.

Installed plugins can't reach files outside their own folder, so each carries a copy.
Edit analyst-studio/quantkit, then run this. `--check` fails if any copy is out of date.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = ROOT / "analyst-studio" / "quantkit"
MODULES = {
    "india-equities": ["__init__.py", "data.py", "fundamentals.py", "valuation.py", "indicators.py", "screener.py", "watch.py"],
    "kite-portfolio": ["__init__.py", "data.py", "fundamentals.py"],
}
NOTE = "# Copied from analyst-studio/quantkit by scripts/sync_quantkit.py. Edit the original, not this file.\n"


def main():
    stale = []
    for plugin, modules in MODULES.items():
        for m in modules:
            target = ROOT / "plugins" / plugin / "scripts" / "quantkit" / m
            text = NOTE + (SOURCE / m).read_text(encoding="utf-8")
            if not target.exists() or target.read_text(encoding="utf-8") != text:
                stale.append((target, text))
    if "--check" in sys.argv:
        sys.exit("Out of date: " + ", ".join(str(t.relative_to(ROOT)) for t, _ in stale) + ". Run scripts/sync_quantkit.py." if stale else 0)
    for target, text in stale:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    print(f"Updated {len(stale)} file(s)")


if __name__ == "__main__":
    main()
