# dark-mode-toggle

- **Repositório oficial:** [GoogleChromeLabs/dark-mode-toggle](https://github.com/GoogleChromeLabs/dark-mode-toggle) (v`0.18.0`)
- **Autor / Organização:** GoogleChromeLabs (Thomas Steiner)
- **Licença:** `Apache-2.0`
- **Playbooks relacionados:** [UI & Design Systems](../playbooks/04-ui-design-systems.md)

## 1. Visão Geral e Arquitetura

O `dark-mode-toggle` é um **Web Component** agnóstico de framework criado pelo GoogleChromeLabs que permite ao usuário alternar entre modo claro, escuro ou preferência do sistema (`prefers-color-scheme`) sem reescrever a arquitetura CSS baseada em media queries nativas.

Estrutura observada:
- `src/dark-mode-toggle.mjs`: definição da classe `DarkModeToggle extends HTMLElement` registrada como `<dark-mode-toggle>`.
- `src/dark-mode-toggle-stylesheets-loader.js`: script síncrono anti-FOUC que reescreve media queries e meta `color-scheme` antes da renderização inicial.
- `src/dark-mode-toggle.d.ts`: declarações TypeScript estendendo `HTMLElementTagNameMap` e `GlobalEventHandlersEventMap`.
- `src/template-contents.tpl`: markup HTML/CSS encapsulado no Shadow DOM.
- `demo/`: exemplos práticos incluindo `without-flashing.html`, `internal-stylesheets.html` e `dark-mode-toggle-playground.mjs`.

## 2. Tecnologias, Frameworks e Ferramentas

- **Padrões Web Nativos:** Custom Elements v1, Shadow DOM (`attachShadow({ mode: 'open' })`), CSS Shadow Parts (`::part()`), CSS Custom Properties (`--dark-mode-toggle-*`) e `matchMedia`.
- **Qualidade & Build:** ESLint (`eslint-config-google`), Stylelint (`stylelint-config-standard`), Prettier e Terser (`--mangle-props regex="^_"`).

## 3. Padrões de Projeto e Fluxo Operacional

1. **Alternância Não-Destrutiva de Stylesheets (`_updateMode`):**
   - Localiza `<link rel="stylesheet">` e `<style>` com `media*="prefers-color-scheme"` e alterna `link.media = 'all'` / `'not all'` junto de `link.disabled`, preservando a separação limpa entre `light.css`, `dark.css` e `common.css`.
2. **Loader Síncrono Anti-FOUC (`dark-mode-toggle-stylesheets-loader.js`):**
   - Lê `<template id="dark-mode-toggle-stylesheets">` (ou elemento equivalente) e a chave `localStorage.getItem('dark-mode-toggle')`, reescrevendo `(prefers-color-scheme: light|dark)` e `color-scheme` antes da primeira pintura para evitar flash branco/escuro.
3. **Três Modos de UI & Reflexão de Atributos:**
   - Suporta `appearance="toggle" | "switch" | "three-way"` (`light`, `system`, `dark`), refletindo propriedades JS/HTML via `installStringReflection` e `installBoolReflection`.
   - Emite `CustomEvent` com `bubbles: true, composed: true` (`colorschemechange` e `permanentcolorscheme`), permitindo múltiplos toggles sincronizados na mesma página.
4. **Customização via Shadow Parts & CSS Variables:**
   - Expõe `::part(form)`, `::part(lightLabel)`, `::part(darkLabel)`, `::part(toggleLabel)` e variáveis como `--dark-mode-toggle-icon-size` e `--dark-mode-toggle-active-mode-background-color`.

## 4. Controles de Segurança e Resiliência

- **Storage Defensivo:** todas as leituras/escritas em `localStorage` ficam dentro de `try/catch` para não quebrar a página quando cookies/armazenamento estão bloqueados pelo navegador.
- **Manipulação Segura de DOM e Validação:** textos configuráveis (`legend`, `light`, `dark`, `remember`) são aplicados com `textContent` (evitando `innerHTML`), e valores inválidos para `mode` ou `appearance` lançam `RangeError` explícito.

## 5. Lições Reaproveitáveis

- Separar folhas de estilo por `media="(prefers-color-scheme: ...)"` permite degradar graciosamente mesmo sem JavaScript e integrar um toggle persistente sem acoplamento a frameworks.
- Sempre envolver acessos a `localStorage` em `try/catch` em bibliotecas de tema executadas no cliente.
