# Learning Atlas

Repositório técnico consolidado que compacta, indexa e operacionaliza o estudo de arquitetura, padrões de projeto, controles de segurança e UX para agentes de IA nos **13 repositórios** da coleção `learning`.

---

## O que este repositório entrega

1. **Catálogo estruturado (`catalog/repositories.json`)**: índice validado por schema e testes automatizados cobrindo todos os 13 repositórios, suas stacks, arquivos-chave, padrões arquiteturais e controles AppSec.
2. **13 Fichas Técnicas Individuais (`docs/repos/*.md`)**: referência detalhada por projeto, baseada exclusivamente em caminhos, símbolos e fluxos observados nos repositórios originais.
3. **4 Playbooks Transversais (`docs/playbooks/*.md`)**:
   - [01 — Agent UX, Portabilidade Multi-Host & MCP](docs/playbooks/01-agent-ux-and-mcp.md)
   - [02 — AppSec, Sandboxing & Supply-Chain Hardening](docs/playbooks/02-security-and-appsec.md)
   - [03 — Workflows, TDD & Evals de Agentes](docs/playbooks/03-workflows-tdd-and-evals.md)
   - [04 — UI Engineering, Design Systems & Visual Diffs](docs/playbooks/04-ui-design-systems.md)
4. **CLI Agent-Native (`atlas/`)**: pacote Python 100% *stdlib-only* com busca lexical BM25, exportação `--json`, matriz de padrões e verificação de integridade.
5. **Dashboard HTML5 Offline (`dashboard/index.html`)**: painel interativo autocontido (sem dependências de CDN), com alternância de tema claro/escuro WCAG AA, filtro por categoria, busca instantânea, diagrama SVG de arquitetura e detecção de drift via `--check`.

---

## Mapa dos 13 Repositórios Estudados

| Repositório | Categoria | Foco Principal | Ficha |
| --- | --- | --- | --- |
| **Understand-Anything** | Agentes, MCP & CLI Toolkits | Grafos de conhecimento AST/Louvain + viewer local seguro | [understand-anything.md](docs/repos/understand-anything.md) |
| **CLI-Anything** | Agentes, MCP & CLI Toolkits | Harness PEP 420 / `--json` + `cli-hub` para transformar GUIs em CLIs | [cli-anything.md](docs/repos/cli-anything.md) |
| **Serena** | Agentes, MCP & CLI Toolkits | Edição simbólica via LSP (40+ linguagens) e FastMCP | [serena.md](docs/repos/serena.md) |
| **Context7** | Agentes, MCP & CLI Toolkits | Servidor MCP stateless, isolamento `<untrusted-data>` e auth JWKS | [context7.md](docs/repos/context7.md) |
| **Gstack** | Workflows, SDD & Meta-Skills | 60+ skills compiladas, daemon browser `$B`, Autoplan e ONNX sidecar | [gstack.md](docs/repos/gstack.md) |
| **Spec-Kit** | Workflows, SDD & Meta-Skills | SDD governado por constituição, `FileHelper` (`dir_fd`) e motor Lark | [spec-kit.md](docs/repos/spec-kit.md) |
| **Superpowers** | Workflows, SDD & Meta-Skills | 15 skills zero-dep com TDD estrito, SDD por subagentes e debug de causa raiz | [superpowers.md](docs/repos/superpowers.md) |
| **Ponytail** | Workflows, SDD & Meta-Skills | Modos anti-over-engineering, hooks fail-open (20+ hosts) e Band/Board | [ponytail.md](docs/repos/ponytail.md) |
| **Unslop** | UI/UX & Design Systems | Auditoria visual em 9 passes, tokens 4px/RTL e snapshot Playwright/ffmpeg | [unslop.md](docs/repos/unslop.md) |
| **UI-UX-Pro-Max-Skill** | UI/UX & Design Systems | Motor BM25 stdlib em 13 CSVs + 23 stacks e tokens W3C DTCG | [ui-ux-pro-max-skill.md](docs/repos/ui-ux-pro-max-skill.md) |
| **Mobbin Skills** | UI/UX & Design Systems | Redesign guiado por evidências reais via MCP Streamable HTTP e `#board-data` | [skills.md](docs/repos/skills.md) |
| **Strix** | Segurança & Plataforma Full-Stack | Pentest multi-agente autônomo em Kali + Caido proxy + SARIF/STRIDE | [strix.md](docs/repos/strix.md) |
| **Supabase** | Segurança & Plataforma Full-Stack | Monorepo Studio (TanStack/Next), `SafeSqlFragment`, Envoy gateway e 22 skills | [supabase.md](docs/repos/supabase.md) |

---

## Como usar a CLI `atlas`

Requer **Python 3.12+** (nenhuma dependência externa necessária):

```bash
# Listar todos os repositórios (ou filtrar por categoria)
python3 -m atlas.cli list
python3 -m atlas.cli list --category "Agentes, MCP & CLI Toolkits" --json

# Consultar detalhes completos de um repositório
python3 -m atlas.cli show serena
python3 -m atlas.cli show spec-kit --json

# Buscar por padrões, tecnologias ou controles de segurança (ranking BM25)
python3 -m atlas.cli search "prompt injection symlink"
python3 -m atlas.cli search "BM25 design tokens" --limit 5 --json

# Exibir matriz comparativa de controles e padrões
python3 -m atlas.cli matrix

# Gerar ou verificar drift do dashboard estático offline
python3 -m atlas.cli build-dashboard
python3 -m atlas.cli build-dashboard --check

# Verificar integridade de catálogo, documentos, links internos e ausência de segredos
python3 -m atlas.cli verify --json
```

---

## Testes e CI

Execute a suíte `unittest` completa com:

```bash
python3 -m unittest discover -s tests -v
```

O workflow de integração contínua em [`.github/workflows/ci.yml`](.github/workflows/ci.yml) executa em toda alteração a suíte de testes unitários, a checagem determinística do dashboard (`build-dashboard --check`) e a auditoria interna (`atlas.cli verify`).
