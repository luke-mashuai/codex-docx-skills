from __future__ import annotations

from pathlib import Path

import yaml


def test_skill_frontmatter_is_valid() -> None:
    skill_path = Path("skills/docx-professional/SKILL.md")
    text = skill_path.read_text(encoding="utf-8")
    assert text.startswith("---\n")
    _, raw_yaml, body = text.split("---", 2)

    metadata = yaml.safe_load(raw_yaml)

    assert metadata["name"] == "docx-professional"
    assert ".docx" in metadata["description"]
    assert body.strip()


def test_agent_metadata_is_present() -> None:
    metadata = yaml.safe_load(Path("skills/docx-professional/agents/openai.yaml").read_text())

    assert metadata["display_name"] == "DOCX Professional"
    assert 25 <= len(metadata["short_description"]) <= 64
    assert metadata["default_prompt"]
