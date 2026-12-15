# Serena

- **Repositório oficial:** [oraios/serena](https://github.com/oraios/serena) (v`2.1.1.dev0`)
- **Autor / Organização:** Oraios AI
- **Licença:** `GPL-3.0-or-later` (`SolidLSP`: `MIT`)
- **Categoria:** Agentes, MCP & CLI Toolkits
- **Playbooks relacionados:** [Agent UX & MCP](../playbooks/01-agent-ux-and-mcp.md) · [AppSec & Sandboxing](../playbooks/02-security-and-appsec.md)

## 1. Visão Geral e Arquitetura

O `Serena` equipa agentes de codificação com compreensão semântica e edição simbólica de código via **Language Server Protocol (LSP)** e **FastMCP**, evitando edições frágeis baseadas apenas em busca textual ou reescrita de arquivos inteiros.

Estrutura principal observada:
- `src/serena/`: servidor MCP, gerenciamento de projetos (`Project`, `ProjectServer`), `TaskExecutor` em fila de thread dedicada, `SerenaRepl`/facade (`s.lsp`, `s.edit`, `s.info`), `ExternalProjectContextManager` (`ext` com auto-registro quando há `project.yml`) e `serena-hooks`.
- `src/solidlsp/`: abstração unificada `SolidLanguageServer` comunicando-se via JSON-RPC 2.0 sobre `stdio` com **mais de 40 servidores LSP** de diferentes linguagens.
- `src/interprompt/`: infraestrutura de gerenciamento e composição de prompts.

## 2. Tecnologias, Frameworks e Ferramentas

- **Linguagem & Empacotamento:** Python `3.11–3.14` com `hatchling`, `uv` e automação de tarefas via `poethepoet`.
- **Protocolos:** `FastMCP` e **JSON-RPC 2.0** sobre `stdio` (`SolidLanguageServer`).
- **Qualidade:** `ruff`, `ty` (type checker), `pytest` e `syrupy` (snapshot testing).

## 3. Padrões de Projeto e Fluxo Operacional

1. **Edição Simbólica e Hierarquia de Tipos via LSP (`Symbol` / `CodeEditor` / `WorkspaceEdit`):**
   - Em vez de manipular linhas soltas, o agente localiza definições, referências e hierarquias de tipos (`FindTypeHierarchyTool` / `find_type_hierarchy`, com fallback de `FindImplementationsTool` para subtipos) pela árvore semântica do LSP e aplica alterações atômicas via `WorkspaceEdit`.
   - `FilenameMatcher.is_relevant_file` roteia scripts sem extensão pela linha *shebang* (com cache por path e `mtime`), tornando scripts executáveis visíveis ao índice de símbolos e ferramentas.
   - Caches de símbolos passam a ser gravados em disco com throttling máximo de 30s (e sempre no desligamento/reinício limpo, inclusive sob `sse` e `streamable-http`).
2. **Gerenciamento Seguro de Buffers (`LSPFileBuffer`) e Operação Headless:**
   - Controla arquivos abertos no servidor de linguagem por contagem de referências (`ref_count`), garantindo sincronização entre disco, editor e estado do LSP.
   - `start-mcp-server --headless` aplica overrides sem interface; modos `ext-full` e `ext-readonly` permitem acesso externo controlado no REPL, com contexto dedicado para OpenCode e `get_current_config` funcional mesmo sem projeto ativo.
3. **Execução Serializada e Fast-Path de Hooks:**
   - `TaskExecutor` enfileira operações para evitar conflitos de concorrência contra servidores LSP stateful.
   - `serena-hooks` mantém a lista `EDIT_CAPABLE_TOOL_NAMES` gerada por código para decidir em caminho rápido quando regras de projeto precisam ser aplicadas.
4. **Sanitização de Schemas OpenAI:**
   - `_sanitize_for_openai_tools` adapta definições de ferramentas FastMCP para compatibilidade estrita com clientes OpenAI.

## 4. Controles de Segurança

- **Fronteira de Confiança do Projeto:** `Project.is_trusted()` e `_is_symlink_escaping_project_trust_boundary()` impedem que links simbólicos escapem da raiz autorizada do repositório.
- **Desserialização Restrita e Sandboxing de Memórias:** caches persistidos usam `SafePickleLoader` com allowlist estrita de tipos permitidos em vez de `pickle.load` irrestrito; `MemoryManager` mantém contenção lexical estrita e evita criar diretórios vazios em leituras ou buscas falhas.
- **Autenticação em Tempo Constante:** `ProjectServer` valida credenciais com `secrets.compare_digest` mitigando ataques de temporização.

## 5. Lições Reaproveitáveis

- Integrar ferramentas de agente diretamente ao protocolo LSP elimina erros comuns de edição por substituição textual e economiza tokens.
- Sempre proteger caches em `pickle` com allowlists explícitas (`SafePickleLoader`) ou preferir formatos estruturados não-executáveis.
