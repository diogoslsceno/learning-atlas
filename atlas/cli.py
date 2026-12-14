"""Interface CLI agent-native para consulta, busca BM25, auditoria e geração de dashboard."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

from atlas.catalog import (
    DEFAULT_ROOT,
    build_matrix,
    filter_repositories,
    get_repository,
    verify_repository_integrity,
    write_credits,
)
from atlas.html_exporter import write_dashboard
from atlas.search import BM25AtlasIndex

EXIT_OK = 0
EXIT_FAIL = 1
EXIT_USAGE = 2


def _emit_json(payload: Any) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="learning-atlas",
        description="CLI para consultar os repositórios estudados, executar busca BM25 e gerar artefatos offline.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=DEFAULT_ROOT,
        help="Raiz alternativa do repositório Learning Atlas (padrão: diretório do projeto).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="Lista repositórios do catálogo.")
    p_list.add_argument("--category", help="Filtra pela categoria exata.")
    p_list.add_argument("--json", action="store_true", help="Saída estruturada em JSON.")

    p_show = sub.add_parser("show", help="Exibe detalhes completos de um repositório.")
    p_show.add_argument("repo_id", help="Identificador (id) do repositório.")
    p_show.add_argument("--json", action="store_true", help="Saída estruturada em JSON.")

    p_search = sub.add_parser("search", help="Executa busca lexical BM25 sobre catálogo e fichas.")
    p_search.add_argument("query", help="Termos da consulta.")
    p_search.add_argument("--limit", type=int, default=5, help="Número máximo de resultados.")
    p_search.add_argument("--category", help="Restringe resultados a uma categoria.")
    p_search.add_argument("--json", action="store_true", help="Saída estruturada em JSON.")

    p_matrix = sub.add_parser("matrix", help="Mostra matriz comparativa dos repositórios catalogados.")
    p_matrix.add_argument("--json", action="store_true", help="Saída estruturada em JSON.")

    p_dash = sub.add_parser("build-dashboard", help="Gera ou verifica dashboard/index.html.")
    p_dash.add_argument("--output", default="dashboard/index.html", help="Caminho relativo de saída.")
    p_dash.add_argument("--check", action="store_true", help="Falha se houver drift no HTML gerado.")
    p_dash.add_argument("--json", action="store_true", help="Saída estruturada em JSON.")

    p_credits = sub.add_parser("build-credits", help="Gera ou verifica CREDITS.md a partir do catálogo.")
    p_credits.add_argument("--output", default="CREDITS.md", help="Caminho relativo de saída.")
    p_credits.add_argument("--check", action="store_true", help="Falha se houver drift no CREDITS.md gerado.")
    p_credits.add_argument("--json", action="store_true", help="Saída estruturada em JSON.")

    p_verify = sub.add_parser("verify", help="Verifica integridade do catálogo, fichas, links e higiene.")
    p_verify.add_argument("--json", action="store_true", help="Saída estruturada em JSON.")

    return parser


def _run_build_artifact(
    writer: Any,
    label: str,
    output_relpath: str,
    root: Path,
    check: bool,
    as_json: bool,
) -> int:
    try:
        ok, target = writer(output_relpath=output_relpath, root=root, check=check)
    except ValueError as exc:
        if as_json:
            _emit_json({"ok": False, "error": str(exc)})
        else:
            print(str(exc), file=sys.stderr)
        return EXIT_FAIL

    rel = str(target.relative_to(root))
    if as_json:
        _emit_json({"ok": ok, "check": check, "output": rel})
    elif check:
        status = f"{label} sincronizado sem drift" if ok else f"{label} desatualizado (drift detectado)"
        print(f"{status}: {rel}")
    else:
        print(f"{label} gerado em: {rel}")
    return EXIT_OK if ok else EXIT_FAIL


def main(argv: Sequence[str] | None = None) -> int:
    """Ponto de entrada principal da CLI retornando código de saída semântico."""
    parser = _build_parser()
    try:
        args = parser.parse_args(list(argv) if argv is not None else None)
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else EXIT_USAGE
        return EXIT_OK if code == 0 else EXIT_USAGE

    root: Path = args.root.resolve()

    if args.command == "list":
        repos = filter_repositories(category=args.category, root=root)
        if args.json:
            _emit_json({"count": len(repos), "repositories": repos})
        else:
            for r in repos:
                print(f"- {r['id']} ({r['category']}): {r['focus']}")
        return EXIT_OK

    if args.command == "show":
        repo = get_repository(args.repo_id, root=root)
        if repo is None:
            msg = f"Repositório não encontrado: {args.repo_id}"
            if args.json:
                _emit_json({"error": msg})
            else:
                print(msg, file=sys.stderr)
            return EXIT_FAIL
        if args.json:
            _emit_json(repo)
        else:
            print(f"# {repo['name']} [{repo['id']}]")
            print(f"Autor: {repo['author']} | Licença: {repo['license']}")
            print(f"Repositório oficial: {repo['upstream_url']}")
            print(f"Categoria: {repo['category']} | Versão analisada: {repo['version']}")
            print(f"Foco: {repo['focus']}")
            print(f"Arquitetura: {repo['architecture']}")
            print("Stack: " + ", ".join(repo["stack"]))
            print("Controles de segurança:")
            for sec in repo["security_controls"]:
                print(f"  * {sec}")
        return EXIT_OK

    if args.command == "search":
        index = BM25AtlasIndex.from_root(root)
        hits = index.search(args.query, limit=args.limit, category=args.category)
        if args.json:
            _emit_json({"query": args.query, "count": len(hits), "results": hits})
        else:
            if not hits:
                print("Nenhum resultado encontrado.")
            for hit in hits:
                print(f"[{hit['score']:.4f}] {hit['name']} ({hit['id']}) -> {hit['doc_path']}")
                print(f"         {hit['focus']}")
        return EXIT_OK

    if args.command == "matrix":
        rows = build_matrix(root)
        if args.json:
            _emit_json({"count": len(rows), "matrix": rows})
        else:
            print(f"{'ID':<22} | {'Cat':<30} | {'Pat':>3} | {'Sec':>3} | Stack")
            print("-" * 92)
            for row in rows:
                stack_str = ", ".join(row["primary_stack"])
                print(
                    f"{row['id']:<22} | {row['category'][:30]:<30} | "
                    f"{row['pattern_count']:>3} | {row['security_count']:>3} | {stack_str}"
                )
        return EXIT_OK

    if args.command == "build-dashboard":
        return _run_build_artifact(write_dashboard, "Dashboard", args.output, root, args.check, args.json)

    if args.command == "build-credits":
        return _run_build_artifact(write_credits, "CREDITS.md", args.output, root, args.check, args.json)

    if args.command == "verify":
        report = verify_repository_integrity(root)
        if args.json:
            _emit_json(report)
        else:
            status = "OK" if report["ok"] else "FALHA"
            print(
                f"Verificação [{status}]: {report['repo_count']} repos, "
                f"{report['doc_count']} fichas, {report['playbook_count']} playbooks."
            )
            for err in report["errors"]:
                print(f"  ! {err}", file=sys.stderr)
        return EXIT_OK if report["ok"] else EXIT_FAIL

    return EXIT_USAGE


if __name__ == "__main__":
    raise SystemExit(main())
