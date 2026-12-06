"""Testes de integridade do catálogo, fichas, playbooks e controles de segurança."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from atlas.catalog import (
    DEFAULT_ROOT,
    REQUIRED_REPO_FIELDS,
    load_catalog,
    resolve_safe_path,
    verify_repository_integrity,
)


class CatalogIntegrityTests(unittest.TestCase):
    def test_catalog_contains_all_13_repositories_with_required_fields(self) -> None:
        catalog = load_catalog(DEFAULT_ROOT)
        repos = catalog["repositories"]
        self.assertEqual(len(repos), 13)

        ids = [r["id"] for r in repos]
        self.assertEqual(len(ids), len(set(ids)))

        for repo in repos:
            for field in REQUIRED_REPO_FIELDS:
                self.assertIn(field, repo)
                self.assertTrue(repo[field], f"Campo vazio {field} em {repo.get('id')}")

    def test_verify_repository_integrity_passes_cleanly(self) -> None:
        report = verify_repository_integrity(DEFAULT_ROOT)
        self.assertTrue(report["ok"], msg=f"Erros encontrados: {report['errors']}")
        self.assertEqual(report["repo_count"], 13)
        self.assertEqual(report["doc_count"], 13)
        self.assertEqual(report["playbook_count"], 4)
        self.assertEqual(report["errors"], [])

    def test_resolve_safe_path_blocks_traversal_and_absolute_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "inside.txt").write_text("ok", encoding="utf-8")

            resolved = resolve_safe_path(root, "inside.txt")
            self.assertEqual(resolved, (root / "inside.txt").resolve())

            for bad in ("../etc/passwd", "/etc/passwd", "subdir/../../outside", ""):
                with self.assertRaises(ValueError):
                    resolve_safe_path(root, bad)

    def test_dashboard_html_has_no_external_cdns_or_git_commit_instructions(self) -> None:
        dash_path = DEFAULT_ROOT / "dashboard" / "index.html"
        self.assertTrue(dash_path.is_file())
        content = dash_path.read_text(encoding="utf-8")
        data_marker = '<script type="application/json" id="atlas-data">'
        self.assertIn(data_marker, content)
        before_data, rest = content.split(data_marker, 1)
        json_chunk, after_data = rest.split("</script>", 1)
        shell_html = before_data + after_data
        self.assertNotIn("https://", shell_html)
        self.assertNotIn("http://", shell_html)
        self.assertNotIn("git commit", content.lower())
        parsed = json.loads(json_chunk)
        self.assertEqual(len(parsed["repositories"]), 13)


if __name__ == "__main__":
    unittest.main()
