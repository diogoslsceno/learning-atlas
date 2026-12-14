"""Carregamento, validação de integridade e matriz comparativa do catálogo Learning Atlas."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

DEFAULT_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_REPO_FIELDS: tuple[str, ...] = (
    "id",
    "name",
    "author",
    "upstream_url",
    "license",
    "category",
    "version",
    "stack",
    "focus",
    "architecture",
    "core_patterns",
    "key_files",
    "security_controls",
    "agent_ux_patterns",
    "doc_path",
    "playbooks",
)

_MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
_SECRET_OR_PII_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("local_home_path", re.compile(r"(?:/home/[a-zA-Z0-9_.-]+|/Users/[a-zA-Z0-9_.-]+)")),
    ("aws_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github_pat", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("private_key_header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
)


def validate_upstream_url(url: str) -> str | None:
    """Valida que `upstream_url` usa HTTPS válido sem credenciais embutidas."""
    cleaned = url.strip()
    if not cleaned or any(ch.isspace() for ch in cleaned):
        return f"URL upstream inválida (vazia ou com espaços): {url!r}"
    parsed = urlsplit(cleaned)
    if parsed.scheme != "https" or not parsed.netloc:
        return f"URL upstream deve usar HTTPS absoluto com host válido: {url!r}"
    if parsed.username or parsed.password:
        return f"URL upstream não deve conter credenciais embutidas: {url!r}"
    return None


def resolve_safe_path(root: Path, relpath: str) -> Path:
    """Resolve um caminho relativo garantindo confinamento estrito dentro de `root`."""
    if not relpath or relpath.startswith(("/", "\\")):
        raise ValueError(f"Caminho relativo inválido ou absoluto rejeitado: {relpath!r}")
    root_resolved = root.resolve()
    candidate = (root_resolved / relpath).resolve()
    if not candidate.is_relative_to(root_resolved):
        raise ValueError(f"Tentativa de traversal fora da raiz bloqueada: {relpath!r}")
    return candidate


def load_catalog(root: Path | None = None) -> dict[str, Any]:
    """Lê e valida a estrutura básica de `catalog/repositories.json`."""
    repo_root = (root or DEFAULT_ROOT).resolve()
    catalog_path = resolve_safe_path(repo_root, "catalog/repositories.json")
    raw = json.loads(catalog_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or not isinstance(raw.get("repositories"), list):
        raise ValueError("Catálogo inválido: campo 'repositories' deve ser uma lista.")
    return raw


def filter_repositories(
    category: str | None = None,
    root: Path | None = None,
) -> list[dict[str, Any]]:
    """Retorna os repositórios do catálogo, opcionalmente filtrados por categoria."""
    catalog = load_catalog(root)
    repos: list[dict[str, Any]] = catalog["repositories"]
    if not category:
        return repos
    needle = category.strip().casefold()
    return [repo for repo in repos if str(repo.get("category", "")).casefold() == needle]


def get_repository(repo_id: str, root: Path | None = None) -> dict[str, Any] | None:
    """Busca um repositório pelo campo `id` (case-insensitive)."""
    needle = repo_id.strip().casefold()
    for repo in load_catalog(root)["repositories"]:
        if str(repo.get("id", "")).casefold() == needle:
            return repo
    return None


def build_matrix(root: Path | None = None) -> list[dict[str, Any]]:
    """Monta matriz comparativa de controles e padrões observados nos repositórios."""
    repos = load_catalog(root)["repositories"]
    rows: list[dict[str, Any]] = []
    for repo in repos:
        rows.append(
            {
                "id": repo["id"],
                "name": repo["name"],
                "author": repo["author"],
                "license": repo["license"],
                "upstream_url": repo["upstream_url"],
                "category": repo["category"],
                "stack_count": len(repo["stack"]),
                "pattern_count": len(repo["core_patterns"]),
                "security_count": len(repo["security_controls"]),
                "agent_ux_count": len(repo["agent_ux_patterns"]),
                "primary_stack": repo["stack"][:4],
                "doc_path": repo["doc_path"],
            }
        )
    return rows


def _md_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ").strip()


def render_credits_markdown(root: Path | None = None) -> str:
    """Gera `CREDITS.md` determinístico a partir de `catalog/repositories.json`."""
    repo_root = (root or DEFAULT_ROOT).resolve()
    catalog = load_catalog(repo_root)
    repos: list[dict[str, Any]] = catalog["repositories"]

    lines = [
        "# Créditos e Atribuições (Upstream Attributions)",
        "",
        (
            "O **Learning Atlas** é um índice técnico independente com análises autorais, "
            "playbooks e ferramentas de consulta/visualização próprias."
        ),
        (
            "A licença MIT em [`LICENSE`](LICENSE) aplica-se ao código do pacote `atlas/`, "
            "aos testes, ao gerador do dashboard e aos textos originais de síntese em português. "
            "Todos os nomes, marcas, arquiteturas e projetos listados abaixo pertencem aos seus "
            "respectivos autores e organizações, sob suas próprias licenças originais."
        ),
        "",
        "## Repositórios Analisados",
        "",
        "| Projeto | Autor / Organização | Licença | Repositório Oficial | Versão Analisada | Ficha Técnica |",
        "| --- | --- | --- | --- | --- | --- |",
    ]

    for repo in repos:
        name = _md_cell(str(repo["name"]))
        author = _md_cell(str(repo["author"]))
        lic = _md_cell(str(repo["license"]))
        url = str(repo["upstream_url"]).strip()
        repo_slug = url.removeprefix("https://github.com/").removesuffix(".git")
        version = _md_cell(str(repo["version"]))
        doc_path = str(repo["doc_path"]).strip()
        lines.append(
            f"| **{name}** | {author} | `{lic}` | [{_md_cell(repo_slug)}]({url}) | `{version}` | [{doc_path}]({doc_path}) |"
        )

    lines.extend(
        [
            "",
            "## Política para Novos Repositórios",
            "",
            (
                "Todo repositório adicionado futuramente em [`catalog/repositories.json`](catalog/repositories.json) "
                "deve declarar obrigatoriamente `author`, `upstream_url` (`https://...`) e `license` (identificador SPDX). "
                "A integridade e a ausência de drift deste arquivo são verificadas automaticamente por "
                "`python3 -m atlas.cli build-credits --check` e `python3 -m atlas.cli verify`."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def write_credits(
    output_relpath: str = "CREDITS.md",
    root: Path | None = None,
    check: bool = False,
) -> tuple[bool, Path]:
    """Escreve `CREDITS.md` determinístico ou verifica drift com `check=True`."""
    repo_root = (root or DEFAULT_ROOT).resolve()
    target = resolve_safe_path(repo_root, output_relpath)
    rendered = render_credits_markdown(repo_root)

    if check:
        if not target.is_file():
            return False, target
        existing = target.read_text(encoding="utf-8")
        return existing == rendered, target

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(rendered, encoding="utf-8")
    return True, target


def _check_markdown_links(md_path: Path, repo_root: Path, errors: list[str]) -> None:
    content = md_path.read_text(encoding="utf-8")
    in_fence = False
    for line_no, line in enumerate(content.splitlines(), start=1):
        stripped = line.lstrip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in _MARKDOWN_LINK_RE.finditer(line):
            target = match.group(1).strip()
            if not target or target.startswith(("#", "http://", "https://", "mailto:")):
                continue
            target_no_anchor = target.split("#", 1)[0]
            if not target_no_anchor:
                continue
            resolved = (md_path.parent / target_no_anchor).resolve()
            if not resolved.is_relative_to(repo_root):
                errors.append(
                    f"Link fora da raiz do repositório em {md_path.relative_to(repo_root)}:{line_no}: {target}"
                )
            elif not resolved.exists():
                errors.append(
                    f"Link quebrado em {md_path.relative_to(repo_root)}:{line_no}: {target}"
                )


def verify_repository_integrity(root: Path | None = None) -> dict[str, Any]:
    """Audita integridade do catálogo, existência de fichas/playbooks, links e ausência de PII/segredos."""
    repo_root = (root or DEFAULT_ROOT).resolve()
    errors: list[str] = []

    try:
        catalog = load_catalog(repo_root)
    except Exception as exc:
        return {
            "ok": False,
            "repo_count": 0,
            "doc_count": 0,
            "playbook_count": 0,
            "errors": [f"Falha ao carregar catálogo: {exc}"],
        }

    repos: list[dict[str, Any]] = catalog["repositories"]
    seen_ids: set[str] = set()
    playbook_paths: set[str] = set()

    for idx, repo in enumerate(repos):
        if not isinstance(repo, dict):
            errors.append(f"Entrada #{idx} em repositories não é objeto JSON.")
            continue
        for field in REQUIRED_REPO_FIELDS:
            val = repo.get(field)
            if val is None or (isinstance(val, (str, list)) and len(val) == 0):
                errors.append(f"Campo obrigatório ausente ou vazio ({field}) em #{idx}.")
        repo_id = str(repo.get("id", ""))
        if repo_id in seen_ids:
            errors.append(f"ID duplicado no catálogo: {repo_id}")
        seen_ids.add(repo_id)

        upstream_url = str(repo.get("upstream_url", ""))
        if upstream_url:
            url_err = validate_upstream_url(upstream_url)
            if url_err:
                errors.append(f"{url_err} (em {repo_id or f'#{idx}'})")

        doc_rel = str(repo.get("doc_path", ""))
        try:
            doc_file = resolve_safe_path(repo_root, doc_rel)
            if not doc_file.is_file():
                errors.append(f"Ficha técnica ausente: {doc_rel}")
        except ValueError as exc:
            errors.append(str(exc))

        for pb in repo.get("playbooks", []):
            pb_rel = str(pb)
            playbook_paths.add(pb_rel)
            try:
                pb_file = resolve_safe_path(repo_root, pb_rel)
                if not pb_file.is_file():
                    errors.append(f"Playbook referenciado ausente: {pb_rel}")
            except ValueError as exc:
                errors.append(str(exc))

    md_files = [
        repo_root / "README.md",
        repo_root / "CREDITS.md",
        *sorted((repo_root / "docs" / "repos").glob("*.md")),
        *sorted((repo_root / "docs" / "playbooks").glob("*.md")),
    ]
    for md_file in md_files:
        if md_file.is_file():
            _check_markdown_links(md_file, repo_root, errors)
        else:
            errors.append(f"Arquivo Markdown esperado ausente: {md_file.relative_to(repo_root)}")

    credits_path = repo_root / "CREDITS.md"
    if credits_path.is_file() and not any("upstream_url" in err or "obrigatório" in err for err in errors):
        credits_ok, _ = write_credits(output_relpath="CREDITS.md", root=repo_root, check=True)
        if not credits_ok:
            errors.append(
                "CREDITS.md desatualizado em relação a catalog/repositories.json (execute build-credits)."
            )

    scan_dirs = [repo_root / "catalog", repo_root / "docs", repo_root / "atlas", repo_root / "dashboard"]
    scan_files = [repo_root / "README.md", repo_root / "CREDITS.md", repo_root / "pyproject.toml"]
    for directory in scan_dirs:
        if directory.is_dir():
            for path in directory.rglob("*"):
                if path.is_file() and "__pycache__" not in path.parts:
                    scan_files.append(path)

    for path in scan_files:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for label, pattern in _SECRET_OR_PII_PATTERNS:
            if pattern.search(text):
                errors.append(f"Padrão sensível ({label}) detectado em {path.relative_to(repo_root)}")

    doc_files_count = len(list((repo_root / "docs" / "repos").glob("*.md")))
    pb_files_count = len(list((repo_root / "docs" / "playbooks").glob("*.md")))

    return {
        "ok": len(errors) == 0,
        "repo_count": len(repos),
        "doc_count": doc_files_count,
        "playbook_count": pb_files_count,
        "referenced_playbooks": len(playbook_paths),
        "errors": errors,
    }
