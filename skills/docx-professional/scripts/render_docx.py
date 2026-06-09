from __future__ import annotations

import argparse
from pathlib import Path

from docx_tools import render_with_libreoffice


def main() -> int:
    parser = argparse.ArgumentParser(description="Render DOCX to PDF with LibreOffice if available.")
    parser.add_argument("docx", type=Path)
    parser.add_argument("--out-dir", type=Path, default=Path("rendered"))
    args = parser.parse_args()
    pdf = render_with_libreoffice(args.docx, args.out_dir)
    print(pdf)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
