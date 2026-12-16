"""Mirror every project's charts and dashboard into the shared folders.

Each project's 02-visualizations folder is the canonical home of its charts,
its dashboard and its gallery README; the scripts in that project's 04-src
write there and nowhere else. This script copies those files, byte for byte,
into two mirrors. First, 01-visualizations/0N-<project>/ at the repo root,
so that every chart in the portfolio can be browsed in one place. Second,
docs/0N-<project>/index.html, the copy GitHub Pages serves, taken from the
project's 01-*.html dashboard. Editing a mirror is therefore pointless, since
the next sync overwrites it; edit the canonical file and sync again.

Run from anywhere:
    python3 01-visualizations/06-sync_visualizations.py           copy
    python3 01-visualizations/06-sync_visualizations.py --check   compare only

In --check mode nothing is written. The exit code is 1 if any mirror is
missing, stale or holds a file the canonical folder no longer has, and 0 when
every mirror matches.
"""

import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIRROR = ROOT / "01-visualizations"
DOCS = ROOT / "docs"
PROJECTS = [
    "01-demand-forecasting",
    "02-inventory-optimization",
    "03-late-delivery-risk",
    "04-freight-cost-analysis",
    "05-logistics-dashboard",
]


def pairs():
    """Yield (canonical file, mirror path) for every file that must match."""
    for project in PROJECTS:
        src_dir = ROOT / project / "02-visualizations"
        files = sorted(p for p in src_dir.iterdir() if p.is_file())
        for f in files:
            yield f, MIRROR / project / f.name
        dashboards = [f for f in files if f.name.startswith("01-") and f.suffix == ".html"]
        if len(dashboards) != 1:
            raise SystemExit(f"{project}: expected one 01-*.html dashboard, found {len(dashboards)}")
        yield dashboards[0], DOCS / project / "index.html"


def extras():
    """Files in a project mirror folder that no canonical file explains."""
    out = []
    for project in PROJECTS:
        names = {p.name for p in (ROOT / project / "02-visualizations").iterdir() if p.is_file()}
        folder = MIRROR / project
        if folder.exists():
            out += [p for p in folder.iterdir() if p.is_file() and p.name not in names]
    return out


def main():
    check = "--check" in sys.argv
    stale, copied = [], 0
    for src, dst in pairs():
        same = dst.exists() and filecmp.cmp(src, dst, shallow=False)
        if same:
            continue
        if check:
            stale.append(dst.relative_to(ROOT))
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            copied += 1
    leftover = extras()
    if check:
        for s in stale:
            print("STALE OR MISSING", s)
        for e in leftover:
            print("EXTRA", e.relative_to(ROOT))
        ok = not stale and not leftover
        print("mirrors match" if ok else "mirrors differ; run without --check")
        return 0 if ok else 1
    for e in leftover:
        e.unlink()
    print(f"copied {copied} files, removed {len(leftover)} stale mirror files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
