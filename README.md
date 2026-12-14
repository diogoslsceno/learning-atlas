# Learning Atlas

Repositório técnico consolidado que compacta, indexa e operacionaliza o estudo de arquitetura, padrões de projeto, controles de segurança e UX para agentes de IA a partir de repositórios open source selecionados.

---

## O que este repositório entrega

1. **Catálogo estruturado (`catalog/repositories.json`)**: índice validado por schema e testes automatizados cobrindo os repositórios estudados, suas stacks, arquivos-chave, padrões arquiteturais, controles AppSec e metadados obrigatórios de atribuição (`author`, `upstream_url`, `license`).
2. **Fichas Técnicas Individuais (`docs/repos/*.md`)**: referência detalhada por projeto, baseada exclusivamente em caminhos, símbolos e fluxos observados nos repositórios originais.
3. **4 Playbooks Transversais (`docs/playbooks/*.md`)**:
   - [01 — Agent UX, Portabilidade Multi-Host & MCP](docs/playbooks/01-agent-ux-and-mcp.md)
   - [02 — AppSec, Sandboxing & Supply-Chain Hardening](docs/playbooks/02-security-and-appsec.md)
   - [03 — Workflows, TDD & Evals de Agentes](docs/playbooks/03-workflows-tdd-and-evals.md)
   - [04 — UI Engineering, Design Systems & Visual Diffs](docs/playbooks/04-ui-design-systems.md)
4. **CLI Agent-Native (`atlas/`)**: pacote Python 100% *stdlib-only* com busca lexical BM25, exportação `--json`, matriz de padrões, geração determinística de `CREDITS.md` e verificação de integridade.
5. **Dashboard HTML5 Offline (`dashboard/index.html`)**: painel interativo autocontido (sem dependências de CDN), com alternância de tema claro/escuro WCAG AA, filtro por categoria, busca instantânea, links para os repositórios oficiais e detecção de drift via `--check`.
6. **Créditos Consolidados ([`CREDITS.md`](CREDITS.md))**: tabela determinística com autores, licenças SPDX e URLs oficiais de todos os projetos analisados.

---

## Mapa dos Repositórios Estudados

| Repositório | Autor / Organização | Licença | Categoria | Foco Principal | Ficha |
| --- | --- | --- | --- | --- | --- |
| [**Understand-Anything**](https://github.com/Egonex-AI/Understand-Anything) | Egonex-AI | `MIT` | Agentes, MCP & CLI Toolkits | Grafos de conhecimento AST/Louvain + viewer local seguro | [understand-anything.md](docs/repos/understand-anything.md) |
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
| [**Strix**](https://github.com/usestrix/strix) | Strix | `Apache-2.0` | Segurança & Plataforma Full-Stack | Pentest multi-agente autônomo em Kali + Caido proxy + SARIF/STRIDE | [strix.md](docs/repos/strix.md) |
| [**Supabase**](https://github.com/supabase/supabase) | Supabase, Inc. | `Apache-2.0` | Segurança & Plataforma Full-Stack | Monorepo Studio (TanStack/Next), `SafeSqlFragment`, Envoy gateway e 23 skills | [supabase.md](docs/repos/supabase.md) |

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

# Gerar ou verificar drift do dashboard estático offline e de CREDITS.md
python3 -m atlas.cli build-dashboard
python3 -m atlas.cli build-dashboard --check
python3 -m atlas.cli build-credits
python3 -m atlas.cli build-credits --check

# Verificar integridade de catálogo, atribuições, documentos, links internos e ausência de segredos
python3 -m atlas.cli verify --json
```

---

## Como adicionar novos repositórios

Todo novo estudo adicionado ao catálogo passa por checagem obrigatória de atribuição no CI:

1. Crie a ficha técnica em `docs/repos/<id>.md` informando **Repositório oficial**, **Autor / Organização** e **Licença**.
2. Adicione a entrada correspondente em [`catalog/repositories.json`](catalog/repositories.json) preenchendo todos os campos obrigatórios, incluindo `author`, `upstream_url` (`https://...`) e `license` (identificador SPDX).
3. Regenere os artefatos derivados e valide:
   ```bash
   python3 -m atlas.cli build-dashboard
   python3 -m atlas.cli build-credits
   python3 -m atlas.cli verify --json
   python3 -m unittest discover -s tests -v
   ```

---

## Créditos, Atribuição e Escopo da Licença

O **Learning Atlas** não redistribui o código-fonte dos projetos estudados; trata-se de um catálogo técnico e material de referência autoral.

- A licença MIT em [`LICENSE`](LICENSE) cobre o pacote Python [`atlas/`](atlas), os testes em [`tests/`](tests), o gerador do dashboard e os textos originais de análise em português.
- Os projetos analisados, suas marcas, nomes de símbolos citados e arquiteturas originais pertencem aos seus respectivos autores e mantenedores, sob suas próprias licenças. A relação completa e atualizada de créditos está em [`CREDITS.md`](CREDITS.md).

---

## Testes e CI

Execute a suíte `unittest` completa com:

```bash
python3 -m unittest discover -s tests -v
```

O workflow de integração contínua em [`.github/workflows/ci.yml`](.github/workflows/ci.yml) executa em toda alteração a suíte de testes unitários, a checagem determinística do dashboard (`build-dashboard --check`) e a auditoria interna (`atlas.cli verify`).
