"""Rebuild the project dashboard from the processed tables."""
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "suite"))
    from build import render
    render(2)
