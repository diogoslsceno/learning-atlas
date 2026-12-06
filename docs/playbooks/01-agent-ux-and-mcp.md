# Playbook 01 — Agent UX, Portabilidade Multi-Host & Servidores MCP

Este playbook sintetiza os padrões de engenharia para tornar CLIs, servidores MCP e plugins verdadeiramente ergonômicos, econômicos em contexto e portáveis entre diferentes agentes de IA.

## 1. Contratos Determinísticos de CLI e Ferramentas

- **Saída Estruturada & Códigos Semânticos ([CLI-Anything](../repos/cli-anything.md), [Spec-Kit](../repos/spec-kit.md)):**
  - Toda CLI operável por agentes deve suportar `--json` para machine-readability, modo `--dry-run` para pré-visualização segura de efeitos colaterais e códigos de saída previsíveis (`EXIT_OK = 0`, `EXIT_FAIL = 1`, `EXIT_USAGE = 2`, `EXIT_PARTIAL = 3` em `CLI-Anything`).
  - Separar a camada de domínio (`_operation_<nome>.py` no `Spec-Kit`) dos adaptadores de entrega (`command_*.py` e `mcp_*.py`) impede duplicação de lógica e elimina chamadas implícitas a `os.chdir()`.
- **Tolerância a Alucinações de Parâmetros ([Context7](../repos/context7.md), [Serena](../repos/serena.md)):**
  - `Context7` normaliza entradas heterogêneas de modelos via `z.preprocess` (`aliasArgs`, `clampNumbers`, `queryAsPattern`) e separa visibilidade (`visibility: ["app"] | ["model"]`).
  - `Serena` adapta definições FastMCP com `_sanitize_for_openai_tools` e controla buffers abertos no LSP com `LSPFileBuffer` + fila serializada `TaskExecutor`.

## 2. Arquitetura de Servidores MCP

| Abordagem | Caso de Uso | Exemplo Observado |
| --- | --- | --- |
| **MCP Stateless HTTP** | APIs compartilhadas e documentação remota escalável | [Context7](../repos/context7.md) (`McpServer` por request + `AsyncLocalStorage`), [Mobbin Skills](../repos/skills.md) (`Streamable HTTP` + OAuth) |
| **MCP Local via Stdio** | Acesso direto a workspace, LSP, AST e ferramentas CLI locais | [Serena](../repos/serena.md) (`FastMCP` + 40+ LSPs), [Spec-Kit](../repos/spec-kit.md) (`run_stdio_server()`), [Understand-Anything](../repos/understand-anything.md) |

## 3. Economia de Janela de Contexto e Preservação de Prompt Cache

- **Indexação e Edição Simbólica ([Understand-Anything](../repos/understand-anything.md), [Serena](../repos/serena.md), [Gstack](../repos/gstack.md)):**
  - Persistir grafo incremental em `.ua/` (`SKIP | PARTIAL | ARCHITECTURE | FULL`), operar por símbolos LSP (`Symbol`/`WorkspaceEdit`) ou usar `ariaSnapshot()` com refs `@e1`/`@c1` evita despejar arquivos ou HTML inteiros no prompt.
- **Limites Rígidos e Progressive Disclosure ([Superpowers](../repos/superpowers.md), [Mobbin Skills](../repos/skills.md), [Gstack](../repos/gstack.md)):**
  - Impor teto de `20.000` bytes em `SKILL.md` (`tests/skill-size/test-skill-size.sh` no `Superpowers`), passar artefatos grandes por arquivo em `.superpowers/sdd/<plan>/`, ou tabelar exatamente quando ler `references/` (`Mobbin Skills`) evita estouro e truncamento pós-compaction.
- **Prefix Caching ([Ponytail](../repos/ponytail.md), [Strix](../repos/strix.md)):**
  - Injetar instruções em seções dedicadas (`sections.ponytail` no Pi, hook `context`/`compaction` no OpenCode V2) ou manter skills estáticas antes de `<cache_point>` (`Strix`) preserva cache de prefixo entre turnos.

## 4. Portabilidade Multi-Host sem Divergência

- **Single Source of Truth + Geração/Verificação em CI ([Gstack](../repos/gstack.md), [Ponytail](../repos/ponytail.md), [UI-UX-Pro-Max-Skill](../repos/ui-ux-pro-max-skill.md)):**
  - Compilar templates (`gen-skill-docs.ts` + `skill-check.ts`), checar cópias equivalentes (`check-rule-copies.js` + `check-versions.js`) ou usar JSONs declarativos (`templates/platforms/*.json` para 26 hosts) evita manter instruções duplicadas manualmente.
- **Hooks Fail-Open Cross-Platform ([Superpowers](../repos/superpowers.md), [Ponytail](../repos/ponytail.md)):**
  - Wrappers poliglotas (`hooks/run-hook.cmd`), timeout `ref'd` em `stdin` contra travamento PowerShell/Windows, `fs.writeSync(1, ...)` síncrono no macOS e bootstrap zero-fork em `session-start` garantem que hooks nunca travem a sessão do usuário.
