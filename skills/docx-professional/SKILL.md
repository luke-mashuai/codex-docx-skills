---
name: docx-professional
description: Create, inspect, edit, validate, repair, comment, redline, render, or convert Microsoft Word .docx documents. Use when a task mentions Word documents, .docx files, professional reports, memos, letters, templates, formatting preservation, tables of contents, page numbers, headers, footers, tracked changes, comments, OOXML editing, document inspection, or DOCX-to-PDF/image review.
---

# DOCX Professional

Use this skill for Word `.docx` work that needs reliable structure, formatting, or review. A `.docx` file is an Open Packaging Convention ZIP archive containing WordprocessingML XML plus relationships, media, styles, and metadata.

## Choose the Workflow

1. For new documents, generate a `.docx` with a library or template, then validate and render it.
2. For existing documents, inspect first, unpack only when structural edits are required, then repack and validate.
3. For tracked changes or comments, edit OOXML deliberately and keep changes minimal.
4. For final delivery, render to PDF or page images when possible and visually verify layout.

## Bundled Tools

Run scripts from this skill directory:

```bash
python scripts/inspect_docx.py document.docx
python scripts/unpack_docx.py document.docx work/unpacked
python scripts/validate_docx.py document.docx
python scripts/pack_docx.py work/unpacked output.docx
python scripts/render_docx.py document.docx --out-dir work/rendered
```

The scripts are intentionally conservative. They validate package structure and XML well-formedness without depending on proprietary assets.

## Required Practices

- Preserve the original file until final verification completes.
- Prefer structured APIs for new documents; use raw OOXML only when needed for fidelity.
- Set page size, margins, fonts, table widths, image dimensions, and alt text explicitly.
- Use real list numbering instead of typed bullet characters.
- Validate every generated or edited `.docx`.
- Render the final document when a rendering tool is available.
- Keep manual XML edits small and inspect the surrounding paragraph/run structure before changing it.

## Reference Loading

Load only the reference needed for the current task:

- `references/creation.md`: new documents, layout, tables, lists, images, headings, TOC.
- `references/editing-ooxml.md`: unpack/edit/repack, relationships, content types, media, whitespace.
- `references/review-redlines.md`: tracked changes and comments.
- `references/verification.md`: validation, rendering, QA checklist, failure triage.

## Safe Editing Loop

1. Inspect:
   ```bash
   python scripts/inspect_docx.py input.docx
   ```
2. Unpack:
   ```bash
   python scripts/unpack_docx.py input.docx work/input
   ```
3. Edit the relevant XML, media, styles, or relationship files.
4. Repack:
   ```bash
   python scripts/pack_docx.py work/input output.docx
   ```
5. Validate:
   ```bash
   python scripts/validate_docx.py output.docx
   ```
6. Render if available:
   ```bash
   python scripts/render_docx.py output.docx --out-dir work/rendered
   ```

If validation fails, fix the first structural error before continuing. Do not layer more edits on a broken package.
