from __future__ import annotations

import json
import shutil
import subprocess
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
from xml.etree import ElementTree


REQUIRED_PARTS = ("[Content_Types].xml", "_rels/.rels", "word/document.xml")
OFFICE_EXTENSIONS = {".docx", ".docm", ".dotx", ".dotm"}


@dataclass
class ValidationIssue:
    level: str
    path: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return {"level": self.level, "path": self.path, "message": self.message}


def is_docx(path: Path) -> bool:
    return path.suffix.lower() in OFFICE_EXTENSIONS


def safe_zip_members(zf: zipfile.ZipFile) -> list[str]:
    names = zf.namelist()
    unsafe = [name for name in names if _is_unsafe_member(name)]
    if unsafe:
        raise ValueError(f"unsafe ZIP member path: {unsafe[0]}")
    return names


def unpack_docx(src: Path, dest: Path, overwrite: bool = False) -> None:
    if not src.is_file():
        raise FileNotFoundError(src)
    if not zipfile.is_zipfile(src):
        raise ValueError(f"{src} is not a valid ZIP/DOCX package")
    if dest.exists():
        if not overwrite:
            raise FileExistsError(f"{dest} already exists; pass --overwrite to replace it")
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(src, "r") as zf:
        safe_zip_members(zf)
        zf.extractall(dest)


def pack_docx(src_dir: Path, dest: Path, overwrite: bool = False) -> None:
    if not src_dir.is_dir():
        raise NotADirectoryError(src_dir)
    issues = validate_unpacked(src_dir)
    errors = [issue for issue in issues if issue.level == "error"]
    if errors:
        first = errors[0]
        raise ValueError(f"cannot pack invalid DOCX: {first.path}: {first.message}")
    if dest.exists() and not overwrite:
        raise FileExistsError(f"{dest} already exists; pass --overwrite to replace it")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(p for p in src_dir.rglob("*") if p.is_file()):
            rel = path.relative_to(src_dir).as_posix()
            zf.write(path, rel)


def validate_docx(path: Path) -> list[ValidationIssue]:
    if not path.is_file():
        return [ValidationIssue("error", str(path), "file does not exist")]
    if not zipfile.is_zipfile(path):
        return [ValidationIssue("error", str(path), "not a ZIP/DOCX package")]
    with zipfile.ZipFile(path, "r") as zf:
        try:
            names = safe_zip_members(zf)
        except ValueError as exc:
            return [ValidationIssue("error", str(path), str(exc))]
        issues = _validate_required_parts(set(names))
        issues.extend(_validate_xml_parts_from_zip(zf, names))
        issues.extend(_validate_relationships_from_zip(zf, names))
        return issues


def validate_unpacked(root: Path) -> list[ValidationIssue]:
    if not root.is_dir():
        return [ValidationIssue("error", str(root), "directory does not exist")]
    names = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    issues = _validate_required_parts(names)
    issues.extend(_validate_xml_parts_from_dir(root))
    issues.extend(_validate_relationships_from_dir(root, names))
    return issues


def inspect_docx(path: Path) -> dict:
    issues = validate_docx(path)
    info = {
        "path": str(path),
        "valid": not any(issue.level == "error" for issue in issues),
        "issues": [issue.to_dict() for issue in issues],
        "parts": [],
        "document_text_preview": "",
    }
    if not path.is_file() or not zipfile.is_zipfile(path):
        return info
    with zipfile.ZipFile(path, "r") as zf:
        names = safe_zip_members(zf)
        info["parts"] = sorted(names)
        if "word/document.xml" in names:
            text = _document_text(zf.read("word/document.xml"))
            info["document_text_preview"] = text[:2000]
    return info


def render_with_libreoffice(src: Path, out_dir: Path) -> Path:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise FileNotFoundError("LibreOffice executable not found on PATH")
    out_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(out_dir), str(src)],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    pdf = out_dir / f"{src.stem}.pdf"
    if not pdf.exists():
        raise FileNotFoundError(f"expected render output was not created: {pdf}")
    return pdf


def emit_json(data: object) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def _validate_required_parts(names: set[str]) -> list[ValidationIssue]:
    return [
        ValidationIssue("error", part, "required package part is missing")
        for part in REQUIRED_PARTS
        if part not in names
    ]


def _validate_xml_parts_from_zip(zf: zipfile.ZipFile, names: Iterable[str]) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for name in names:
        if name.endswith(".xml") or name.endswith(".rels"):
            try:
                ElementTree.fromstring(zf.read(name))
            except ElementTree.ParseError as exc:
                issues.append(ValidationIssue("error", name, f"XML parse error: {exc}"))
    return issues


def _validate_xml_parts_from_dir(root: Path) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for path in root.rglob("*"):
        if path.is_file() and (path.name.endswith(".xml") or path.name.endswith(".rels")):
            rel = path.relative_to(root).as_posix()
            try:
                ElementTree.parse(path)
            except ElementTree.ParseError as exc:
                issues.append(ValidationIssue("error", rel, f"XML parse error: {exc}"))
    return issues


def _validate_relationships_from_zip(zf: zipfile.ZipFile, names: Iterable[str]) -> list[ValidationIssue]:
    name_set = set(names)
    issues: list[ValidationIssue] = []
    for rels_name in [name for name in name_set if name.endswith(".rels")]:
        rels_base = _rels_source_base(rels_name)
        try:
            root = ElementTree.fromstring(zf.read(rels_name))
        except ElementTree.ParseError:
            continue
        issues.extend(_relationship_target_issues(root, rels_name, rels_base, name_set))
    return issues


def _validate_relationships_from_dir(root_dir: Path, names: set[str]) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for rels_path in root_dir.rglob("*.rels"):
        rels_name = rels_path.relative_to(root_dir).as_posix()
        rels_base = _rels_source_base(rels_name)
        try:
            root = ElementTree.parse(rels_path).getroot()
        except ElementTree.ParseError:
            continue
        issues.extend(_relationship_target_issues(root, rels_name, rels_base, names))
    return issues


def _relationship_target_issues(
    rels_root: ElementTree.Element,
    rels_name: str,
    rels_base: str,
    names: set[str],
) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for rel in rels_root:
        target = rel.attrib.get("Target", "")
        mode = rel.attrib.get("TargetMode", "")
        if not target or mode.lower() == "external":
            continue
        normalized = _normalize_package_path(rels_base, target)
        if not normalized:
            issues.append(ValidationIssue("error", rels_name, f"unsafe relationship target: {target}"))
        elif normalized not in names:
            issues.append(ValidationIssue("warning", rels_name, f"relationship target not found: {target}"))
    return issues


def _rels_source_base(rels_name: str) -> str:
    if rels_name == "_rels/.rels":
        return ""
    marker = "/_rels/"
    if marker not in rels_name:
        return str(Path(rels_name).parent).replace("\\", "/")
    prefix, filename = rels_name.split(marker, 1)
    source_name = filename.removesuffix(".rels")
    return f"{prefix}/{source_name}".rsplit("/", 1)[0]


def _normalize_package_path(base: str, target: str) -> str | None:
    if target.startswith("/"):
        candidate = Path(target.lstrip("/"))
    else:
        candidate = Path(base) / target
    parts: list[str] = []
    for part in candidate.as_posix().split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if not parts:
                return None
            parts.pop()
        else:
            parts.append(part)
    return "/".join(parts)


def _is_unsafe_member(name: str) -> bool:
    path = Path(name)
    return path.is_absolute() or ".." in path.parts or "\\" in name


def _document_text(xml_bytes: bytes) -> str:
    try:
        root = ElementTree.fromstring(xml_bytes)
    except ElementTree.ParseError:
        return ""
    texts = []
    for elem in root.iter():
        if elem.tag.endswith("}t") or elem.tag.endswith("}delText"):
            if elem.text:
                texts.append(elem.text)
    return " ".join(texts)
