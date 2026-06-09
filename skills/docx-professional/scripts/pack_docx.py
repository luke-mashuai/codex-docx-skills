from __future__ import annotations

import argparse
from pathlib import Path

from docx_tools import pack_docx


def main() -> int:
    parser = argparse.ArgumentParser(description="Pack an unpacked DOCX directory.")
    parser.add_argument("src_dir", type=Path)
    parser.add_argument("docx", type=Path)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    pack_docx(args.src_dir, args.docx, overwrite=args.overwrite)
    print(f"packed {args.src_dir} -> {args.docx}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
