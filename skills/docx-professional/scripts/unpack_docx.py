from __future__ import annotations

import argparse
from pathlib import Path

from docx_tools import unpack_docx


def main() -> int:
    parser = argparse.ArgumentParser(description="Safely unpack a DOCX package.")
    parser.add_argument("docx", type=Path)
    parser.add_argument("out_dir", type=Path)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    unpack_docx(args.docx, args.out_dir, overwrite=args.overwrite)
    print(f"unpacked {args.docx} -> {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
