# Superpowers

- **Repositório oficial:** [obra/superpowers](https://github.com/obra/superpowers)
- **Autor / Organização:** Jesse Vincent (`@obra`)
- **Licença:** `MIT`
- **Categoria:** Workflows, SDD & Meta-Skills
- **Playbooks relacionados:** [Workflows, TDD & Evals](../playbooks/03-workflows-tdd-and-evals.md) · [Agent UX & MCP](../playbooks/01-agent-ux-and-mcp.md)

## 1. Visão Geral e Arquitetura

O `Superpowers` (v`7.1.0`, runtime **zero-dependency** por design em `AGENTS.md`) é um sistema multi-harness contendo **15 skills composáveis** que impõem disciplina estrita de engenharia — brainstorming adaptativo antes do código, planos em passos TDD, execução isolada por subagentes, debug por causa raiz e verificação empírica obrigatória.

Estrutura observada:
- `skills/`: 15 diretórios planos (`brainstorming`, `subagent-driven-development`, `executing-plans`, `test-driven-development`, `systematic-debugging`, `writing-plans`, `writing-skills`, `using-git-worktrees`, `finishing-a-development-branch`, `verification-before-completion`, `requesting-code-review`, `receiving-code-review`, `dispatching-parallel-agents`, `using-superpowers`, `diagnosing-superpowers`).
- `hooks/`: `hooks.json`, `hooks-cursor.json`, `run-hook.cmd` e `session-start`.
- Adaptadores por plataforma: `.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/`, `.devin-plugin/`, `.kimi-plugin/`, `.muse-plugin/`, `.hermes-plugin/__init__.py`, `.opencode/plugins/superpowers.js`, `.pi/extensions/superpowers.ts` e `gemini-extension.json`.
- `scripts/` e `tests/`: scripts de versionamento/lint (`bump-version.sh`, `lint-shell.sh`) e 20 suítes de testes.

## 2. Tecnologias, Frameworks e Ferramentas

- **Núcleo Runtime:** Node.js ESM (`"type": "module"` sem `dependencies` ou `devDependencies` na raiz) e CommonJS em `skills/brainstorming/scripts/server.cjs` (HTTP + WebSocket RFC 6455 implementado do zero com `crypto`, `http`, `fs`, `path`).
- **Multi-Plataforma:** wrapper poliglota Windows Batch + Bash (`hooks/run-hook.cmd`), Bash/AWK (`task-brief`), TypeScript (`.pi/extensions/superpowers.ts`) e Python stdlib (`.hermes-plugin/__init__.py`).
- **Qualidade & CI:** `shellcheck`, `shfmt`, `.version-bump.json` mantendo 12 manifestos sincronizados e `tests/skill-size/test-skill-size.sh`.

## 3. Padrões de Projeto e Fluxo Operacional

1. **Bootstrap Poliglota Zero-Fork e Multi-Harness:**
   - `hooks/run-hook.cmd` combina `: << 'CMDBLOCK'` para rodar em `cmd.exe` e Unix shell sem extensão `.sh`.
   - `hooks/session-start` evita subshells `$(...)`, `cat` e `dirname` para eliminar latência no Git Bash e contornar `PATH` vazio na inicialização.
   - Adaptadores traduzem nomes de ferramentas (`V1_MAPPING`/`V2_MAPPING`, `piToolMapping()`) e bloqueiam re-injeção em sessões filhas (`_childSessionCache` com limite `CHILD_SESSION_CACHE_MAX = 512`, `platform != "subagent"`).
2. **Resiliência a Context Compaction:**
   - `tests/skill-size/test-skill-size.sh` bloqueia qualquer `SKILL.md >= 20000` bytes.
   - `subagent-driven-development` grava briefs, relatórios, diffs (`review-package`) e ledger `progress.md` em `.superpowers/sdd/<plan-basename>/` em vez de inflar o prompt com texto.
3. **Ciclo de Vida com Brainstorming Adaptativo, Gates e Circuit Breaker:**
   - `brainstorming` aplica `<HARD-GATE>` e adaptação ao escopo: reduz perguntas redundantes quando o objetivo já está claro, permite aprovação direta em 1 mensagem para correções pequenas e usa visualização acessível por teclado.
   - `subagent-driven-development` executa duas revisões por tarefa (**Spec Compliance** e **Code Quality**) e após 5 rodadas no `fix-loop.md` aciona um *breaker* exigindo adjudicação registrada como `Ruling:` no ledger.
   - `test-driven-development` e `systematic-debugging` aplicam *Iron Laws* (deletar código escrito antes do teste; proibir correções sem causa raiz em 4 fases).
   - `writing-skills` aplica TDD à criação de prompts com cenários de pressão, enquanto `diagnosing-superpowers` audita e redige PII/segredos (`scrub.md` / `scrub-audit.md`).

## 4. Controles de Segurança

- **Visual Companion & Subshells:** `skills/brainstorming/scripts/server.cjs` protege conexões locais com chave secreta de sessão (`?key=` espelhada em cookie) contra DNS rebinding, suporta seleção por teclado/leitores de tela e exige valor explícito em flags como `--project-dir`.
- **Segurança de Worktrees, Specs & Shell:** `brainstorming` commita explicitamente apenas o arquivo de spec (preservando demais alterações em *staging*); `using-git-worktrees` valida commits locais e detecta `poetry.lock`/`pyproject.toml`; `finishing-a-development-branch` cria branch a partir de `main` e exige confirmação explícita antes de remover worktrees com arquivos não rastreados ou descarte (`discard`).

## 5. Lições Reaproveitáveis

- Limitar rigidamente o tamanho de skills (`< 20 KB`) com teste automático evita truncamento silencioso pós-compaction.
- Persistir estado de orquestração multi-agente em um ledger em disco (`progress.md`) permite retomar execuções longas com segurança.
