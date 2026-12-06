# Playbook 03 — Workflows, TDD & Evals de Agentes

Síntese das arquiteturas de orquestração, disciplina de testes (inclusive testes de prompts/skills) e pipelines de avaliação empírica encontrados no estudo.

## 1. Fluxos Estruturados e Spec-Driven Development (SDD)

- **Governança por Constituição & Fases ([Spec-Kit](../repos/spec-kit.md)):**
  - Separa *O QUÊ/POR QUÊ* (`spec.md` com no máximo 3 `[NEEDS CLARIFICATION]`) de *COMO* (`plan.md` validado pelo Constitution Check), decompõe em tarefas paralelizáveis (`tasks.md` `[P]`) e realiza iteração final estritamente *append-only* (`/speckit.converge`).
  - Motor `WorkflowDefinition` suporta `gate`, `if_then`, `switch`, `while_loop`, `do_while`, `fan_out` thread-safe e linguagem de expressão LALR em `Lark`.
- **Orquestração com Gates e Circuit Breaker ([Superpowers](../repos/superpowers.md), [Gstack](../repos/gstack.md)):**
  - `Superpowers` aplica `<HARD-GATE>` após brainstorming, persiste ledger resistente a compaction (`.superpowers/sdd/<plan>/progress.md`), executa revisão dupla (**Spec Compliance** + **Code Quality**) e dispara circuit breaker após 5 rodadas no `fix-loop.md`.
  - `Gstack` encadeia perspectivas (`Autoplan`: `CEO -> Design -> DX -> Eng`), `Review Army`, `Evidence-Backed Blocker Gate` e `Outside Voice`.

## 2. Disciplina de Testes, Depuração e Verificação

- **TDD Aplicado a Código e Prompts ([Superpowers](../repos/superpowers.md)):**
  - *Iron Law* de código: nenhum código de produção sem teste falhando primeiro (deletando código adiantado).
  - *Iron Law* de depuração: 4 fases obrigatórias centradas em causa raiz antes de qualquer patch; questionamento arquitetural após 3+ falhas.
  - `writing-skills`: usa cenários de pressão como fase **RED**, texto mínimo como **GREEN** e fechamento de brechas como **REFACTOR**.
- **Verificação Empírica de Artefatos & Paridade ([CLI-Anything](../repos/cli-anything.md), [Spec-Kit](../repos/spec-kit.md), [Strix](../repos/strix.md)):**
  - Inspecionar magic bytes reais (`PNG_MAGIC`, `%PDF-`) em exportações CLI; validar referências contra tráfego HTTP real no proxy Caido (`_verify_http_exchange_ids` no `Strix`); testar paridade funcional multi-shell (Bash 3.2, PowerShell 5.1, Python).
- **Prevenção de Regressão Estrutural em Escala ([Supabase](../repos/supabase.md), [Ponytail](../repos/ponytail.md)):**
  - Separar projetos Vitest por custo (`node` vs `jsdom` vs `jsdom-platform`), usar `lint:ratchet`, `knip` e checagem de ciclos de chunk via algoritmo de Tarjan (`assertNoChunkCycles()`).

## 3. Benchmarks e Avaliação Quantitativa (Evals)

| Dimensão Avaliada | Estratégia Observada | Repositório |
| --- | --- | --- |
| **Recuperação Lexical (IR)** | `NDCG@k`, `Precision@k`, `MRR` offline sobre bases curadas | [UI-UX-Pro-Max-Skill](../repos/ui-ux-pro-max-skill.md) (`relevance_metrics.py`) |
| **Qualidade & Simplicidade** | Juízes calibrados com `--selftest`, controle cold-cache e testes adversariais (SQLi/DoS/traversal) | [Ponytail](../repos/ponytail.md) (`benchmarks/agentic/`) |
| **Regressão de Skills & Prompts** | Evals em 3 níveis + detecção de drift em docs gerados | [Gstack](../repos/gstack.md) (`skill-check.ts`), [Superpowers](../repos/superpowers.md) |
| **Qualidade de Respostas LLM em Produção** | Pipeline com `braintrust` e parser AST SQL `libpg-query` | [Supabase](../repos/supabase.md) |
