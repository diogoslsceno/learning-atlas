# Ponytail

- **Repositório oficial:** [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail)
- **Autor / Organização:** DietrichGebert
- **Licença:** `MIT`
- **Categoria:** Workflows, SDD & Meta-Skills
- **Playbooks relacionados:** [Workflows, TDD & Evals](../playbooks/03-workflows-tdd-and-evals.md) · [AppSec & Sandboxing](../playbooks/02-security-and-appsec.md) · [Agent UX & MCP](../playbooks/01-agent-ux-and-mcp.md)

## 1. Visão Geral e Arquitetura

O `Ponytail` (v`5.4.0`) implementa a filosofia "lazy senior dev" — combater over-engineering, abstrações especulativas e verbosidade excessiva em agentes de código — por meio de um núcleo portátil com **zero dependências runtime no `package.json`** e suporte a **mais de 20 hosts**.

Estrutura observada:
- `skills/`: `ponytail/SKILL.md` (níveis `lite`, `full`, `ultra`), `ponytail-task-to-pr` (fluxo end-to-end da tarefa/issue/PR aberto até PR revisado), `ponytail-review`, `ponytail-audit`, `ponytail-debt` (coleta comentários `shortcut:`), `ponytail-gain` e `ponytail-help`, mais `AGENTS.md`.
- `hooks/`: runtime Node.js (`ponytail-config.js`, `ponytail-instructions.js`, `ponytail-runtime.js`, `ponytail-activate.js`, `ponytail-mode-tracker.js`, `ponytail-subagent.js`, `ponytail-map.js`, `ponytail-band-import.js`) e `hooks/band/` (`register.tsx`, `metrics.ts`, `board.ts`, `threads.js`, `navigation.mjs`, `rows.mjs`, `ledger.js`).
- Adaptadores nativos para Claude Code, Codex, Copilot, OpenCode/Kilo, Pi (`pi-extension/`), Hermes (`__init__.py`), Gemini/Qwen (`commands/*.toml`), Cursor (`.cursor/rules/ponytail.mdc`), Windsurf, Cline, Kiro e OpenClaw (`.openclaw/skills/`).
- `scripts/`: verificadores CI (`check-rule-copies.js`, `check-versions.js`, `cursor-hooks.js`, `build-openclaw-skills.js`).
- `benchmarks/`: suíte single-shot (Promptfoo) e agêntica multi-arquivo (`benchmarks/agentic/run.py`, `judge.py`, `tasks.py`, `complete.py`).

## 2. Tecnologias, Frameworks e Ferramentas

- **Core Runtime:** Node.js `v22+` (exclusivamente módulos nativos: `fs`, `path`, `os`, `crypto`, `child_process`, `vm`, `string_decoder`) com runner `node --test`.
- **Telemetria & UI Band:** TypeScript/TSX sobre SDK `claude-code` (`atom`, `read`, `update`) gerando página HTML/SVG/JS autocontida (`boardHtml`).
- **Benchmarks & Multi-Host:** Python 3.12 (`__init__.py` stdlib e `benchmarks/agentic/*.py`), Promptfoo e GitHub Actions com publicação npm via **OIDC Trusted Publishing** (`id-token: write`).

## 3. Padrões de Projeto e Fluxo Operacional

1. **Invariância Automatizada em CI (`check-rule-copies.js`, `check-versions.js`):**
   - Garante correspondência exata do corpo de `AGENTS.md` com 7 cópias de host (`.cursor`, `.windsurf`, `.clinerules`, `.agents`, `.qoder`, `.github`, `.kiro`) e consistência semver em 7 manifestos.
2. **Hooks Fail-Open Cross-Platform:**
   - Tratamento de `stdin` com `setTimeout(..., 1000)` *ref'd* contra deadlock do wrapper PowerShell no Windows, `fs.writeSync(1, text)` antes de `process.exit(0)` para evitar perda de pipe no macOS e remoção de UTF-8 BOM.
   - Orçamento estrito para mapa estrutural (`ponytail-map.js`: 3s timeout, 2000 chars); se falhar, segue sem bloquear o turno.
3. **Preservação Explícita de Prompt Cache e Estado Isolado:**
   - Injeta instruções em canais que mantêm prefixo cacheável (`sections.ponytail` no Pi, hook `context`/`compaction` no OpenCode V2, detecção de `api_content` no Hermes).
   - Isola estado por hash SHA-256 do caminho do projeto (`ponytail-modes/<sha256>`).
4. **Telemetria Local, Board por Thread & Benchmarks Adversariais:**
   - `ponytail-band-import.js` faz streaming de JSONLs >500 MB em chunks de 1 MB (`StringDecoder`), deduplica cópias de forks/worktrees em uma mesma sessão, serializa escritores concorrentes no ledger e agrupa atividade do Board por chat/runs relacionados na barra lateral (`threads.js`, `navigation.mjs`, `rows.mjs`).
   - `benchmarks/agentic/` mede over-engineering, corretude e segurança adversarial (SQLi, traversal, HMAC, rate-limit DoS).

## 4. Controles de Segurança

- **Anti-ReDoS com Sandbox VM:** regex de usuário em `PONYTAIL_SUBAGENT_MATCHER` roda dentro de `vm.runInNewContext('re.test(s)', ..., { timeout: 100 })` com fallback fail-open.
- **Anti-Command Injection & Escrita Atômica:** `isShellSafe` valida caminhos antes de interpolação; scripts copiados recebem escrita temporária + `chmod 0o644` + `renameSync`.
- **Anti-XSS, Privacidade de Webhook & Transporte Seguro:** `board.ts` escapa `<` como `\u003c` em JSON embutido e usa `textContent`; `webhookRequest` exige `https:` (liberando `http:` apenas em loopback) e mantém nomes de tarefas em webhooks estritamente *opt-in*.

## 5. Lições Reaproveitáveis

- Injetar contexto extra no meio do histórico quebra prefix caching e encarece cada turno; usar seções dedicadas ou hooks de sistema preserva cache e latência.
- Regras distribuídas para vários editores precisam de verificação automática em CI (`check-rule-copies.js`) para nunca ficarem defasadas.
