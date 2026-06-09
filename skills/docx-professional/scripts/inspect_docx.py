from __future__ import annotations

import argparse
from pathlib import Path

from docx_tools import emit_json, inspect_docx


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect a DOCX package and print JSON metadata.")
    parser.add_argument("docx", type=Path)
    args = parser.parse_args()
    emit_json(inspect_docx(args.docx))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
