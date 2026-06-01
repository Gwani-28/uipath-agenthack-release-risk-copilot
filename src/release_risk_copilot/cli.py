from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from release_risk_copilot.analyzer import analyze_from_paths, render_markdown_report


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description="Run release-risk analysis.")
    parser.add_argument("--requirements", default=root / "data" / "sample_requirements.md", type=Path)
    parser.add_argument("--diff", default=root / "data" / "sample_diff.patch", type=Path)
    parser.add_argument("--inventory", default=root / "data" / "test_inventory.json", type=Path)
    parser.add_argument("--failed-log", default=root / "data" / "failed_test_log.txt", type=Path)
    parser.add_argument("--output", default=None, type=Path)
    parser.add_argument("--markdown", default=None, type=Path)
    args = parser.parse_args()

    report = analyze_from_paths(args.requirements, args.diff, args.inventory, args.failed_log)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n")
    if args.markdown:
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        args.markdown.write_text(render_markdown_report(report))

    print(json.dumps(report["summary"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
