# Gstack

- **Repositório oficial:** [garrytan/gstack](https://github.com/garrytan/gstack) (v`1.111.7.0`)
- **Autor / Organização:** Garry Tan
- **Licença:** `MIT`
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
- `lib/branch-review-rounds.ts`, `lib/branch-review-starts.ts`, `lib/review-convergence.ts` e `bin/gstack-review-dispatch`: teto mecânico pré-PR de 2 rodadas, avaliador puro de convergência de revisão (com telemetria shadow fail-open) e retomada isolada de estágios sobre árvore exata.
- `crew/bin/gstack-ship-preadmit` e `crew/lib/ship-queue-preadmit.ts`: probe *read-only* de pré-admissão para detectar conflitos e drift de dependências em PRs na fila antes do merge.

## 2. Tecnologias, Frameworks e Ferramentas

- **Runtime & Linguagem:** **Bun (`>=1.4.2`)** e TypeScript.
- **Automação Web:** **Playwright** encapsulado no daemon `$B` com árvore de acessibilidade `ariaSnapshot()`.
- **Segurança & ML Local:** runtime **ONNX** em sidecar dedicado (`security-sidecar-entry.ts`).

## 3. Padrões de Projeto e Fluxo Operacional

1. **Compilação de Skills, Baixo Custo de Arranque e Orçamento de Contexto:**
   - Em vez de duplicar Markdown manualmente entre plataformas, `gen-skill-docs.ts` gera artefatos por host (`hosts/define-host.ts`) e `skill-check.ts` garante sincronia.
   - `bin/gstack-skill-start` reduz forks extras de subprocessos no arranque em Linux mesmo em checkouts shallow, mantendo distribuição **Core-10** + packs opt-in com `preamble-hoist.ts` e orçamento em `docs/context-bill.md`.
2. **Daemon `$B` com Referências Compactas (`@e1`/`@c1`):**
   - Mantém sessão persistente de navegador via locks PID com `linkSync` e expõe elementos interativos pelo `ariaSnapshot()` usando identificadores curtos (`@e1`, `@c1`), economizando milhares de tokens por interação; skills de browser/design usam APIs suportadas do Playwright (substituindo chamadas privadas CDP do Aside) e `$B text` lê o texto renderizado preservando quebras de linha.
3. **Máquina de Estados `Autoplan`, Estágios Desacoplados e Testing Stateful:**
   - Pipeline sequencial `CEO -> Design -> DX -> Eng`, reforçado pelo `Review Army`, estágios de revisão desacoplados por árvore exata (`gstack-review-dispatch stage-status` e `resume`), teto pré-PR de duas rodadas (`lib/branch-review-rounds.ts`), prompts leves dedicados para diffs de risco zero (`#5372`), auditorias documentais amplas limitadas a 1 passagem por ciclo (`gstack-docs-candidate broad-cap`) e orientação de testes baseados em modelo de referência e tempo virtual em skills de engenharia.
   - O modo commitado em repositório (`.gstack/decisions.jsonl`) utiliza `gstack-jsonl-merge` sem conflitos entre branches paralelas e append seguro em `lib/jsonl-store.ts` (`O_APPEND` verificando newline final).

## 4. Controles de Segurança

- **Scanner Estático Anti-Armadilhas (`gstack-doctor --scan-repo`):** inspeciona repositórios sem executar código contra hooks/configs Git maliciosos, tasks automáticas do VS Code, comandos/mounts sensíveis de Dev Containers, configs locais de MCP/Claude/Codex e spoofing por Unicode invisível/bidi (`lib/repo-trap/`).
- **Isolamento de Listeners e Sidecar ONNX:** `browse/src/server.ts` separa dois listeners TCP distintos e acopla um sidecar ONNX (`security-sidecar-entry.ts`) para classificar conteúdo potencialmente malicioso/prompt injection.
- **Integridade de Egresso, Classificação de Risco e Higienização:** recibos de egresso encadeados por hash em `egress-receipt.ts`, guarda `--check-append-only`, recusa fail-closed em recibos de ship com estágios incompletos ou obsoletos (`RECEIPT_REVIEW_INCOMPLETE`, `STAGE_RESUME_STALE_TREE`), escalonamento linear-time de diffs de risco (handlers HTTP, auth, criptografia, subprocessos, SQL, desserialização e credenciais) e `stripLoneSurrogates`.
- **Execução Limpa do Runtime:** subprocessos Bun são isolados via flags `--no-env-file --config=/dev/null`.

## 5. Lições Reaproveitáveis

- Compilar skills de templates para múltiplos hosts (`SKILL.md.tmpl` -> `gen-skill-docs.ts` + `skill-check.ts`) evita divergência silenciosa.
- Mapear DOM via `ariaSnapshot()` com refs curtas (`@e1`) é ordens de magnitude mais confiável e barato para agentes do que HTML bruto.
