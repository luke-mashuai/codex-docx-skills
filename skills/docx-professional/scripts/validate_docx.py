from __future__ import annotations

import argparse
from pathlib import Path

from docx_tools import emit_json, validate_docx, validate_unpacked


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a packed or unpacked DOCX package.")
    parser.add_argument("path", type=Path)
    parser.add_argument("--json", action="store_true", help="Print machine-readable issue details.")
    args = parser.parse_args()
    issues = validate_unpacked(args.path) if args.path.is_dir() else validate_docx(args.path)
    errors = [issue for issue in issues if issue.level == "error"]
    if args.json:
        emit_json([issue.to_dict() for issue in issues])
    elif issues:
        for issue in issues:
            print(f"{issue.level.upper()}: {issue.path}: {issue.message}")
    else:
        print("DOCX validation passed")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
