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
    validate_upstream_url,
    verify_repository_integrity,
    write_credits,
)


class CatalogIntegrityTests(unittest.TestCase):
    def test_catalog_contains_all_repositories_with_required_fields_and_credits(self) -> None:
        catalog = load_catalog(DEFAULT_ROOT)
        repos = catalog["repositories"]
        self.assertGreaterEqual(len(repos), 13)

        ids = [r["id"] for r in repos]
        self.assertEqual(len(ids), len(set(ids)))

        for repo in repos:
            for field in REQUIRED_REPO_FIELDS:
                self.assertIn(field, repo)
                self.assertTrue(repo[field], f"Campo vazio {field} em {repo.get('id')}")
            self.assertIsNone(validate_upstream_url(repo["upstream_url"]))

    def test_verify_repository_integrity_passes_cleanly(self) -> None:
        report = verify_repository_integrity(DEFAULT_ROOT)
        self.assertTrue(report["ok"], msg=f"Erros encontrados: {report['errors']}")
        self.assertGreaterEqual(report["repo_count"], 13)
        self.assertEqual(report["doc_count"], report["repo_count"])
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
        expected_count = len(load_catalog(DEFAULT_ROOT)["repositories"])
        self.assertEqual(len(parsed["repositories"]), expected_count)
        for repo in parsed["repositories"]:
            self.assertTrue(repo.get("author"))
            self.assertTrue(repo.get("license"))
            self.assertIsNone(validate_upstream_url(repo.get("upstream_url", "")))

    def test_verify_rejects_missing_credits_or_unsafe_upstream_url(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "catalog").mkdir()
            (root / "docs" / "repos").mkdir(parents=True)
            (root / "docs" / "playbooks").mkdir(parents=True)
            (root / "README.md").write_text("# Test\n", encoding="utf-8")
            (root / "docs" / "repos" / "demo.md").write_text("# Demo\n", encoding="utf-8")
            (root / "docs" / "playbooks" / "pb.md").write_text("# PB\n", encoding="utf-8")

            bad_catalog = {
                "title": "Demo",
                "description": "Demo",
                "categories": ["Cat"],
                "repositories": [
                    {
                        "id": "demo",
                        "name": "Demo",
                        "author": "",
                        "upstream_url": "http://example.com/demo",
                        "license": "MIT",
                        "category": "Cat",
                        "version": "1.0.0",
                        "stack": ["Python"],
                        "focus": "Demo",
                        "architecture": "Demo",
                        "core_patterns": ["P1"],
                        "key_files": ["a.py"],
                        "security_controls": ["S1"],
                        "agent_ux_patterns": ["U1"],
                        "doc_path": "docs/repos/demo.md",
                        "playbooks": ["docs/playbooks/pb.md"],
                    }
                ],
            }
            (root / "catalog" / "repositories.json").write_text(json.dumps(bad_catalog), encoding="utf-8")
            (root / "CREDITS.md").write_text("# Credits\n", encoding="utf-8")

            report = verify_repository_integrity(root)
            self.assertFalse(report["ok"])
            joined = "\n".join(report["errors"])
            self.assertIn("author", joined)
            self.assertIn("HTTPS", joined)

    def test_credits_drift_detection(self) -> None:
        ok, _ = write_credits("CREDITS.md", DEFAULT_ROOT, check=True)
        self.assertTrue(ok)

        with tempfile.TemporaryDirectory() as tmpdir:
            root_copy = Path(tmpdir)
            for subdir in ("catalog", "docs", "dashboard"):
                src = DEFAULT_ROOT / subdir
                dst = root_copy / subdir
                dst.mkdir(parents=True, exist_ok=True)
                for file in src.rglob("*"):
                    if file.is_file():
                        rel = file.relative_to(src)
                        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
                        (dst / rel).write_bytes(file.read_bytes())
            (root_copy / "README.md").write_text(
                (DEFAULT_ROOT / "README.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (root_copy / "CREDITS.md").write_text("# stale credits\n", encoding="utf-8")

            ok_copy, _ = write_credits("CREDITS.md", root_copy, check=True)
            self.assertFalse(ok_copy)
            report = verify_repository_integrity(root_copy)
            self.assertFalse(report["ok"])
            self.assertTrue(any("CREDITS.md desatualizado" in err for err in report["errors"]))


if __name__ == "__main__":
    unittest.main()
