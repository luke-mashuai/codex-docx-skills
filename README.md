# codex-docx-skills

This repository contains Codex skill projects.

## Skills

- `skills/docx-professional`: create, inspect, edit, validate, and render Word `.docx` documents.

## Upstream Context

The DOCX skill design was informed by the public Anthropic skills repository path `skills/docx`. That upstream material is proprietary licensed, so this repository does not copy or redistribute its text, scripts, schemas, or assets. The implementation here is original and keeps only high-level workflow compatibility: inspect, unpack, edit, pack, validate, and render.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
```

When developing inside Codex, also run the local `skill-creator` quick validator if it is available.

## Project Layout

```text
skills/
  docx-professional/
    SKILL.md
    agents/openai.yaml
    references/
    scripts/
tests/
```
