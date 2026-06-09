# Editing OOXML

Use raw OOXML editing when preserving an existing document matters more than regenerating it.

## Package Map

- `[Content_Types].xml`: declares content types for package parts.
- `_rels/.rels`: package-level relationships.
- `word/document.xml`: main body content.
- `word/styles.xml`: styles.
- `word/numbering.xml`: list definitions.
- `word/_rels/document.xml.rels`: relationships used by the main document.
- `word/media/`: embedded images and media.

## Editing Rules

- Preserve namespaces and relationship ids.
- Keep XML well-formed at every step.
- Add `xml:space="preserve"` when text has leading or trailing whitespace.
- Preserve run properties (`w:rPr`) when replacing formatted text.
- Replace complete run or paragraph structures when adding complex markup.
- Keep relationship targets relative and inside the package.

## Media Insertions

1. Copy media into `word/media/`.
2. Add a unique relationship in `word/_rels/document.xml.rels`.
3. Ensure `[Content_Types].xml` contains the extension.
4. Reference the relationship id in drawing markup.

## Repacking

Use `scripts/pack_docx.py` after edits. It checks that required package parts exist and refuses to pack invalid XML.
