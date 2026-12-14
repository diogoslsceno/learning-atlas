# Mobbin Skills

- **Repositório oficial:** [mobbin/skills](https://github.com/mobbin/skills)
- **Autor / Organização:** Mobbin
- **Licença:** `MIT`
- **Categoria:** UI/UX & Design Systems
- **Playbooks relacionados:** [UI & Design Systems](../playbooks/04-ui-design-systems.md) · [Agent UX & MCP](../playbooks/01-agent-ux-and-mcp.md)

## 1. Visão Geral e Arquitetura

O repositório `mobbin/skills` (v`1.5.0` nos manifestos, `1.0.2` em `server.json`, licença MIT) fornece um conjunto enxuto de **4 skills** sem dependências externas nem backend local, conectando agentes diretamente ao servidor MCP remoto `https://api.mobbin.com/mcp` via **Streamable HTTP** e OAuth no navegador.

Estrutura observada:
- Manifestos multi-plataforma na raiz e pastas ocultas: `plugin.json`, `mcp.json`, `mcp_config.json`, `server.json` (MCP Registry schema `2025-12-11`), `gemini-extension.json`, `.antigravity-plugin/`, `.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `.devin-plugin/`, `.grok-plugin/`, `.kimi-plugin/`.
- `skills/best-practices/`: triagem, onboarding (`introduction.md`), templates literais de recusa/recorte (`reply-templates.md`) e tratamento de falhas MCP.
- `skills/plain-writing/`: filtro editorial anti-IA removendo jargões vazios mantendo fatos, caminhos e links.
- `skills/search/`: protocolo semântico para `search_screens`, `search_flows` e `search_sections`.
- `skills/redesign-screen/`: workflow de redesign em 8 etapas + `references/` (9 documentos) + `assets/` (`board.html`, `variations.html`, `reference-board.html`, `shell.html`, `chrome/ios.css`) + `scripts/embed-images.py`.

## 2. Tecnologias, Frameworks e Ferramentas

- **Protocolo Remoto:** **MCP sobre Streamable HTTP** (`https://api.mobbin.com/mcp`) com autenticação OAuth no navegador.
- **Templates Visuais:** HTML5 + CSS3 moderno (`grid-template-rows: subgrid`, CSS Custom Properties dark/light, `color-mix(in srgb, ...)`, CSS mask SVGs para iOS em `ios.css`) + Vanilla JS calculando callouts proporcionais (`%`) e recortes escalados (`fitCrop()`).
- **Script Auxiliar:** Python 3 **100% stdlib** (`base64`, `json`, `re`, `sys`, `pathlib.Path`) em `embed-images.py`.

## 3. Padrões de Projeto e Fluxo Operacional

1. **Progressive Disclosure por Tabela de Etapas:**
   - `skills/redesign-screen/SKILL.md` mapeia explicitamente qual documento de `references/` deve ser carregado integralmente em cada etapa, evitando poluição prematura da janela de contexto.
2. **Separação Estrita Data vs. Presentation (`#board-data`):**
   - Os templates visuais impõem a regra *"a run writes data, not CSS"*: o agente edita apenas o `<script type="application/json" id="board-data">`, preservando layout e scripts intactos.
3. **Rastreabilidade Baseada em Evidências & Modo Explore:**
   - Proíbe promessas sem prova ou heurísticas genéricas; distingue **precedente** ($\ge 2$ produtos), **exemplo** ($1$ produto) e opinião própria explícita, além de exigir seção `**Degraded.**` quando algo falha.
   - Modo Explore (`variations.md`) usa `shell.html` + `ios.css` e isola variações entre `<!-- region:start -->` e `<!-- region:end -->`.
4. **Roteamento, Triagem & Escrita Enxuta:**
   - `best-practices` faz triagem antes de buscar, diferencia erros recuperáveis de bloqueios de plano OAuth e protege contra pedidos amplos demais; `plain-writing` enxuga o relatório final em 120–150 palavras.

## 4. Controles de Segurança

- **Zero Credenciais Locais (`SECURITY.md`):** nenhum segredo armazenado no repositório ou servidor local; autenticação OAuth delegada ao navegador.
- **Prevenção de XSS em JSON Embutido (`embed-images.py`):** escapa `</` como `<\/` em `json.dumps(...)` evitando fechamento prematuro de `<script>` ao injetar imagens `data:` URI idempotentes; aborta antes de sobrescrever o HTML caso qualquer caminho local seja inválido.

## 5. Lições Reaproveitáveis

- Separar dados (`<script type="application/json">`) de apresentação fixa torna saídas visuais geradas por agentes consistentes e fáceis de automatizar.
- Definir regras explícitas de *Progressive Disclosure* por etapa reduz erros sem estourar tokens de entrada.
