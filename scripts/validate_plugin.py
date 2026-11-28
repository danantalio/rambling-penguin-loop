#!/usr/bin/env python3
"""Validate local marketplace/plugin manifests and bundled agent documents."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
SEMVER = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")


class ValidationError(Exception):
    pass


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValidationError(f"{path.relative_to(ROOT)}: {error}") from error
    if not isinstance(value, dict):
        raise ValidationError(f"{path.relative_to(ROOT)}: expected an object")
    return value


def frontmatter(path: Path) -> dict[str, str]:
    content = path.read_text(encoding="utf-8")
    if not content.startswith("---\n"):
        raise ValidationError(f"{path.relative_to(ROOT)}: missing YAML frontmatter")
    _, raw, *_ = content.split("---", 2)
    fields: dict[str, str] = {}
    for line in raw.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip("\"'")
    for required in ("name", "description"):
        if not fields.get(required):
            raise ValidationError(
                f"{path.relative_to(ROOT)}: frontmatter needs {required}"
            )
    return fields


def validate() -> list[str]:
    marketplace_path = ROOT / ".github" / "plugin" / "marketplace.json"
    marketplace = read_json(marketplace_path)
    plugins = marketplace.get("plugins")
    if not isinstance(plugins, list) or not plugins:
        raise ValidationError("marketplace.json must list at least one plugin")

    messages: list[str] = []
    for entry in plugins:
        if not isinstance(entry, dict):
            raise ValidationError("marketplace plugin entries must be objects")
        source = entry.get("source")
        if not isinstance(source, str) or not source.startswith("./"):
            raise ValidationError("marketplace plugin source must be a relative path")
        plugin_dir = (ROOT / source).resolve()
        if not plugin_dir.is_relative_to(ROOT):
            raise ValidationError("marketplace plugin source escapes the repository")
        manifest_path = plugin_dir / "plugin.json"
        manifest = read_json(manifest_path)
        if entry.get("name") != manifest.get("name"):
            raise ValidationError(f"{source}: marketplace and manifest names differ")
        if entry.get("version") != manifest.get("version"):
            raise ValidationError(f"{source}: marketplace and manifest versions differ")
        if not SEMVER.fullmatch(str(manifest.get("version", ""))):
            raise ValidationError(f"{source}: invalid semantic version")
        for field in ("description", "author", "repository", "license"):
            if not manifest.get(field):
                raise ValidationError(f"{source}: plugin manifest needs {field}")

        skills_dir = plugin_dir / "skills"
        skill_docs = sorted(skills_dir.glob("*/SKILL.md"))
        skill_names: set[str] = set()
        for skill_doc in skill_docs:
            fields = frontmatter(skill_doc)
            directory_name = skill_doc.parent.name
            if fields["name"] != directory_name:
                raise ValidationError(
                    f"{skill_doc.relative_to(ROOT)}: name must match its directory"
                )
            if fields["name"] in skill_names:
                raise ValidationError(f"{source}: duplicate skill name {fields['name']}")
            skill_names.add(fields["name"])
        if not skill_docs:
            raise ValidationError(f"{source}: no bundled skills found")

        agents_dir = plugin_dir / "com.github.copilot" / "agents"
        agent_names: set[str] = set()
        for agent_doc in sorted(agents_dir.glob("*.agent.md")):
            fields = frontmatter(agent_doc)
            if fields["name"] in agent_names:
                raise ValidationError(f"{source}: duplicate agent name {fields['name']}")
            agent_names.add(fields["name"])
        if not agent_names:
            raise ValidationError(f"{source}: no Copilot agents found")
        messages.append(
            f"{entry['name']}: {len(skill_names)} skills, {len(agent_names)} agents"
        )
    return messages


def main() -> int:
    try:
        for message in validate():
            print(f"OK: {message}")
    except ValidationError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
