# Spec-Kit

- **Repositório oficial:** [github/spec-kit](https://github.com/github/spec-kit)
- **Autor / Organização:** GitHub, Inc.
- **Licença:** `MIT`
- **Categoria:** Workflows, SDD & Meta-Skills
- **Playbooks relacionados:** [Workflows, TDD & Evals](../playbooks/03-workflows-tdd-and-evals.md) · [AppSec & Sandboxing](../playbooks/02-security-and-appsec.md) · [Agent UX & MCP](../playbooks/01-agent-ux-and-mcp.md)

## 1. Visão Geral e Arquitetura

O `Spec-Kit` (`specify-cli` v`1.5.2.dev0`, após release `1.5.1`) é a plataforma oficial de **Spec-Driven Development (SDD)** da GitHub, combinando uma CLI Python altamente modular, servidor MCP local, 43 integrações nativas de agentes e um motor de workflows multi-etapas com linguagem de expressões própria.

Estrutura observada:
- `src/specify_cli/`: núcleo da CLI (`__init__.py` com `app = typer.Typer(...)`, `command_init.py`, `file_helper.py`, `shared_infra.py`, `catalogs.py`), `integrations/` (**43 integrações**), `extensions/`, `presets/` (`PresetResolver`), `bundles/`, `workflows/` (motor + **14 step types** + `expressions/` com **Lark** + `overlay/`), `mcp_server/` (`create_server()`, `run_stdio_server()`), `authentication/` (`AUTH_REGISTRY`), `artifacts/` e `events/`.
- `templates/` e `templates/commands/`: 9 comandos agnósticos (`constitution`, `specify`, `clarify`, `plan`, `tasks`, `checklist`, `analyze`, `implement`, `converge`).
- `scripts/{bash,powershell,python}/`: paridade tripla entre Bash 3.2 (macOS), PowerShell 7 (`pwsh`, depreciando Windows PowerShell 5.1) e Python, preservando prioridade de registry layer no Windows e suporte `uvx` em caches realocados.
- `design/`: arquitetura normativa (`shared.md`, `cli.md`, `mcp.md`, `file-helper.md`, `catalogs.md`, etc.).
- `.specify/`: dogfooding do próprio Spec-Kit dentro do repositório (`constitution.md`).

## 2. Tecnologias, Frameworks e Ferramentas

- **Linguagem & Build:** Python `>=3.11`, **Hatchling** (embutindo `templates/`, `scripts/` e workflows em `specify_cli/core_pack/` para uso offline/air-gapped) e `uv`.
- **CLI & Protocolo:** `typer>=0.24.0`, `click>=8.2.1`, `rich`, `readchar`, `mcp>=2.2.0,<3.0.0` (`stdio`).
- **Dados & Gramática:** `pydantic>=2.13.0`, `pyyaml>=6.0`, `lark>=1.3.1` (parser LALR para `{{ ... }}`), `json5>=0.13.0`, `packaging>=23.0`, `pathspec>=0.12.0`.
- **Qualidade & Segurança CI:** `pytest` (+ `xdist`), `ruff` (`S602`, `S604`, `S605` bloqueando `shell=True`), `pip-audit==2.10.0`, `CodeQL`, `shellcheck`, `markdownlint-cli2` e **DocFX**.

## 3. Padrões de Projeto e Fluxo Operacional

1. **Arquitetura Hexagonal (`design/shared.md`):**
   - Camada de aplicação compartilhada (`_operation_<nome>.py`) totalmente separada dos adaptadores `command_*.py` (Typer) e `mcp_*.py` (MCP), sem usar `os.chdir()` global e com inventário MCP explícito (`available` / `unavailable` / `excluded`).
2. **Registries Explícitos & Stack de Camadas:**
   - `INTEGRATION_REGISTRY`, `STEP_REGISTRY` e `AUTH_REGISTRY` com chaves imutáveis (`BUILTIN_INTEGRATION_KEYS`, `BUILTIN_STEP_TYPES`).
   - `PresetResolver` aplica resolução determinística: `.specify/templates/overrides/` → `presets/` (`replace`/`append`/`prepend`/`wrap`) → `extensions/` → core `.specify/templates/`.
3. **Ciclo SDD Governado por Constituição:**
   - Fluxo estruturado: `constitution` → `specify` (teto de 3 `[NEEDS CLARIFICATION]`, registra `.specify/feature.json`) → `clarify` → `plan` (Constitution Check + `research.md` + `data-model.md`) → `checklist` → `tasks` (`[P]` paralelizáveis) → `analyze` → `implement` → `converge` (estritamente *append-only* adicionando `## Phase N: Convergence`).
   - Motor de workflows (`WorkflowDefinition`) executa `gate`, `if_then`, `switch`, `while_loop`, `do_while`, `fan_out` thread-safe e `fan_in` com linguagem de expressão LALR em **Lark** (mantendo semântica booleana estrita sem coerção de strings numéricas em `expressions/operators.py` e ignorando blocos de comentários HTML em `markdown_sections.py`).

## 4. Controles de Segurança

- **`FileHelper` Anti-TOCTOU e Anti-Symlink (`file_helper.py` / `_file_handles.py`):** usa descritores `dir_fd` no POSIX e parent-relative handles no Windows para confinar operações de leitura/escrita; agora expõe `stat()`, `open_rewrite()` e `rewrite_descriptor()` com `_full_fsync` (`F_FULLFSYNC` no macOS) para reescrita segura por descritor já ancorado. Metadata crítica (`.specify/integration.json`, `init-options.json`) nega symlinks sempre.
- **Integridade & Rede (`_download_security.py`, `shared_infra.py`):** verificação SHA-256 com `hmac.compare_digest`, política HTTPS estrita inspecionando cada redirecionamento, lock exclusivo `_exclusive_project_lock` e trust explícito em `~/.specify/integration-trust.json`.
- **Execução Segura de Processos:** regras Ruff `S602`/`S604`/`S605` proíbem `shell=True` em todo o código Python.

## 5. Lições Reaproveitáveis

- Confinar manipulações de arquivo via `dir_fd` e manter manifestos de ownership (`whole`/`partial`/`shared`) previne sobrescrita acidental de customizações do usuário.
- Manter paridade testada em CI entre Bash 3.2, PowerShell 7 (`pwsh`) e Python garante portabilidade real em times mistos.
