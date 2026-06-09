# Creating DOCX Files

Use a document library or a known-good template for new documents. Set document geometry explicitly because defaults differ between tools and locales.

## Layout Defaults

- Set page size and margins directly.
- Use consistent fonts and define heading styles.
- Use headings with real outline levels when a table of contents is needed.
- Insert page breaks using document primitives, not raw newline text.
- Use headers and footers for repeated page furniture.

## Lists

Use real numbering definitions for bullets and ordered lists. Do not type bullet symbols into text runs. Separate numbering definitions when a list must restart.

## Tables

Use fixed widths when layout must survive Word, LibreOffice, and Google Docs import:

- Table width equals the sum of column widths.
- Cell widths match their columns.
- Use internal cell margins for padding.
- Prefer simple borders and shading.
- Avoid tables as decorative rules; use paragraph borders instead.

## Images

- Store images in `word/media/`.
- Add relationships from the document part to the media part.
- Add content type defaults or overrides for the image extension.
- Specify dimensions and alt text when the library supports it.

## New Document QA

After generation:

1. Validate package structure.
2. Render to PDF or page images when possible.
3. Open the document in the target editor if the user cares about Word or Google Docs fidelity.
