"""Motor de busca lexical BM25 pure-stdlib sobre o catálogo e fichas técnicas."""

from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from atlas.catalog import DEFAULT_ROOT, load_catalog, resolve_safe_path

_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_+-]*")


def normalize_text(text: str) -> str:
    """Remove acentos e converte texto para minúsculas para matching uniforme EN/PT."""
    decomposed = unicodedata.normalize("NFKD", text)
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return stripped.casefold()


def tokenize(text: str) -> list[str]:
    """Tokeniza texto normalizado preservando identificadores técnicos compostos."""
    normalized = normalize_text(text)
    raw_tokens = _TOKEN_RE.findall(normalized)
    tokens: list[str] = []
    for tok in raw_tokens:
        tokens.append(tok)
        if "-" in tok or "_" in tok:
            for part in re.split(r"[-_]+", tok):
                if len(part) >= 2:
                    tokens.append(part)
    return tokens


@dataclass(frozen=True)
class IndexedDoc:
    """Documento indexado representando um repositório e suas evidências."""

    repo: dict[str, Any]
    tokens: tuple[str, ...]
    title_tokens: frozenset[str]
    term_freqs: Counter[str]


class BM25AtlasIndex:
    """Índice BM25 determinístico sem dependências externas."""

    def __init__(self, docs: list[IndexedDoc], k1: float = 1.5, b: float = 0.75) -> None:
        self._docs = docs
        self._k1 = k1
        self._b = b
        self._n = len(docs)
        self._avgdl = (sum(len(d.tokens) for d in docs) / self._n) if self._n else 1.0
        self._df: Counter[str] = Counter()
        for doc in docs:
            for term in doc.term_freqs:
                self._df[term] += 1

    @classmethod
    def from_root(cls, root: Path | None = None) -> BM25AtlasIndex:
        """Constrói o índice a partir de `catalog/repositories.json` e `docs/repos/*.md`."""
        repo_root = (root or DEFAULT_ROOT).resolve()
        catalog = load_catalog(repo_root)
        docs: list[IndexedDoc] = []

        for repo in catalog["repositories"]:
            parts = [
                repo["id"],
                repo["name"],
                repo["author"],
                repo["license"],
                repo["upstream_url"],
                repo["category"],
                " ".join(repo["stack"]),
                repo["focus"],
                repo["architecture"],
                " ".join(repo["core_patterns"]),
                " ".join(repo["key_files"]),
                " ".join(repo["security_controls"]),
                " ".join(repo["agent_ux_patterns"]),
            ]
            doc_path = resolve_safe_path(repo_root, repo["doc_path"])
            if doc_path.is_file():
                parts.append(doc_path.read_text(encoding="utf-8"))

            full_text = "\n".join(parts)
            tokens = tuple(tokenize(full_text))
            title_tokens = frozenset(
                tokenize(f"{repo['id']} {repo['name']} {repo['author']} {' '.join(repo['stack'])}")
            )
            docs.append(
                IndexedDoc(
                    repo=repo,
                    tokens=tokens,
                    title_tokens=title_tokens,
                    term_freqs=Counter(tokens),
                )
            )
        return cls(docs)

    def _idf(self, term: str) -> float:
        df = self._df.get(term, 0)
        return math.log(1.0 + (self._n - df + 0.5) / (df + 0.5))

    def search(
        self,
        query: str,
        limit: int = 5,
        category: str | None = None,
    ) -> list[dict[str, Any]]:
        """Executa consulta BM25 retornando resultados ordenados com score determinístico."""
        query_terms = tokenize(query)
        if not query_terms:
            return []

        unique_terms = list(dict.fromkeys(query_terms))
        category_filter = category.strip().casefold() if category else None
        results: list[dict[str, Any]] = []

        for doc in self._docs:
            if category_filter and str(doc.repo["category"]).casefold() != category_filter:
                continue

            dl = len(doc.tokens) or 1
            score = 0.0
            matched: list[str] = []

            for term in unique_terms:
                tf = doc.term_freqs.get(term, 0)
                if tf == 0:
                    continue
                matched.append(term)
                idf = self._idf(term)
                denom = tf + self._k1 * (1.0 - self._b + self._b * (dl / self._avgdl))
                score += idf * ((tf * (self._k1 + 1.0)) / denom)
                if term in doc.title_tokens:
                    score += 0.35 * idf

            if score > 0.0:
                results.append(
                    {
                        "id": doc.repo["id"],
                        "name": doc.repo["name"],
                        "category": doc.repo["category"],
                        "score": round(score, 4),
                        "matched_terms": matched,
                        "focus": doc.repo["focus"],
                        "doc_path": doc.repo["doc_path"],
                    }
                )

        results.sort(key=lambda item: (-item["score"], item["id"]))
        return results[: max(1, limit)]
