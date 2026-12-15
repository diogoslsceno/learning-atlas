# Context7

- **Repositório oficial:** [upstash/context7](https://github.com/upstash/context7) (`packages/mcp` v`4.9.10`, `packages/cli` `ctx7` v`0.13.4`)
- **Autor / Organização:** Upstash, Inc.
- **Licença:** `MIT`
- **Categoria:** Agentes, MCP & CLI Toolkits
- **Playbooks relacionados:** [Agent UX & MCP](../playbooks/01-agent-ux-and-mcp.md) · [AppSec & Sandboxing](../playbooks/02-security-and-appsec.md)

## 1. Visão Geral e Arquitetura

O `Context7` (`@upstash/context7`) é uma plataforma de entrega de documentação atualizada e versionada diretamente para LLMs e editores agênticos, com forte foco em servidor MCP stateless, SDKs e hardening de entrada/saída.

Estrutura do workspace `pnpm`:
- `packages/mcp/`: servidor MCP HTTP sobre Express (`McpServer` stateless com `AsyncLocalStorage`).
- `packages/cli/`: instalador, leitor de documentação e comando experimental `ctx7 diff` para clientes agênticos.
- `packages/sdk/` e `packages/tools-ai-sdk/`: SDKs TypeScript e adaptadores para Vercel AI SDK.
- `packages/admin-mcp/`: MCP administrativo com proteções criptográficas adicionais.
- `packages/opencode/`, `packages/pi/` e plugins nativos: distribuição integrada para mais de **10 agentes**.

## 2. Tecnologias, Frameworks e Ferramentas

- **Runtime & HTTP:** TypeScript, Node.js, Express, `@modelcontextprotocol/sdk`, `AsyncLocalStorage`, `pnpm` workspaces (`catalog:`, `minimumReleaseAge: 10080`).
- **Validação & Patching:** `Zod` (`z.preprocess`) e `jsonc-parser` (alteração não-destrutiva de arquivos JSON/JSONC preservando comentários).
- **Segurança & Telemetria:** `jose` (JWT/JWKS), `node:crypto` (`aes-256-gcm`), **OpenTelemetry** e métricas **Prometheus**.

## 3. Padrões de Projeto e Fluxo Operacional

1. **Servidor MCP Stateless por Requisição:**
   - Instancia `McpServer` por requisição mantendo contexto isolado em `AsyncLocalStorage`, evitando vazamento de estado entre usuários concorrentes e usando `filterBatchSelfCancellations` no fluxo em lote.
2. **Coerção Defensiva de Argumentos LLM (`z.preprocess`):**
   - `aliasArgs`, `clampNumbers` e `queryAsPattern` absorvem variações comuns de chamadas de ferramentas feitas por diferentes modelos sem quebrar validação estrita.
3. **Visibilidade Explícita, Comparação de Versões, Telemetria & Experimentos A/B:**
   - Ferramentas diferenciam quem vê cada dado via `visibility: ["app"] | ["model"]`; `diff-code` (`DIFF_CODE_TOOL`) compara implementações entre versões e ativa automaticamente ferramentas de leitura de código, somando-se a 6 ferramentas experimentais opt-in de code intelligence/navigation (`packages/mcp/src/lib/code-navigation-tools.ts`, `code-navigation.ts`); `skills.ts` mantém cache LRU indexado por SHA-256 e `team-skills-usage.ts` contabiliza carregamento ao ler `SKILL.md`.
   - O cliente MCP propaga o identificador de conversa (`conversation ID`) à API Context7 (documentado na página de privacidade), enquanto `instructions-experiment.ts` e `server-instructions.ts` permitem testar variações diretivas (*when to call*).
4. **Resiliência HTTP e Orientações de Indexação:**
   - `HttpClient` compõe múltiplos `AbortSignal` para timeouts/cancelamentos e aplica retentativas apenas em operações idempotentes; durante indexações em andamento (HTTP 202), `indexingAnswer` informa limites concretos de espera (`Retry-After` / `retryMinutes`) para evitar chamadas prematuras contra a cota.

## 4. Controles de Segurança

- **Mitigação de Prompt Injection Indireta:** conteúdos externos são encapsulados entre marcadores imprevisíveis `<untrusted-data-${randomUUID()}>` após remoção de sequências de escape de terminal via `stripVTControlCharacters`.
- **Criptografia Autenticada & OAuth Multi-Emissor:** asserções MCP são seladas com `aes-256-gcm` (`sealMcpAssertion`), e tokens passam por verificação JWT/JWKS multi-emissor via `jose` com suporte a **RFC 9728**.
- **Higiene de Cadeia de Suprimentos:** workspace exige janela de maturação mínima de pacotes (`minimumReleaseAge: 10080`, equivalente a 7 dias), e os workflows `.github/workflows/release.yml` e `canary-release.yml` isolam `NPM_TOKEN` apenas na etapa de publicação — fora dos passos de instalação e build.

## 5. Lições Reaproveitáveis

- Nunca confiar cegamente em documentação ou código recuperado de terceiros: limpar sequências VT e envolver em delimitadores com nonce (`randomUUID()`) reduz sequestro de instruções.
- Usar `jsonc-parser` ao editar arquivos de configuração de editores preserva comentários e formatação do usuário.
