# Supabase

- **Repositório oficial:** [supabase/supabase](https://github.com/supabase/supabase)
- **Autor / Organização:** Supabase, Inc.
- **Licença:** `Apache-2.0`
- **Categoria:** Segurança & Plataforma Full-Stack
- **Playbooks relacionados:** [AppSec & Sandboxing](../playbooks/02-security-and-appsec.md) · [UI & Design Systems](../playbooks/04-ui-design-systems.md) · [Workflows, TDD & Evals](../playbooks/03-workflows-tdd-and-evals.md)

## 1. Visão Geral e Arquitetura

O monorepo `supabase` orquestra em escala industrial o dashboard `Studio` (migrado para TanStack Start + Vite + Nitro + React 19), sites institucionais/documentação/design system (Next.js 16 / Astro 7 / React Router 7), pacotes internos tipados, stack self-hosted em Docker + **Envoy** e **23 skills versionadas para agentes**.

Estrutura observada (`pnpm 12.21` + `Turborepo 2.11.10`, Node 26):
- `apps/`: `studio` (BFF/Dashboard), `docs`, `www` (proxy/zone router multi-zona em `lib/rewrites.js`), `design-system`, `ui-library`, `lite-studio`, `kb`, `learn`.
- `packages/`: `ui` (shadcn + Radix + Base UI), `ui-patterns` (subpath exports), `common`, `api-types` (OpenAPI), `pg-meta` (construtores SQL seguros), `shared-data`, `ai-commands`, `eslint-config-supabase`, `maybe-turbo`, `generator`.
- `blocks/vue/` e `e2e/` (`studio`, `docs`, `www`, `kb`, `shared` com `@axe-core/playwright`).
- `docker/`: Compose completo com `postgres:17.6`, `envoyproxy/envoy:v1.39.6` (gateway padrão L7 roteando `/auth/v1`, `/rest/v1`, `/graphql/v1`, `/realtime/v1`, `/storage/v1`, `/functions/v1`, `/pg`, `/`), `gotrue`, `postgrest`, `realtime`, `storage-api`, `edge-runtime`, `supavisor`, `logflare`/`vector`.
- `.agents/skills/` (23 skills espelhadas em `.claude/skills`), `.agents/hooks.json` e `.mcp.json` (`https://mcp.supabase.com/mcp`).

## 2. Tecnologias, Frameworks e Ferramentas

- **Monorepo & Qualidade:** `pnpm@12.21.0` (`catalog:`, `blockExoticSubdeps: true`, `minimumReleaseAge: 4320`), `turbo`, `typescript` (`~6.0.2` + `@typescript/native`), `oxfmt`, `oxlint` (`oxlint-config-supabase` nos apps web) + `eslint` (`lint:ratchet`), `knip` (código morto), `check-case-hazards.mjs`.
- **Frontend & BFF:** React `^19.2.6`, TanStack Start/Router/Query + Nitro + Vite 8, Next.js 16, Astro 7, Tailwind CSS v4, Valtio, Zod, `@supabase/supabase-js`.
- **IA, SQL & Testes:** Vercel `ai` SDK, `@modelcontextprotocol/sdk`, `braintrust` (evals), `libpg-query` (WASM parser SQL), Vitest (`node` / `jsdom` / `jsdom-platform`), MSW, Playwright + `@axe-core/playwright`.

## 3. Padrões de Projeto e Fluxo Operacional

1. **Contratos Tipados, Onboarding Agent-First & Detecção de Ciclos no Build:**
   - Frontend consome `apps/studio/data/fetchers.ts` via `createClient<paths>` (`openapi-fetch`) tipado por `packages/api-types`; a Home do projeto oferece experiência agent-first compartilhada por `packages/common/agent-setup-prompt.ts` (`AGENT_SETUP_COMMANDS`).
   - `packages/ui-patterns/src/CodeBlock/CodeBlock.tsx` importa linguagens do build ESM de `react-syntax-highlighter` para evitar quebra de interop CJS/ESM no Rolldown em produção; `apps/studio/vite.config.ts` injeta `assertNoChunkCycles()` (Tarjan) no `generateBundle` e o Studio proíbe novos *barrel files*.
2. **Paridade Platform vs. Self-Hosted Transparente:**
   - Em modo self-hosted (`IS_PLATFORM=false`), `API_URL` aponta para `/api` dentro do próprio servidor Nitro/TanStack Start do Studio (`apps/studio/lib/api/self-hosted/`), permitindo que a UI reutilize os mesmos hooks React Query.
3. **Governança Contínua para Humanos e Agentes:**
   - Hook `PostToolUse` executa `.agents/scripts/format_and_lint.sh`, enquanto `.claude/settings.json` bloqueia edição manual de arquivos gerados; `lint:ratchet` proíbe aumento de warnings acumulados.

## 4. Controles de Segurança

- **SQL Seguro por Branded Types (`packages/pg-meta/src/pg-format/index.ts`):** distingue `SafeSqlFragment`, `WriteSqlFragment` e `UntrustedSqlFragment` (exigindo promoção explícita via `acceptUntrustedSql()` em fluxos iniciados pelo usuário) além de parsing WASM `libpg-query`.
- **Middlewares & API Wrapper (`apps/studio/start.ts`, `apiWrapper.ts`):** `createApiHandlers` encapsula `withAuth` JWT, parsing JSON seguro (`400`) e HTTP `405 Allow`; `platformApiGuard` e `crossOriginGuard` protegem contra rotas indevidas e CSRF em self-hosted.
- **Gateway, Self-Hosted & Criptografia Interna:** Envoy impõe RBAC `DENY` por padrão para `/mcp`; `docker/update.sh`, `setup.sh` e `reset.sh` fixam SHA exato em snapshots completos, alertam sobre variáveis `.env` inválidas antes de atualizar e desligam *phone sign-up* por padrão, enquanto scripts de chaves (`generate-keys.sh`, `add-new-auth-keys.sh`, `rotate-new-api-keys.sh`) falham em modo não-interativo sem `--update-env`; o BFF encripta strings Postgres com `PG_META_CRYPTO_KEY` em `x-connection-encrypted`.
- **Cadeia de Suprimentos:** `minimumReleaseAge: 4320` (72h) + `blockExoticSubdeps: true` + `only-allow pnpm`.

## 5. Lições Reaproveitáveis

- Modelar segurança de SQL em nível de tipo (`SafeSqlFragment` vs `UntrustedSqlFragment`) impede que SQL oriundo de IA ou URL seja executado por engano.
- Usar `lint:ratchet`, `knip` e plugins de grafo no bundler (`assertNoChunkCycles`) evita degradação lenta de monorepos grandes.
