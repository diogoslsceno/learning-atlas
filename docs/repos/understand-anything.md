# Understand-Anything

- **Repositório oficial:** [Egonex-AI/Understand-Anything](https://github.com/Egonex-AI/Understand-Anything) (v`2.9.9`)
- **Autor / Organização:** Egonex-AI (Yuxiang Lin / Infinite Universe, Inc.)
- **Licença:** `MIT`
- **Categoria:** Agentes, MCP & CLI Toolkits
- **Playbooks relacionados:** [Agent UX & MCP](../playbooks/01-agent-ux-and-mcp.md) · [AppSec & Sandboxing](../playbooks/02-security-and-appsec.md)

## 1. Visão Geral e Arquitetura

O `Understand-Anything` transforma repositórios complexos em grafos de conhecimento persistidos localmente (`.ua/`), combinando análise sintática multi-linguagem com visualização interativa e consumo direto via MCP.

Estrutura principal observada no monorepo `pnpm`:
- `understand-anything-plugin/`: plugin principal com orquestração de **12 agentes** especializados e **9 skills**.
- `packages/core/`: núcleo de parsing AST, agrupamento por comunidades e validação/reparo do grafo.
- `mcp/`: exposição do grafo de conhecimento via Model Context Protocol.
- `viewer/` e `dashboard/`: interface web de exploração local dos módulos e relacionamentos.
- `tree-sitter-dart-wasm` e `tree-sitter-swift-wasm`: gramáticas WebAssembly adicionais somadas ao `web-tree-sitter`.
- `homepage/`: site de documentação/apresentação do projeto.

## 2. Tecnologias, Frameworks e Ferramentas

- **Linguagem & Runtime:** TypeScript / JavaScript ESM sobre Node.js gerenciado com `pnpm`.
- **Parsing AST:** `web-tree-sitter` com extensões WASM para linguagens adicionais (Dart, Swift).
- **Validação de Schema:** `Zod` (`KnowledgeGraphSchema`).
- **Grafos e Busca:** `graphology-communities-louvain` (clusterização de comunidades), `Fuse.js` (busca fuzzy) e `cosineSimilarity` (similaridade vetorial/semântica).

## 3. Padrões de Projeto e Fluxo Operacional

1. **Validação e Auto-Reparo de Grafos (`Zod`) e Parsing Figma:**
   - Saídas de análise passam por `KnowledgeGraphSchema`, `validateGraph`, `sanitizeGraph`, `autoFixGraph` e mapeamentos `*Aliases` para corrigir inconsistências estruturais antes de persistir ou renderizar.
   - Em análises Figma (`parse-document.ts`), nós `GROUP` de topo passam a ser achatados de forma equivalente a `SECTION` para garantir visitação de telas aninhadas.
2. **Incrementalismo Orientado por SHA (`.ua/`):**
   - `prepare-incremental.mjs` e `classifyUpdate` avaliam fingerprints SHA das alterações no workspace e classificam o custo da atualização em quatro regimes: `SKIP`, `PARTIAL`, `ARCHITECTURE` ou `FULL`.
3. **Busca Híbrida e Agrupamento Estrutural:**
   - Comunidades arquiteturais são descobertas automaticamente via Louvain e indexadas para consulta rápida via Fuse.js + `cosineSimilarity`, evitando que o agente releia o repositório inteiro a cada tarefa.

## 4. Controles de Segurança

- **Superfície Local Isolada & Acessibilidade:** o servidor do `viewer/` realiza bind estrito em `127.0.0.1` e exige token de acesso efêmero (`ACCESS_TOKEN` gerado via `crypto.randomBytes(16)`); os presets de tema do `dashboard/` validam contraste de texto via testes automatizados (`themeContrast.test.ts`).
- **Sanitização e Limites de Leitura:** caminhos passam por `sanitiseFilePaths` para bloquear traversal, com teto explícito `MAX_SOURCE_FILE_BYTES = 1 MB` por arquivo fonte inspecionado.

## 5. Lições Reaproveitáveis

- Persistir metadados estruturais indexados por SHA reduz drasticamente o consumo de contexto de agentes recorrentes.
- Aplicações locais geradas para desenvolvedores precisam combinar bind em loopback (`127.0.0.1`), token criptográfico efêmero e sanitização estrita de caminhos.
