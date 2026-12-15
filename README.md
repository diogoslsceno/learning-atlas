# Learning Atlas

Base técnica consolidada que extrai, indexa e compara padrões de arquitetura, segurança (AppSec), design systems e Agent UX a partir de **repositórios open source de referência**.

> **Pré-requisito:** Python **3.12+** (100% *stdlib-only*, sem dependências externas).

---

## Início Rápido

Escolha como explorar o material:

1. **Painel visual offline:** abra [`dashboard/index.html`](dashboard/index.html) diretamente no navegador (busca instantânea, filtro por categoria, tema claro/escuro e links para fichas e repositórios oficiais).
2. **Guias práticos por tema:** comece pelos [4 Playbooks Transversais](#playbooks-transversais) em [`docs/playbooks/`](docs/playbooks).
3. **Busca via CLI (BM25):**
   ```bash
   git clone https://github.com/diogoslsceno/learning-atlas.git
   cd learning-atlas

   # Buscar padrões, controles de segurança ou stacks (ranking BM25 offline)
   python3 -m atlas.cli search "anti-FOUC dark mode nonce"
   python3 -m atlas.cli show next-themes
   python3 -m atlas.cli list --json
   ```

*(Opcional)* Para instalar o comando global `learning-atlas` localmente:
```bash
pip install -e . --no-build-isolation
learning-atlas search "prompt injection symlink"
```

---

## Estrutura do Projeto

```text
learning-atlas/
├── catalog/repositories.json   # Fonte única de verdade (schema validado + atribuições)
├── docs/
│   ├── playbooks/              # 4 guias práticos consolidando padrões entre projetos
│   └── repos/                  # Fichas técnicas individuais por repositório
├── atlas/                      # Pacote Python stdlib (catálogo, BM25, CLI, geradores)
├── dashboard/index.html        # Painel HTML5 estático gerado offline (sem CDNs)
├── CREDITS.md                  # Tabela determinística de autores, licenças e URLs upstream
└── tests/                      # Suíte unittest (integridade, BM25, CLI e drift)
```

---

## Playbooks Transversais

| Playbook | Quando consultar |
| --- | --- |
| [01 — Agent UX, Portabilidade & MCP](docs/playbooks/01-agent-ux-and-mcp.md) | Projetar CLIs com `--json`, servidores MCP stateless/stdio, economia de contexto e hooks multi-host. |
| [02 — AppSec, Sandboxing & Supply-Chain](docs/playbooks/02-security-and-appsec.md) | Prevenir path traversal/TOCTOU, prompt injection, XSS, SQL injection e ataques na cadeia de dependências. |
| [03 — Workflows, TDD & Evals de Agentes](docs/playbooks/03-workflows-tdd-and-evals.md) | Estruturar Spec-Driven Development (SDD), gates, circuit breakers, TDD e benchmarks quantitativos. |
| [04 — UI Engineering, Design Systems & Dark Mode](docs/playbooks/04-ui-design-systems.md) | Definir tokens 4px/W3C DTCG, WCAG AA, RTL, auditorias visuais e tema escuro em produção (anti-FOUC + CSP). |

---

## Repositórios Estudados

| Repositório | Autor / Organização | Licença | Categoria | Foco Principal | Ficha |
| --- | --- | --- | --- | --- | --- |
| [**Understand-Anything**](https://github.com/KnowifyLab/Understand-Anything) | KnowifyLab / Egonex-AI | `MIT` | Agentes, MCP & CLI Toolkits | Grafos de conhecimento AST/Louvain + viewer local seguro | [understand-anything.md](docs/repos/understand-anything.md) |
| [**CLI-Anything**](https://github.com/HKUDS/CLI-Anything) | HKUDS | `Apache-2.0` | Agentes, MCP & CLI Toolkits | Harness PEP 420 / `--json` + `cli-hub` para transformar GUIs em CLIs | [cli-anything.md](docs/repos/cli-anything.md) |
| [**Serena**](https://github.com/oraios/serena) | Oraios AI | `GPL-3.0-or-later` (`SolidLSP: MIT`) | Agentes, MCP & CLI Toolkits | Edição simbólica via LSP (40+ linguagens) e FastMCP | [serena.md](docs/repos/serena.md) |
| [**Context7**](https://github.com/upstash/context7) | Upstash, Inc. | `MIT` | Agentes, MCP & CLI Toolkits | Servidor MCP stateless, isolamento `<untrusted-data>` e auth JWKS | [context7.md](docs/repos/context7.md) |
| [**Gstack**](https://github.com/garrytan/gstack) | Garry Tan | `MIT` | Workflows, SDD & Meta-Skills | 60+ skills compiladas, daemon browser `$B`, Autoplan e ONNX sidecar | [gstack.md](docs/repos/gstack.md) |
| [**Spec-Kit**](https://github.com/github/spec-kit) | GitHub, Inc. | `MIT` | Workflows, SDD & Meta-Skills | SDD governado por constituição, `FileHelper` (`dir_fd`) e motor Lark | [spec-kit.md](docs/repos/spec-kit.md) |
| [**Superpowers**](https://github.com/obra/superpowers) | Jesse Vincent (`@obra`) | `MIT` | Workflows, SDD & Meta-Skills | 15 skills zero-dep com TDD estrito, SDD por subagentes e debug de causa raiz | [superpowers.md](docs/repos/superpowers.md) |
| [**Ponytail**](https://github.com/DietrichGebert/ponytail) | DietrichGebert | `MIT` | Workflows, SDD & Meta-Skills | Modos anti-over-engineering, hooks fail-open (20+ hosts) e Band/Board | [ponytail.md](docs/repos/ponytail.md) |
| [**Unslop**](https://github.com/heydamir/unslop) | Damir Sokolovsky (`@heydamir`) | `CC-BY-4.0` | UI/UX & Design Systems | Auditoria visual em 9 passes, tokens 4px/RTL e snapshot Playwright/ffmpeg | [unslop.md](docs/repos/unslop.md) |
| [**UI-UX-Pro-Max-Skill**](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Next Level Builder | `MIT` | UI/UX & Design Systems | Motor BM25 stdlib em 13 CSVs + 23 stacks e tokens W3C DTCG | [ui-ux-pro-max-skill.md](docs/repos/ui-ux-pro-max-skill.md) |
| [**Mobbin Skills**](https://github.com/mobbin/skills) | Mobbin | `MIT` | UI/UX & Design Systems | Redesign guiado por evidências reais via MCP Streamable HTTP e `#board-data` | [skills.md](docs/repos/skills.md) |
| [**Darkmode.js**](https://github.com/sandoche/Darkmode.js) | Sandoche Adittane | `MIT` | UI/UX & Design Systems | Widget drop-in de tema escuro via `mix-blend-mode: difference` e `isolation: isolate` | [darkmode-js.md](docs/repos/darkmode-js.md) |
| [**dark-mode-toggle**](https://github.com/GoogleChromeLabs/dark-mode-toggle) | GoogleChromeLabs | `Apache-2.0` | UI/UX & Design Systems | Web Component com Shadow DOM (`::part()`) e loader síncrono anti-FOUC | [dark-mode-toggle.md](docs/repos/dark-mode-toggle.md) |
| [**next-themes**](https://github.com/pacocoursey/next-themes) | Paco Coursey | `MIT` | UI/UX & Design Systems | Provider React/Next.js SSR anti-FOUC (`<ThemeScript>`), `nonce` CSP e sincronia entre abas | [next-themes.md](docs/repos/next-themes.md) |
| [**Strix**](https://github.com/usestrix/strix) | Strix | `Apache-2.0` | Segurança & Plataforma Full-Stack | Pentest multi-agente autônomo em Kali + Caido proxy + SARIF/STRIDE | [strix.md](docs/repos/strix.md) |
| [**Supabase**](https://github.com/supabase/supabase) | Supabase, Inc. | `Apache-2.0` | Segurança & Plataforma Full-Stack | Monorepo Studio (TanStack/Next), `SafeSqlFragment`, Envoy gateway e 23 skills | [supabase.md](docs/repos/supabase.md) |

---

## Comandos da CLI `atlas`

Todos os comandos aceitam `--json` (saída estruturada para scripts/agentes) e `--root <caminho>`:

| Comando | O que faz | Exemplo |
| --- | --- | --- |
| `list` | Lista repositórios (com filtro opcional `--category`) | `python3 -m atlas.cli list --category "UI/UX & Design Systems"` |
| `show <id>` | Exibe arquitetura, stack, segurança, autor e licença | `python3 -m atlas.cli show serena` |
| `search <query>` | Ranqueia repositórios e fichas via BM25 (`--limit N`) | `python3 -m atlas.cli search "BM25 design tokens" --limit 5 --json` |
| `matrix` | Tabela comparativa de padrões e controles | `python3 -m atlas.cli matrix --json` |
| `build-dashboard` | Gera `dashboard/index.html` (ou verifica drift com `--check`) | `python3 -m atlas.cli build-dashboard --check` |
| `build-credits` | Gera `CREDITS.md` (ou verifica drift com `--check`) | `python3 -m atlas.cli build-credits --check` |
| `verify` | Audita schema, atribuições HTTPS, links Markdown e ausência de segredos | `python3 -m atlas.cli verify --json` |

---

## Como Adicionar Novos Repositórios

O CI exige atribuição completa e zero *drift* entre catálogo, dashboard e créditos:

1. Crie a ficha em `docs/repos/<id>.md` com **Repositório oficial**, **Autor / Organização** e **Licença**.
2. Registre o item em [`catalog/repositories.json`](catalog/repositories.json) preenchendo todos os campos obrigatórios, incluindo `author`, `upstream_url` (`https://...`) e `license` (SPDX).
3. Regenere os artefatos e execute todas as validações:
   ```bash
   python3 -m atlas.cli build-dashboard
   python3 -m atlas.cli build-credits
   python3 -m atlas.cli verify --json
   python3 -m unittest discover -s tests -v
   ```

---

## Testes e CI

A suíte local e o workflow [`.github/workflows/ci.yml`](.github/workflows/ci.yml) validam quatro etapas:

```bash
python3 -m unittest discover -s tests -v
python3 -m atlas.cli build-dashboard --check
python3 -m atlas.cli build-credits --check
python3 -m atlas.cli verify --json
```

---

## Créditos e Licença

O **Learning Atlas** não redistribui o código-fonte dos projetos estudados; trata-se de um índice técnico e material de referência autoral.

- A licença MIT em [`LICENSE`](LICENSE) cobre o pacote [`atlas/`](atlas), os testes em [`tests/`](tests), o gerador do dashboard e os textos originais de síntese em português.
- Nomes, marcas, símbolos e arquiteturas analisadas pertencem aos respectivos autores e mantenedores sob suas licenças originais, listadas em [`CREDITS.md`](CREDITS.md).
