"""Testes de busca lexical BM25, exportador determinístico HTML e contratos CLI."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from atlas.catalog import DEFAULT_ROOT, load_catalog
from atlas.cli import EXIT_FAIL, EXIT_OK, EXIT_USAGE, main
from atlas.search import BM25AtlasIndex


class SearchAndCliTests(unittest.TestCase):
    def test_bm25_ranks_expected_repositories_for_domain_queries(self) -> None:
        index = BM25AtlasIndex.from_root(DEFAULT_ROOT)

        lsp_hits = index.search("SolidLanguageServer WorkspaceEdit FastMCP", limit=3)
        self.assertGreaterEqual(len(lsp_hits), 1)
        self.assertEqual(lsp_hits[0]["id"], "serena")

        sql_hits = index.search("SafeSqlFragment Envoy pg-meta", limit=3)
        self.assertGreaterEqual(len(sql_hits), 1)
        self.assertEqual(sql_hits[0]["id"], "supabase")

        accent_hits = index.search("seguranca", limit=5)
        self.assertGreaterEqual(len(accent_hits), 1)

        author_hits = index.search("Upstash Context7", limit=3)
        self.assertGreaterEqual(len(author_hits), 1)
        self.assertEqual(author_hits[0]["id"], "context7")

        theme_hits = index.search("ThemeScript disableTransitionOnChange nonce", limit=3)
        self.assertGreaterEqual(len(theme_hits), 1)
        self.assertEqual(theme_hits[0]["id"], "next-themes")

    def test_cli_list_show_search_matrix_and_verify_json_contracts(self) -> None:
        expected_count = len(load_catalog(DEFAULT_ROOT)["repositories"])
        self.assertGreaterEqual(expected_count, 13)

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["list", "--json"])
        self.assertEqual(code, EXIT_OK)
        list_payload = json.loads(buf.getvalue())
        self.assertEqual(list_payload["count"], expected_count)

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["show", "spec-kit", "--json"])
        self.assertEqual(code, EXIT_OK)
        show_payload = json.loads(buf.getvalue())
        self.assertEqual(show_payload["id"], "spec-kit")
        self.assertEqual(show_payload["author"], "GitHub, Inc.")
        self.assertEqual(show_payload["license"], "MIT")
        self.assertEqual(show_payload["upstream_url"], "https://github.com/github/spec-kit")

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["search", "magic bytes PNG_MAGIC", "--limit", "3", "--json"])
        self.assertEqual(code, EXIT_OK)
        search_payload = json.loads(buf.getvalue())
        self.assertEqual(search_payload["results"][0]["id"], "cli-anything")

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["matrix", "--json"])
        self.assertEqual(code, EXIT_OK)
        matrix_payload = json.loads(buf.getvalue())
        self.assertEqual(matrix_payload["count"], expected_count)
        self.assertIn("author", matrix_payload["matrix"][0])
        self.assertIn("license", matrix_payload["matrix"][0])
        self.assertIn("upstream_url", matrix_payload["matrix"][0])

    def test_cli_error_exit_codes_and_dashboard_drift_check(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["show", "nao-existe", "--json"])
        self.assertEqual(code, EXIT_FAIL)
        self.assertIn("error", json.loads(buf.getvalue()))

        err_buf = io.StringIO()
        with contextlib.redirect_stderr(err_buf):
            code = main(["comando-invalido"])
        self.assertEqual(code, EXIT_USAGE)

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["build-dashboard", "--check", "--json"])
        self.assertEqual(code, EXIT_OK)
        self.assertTrue(json.loads(buf.getvalue())["ok"])

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main(["build-credits", "--check", "--json"])
        self.assertEqual(code, EXIT_OK)
        self.assertTrue(json.loads(buf.getvalue())["ok"])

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

            (root_copy / "dashboard" / "index.html").write_text("stale", encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = main(["--root", str(root_copy), "build-dashboard", "--check", "--json"])
            self.assertEqual(code, EXIT_FAIL)
            self.assertFalse(json.loads(buf.getvalue())["ok"])


if __name__ == "__main__":
    unittest.main()
