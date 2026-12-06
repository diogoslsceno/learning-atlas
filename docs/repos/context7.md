# Context7

- **Origem estudada:** `learning/context7` (`packages/mcp` v`4.9.6`)
- **Categoria:** Agentes, MCP & CLI Toolkits
- **Playbooks relacionados:** [Agent UX & MCP](../playbooks/01-agent-ux-and-mcp.md) · [AppSec & Sandboxing](../playbooks/02-security-and-appsec.md)

## 1. Visão Geral e Arquitetura

O `Context7` (`@upstash/context7`) é uma plataforma de entrega de documentação atualizada e versionada diretamente para LLMs e editores agênticos, com forte foco em servidor MCP stateless, SDKs e hardening de entrada/saída.

Estrutura do workspace `pnpm`:
- `packages/mcp/`: servidor MCP HTTP sobre Express (`McpServer` stateless com `AsyncLocalStorage`).
- `packages/cli/`: instalador e gerenciador CLI de configurações para clientes agênticos.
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
3. **Visibilidade Explícita, Telemetria de Skills & Experimentos A/B:**
   - Ferramentas diferenciam quem vê cada dado via `visibility: ["app"] | ["model"]`; `skills.ts` mantém cache LRU indexado por SHA-256 e `team-skills-usage.ts` contabiliza carregamento ao ler `SKILL.md`.
   - `instructions-experiment.ts` e `server-instructions.ts` permitem testar variações diretivas nas instruções MCP e descrições de ferramentas (*when to call*).
4. **Resiliência HTTP:**
   - `HttpClient` compõe múltiplos `AbortSignal` para timeouts/cancelamentos e aplica retentativas apenas em operações idempotentes.

## 4. Controles de Segurança

- **Mitigação de Prompt Injection Indireta:** conteúdos externos são encapsulados entre marcadores imprevisíveis `<untrusted-data-${randomUUID()}>` após remoção de sequências de escape de terminal via `stripVTControlCharacters`.
- **Criptografia Autenticada & OAuth Multi-Emissor:** asserções MCP são seladas com `aes-256-gcm` (`sealMcpAssertion`), e tokens passam por verificação JWT/JWKS multi-emissor via `jose` com suporte a **RFC 9728**.
- **Higiene de Cadeia de Suprimentos:** workspace exige janela de maturação mínima de pacotes (`minimumReleaseAge: 10080`, equivalente a 7 dias).

## 5. Lições Reaproveitáveis

- Nunca confiar cegamente em documentação ou código recuperado de terceiros: limpar sequências VT e envolver em delimitadores com nonce (`randomUUID()`) reduz sequestro de instruções.
- Usar `jsonc-parser` ao editar arquivos de configuração de editores preserva comentários e formatação do usuário.
