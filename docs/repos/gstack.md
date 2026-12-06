# Gstack

- **Origem estudada:** `learning/gstack` (v`1.109.0`)
- **Categoria:** Workflows, SDD & Meta-Skills
- **Playbooks relacionados:** [Workflows, TDD & Evals](../playbooks/03-workflows-tdd-and-evals.md) · [AppSec & Sandboxing](../playbooks/02-security-and-appsec.md)

## 1. Visão Geral e Arquitetura

O `Gstack` é uma suíte de engenharia multi-agente e navegador daemon para IA rodando em **Bun (`>=1.4.2`)**, reunindo **mais de 60 skills** geradas a partir de templates únicos para **13 hosts**, orquestração executiva (`Autoplan` + `Review Army`) e proteção ativa contra prompt injection via ONNX.

Estrutura principal observada:
- `SKILL.md.tmpl` e `sections/*.md.tmpl`: fonte modular das mais de 60 skills.
- `scripts/gen-skill-docs.ts` e `scripts/skill-check.ts`: compilador de skills para hosts e verificador de drift em CI.
- `hosts/define-host.ts`: definição declarativa dos **13 hosts** suportados.
- `browse/src/server.ts`: servidor daemon do navegador de IA (`$B` com Playwright / Aside).
- `docs/context-bill.md` e `preamble-hoist.ts`: orçamento explícito de tokens no prompt inicial.
- `bin/gstack-doctor`, `bin/gstack-repo-trap-scan.ts`, `lib/repo-trap-scan.ts` e `lib/repo-trap/*`: scanner estático preventivo para repositórios não confiáveis.
- `bin/gstack-decision-log`, `lib/gstack-decision-repo.ts` e `lib/gstack-decision-repo-guard.ts`: log de decisões versionado sem conflitos de merge.

## 2. Tecnologias, Frameworks e Ferramentas

- **Runtime & Linguagem:** **Bun (`>=1.4.2`)** e TypeScript.
- **Automação Web:** **Playwright** encapsulado no daemon `$B` com árvore de acessibilidade `ariaSnapshot()`.
- **Segurança & ML Local:** runtime **ONNX** em sidecar dedicado (`security-sidecar-entry.ts`).

## 3. Padrões de Projeto e Fluxo Operacional

1. **Compilação de Skills e Controle de Orçamento de Contexto:**
   - Em vez de duplicar Markdown manualmente entre plataformas, `gen-skill-docs.ts` gera artefatos por host (`hosts/define-host.ts`) e `skill-check.ts` garante sincronia.
   - A distribuição é segmentada em **Core-10** + packs opt-in, utilizando `preamble-hoist.ts` e o controle de custo documentado em `docs/context-bill.md`.
2. **Daemon `$B` com Referências Compactas (`@e1`/`@c1`):**
   - Mantém sessão persistente de navegador via locks PID com `linkSync` e expõe elementos interativos pelo `ariaSnapshot()` usando identificadores curtos (`@e1`, `@c1`), economizando milhares de tokens por interação.
3. **Máquina de Estados `Autoplan`, Gates de Precisão e Decision Log:**
   - Pipeline sequencial `CEO -> Design -> DX -> Eng`, reforçado pelo `Review Army`, `Evidence-Backed Blocker Gate` (`gstack-review-precision`), `Outside Voice`, skills opt-in (`/ci-audit`, `/port`) e suíte de evals em **3 níveis** com benchmarks publicados em `docs/context-bill.md`.
   - O modo commitado em repositório (`.gstack/decisions.jsonl`) utiliza `gstack-jsonl-merge` sem conflitos entre branches paralelas e append seguro em `lib/jsonl-store.ts` (`O_APPEND` verificando newline final).

## 4. Controles de Segurança

- **Scanner Estático Anti-Armadilhas (`gstack-doctor --scan-repo`):** inspeciona repositórios sem executar código contra hooks/configs Git maliciosos, tasks automáticas do VS Code, comandos/mounts sensíveis de Dev Containers, configs locais de MCP/Claude/Codex e spoofing por Unicode invisível/bidi (`lib/repo-trap/`).
- **Isolamento de Listeners e Sidecar ONNX:** `browse/src/server.ts` separa dois listeners TCP distintos e acopla um sidecar ONNX (`security-sidecar-entry.ts`) para classificar conteúdo potencialmente malicioso/prompt injection.
- **Integridade de Egresso & Higienização:** recibos de egresso encadeados por hash em `egress-receipt.ts`, guarda `--check-append-only` para histórico de decisões e remoção de pares substitutos inválidos com `stripLoneSurrogates`.
- **Execução Limpa do Runtime:** subprocessos Bun são isolados via flags `--no-env-file --config=/dev/null`.

## 5. Lições Reaproveitáveis

- Compilar skills de templates para múltiplos hosts (`SKILL.md.tmpl` -> `gen-skill-docs.ts` + `skill-check.ts`) evita divergência silenciosa.
- Mapear DOM via `ariaSnapshot()` com refs curtas (`@e1`) é ordens de magnitude mais confiável e barato para agentes do que HTML bruto.
