# next-themes

- **Repositório oficial:** [pacocoursey/next-themes](https://github.com/pacocoursey/next-themes) (v`0.4.6`)
- **Autor / Organização:** Paco Coursey
- **Licença:** `MIT`
- **Playbooks relacionados:** [UI & Design Systems](../playbooks/04-ui-design-systems.md)

## 1. Visão Geral e Arquitetura

O `next-themes` é a implementação de referência para tema claro, escuro e multi-tema em aplicações React e Next.js (Pages e App Router), resolvendo hidratação SSR sem flash inicial (FOUC), sincronização entre abas e conformidade com Content Security Policy (CSP).

Estrutura observada (`pnpm` + `Turborepo`):
- `next-themes/src/index.tsx`: `ThemeProvider`, hook `useTheme`, componente `ThemeScript` e helper `disableAnimation`.
- `next-themes/src/script.ts`: função autocontida serializada para execução síncrona antes da hidratação React.
- `next-themes/src/types.ts`: contratos TypeScript (`ThemeProviderProps`, `UseThemeProps`, `Attribute`, `ScriptProps`).
- `next-themes/__tests__/index.test.tsx`: testes unitários em Vitest.
- `test/`: testes E2E em Playwright (`switch-theme.test.ts`, `forced-theme.test.ts`, `storage-event.test.ts`, `system-theme.test.ts`).
- `examples/`: exemplos para App Router (`with-app-dir`), Tailwind CSS e multi-tema.

## 2. Tecnologias, Frameworks e Ferramentas

- **Core:** TypeScript, React (`^16.8 || ^17 || ^18 || ^19`), diretiva `'use client'`, `tsup` (ESM/CJS/DTS).
- **Testes:** Vitest e Playwright.

## 3. Padrões de Projeto e Fluxo Operacional

1. **Execução Síncrona Pré-Hidratação (`<ThemeScript>`):**
   - `ThemeScript` (`React.memo`) serializa `(${script.toString()})(${scriptArgs})` em uma tag `<script suppressHydrationWarning>` que atualiza `document.documentElement` antes de o navegador pintar o primeiro frame.
   - Em SSR, evita incompatibilidade visual entre HTML renderizado no servidor e preferência salva no cliente (`localStorage` ou `prefers-color-scheme`).
2. **Mapeamento Flexível de Atributos e `color-scheme` Nativo:**
   - Suporta `attribute="class"`, qualquer `data-*` (ex.: `data-theme`, `data-mode`) ou arrays de atributos, além de dicionário `value` e `forcedTheme` por página.
   - Com `enableColorScheme = true`, define `document.documentElement.style.colorScheme` para que scrollbars, inputs e UI nativa do navegador acompanhem o tema ativo.
3. **Supressão Limpa de Transições (`disableTransitionOnChange`):**
   - `disableAnimation(nonce)` injeta temporariamente `transition: none !important`, aplica o tema, força recálculo de estilo via `window.getComputedStyle(document.body)` e remove o `<style>` no próximo tick (`setTimeout(..., 1)`), evitando transições parciais entre cores durante a troca.
4. **Sincronia entre Abas & Proteção de Provider:**
   - Escuta o evento `window.addEventListener('storage', ...)` para propagar mudanças entre abas abertas e ignora `ThemeProvider` aninhados duplicados repassando `children` diretamente.

## 4. Controles de Segurança

- **Suporte Completo a CSP (`nonce`):** aceita prop `nonce` aplicada tanto ao `<script>` inline em `ThemeScript` (passando `nonce={typeof window === 'undefined' ? nonce : ''}` para evitar exposição do nonce no DOM pós-hidratação) quanto ao `<style>` temporário de `disableAnimation`.
- **Resiliência de Storage & DOM:** `getTheme` e `saveToLS` isolam `localStorage` em `try/catch`; `disableAnimation` cria CSS via `document.createTextNode` em vez de `innerHTML`.

## 5. Lições Reaproveitáveis

- Para produção em React/Next.js, evitar FOUC exige um script bloqueante mínimo pré-hidratação (`ThemeScript`) alinhado ao mesmo contrato de `attribute` e `storageKey` do estado React.
- Configurar `style.colorScheme` e suportar `nonce` de CSP garante integração limpa com controles nativos do navegador e políticas estritas de segurança.
