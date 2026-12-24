"""The standalone ``bmn-nextjs`` plugin shares the Next.js reference with the bmn pipeline.

Its marketplace source is bmn's own ``references/`` folder, so there is one copy of the standard.
These tests pin that every skill it lists exists, resolves its links inside the plugin source
(only that folder is copied on install) and that every topic file has a skill.
"""

import json
import re

import nextjs_doc_helpers as h

MARKETPLACE = h.PLUGIN.parents[1] / ".claude-plugin" / "marketplace.json"
LINK = re.compile(r"\]\(([^)#]+)\)")


def _entry():
    plugins = json.loads(h.read(MARKETPLACE))["plugins"]
    return next(p for p in plugins if p["name"] == "bmn-nextjs")


def _skills():
    return {path.removeprefix("./"): h.REFERENCES_DIR / path / "SKILL.md"
            for path in _entry()["skills"]}


def test_source_is_the_shared_references_folder():
    assert (h.PLUGIN.parents[1] / _entry()["source"]).resolve() == h.REFERENCES_DIR.resolve()


def test_every_skill_folder_is_listed_and_named_after_itself():
    skills = _skills()
    assert set(skills) == {p.parent.name for p in h.REFERENCES_DIR.glob("*/SKILL.md")}
    for name, path in skills.items():
        assert name.startswith("bmn-")
        assert f"\nname: {name}\n" in h.read(path)


def test_links_resolve_inside_the_plugin_source():
    root = h.REFERENCES_DIR.resolve()
    for path in _skills().values():
        links = LINK.findall(h.read(path))
        assert links, f"{path} links nothing"
        for link in links:
            target = (path.parent / link).resolve()
            assert target.is_file() and target.is_relative_to(root), f"{path}: {link}"


def test_every_topic_file_has_exactly_one_skill():
    linked = [link.rsplit("/", 1)[1] for path in _skills().values()
              for link in LINK.findall(h.read(path)) if link.startswith("../nextjs/")]
    assert sorted(linked) == sorted(p.name for p in (h.REFERENCES_DIR / "nextjs").glob("*.md"))
