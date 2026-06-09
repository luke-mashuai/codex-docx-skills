# Verification

Every DOCX task should end with validation. Visual tasks should also render.

## Validation Checklist

- The file is a valid ZIP archive.
- Required parts exist: `[Content_Types].xml`, `_rels/.rels`, and `word/document.xml`.
- XML parts are well-formed.
- Relationship targets resolve inside the package.
- Content types cover embedded media.
- No absolute local paths are embedded.

## Rendering

Use `scripts/render_docx.py` when LibreOffice is available. It converts `.docx` to PDF. If Poppler is available, convert PDF pages to images for screenshot-style review.

## Triage

- Broken ZIP: regenerate or repack from a clean directory.
- XML parse error: fix the named file and line first.
- Missing relationship target: add the part or remove the relationship.
- Bad image rendering: verify content type, relationship id, dimensions, and actual image bytes.
- Layout drift: check page size, margins, table widths, and font availability.
