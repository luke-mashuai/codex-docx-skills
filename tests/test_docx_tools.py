from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

from docx_tools import inspect_docx, pack_docx, unpack_docx, validate_docx, validate_unpacked


def write_minimal_docx(path: Path) -> None:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            "[Content_Types].xml",
            """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>""",
        )
        zf.writestr(
            "_rels/.rels",
            """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>""",
        )
        zf.writestr(
            "word/document.xml",
            """<?xml version="1.0" encoding="UTF-8"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p><w:r><w:t>Hello DOCX</w:t></w:r></w:p>
  </w:body>
</w:document>""",
        )


def test_validate_minimal_docx(tmp_path: Path) -> None:
    docx = tmp_path / "minimal.docx"
    write_minimal_docx(docx)

    issues = validate_docx(docx)

    assert [issue for issue in issues if issue.level == "error"] == []


def test_inspect_extracts_text_preview(tmp_path: Path) -> None:
    docx = tmp_path / "minimal.docx"
    write_minimal_docx(docx)

    info = inspect_docx(docx)

    assert info["valid"] is True
    assert "Hello DOCX" in info["document_text_preview"]


def test_unpack_and_pack_roundtrip(tmp_path: Path) -> None:
    docx = tmp_path / "minimal.docx"
    unpacked = tmp_path / "unpacked"
    repacked = tmp_path / "repacked.docx"
    write_minimal_docx(docx)

    unpack_docx(docx, unpacked)
    assert validate_unpacked(unpacked) == []
    pack_docx(unpacked, repacked)

    assert repacked.exists()
    assert [issue for issue in validate_docx(repacked) if issue.level == "error"] == []


def test_unpack_rejects_zip_slip(tmp_path: Path) -> None:
    docx = tmp_path / "bad.docx"
    with zipfile.ZipFile(docx, "w") as zf:
        zf.writestr("../evil.xml", "<x/>")

    with pytest.raises(ValueError, match="unsafe ZIP member"):
        unpack_docx(docx, tmp_path / "out")


def test_pack_rejects_missing_required_part(tmp_path: Path) -> None:
    root = tmp_path / "broken"
    root.mkdir()
    (root / "[Content_Types].xml").write_text("<Types/>", encoding="utf-8")

    with pytest.raises(ValueError, match="cannot pack invalid DOCX"):
        pack_docx(root, tmp_path / "broken.docx")
