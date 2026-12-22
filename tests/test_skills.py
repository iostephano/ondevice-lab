"""Contract tests for every skill shipped in plugins/*/skills/*/SKILL.md."""

import re
from pathlib import Path

import pytest
from frontmatter import parse_frontmatter

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGINS_DIR = REPO_ROOT / "plugins"
SKILL_FILES = sorted(PLUGINS_DIR.glob("*/skills/*/SKILL.md"))
PLUGIN_NAMES = {path.name for path in PLUGINS_DIR.iterdir() if path.is_dir()}

PORTABLE_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
REFERENCE_RE = re.compile(r"\b([a-z0-9][a-z0-9-]*):([a-z0-9][a-z0-9-]*)\b")

def skill_id(path: Path) -> str:
    return f"{path.parents[2].name}/{path.parent.name}"


def agent_references(body: str) -> set[tuple[str, str]]:
    """Return every `<plugin>:<agent>` reference whose plugin part is a plugin folder."""
    return {
        (plugin, agent)
        for plugin, agent in REFERENCE_RE.findall(body)
        if plugin in PLUGIN_NAMES
    }


def test_skills_are_discovered() -> None:
    assert SKILL_FILES, "no skill files found under plugins/*/skills/*/SKILL.md"


@pytest.mark.parametrize("path", SKILL_FILES, ids=skill_id)
def test_frontmatter_is_well_formed(path: Path) -> None:
    parse_frontmatter(path)


@pytest.mark.parametrize("path", SKILL_FILES, ids=skill_id)
def test_only_portable_keys(path: Path) -> None:
    fields, _ = parse_frontmatter(path)
    extra = sorted(set(fields) - PORTABLE_KEYS)
    assert not extra, f"non-portable frontmatter keys: {extra}"


@pytest.mark.parametrize("path", SKILL_FILES, ids=skill_id)
def test_name_matches_folder(path: Path) -> None:
    fields, _ = parse_frontmatter(path)
    assert fields.get("name") == path.parent.name


@pytest.mark.parametrize("path", SKILL_FILES, ids=skill_id)
def test_description(path: Path) -> None:
    fields, _ = parse_frontmatter(path)
    description = fields.get("description", "")
    assert description
    assert len(description) <= 1536


@pytest.mark.parametrize("path", SKILL_FILES, ids=skill_id)
def test_size_and_ascii(path: Path) -> None:
    data = path.read_bytes()
    assert len(data.decode("utf-8").splitlines()) < 500
    assert data.isascii()


@pytest.mark.parametrize("path", SKILL_FILES, ids=skill_id)
def test_agent_references_exist(path: Path) -> None:
    _, body = parse_frontmatter(path)
    missing = [
        f"{plugin}:{agent}"
        for plugin, agent in sorted(agent_references(body))
        if not (PLUGINS_DIR / plugin / "agents" / f"{agent}.md").is_file()
    ]
    assert not missing, f"references to missing agents: {missing}"


DIRECTORY_ALLOWED_TOOLS = {"Read", "Grep", "Glob", "LS"}


@pytest.mark.parametrize("skill_file", SKILL_FILES, ids=skill_id)
def test_skill_allowed_tools_meet_directory_rule(skill_file) -> None:
    """The directory accepts allowed-tools beyond Read, Grep, Glob and LS only from Verified organizations."""
    fields, _ = parse_frontmatter(skill_file)
    tools = str(fields.get("allowed-tools", "")).replace(",", " ").split()
    assert set(tools) <= DIRECTORY_ALLOWED_TOOLS, tools
