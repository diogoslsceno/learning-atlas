# Playbook 04 — UI Engineering, Design Systems & Visual Diffs

Consolidado das técnicas usadas pelos repositórios de interface e design para transformar decisões visuais subjetivas em sistemas determinísticos, acessíveis e verificáveis.

## 1. Tokenização Disciplinada e Acessibilidade Real

- **Restrições Numéricas e Gramática Fechada ([Unslop](../repos/unslop.md), [UI-UX-Pro-Max-Skill](../repos/ui-ux-pro-max-skill.md)):**
  - Grade espacial de **4px**, neutros coerentes (`Graphite` / `Warm` / `Ink`), máximo de **1 cor de acento** (>= 4.5:1) e curva de movimento padronizada (`cubic-bezier(0.22, 1, 0.36, 1)`).
  - Motor de raciocínio `reasoning_contract.py` avalia `Decision_Rules` contra listas fechadas (`ALLOWED_CONDITIONS`, `ACTION_PREFIXES`) sem `eval()`, gerando hierarquia **Master + Overrides** (`MASTER.md`, `pages/<page>.md`), tokens **W3C DTCG** (`tokens.json`) e `tokens.css`.
- **Acessibilidade e Internacionalização First-Class:**
  - Validação automatizada de contraste WCAG AA em `COLOR_CONTRAST_PAIRS` (4.5:1 texto, 3.0:1 anel de foco) em `validate_data.py`; auditoria Playwright + `@axe-core/playwright` em `Supabase`.
  - Suporte RTL (árabe e hebraico em `rtl.md`) e CJK sensível ao script (`cjk.md` no `Unslop`; aliases de chinês tradicional no `UI-UX-Pro-Max-Skill`) com `<bdi>`, `Intl.NumberFormat`, `dir="auto"`, `unicode-bidi: isolate`, propriedades CSS lógicas e respeito a `prefers-reduced-motion: reduce`.

## 2. Separação Estrita Dados vs. Apresentação em Boards Visuais

- **Templates Imutáveis Dirigidos por JSON ([Mobbin Skills](../repos/skills.md), [Ponytail](../repos/ponytail.md)):**
  - Em `board.html`, `variations.html` e `reference-board.html`, os agentes modificam **apenas** `<script type="application/json" id="board-data">` (*"a run writes data, not CSS"*), enquanto layout (`subgrid`, chrome iOS em `chrome/ios.css`) e lógica de posicionamento permanecem congelados.
  - `hooks/band/board.ts` gera dashboards HTML/CSS/SVG autocontidos sem dependências externas ou backend.

## 3. Auditoria Multi-Passe e Provas Visuais Portáteis

- **Auditorias Enumeradas ([Unslop](../repos/unslop.md)):**
  - Execução rigorosa dos **9 passes** (*Spacing, Color, Icons, Copy, Type, Layout, Details, Visuals, Motion*) e renderização de vídeo comparativo 60fps (`unslop-story.mp4` via `ffmpeg`).
- **Evidência Visual Autocontida ([Mobbin Skills](../repos/skills.md), [Unslop](../repos/unslop.md)):**
  - `embed-images.py` injeta imagens locais como `data:` URIs dentro do JSON com atomicidade e escape `</` -> `<\/`; `snapshot.mjs` produz capturas HTML autocontidas removendo scripts ativos.
- **Design System Vivo em Monorepo ([Supabase](../repos/supabase.md)):**
  - Separação limpa entre primitivos nominais (`packages/ui` com shadcn/Radix/Base UI), padrões compostos com *subpath exports* para tree-shaking (`packages/ui-patterns`) e registry/demos dedicados (`apps/design-system`, `apps/ui-library`).

## 4. Produção de Tema Escuro, Anti-FOUC e CSP

| Abordagem | Caso de Uso | Exemplo Observado |
| --- | --- | --- |
| **React/Next.js SSR (`ThemeScript` + `ThemeProvider`)** | Apps SSR/SSG exigindo zero flash (FOUC), multi-tema, `style.colorScheme`, `nonce` CSP e sincronia entre abas (`storage`) | [next-themes](../repos/next-themes.md) |
| **Web Component + Media Queries (`<dark-mode-toggle>`)** | Sites framework-free com Shadow DOM (`::part()`), loader síncrono (`dark-mode-toggle-stylesheets-loader.js`) e `prefers-color-scheme` | [dark-mode-toggle](../repos/dark-mode-toggle.md) |
| **Overlay `mix-blend-mode: difference`** | Páginas legadas sem design tokens prévios, usando `isolation: isolate` em imagens e `.darkmode-ignore` | [Darkmode.js](../repos/darkmode-js.md) |

- **Invariantes para Tema Escuro em Produção:**
  - Aplicar preferência salva antes da primeira pintura (`ThemeScript` ou loader síncrono) para evitar flash claro/escuro em SSR ou carregamento inicial.
  - Propagar `color-scheme` (`light`/`dark`) para alinhar scrollbars e inputs nativos, envolver `localStorage` em `try/catch` (cookies bloqueados) e suprimir transições parciais durante a troca (`disableTransitionOnChange` com reflow via `getComputedStyle`).
  - Evitar `innerHTML` em rótulos dinâmicos (preferir `textContent` como em `dark-mode-toggle`) e propagar `nonce` em `<script>`/`<style>` quando houver Content Security Policy estrita.
