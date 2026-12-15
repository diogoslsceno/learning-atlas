# Darkmode.js

- **Repositório oficial:** [sandoche/Darkmode.js](https://github.com/sandoche/Darkmode.js) (v`1.5.8`)
- **Autor / Organização:** Sandoche Adittane
- **Licença:** `MIT`
- **Playbooks relacionados:** [UI & Design Systems](../playbooks/04-ui-design-systems.md)

## 1. Visão Geral e Arquitetura

O `Darkmode.js` é uma biblioteca minimalista *drop-in* que adiciona modo escuro a páginas web existentes sem exigir reescrita de folhas de estilo ou sistema prévio de design tokens.

Estrutura observada:
- `src/darkmode.js`: classe principal `Darkmode` com guarda SSR (`IS_BROWSER = typeof window !== 'undefined'`), criação de DOM, persistência e método `addStyle(css)`.
- `src/index.js`: ponto de entrada que exporta `Darkmode` e expõe `window.Darkmode` no navegador.
- `lib/darkmode-js.js` e `lib/darkmode-js.min.js`: artefatos gerados pelo `webpack.config.js`.
- `test/index.spec.js`: suíte Mocha + Chai + JSDOM.

## 2. Tecnologias, Frameworks e Ferramentas

- **Linguagem & Runtime:** JavaScript ES6+ sem dependências de produção (`dependencies` vazio no `package.json`).
- **CSS & Renderização:** `mix-blend-mode: difference` combinado com `isolation: isolate` e injeção de CSS via URI `data:text/css;charset=UTF-8,...`.
- **Build & Testes:** Webpack 4, Babel 7, Mocha, Chai, `chai-dom` e `jsdom`.

## 3. Padrões de Projeto e Fluxo Operacional

1. **Inversão Visual por Camada Blend (`.darkmode-layer`):**
   - Injeta três elementos no início do `document.body`: `.darkmode-background`, `.darkmode-layer` (`mix-blend-mode: difference`) e o botão `.darkmode-toggle`.
   - Ao ativar, expande o círculo via `transform: scale(100)` e fixa `darkmode--activated` no `body`.
2. **Escape Hatch para Mídia (`isolation: isolate`):**
   - Aplica `isolation: isolate` em `img` e `.darkmode-ignore` para impedir que fotografias, logotipos e ilustrações tenham suas cores invertidas pelo blend mode.
3. **Resolução Inicial e Persistência:**
   - Respeita `window.localStorage.getItem('darkmode')` quando `saveInCookies` (nome histórico da opção para `localStorage`) está habilitado; caso nunca tenha sido alterado manualmente, segue `window.matchMedia('(prefers-color-scheme: dark)')` via `autoMatchOsTheme`.
4. **Acessibilidade Básica do Widget:**
   - `showWidget()` configura `aria-label`, `aria-checked` e `role="checkbox"` no botão flutuante; também permite operar de forma programática via `new Darkmode().toggle()` mantendo o botão oculto (`.darkmode-toggle--inactive`).

## 4. Controles e Cuidados de Segurança

- **Risco de XSS em `options.label`:** `src/darkmode.js` atribui `button.innerHTML = options.label` diretamente, exigindo que o rótulo venha apenas de HTML estático/confiável (nunca entrada de usuário).
- **Interpolação CSS em `data:` URI:** propriedades como `mixColor`, `backgroundColor`, `buttonColorDark` e `right`/`bottom` são interpoladas no template CSS passado para `encodeURIComponent(css)` em `addStyle(css)`, devendo aceitar apenas valores confiáveis.

## 5. Lições Reaproveitáveis

- Útil como referência de *fallback* rápido para sites legados sem tokens CSS, mas inadequado quando se precisa de controle preciso de contraste WCAG AA, CSP estrita (`data:` stylesheets) ou design system dedicado (onde `dark-mode-toggle` e `next-themes` são superiores).
