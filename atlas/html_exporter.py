"""Gerador HTML5 offline e autocontido para o dashboard do Learning Atlas."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

from atlas.catalog import DEFAULT_ROOT, load_catalog, resolve_safe_path


def _safe_inline_json(payload: Any) -> str:
    """Serializa JSON seguro para embutimento em tag `<script type="application/json">`."""
    dumped = json.dumps(payload, ensure_ascii=False, indent=2)
    return dumped.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def render_dashboard_html(root: Path | None = None) -> str:
    """Renderiza HTML5 completo, autocontido e com alto contraste (claro/escuro)."""
    repo_root = (root or DEFAULT_ROOT).resolve()
    catalog = load_catalog(repo_root)
    repos: list[dict[str, Any]] = catalog["repositories"]
    categories: list[str] = catalog.get("categories", [])

    total_patterns = sum(len(r["core_patterns"]) for r in repos)
    total_security = sum(len(r["security_controls"]) for r in repos)
    total_stacks = len({s for r in repos for s in r["stack"]})

    embedded_data = {
        "title": catalog["title"],
        "description": catalog["description"],
        "categories": categories,
        "repositories": repos,
        "playbooks": [
            {
                "id": "01-agent-ux-and-mcp",
                "title": "01 — Agent UX, Portabilidade & MCP",
                "path": "../docs/playbooks/01-agent-ux-and-mcp.md",
                "summary": "Contratos --json, MCP stateless/stdio, ariaSnapshot(), prompt caching e hooks fail-open.",
            },
            {
                "id": "02-security-and-appsec",
                "title": "02 — AppSec, Sandboxing & Supply-Chain",
                "path": "../docs/playbooks/02-security-and-appsec.md",
                "summary": "FileHelper dir_fd, SafeSqlFragment, ONNX/delimiter injection defense, Caido/Kali e cooldown npm/uv.",
            },
            {
                "id": "03-workflows-tdd-and-evals",
                "title": "03 — Workflows, TDD & Evals de Agentes",
                "path": "../docs/playbooks/03-workflows-tdd-and-evals.md",
                "summary": "SDD constitucional, circuit breaker, Iron Laws TDD, NDCG@k/MRR e benchmarks adversariais.",
            },
            {
                "id": "04-ui-design-systems",
                "title": "04 — UI Engineering & Design Systems",
                "path": "../docs/playbooks/04-ui-design-systems.md",
                "summary": "Tokens 4px/W3C DTCG, WCAG AA, RTL first-class, 9 passes Unslop, #board-data e tema escuro anti-FOUC.",
            },
        ],
    }

    safe_title = html.escape(str(catalog["title"]))
    safe_json = _safe_inline_json(embedded_data)

    return f"""<!DOCTYPE html>
<html lang="pt-BR" data-theme="light">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{safe_title}</title>
  <style>
    :root {{
      --bg: #f6f7f9;
      --surface: #ffffff;
      --surface-muted: #eef1f5;
      --text: #111827;
      --text-muted: #4b5563;
      --border: #d1d5db;
      --accent: #0f4c81;
      --accent-ink: #ffffff;
      --accent-soft: #e0ecf7;
      --badge-bg: #e5e7eb;
      --badge-text: #1f2937;
      --ok: #065f46;
      --ok-bg: #d1fae5;
      --focus: #0284c7;
      --shadow: 0 1px 3px rgba(17, 24, 39, 0.08);
    }}
    :root[data-theme="dark"] {{
      --bg: #0f141c;
      --surface: #161d27;
      --surface-muted: #1e2734;
      --text: #f3f4f6;
      --text-muted: #cbd5e1;
      --border: #334155;
      --accent: #38bdf8;
      --accent-ink: #082f49;
      --accent-soft: #0c2d48;
      --badge-bg: #243041;
      --badge-text: #e2e8f0;
      --ok: #6ee7b7;
      --ok-bg: #064e3b;
      --focus: #7dd3fc;
      --shadow: 0 2px 6px rgba(0, 0, 0, 0.35);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.55;
    }}
    a {{ color: var(--accent); text-decoration: underline; text-underline-offset: 2px; }}
    button:focus-visible, input:focus-visible, a:focus-visible {{
      outline: 2px solid var(--focus);
      outline-offset: 2px;
    }}
    .container {{
      max-width: 1200px;
      margin: 0 auto;
      padding: 24px 20px 48px;
    }}
    header.hero {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-start;
      gap: 16px;
      padding: 24px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      box-shadow: var(--shadow);
    }}
    .hero h1 {{
      margin: 0 0 8px;
      font-size: 1.65rem;
      line-height: 1.25;
      letter-spacing: -0.02em;
    }}
    .hero p {{
      margin: 0;
      color: var(--text-muted);
      max-width: 72ch;
    }}
    .theme-btn {{
      border: 1px solid var(--border);
      background: var(--surface-muted);
      color: var(--text);
      padding: 8px 14px;
      border-radius: 8px;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
    }}
    .stats-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 12px;
      margin: 20px 0;
    }}
    .stat-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px;
      box-shadow: var(--shadow);
    }}
    .stat-value {{
      font-size: 1.75rem;
      font-weight: 700;
      line-height: 1.1;
      color: var(--accent);
    }}
    .stat-label {{
      font-size: 0.875rem;
      color: var(--text-muted);
      margin-top: 4px;
    }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 20px;
      box-shadow: var(--shadow);
    }}
    .panel h2 {{
      margin: 0 0 12px;
      font-size: 1.15rem;
    }}
    .diagram-wrap {{
      overflow-x: auto;
      padding: 8px 0;
    }}
    .diagram-wrap svg {{
      width: 100%;
      min-width: 680px;
      height: auto;
      display: block;
    }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: center;
      margin-bottom: 16px;
    }}
    .search-input {{
      flex: 1 1 280px;
      padding: 10px 14px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: var(--surface);
      color: var(--text);
      font-size: 0.95rem;
    }}
    .chip-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .chip {{
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 0.85rem;
      font-weight: 600;
      cursor: pointer;
    }}
    .chip[aria-pressed="true"] {{
      background: var(--accent);
      color: var(--accent-ink);
      border-color: var(--accent);
    }}
    .cards-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
      gap: 16px;
    }}
    .repo-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      box-shadow: var(--shadow);
    }}
    .repo-header {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 8px;
    }}
    .repo-title {{
      margin: 0;
      font-size: 1.1rem;
    }}
    .repo-cat {{
      font-size: 0.75rem;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 6px;
      background: var(--accent-soft);
      color: var(--text);
      white-space: nowrap;
    }}
    .repo-focus {{
      margin: 0;
      font-size: 0.92rem;
      color: var(--text-muted);
    }}
    .tag-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}
    .tag {{
      font-size: 0.75rem;
      padding: 2px 8px;
      border-radius: 5px;
      background: var(--badge-bg);
      color: var(--badge-text);
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    details.repo-details {{
      border-top: 1px solid var(--border);
      padding-top: 8px;
      font-size: 0.86rem;
    }}
    details.repo-details summary {{
      cursor: pointer;
      font-weight: 600;
      color: var(--accent);
    }}
    details.repo-details ul {{
      margin: 8px 0 0;
      padding-left: 18px;
    }}
    .repo-footer {{
      margin-top: auto;
      padding-top: 8px;
      border-top: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      font-size: 0.82rem;
    }}
    .repo-meta {{
      color: var(--text-muted);
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .repo-links {{
      display: flex;
      gap: 10px;
      align-items: center;
      white-space: nowrap;
      flex-shrink: 0;
    }}
    .playbook-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: 12px;
    }}
    .playbook-card {{
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px;
      background: var(--surface-muted);
    }}
    .playbook-card h3 {{
      margin: 0 0 6px;
      font-size: 0.96rem;
    }}
    .playbook-card p {{
      margin: 0 0 8px;
      font-size: 0.86rem;
      color: var(--text-muted);
    }}
    .empty-state {{
      padding: 24px;
      text-align: center;
      border: 1px dashed var(--border);
      border-radius: 10px;
      color: var(--text-muted);
      display: none;
    }}
  </style>
</head>
<body>
  <div class="container">
    <header class="hero">
      <div>
        <h1>Learning Atlas — Mapa Consolidado de {len(repos)} Repositórios</h1>
        <p>Síntese executável de arquiteturas de agentes, servidores MCP, design systems, segurança ofensiva/defensiva e engenharia de monorepos. Gerado offline a partir de <code>catalog/repositories.json</code> · <a href="../CREDITS.md">Créditos e licenças upstream</a>.</p>
      </div>
      <button type="button" class="theme-btn" id="theme-toggle" aria-label="Alternar tema claro e escuro">Tema: Claro</button>
    </header>

    <section class="stats-grid" aria-label="Indicadores do catálogo">
      <div class="stat-card">
        <div class="stat-value">{len(repos)}</div>
        <div class="stat-label">Repositórios estudados</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">4</div>
        <div class="stat-label">Playbooks transversais</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{total_patterns}</div>
        <div class="stat-label">Padrões arquiteturais mapeados</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{total_security}</div>
        <div class="stat-label">Controles de segurança catalogados</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{total_stacks}</div>
        <div class="stat-label">Tecnologias e ferramentas únicas</div>
      </div>
    </section>

    <section class="panel" aria-label="Arquitetura conceitual do estudo">
      <h2>Arquitetura em 4 Pilares</h2>
      <div class="diagram-wrap">
        <svg viewBox="0 0 880 176" role="img" aria-label="Fluxo dos repositórios estudados para 4 playbooks e ferramentas CLI/Dashboard">
          <rect x="8" y="16" width="200" height="144" rx="10" fill="var(--surface-muted)" stroke="var(--border)" />
          <text x="108" y="42" text-anchor="middle" fill="var(--text)" font-size="13" font-weight="700">Agentes, MCP &amp; CLI</text>
          <text x="108" y="68" text-anchor="middle" fill="var(--text-muted)" font-size="12">Understand-Anything</text>
          <text x="108" y="90" text-anchor="middle" fill="var(--text-muted)" font-size="12">CLI-Anything</text>
          <text x="108" y="112" text-anchor="middle" fill="var(--text-muted)" font-size="12">Serena · Context7</text>
          <text x="108" y="140" text-anchor="middle" fill="var(--accent)" font-size="11" font-weight="700">LSP · AST · JSON · MCP</text>

          <rect x="228" y="16" width="200" height="144" rx="10" fill="var(--surface-muted)" stroke="var(--border)" />
          <text x="328" y="42" text-anchor="middle" fill="var(--text)" font-size="13" font-weight="700">Workflows &amp; Meta-Skills</text>
          <text x="328" y="68" text-anchor="middle" fill="var(--text-muted)" font-size="12">Gstack · Spec-Kit</text>
          <text x="328" y="90" text-anchor="middle" fill="var(--text-muted)" font-size="12">Superpowers · Ponytail</text>
          <text x="328" y="112" text-anchor="middle" fill="var(--text-muted)" font-size="12">SDD · Circuit Breaker</text>
          <text x="328" y="140" text-anchor="middle" fill="var(--accent)" font-size="11" font-weight="700">TDD · Evals · Cache</text>

          <rect x="448" y="16" width="200" height="144" rx="10" fill="var(--surface-muted)" stroke="var(--border)" />
          <text x="548" y="42" text-anchor="middle" fill="var(--text)" font-size="13" font-weight="700">UI/UX &amp; Design Systems</text>
          <text x="548" y="68" text-anchor="middle" fill="var(--text-muted)" font-size="11">Unslop · UI-UX-Pro-Max</text>
          <text x="548" y="90" text-anchor="middle" fill="var(--text-muted)" font-size="11">Mobbin · next-themes</text>
          <text x="548" y="112" text-anchor="middle" fill="var(--text-muted)" font-size="11">dark-mode-toggle · Darkmode.js</text>
          <text x="548" y="140" text-anchor="middle" fill="var(--accent)" font-size="11" font-weight="700">WCAG AA · RTL · Dark Mode</text>

          <rect x="668" y="16" width="204" height="144" rx="10" fill="var(--surface-muted)" stroke="var(--border)" />
          <text x="770" y="42" text-anchor="middle" fill="var(--text)" font-size="13" font-weight="700">AppSec &amp; Plataforma</text>
          <text x="770" y="68" text-anchor="middle" fill="var(--text-muted)" font-size="12">Strix (Kali + Caido)</text>
          <text x="770" y="90" text-anchor="middle" fill="var(--text-muted)" font-size="12">Supabase (Envoy + pg-meta)</text>
          <text x="770" y="112" text-anchor="middle" fill="var(--text-muted)" font-size="12">SARIF · STRIDE · Branded SQL</text>
          <text x="770" y="140" text-anchor="middle" fill="var(--accent)" font-size="11" font-weight="700">Sandbox · Supply-Chain</text>
        </svg>
      </div>
    </section>

    <section class="panel" aria-label="Playbooks transversais">
      <h2>Playbooks de Engenharia</h2>
      <div class="playbook-grid" id="playbook-grid"></div>
    </section>

    <section aria-label="Explorar repositórios">
      <div class="controls">
        <input
          type="search"
          id="search-input"
          class="search-input"
          placeholder="Filtrar por repositório, padrão, tecnologia ou controle de segurança..."
          aria-label="Filtrar repositórios"
        />
        <div class="chip-row" id="category-chips" role="group" aria-label="Filtrar por categoria"></div>
      </div>

      <p id="results-count" style="margin: 0 0 12px; color: var(--text-muted); font-size: 0.9rem;"></p>
      <div class="cards-grid" id="cards-grid"></div>
      <div class="empty-state" id="empty-state">Nenhum repositório corresponde ao filtro informado.</div>
    </section>
  </div>

  <script type="application/json" id="atlas-data">
{safe_json}
  </script>

  <script>
    (function () {{
      const dataEl = document.getElementById("atlas-data");
      const atlas = JSON.parse(dataEl.textContent || "{{}}");
      const repos = atlas.repositories || [];
      const categories = ["Todas", ...(atlas.categories || [])];
      const playbooks = atlas.playbooks || [];

      let activeCategory = "Todas";
      let searchTerm = "";

      const rootEl = document.documentElement;
      const themeBtn = document.getElementById("theme-toggle");
      const searchInput = document.getElementById("search-input");
      const chipsEl = document.getElementById("category-chips");
      const gridEl = document.getElementById("cards-grid");
      const countEl = document.getElementById("results-count");
      const emptyEl = document.getElementById("empty-state");
      const pbGridEl = document.getElementById("playbook-grid");

      function applyTheme(theme) {{
        rootEl.setAttribute("data-theme", theme);
        themeBtn.textContent = theme === "dark" ? "Tema: Escuro" : "Tema: Claro";
        try {{
          localStorage.setItem("learning-atlas-theme", theme);
        }} catch (_err) {{}}
      }}

      let initialTheme = "light";
      try {{
        const saved = localStorage.getItem("learning-atlas-theme");
        if (saved === "dark" || saved === "light") {{
          initialTheme = saved;
        }} else if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {{
          initialTheme = "dark";
        }}
      }} catch (_err) {{}}
      applyTheme(initialTheme);

      themeBtn.addEventListener("click", function () {{
        const current = rootEl.getAttribute("data-theme") === "dark" ? "light" : "dark";
        applyTheme(current);
      }});

      function createEl(tag, className, text) {{
        const el = document.createElement(tag);
        if (className) el.className = className;
        if (text !== undefined) el.textContent = text;
        return el;
      }}

      playbooks.forEach(function (pb) {{
        const card = createEl("article", "playbook-card");
        card.appendChild(createEl("h3", "", pb.title));
        card.appendChild(createEl("p", "", pb.summary));
        const link = createEl("a", "", "Abrir playbook");
        link.href = pb.path;
        card.appendChild(link);
        pbGridEl.appendChild(card);
      }});

      function renderChips() {{
        chipsEl.textContent = "";
        categories.forEach(function (cat) {{
          const btn = createEl("button", "chip", cat);
          btn.type = "button";
          btn.setAttribute("aria-pressed", String(cat === activeCategory));
          btn.addEventListener("click", function () {{
            activeCategory = cat;
            renderChips();
            renderCards();
          }});
          chipsEl.appendChild(btn);
        }});
      }}

      function buildDetailSection(title, items) {{
        const det = createEl("details", "repo-details");
        det.appendChild(createEl("summary", "", title + " (" + items.length + ")"));
        const ul = createEl("ul");
        items.forEach(function (item) {{
          ul.appendChild(createEl("li", "", item));
        }});
        det.appendChild(ul);
        return det;
      }}

      function renderCards() {{
        const needle = searchTerm.trim().toLowerCase();
        const filtered = repos.filter(function (repo) {{
          if (activeCategory !== "Todas" && repo.category !== activeCategory) {{
            return false;
          }}
          if (!needle) return true;
          const haystack = [
            repo.id,
            repo.name,
            repo.author,
            repo.license,
            repo.category,
            repo.focus,
            repo.architecture,
            ...(repo.stack || []),
            ...(repo.core_patterns || []),
            ...(repo.security_controls || []),
            ...(repo.agent_ux_patterns || [])
          ].join(" ").toLowerCase();
          return haystack.includes(needle);
        }});

        gridEl.textContent = "";
        countEl.textContent = "Exibindo " + filtered.length + " de " + repos.length + " repositórios";
        emptyEl.style.display = filtered.length === 0 ? "block" : "none";

        filtered.forEach(function (repo) {{
          const card = createEl("article", "repo-card");

          const header = createEl("div", "repo-header");
          header.appendChild(createEl("h3", "repo-title", repo.name));
          header.appendChild(createEl("span", "repo-cat", repo.category));
          card.appendChild(header);

          card.appendChild(createEl("p", "repo-focus", repo.focus));

          const tags = createEl("div", "tag-row");
          (repo.stack || []).slice(0, 6).forEach(function (tech) {{
            tags.appendChild(createEl("span", "tag", tech));
          }});
          card.appendChild(tags);

          card.appendChild(buildDetailSection("Padrões-chave", repo.core_patterns || []));
          card.appendChild(buildDetailSection("Controles de segurança", repo.security_controls || []));
          card.appendChild(buildDetailSection("Arquivos centrais", repo.key_files || []));

          const footer = createEl("div", "repo-footer");
          const metaParts = [repo.author, repo.license].filter(Boolean);
          footer.appendChild(createEl("span", "repo-meta", metaParts.join(" · ")));
          const links = createEl("div", "repo-links");
          if (repo.upstream_url) {{
            try {{
              const parsedUrl = new URL(repo.upstream_url);
              if (parsedUrl.protocol === "https:") {{
                const extLink = createEl("a", "", "GitHub");
                extLink.href = parsedUrl.href;
                extLink.target = "_blank";
                extLink.rel = "noopener noreferrer";
                links.appendChild(extLink);
              }}
            }} catch (_err) {{}}
          }}
          const link = createEl("a", "", "Ficha técnica");
          link.href = "../" + repo.doc_path;
          links.appendChild(link);
          footer.appendChild(links);
          card.appendChild(footer);

          gridEl.appendChild(card);
        }});
      }}

      searchInput.addEventListener("input", function (ev) {{
        searchTerm = ev.target.value || "";
        renderCards();
      }});

      renderChips();
      renderCards();
    }})();
  </script>
</body>
</html>
"""


def write_dashboard(
    output_relpath: str = "dashboard/index.html",
    root: Path | None = None,
    check: bool = False,
) -> tuple[bool, Path]:
    """Escreve o dashboard offline determinístico ou verifica drift com `check=True`."""
    repo_root = (root or DEFAULT_ROOT).resolve()
    target = resolve_safe_path(repo_root, output_relpath)
    rendered = render_dashboard_html(repo_root)

    if check:
        if not target.is_file():
            return False, target
        existing = target.read_text(encoding="utf-8")
        return existing == rendered, target

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(rendered, encoding="utf-8")
    return True, target
