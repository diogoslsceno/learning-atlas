# UI-UX-Pro-Max-Skill

- **Repositório oficial:** [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) (`cli` v`2.5.0`, plugin `.claude-plugin/plugin.json` v`2.15.0`)
- **Autor / Organização:** Next Level Builder
- **Licença:** `MIT`
- **Categoria:** UI/UX & Design Systems
- **Playbooks relacionados:** [UI & Design Systems](../playbooks/04-ui-design-systems.md) · [Workflows, TDD & Evals](../playbooks/03-workflows-tdd-and-evals.md)

## 1. Visão Geral e Arquitetura

O `ui-ux-pro-max-skill` combina uma base curada de inteligência visual (13 catálogos CSV + 23 CSVs de stacks), um motor de busca e raciocínio **BM25 pure-stdlib** em Python, uma CLI Node/TypeScript (`uipro`) para **26 plataformas**, galeria web em Next.js e um stack de auditoria em Playwright/MCP.

Estrutura observada:
- `src/ui-ux-pro-max/` *(Source of Truth)*:
  - `data/`: `styles.csv` (80 estilos), `colors.csv` (194 paletas), `products.csv` (194 categorias), `ui-reasoning.csv`, `typography.csv`, `google-fonts.csv` (1.934 fontes), `ux-guidelines.csv` (141 diretrizes), `icons.csv` (105 ícones validados contra Phosphor), `motion.csv` (20 presets GSAP), além de `data/stacks/*.csv` (23 stacks).
  - `scripts/`: `search.py`, `core.py`, `design_system.py`, `reasoning_contract.py`, `preview.py`, `validate_data.py`.
  - `templates/`: `base/{skill-content,quick-reference}.md` e `platforms/*.json` (26 arquivos).
- `cli/`: pacote npm `ui-ux-pro-max-cli` (binário `uipro`) + `cli/scripts/sync-assets.mjs` espelhando `src/` sem symlinks.
- `.claude/skills/`: orquestrador + 6 sub-skills (`ui-styling`, `design-system`, `brand`, `design`, `banner-design`, `slides`).
- `stack/` (Playwright, `design-audit.mjs` amostrando apenas elementos focalizáveis no cheque de `:focus-visible`, e MCPs Playwright/Chrome DevTools/shadcn).

## 2. Tecnologias, Frameworks e Ferramentas

- **Motor Python:** **100% biblioteca padrão** (`csv`, `math`, `difflib`, `unicodedata`, `tempfile`, `pathlib`, `hashlib`, `html`, `argparse`) — zero chamadas de rede ou dependências PyPI em runtime.
- **CLI & Empacotamento:** TypeScript `^5.7.2`, Node.js / Bun, `commander`, `chalk`, `ora`, `prompts`, testes E2E Playwright.
- **Qualidade & IR Metrics:** `validate_data.py`, `evaluate-relevance.py` e `relevance_metrics.py` (`NDCG@k`, `Precision@k`, `MRR`).

## 3. Padrões de Projeto e Fluxo Operacional

1. **Single Source of Truth Sincronizada por SHA-256 (`sync-assets.mjs`):**
   - Evita symlinks (incompatíveis com Windows Git); copia normalizando CRLF→LF (`toLF`) e bloqueia drift no CI com `--check`.
   - `resolveInstallPaths()` garante paridade exata entre `--dry-run` e instalação real; `SKILL.md` é gravado por último para permitir retry seguro.
2. **Gramática Fechada Determinística (`reasoning_contract.py`):**
   - `parse_decision_rules()` e `apply_decision_rules()` avaliam regras JSON contra conjuntos fechados (`ALLOWED_CONDITIONS`, `ACTION_PREFIXES = {"constraint", "style", "pattern", "mode"}`) sem `eval()`.
3. **Motor BM25 Multilíngue e Hierarquia *Master + Overrides*:**
   - Normaliza EN/AR/ZH/JA (incluindo aliases de chinês tradicional e tipografia CJK sensível ao script), garante pontuação correta com `--rtl` (sem falsos resultados vazios), detecta negações como `"without dark mode"` e exige `--persist` ou `--preview` explícito para flags de escrita de arquivos no modo `--design-system`.
   - `persist_design_system()` grava `design-system/<slug>/MASTER.md`, sobrescritas `pages/<page>.md`, tokens **W3C DTCG** (`tokens.json`), `tokens.css` e `preview.html` com suporte RTL (`--ui-direction`, `dir="auto"`, `unicode-bidi: isolate`) e `prefers-reduced-motion`.
4. **Validação Contínua de Dados, Ativos e Contraste (`validate_data.py`, `validate-asset.cjs`):**
   - Verifica alinhamento 1:1 de 194 categorias, pares de contraste WCAG AA em `COLOR_CONTRAST_PAIRS` (4.5:1 texto, 3.0:1 foco), ausência de ciclos em `Parent Style ID`, dimensões mínimas de ativos na skill `brand` (`validate-asset.cjs`) e proveniência de licenças/fontes.

## 4. Controles de Segurança

- **Persistência Atômica Concorrente (`design_system.py`):** `safe_slug()` limita identificadores a `[a-z0-9_-]`; `_write_persisted_file()` usa `NamedTemporaryFile` + `os.fsync()` + `os.replace()` ou `os.link()` exclusivo contra race conditions entre agentes paralelos.
- **Sanitização HTML/CSS & Execução Segura:** `preview.py` aplica `_text`, `_attr`, `_SAFE_HEX`, allowlist estrita em `_css_font()` (`[^\w \-]`) impedindo quebra de `</style>` com injeção de `<script>`, além de whitelist `_GOOGLE_FONTS_PREFIXES`; CLI usa `execFileSync` sem shell, preserva pastas de skills homônimas do usuário na desinstalação, detecta AutoClaw em `~/.openclaw-autoclaw` e aplica timeout de 15s via `AbortController`.

## 5. Lições Reaproveitáveis

- Medir buscadores locais de agentes com métricas clássicas de IR (`NDCG@k`, `MRR`) impede regressões de qualidade ao ampliar catálogos.
- Substituir regras ad-hoc em código por tabelas CSV + gramática fechada sem `eval()` torna o motor auditável e portável.
