# Strix

- **Repositório oficial:** [usestrix/strix](https://github.com/usestrix/strix)
- **Autor / Organização:** Strix
- **Licença:** `Apache-2.0`
- **Categoria:** Segurança & Plataforma Full-Stack
- **Playbooks relacionados:** [AppSec & Sandboxing](../playbooks/02-security-and-appsec.md) · [Workflows, TDD & Evals](../playbooks/03-workflows-tdd-and-evals.md)

## 1. Visão Geral e Arquitetura

O `Strix` (v`1.8.1`) é uma plataforma autônoma de pentest multi-agente executada dentro de containers Kali Linux isolados com proxy HTTP Caido integrado, combinando orquestração assíncrona em Python, TUI híbrida em Go (Bubble Tea) e visualizador SPA em React.

Estrutura observada:
- `strix/core/`: motor (`runner.py`, `execution.py`, `agents.py` com `AgentCoordinator` + `asyncio.Lock`, `action_approvals.py`, `action_approval_files.py`, `sessions.py`).
- `strix/agents/`: `factory.py` (`SandboxAgent`) e prompts Jinja2 (`system_prompt.jinja`, `scope.jinja`).
- `strix/runtime/`: `session_manager.py`, registry plugável `backends.py`, `docker_client.py`, `caido_bootstrap.py`.
- `strix/tools/` e `strix/skills/`: ferramentas registradas nos agentes (`proxy`, `mcp` com `failures.py`/`session.py`, `threat_model`, `coverage`, `reporting`, `output_store.py`) e **29 guias internos de vulnerabilidades** (`strix/skills/vulnerabilities/`), além de **9 skills externas** em `skills/`.
- `strix/report/`: persistência (`state.py`), deduplicação LLM (`dedupe.py`) e exportação `sarif.py`.
- `strix/interface/`: CLI, cloud (`strix cloud`), TUI Go (`tui/cmd/strix-tui`) e Viewer React (`viewer/frontend/`).
- `containers/`: imagem `kalilinux/kali-rolling:latest` pré-equipada (`caido-cli`, `nuclei`, `sqlmap`, `opengrep`, `gitleaks`, `trufflehog`, `trivy`, `agent-browser`, etc.).

## 2. Tecnologias, Frameworks e Ferramentas

- **Núcleo Python (`>=3.12`, Hatchling, `uv` com `exclude-newer = "5 days"`):** `openai-agents[litellm]`, `openai`, `litellm`, `pydantic`, `docker`, `caido-sdk-client`, `cvss` (CVSS 3.1), `reportlab`/`pypdf`, `cryptography`, `rich`.
- **Interfaces:** Go `1.24.0` (`bubbletea`, `lipgloss`), React 19 + Vite 6 + Tailwind CSS 4 + `@xyflow/react` + `@dagrejs/dagre`.
- **Qualidade Estática:** `mypy --strict`, `pyright` estrito (`reportImportCycles = true`), `ruff` (regras `S` Bandit, `PTH`, `DTZ`), `bandit` e 126 arquivos em `tests/`.

## 3. Padrões de Projeto e Fluxo Operacional

1. **Orquestração Hierárquica com Estado Persistido:**
   - `Root Agent` mantém modelo de ameaças, cobertura e mailbox assíncrona (`SQLiteSession` em `agents.db` + `agents.json` atômico permitindo `--resume`), delegando sub-tarefas com até 5 skills relevantes e esforço ajustado (`STRIX_EFFORT_LLMS`).
2. **Lifecycle Enforcement, Limpeza de Processos & Resiliência MCP:**
   - `_finish_tool_use_behavior` e `_run_until_lifecycle` impedem encerramento em texto livre, forçando chamada estruturada (`finish_scan`, `agent_finish`, `wait_for_agents`, `wait_for_user`), enquanto o runtime encerra processos filhos/sandbox ao finalizar sub-agentes (preservando processos quando um sub-agente interrompido é reativado) e propaga o ID do agente no ambiente do shell.
   - `strix/tools/mcp/failures.py` classifica falhas MCP em nível de conexão e HTTP registrando a causa raiz; `bound_and_store()` realiza *output spilling* para `/workspace/.strix-outputs/` e `maybe_compact()` preserva pares tool-call/tool-result ao compactar contexto; `render_system_prompt()` usa `<cache_point>` antes de `scope.jinja`.
3. **Verificação Empírica e Relatórios DevSecOps:**
   - `create_vulnerability_report` exige PoC, calcula CVSS 3.1, valida `http_exchange_ids` diretamente no Caido (`_verify_http_exchange_ids`), deduplica semanticamente (re-checagem concorrente sem lock bloqueante em `reporting/tool.py` + telemetria de latência em `dedupe.py`) e gera `findings.sarif` (**SARIF 2.1.0** com mapeamento **CWE → STRIDE**), retornando exit code `2` via `--fail-on`.

## 4. Controles de Segurança

- **`ActionApprovalGuard` (`action_approvals.py`, `action_approval_files.py`):** intercepta comandos sensíveis (`exec_command`, `write_stdin`, `repeat_request`, `call_mcp`, `apply_patch`) usando classificador + registry `test_objects`, tratando IDs fictícios de placeholder como seguros e limitando pré-leitura de arquivos (`stat -L`, teto de `64 KiB` por arquivo / `128 KiB` total) antes do juiz de aprovação.
- **Isolamento do Sandbox:** mounts de código `.git`/`.agents`/`.codex` protegidos em read-only, validação estrita de `_extra_file_rel_path()`, extração tar `--no-same-owner`, filtragem `secret_files.py` e CA dedicada em `/app/certs/ca.p12`.
- **Supply-Chain & Tipagem:** cooldown de dependências `exclude-newer = "5 days"` no `uv` somado a checagem dupla `mypy` + `pyright` strict + `bandit`.

## 5. Lições Reaproveitáveis

- Separar um classificador/guardião (`ActionApprovalGuard`) e um registro explícito de objetos de teste (`test_objects`) torna agentes ofensivos e ferramentas de automação muito mais seguros.
- Validar evidências referenciadas contra logs reais de proxy (`_verify_http_exchange_ids`) reduz falsos positivos alucinados em relatórios.
