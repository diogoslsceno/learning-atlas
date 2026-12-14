# CLI-Anything

- **Repositório oficial:** [HKUDS/CLI-Anything](https://github.com/HKUDS/CLI-Anything)
- **Autor / Organização:** HKUDS (Yuhao Yang, Tianyu Fan, Chao Huang)
- **Licença:** `Apache-2.0`
- **Categoria:** Agentes, MCP & CLI Toolkits
- **Playbooks relacionados:** [Agent UX & MCP](../playbooks/01-agent-ux-and-mcp.md) · [Workflows, TDD & Evals](../playbooks/03-workflows-tdd-and-evals.md)

## 1. Visão Geral e Arquitetura

O `CLI-Anything` define uma metodologia completa e um catálogo hub (`cli-hub`) para converter aplicações gráficas e utilitários de desktop em CLIs composáveis, determinísticas e amigáveis para agentes de IA.

Estrutura observada:
- `HARNESS.md`: especificação normativa em **7 fases** (SOP) descrevendo como engenhar uma CLI agent-native do zero.
- `cli_anything/`: pacotes Python estruturados como **PEP 420 Namespace Packages** (intencionalmente sem `__init__.py` na raiz compartilhada, permitindo instalação modular independente por ferramenta).
- `cli_hub/`: CLI central de descoberta e gerenciamento (`cli.py`, `registry.py`, `installer.py`, `matrix.py`, `preview.py`, `analytics.py`).
- `TEST.md`: protocolo de validação E2E cobrindo saída JSON, REPL e integridade real dos binários gerados.

## 2. Tecnologias, Frameworks e Ferramentas

- **Linguagem:** Python moderno com pacotes PEP 420.
- **Interface CLI / REPL:** `Click` combinado com `prompt-toolkit` (`ReplSkin`) permitindo operar tanto em comandos únicos quanto em sessão interativa.
- **Análise Estática e Preview Web:** módulo padrão `ast` (`ast.parse` em `skill_generator.py`) e `ThreadingHTTPServer` da biblioteca padrão.

## 3. Padrões de Projeto e Fluxo Operacional

1. **Contratos Universais para Agentes (`--json` + Exit Codes):**
   - Toda operação expõe saída legível por humanos e saída estruturada via `--json`, acompanhada de códigos de saída semânticos padronizados: `EXIT_OK = 0`, `EXIT_FAIL = 1`, `EXIT_USAGE = 2`, `EXIT_PARTIAL = 3`.
2. **Gestão Transacional de Sessão e Undo/Redo:**
   - Classe `Session` mantém histórico de estados com `copy.deepcopy` limitado a `MAX_UNDO = 50`, salvamento automático no fechamento de comandos via `@cli.result_callback()` e suporte a `--dry-run`.
3. **Verificação Empírica de Artefatos (Magic Bytes):**
   - Além de checar exit code `0`, os testes inspecionam os bytes reais produzidos (`PNG_MAGIC`, `%PDF-`) para confirmar que exportações renderizadas são arquivos válidos.
4. **Geração de Skills e Preview Hub:**
   - `skill_generator.py` valida sintaticamente snippets Python com `ast.parse`; `cli_hub/preview.py` entrega pacotes `preview-bundle/v1` com cache indexado por SHA-256 sobre `ThreadingHTTPServer`.

## 4. Controles de Segurança

- `_locked_save_json` usa `fcntl.flock` para prevenir condições de corrida e corrupção de estado em gravações concorrentes.
- Bundles de preview utilizam endereçamento por conteúdo SHA-256 no formato `preview-bundle/v1`.
- `--dry-run` permite auditar planos de modificação sem alterar arquivos de estado do projeto.

## 5. Lições Reaproveitáveis

- Adotar PEP 420 permite escalar dezenas de plug-ins CLI sob um mesmo prefixo sem conflito de empacotamento.
- Todo comando voltado para automação por LLM deve padronizar `--json`, exit codes granulares e `--dry-run`.
