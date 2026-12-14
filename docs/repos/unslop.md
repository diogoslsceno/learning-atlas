# Unslop

- **Repositório oficial:** [heydamir/unslop](https://github.com/heydamir/unslop)
- **Autor / Organização:** Damir Sokolovsky (`@heydamir`)
- **Licença:** `CC-BY-4.0`
- **Categoria:** UI/UX & Design Systems
- **Playbooks relacionados:** [UI & Design Systems](../playbooks/04-ui-design-systems.md) · [AppSec & Sandboxing](../playbooks/02-security-and-appsec.md)

## 1. Visão Geral e Arquitetura

O `Unslop` (licença CC-BY-4.0) é uma skill especializada em auditoria e refatoração estética/funcional de interfaces web, estruturada para identificar e corrigir padrões genéricos de UI gerada por IA ("AI slop") em **9 passes sistemáticos**.

Estrutura observada:
- Sem `package.json` na raiz; distribuído como skill Node ESM (`.mjs`) compatível com `.claude-plugin/` e `skills/unslop/agents/openai.yaml`.
- `skills/unslop/SKILL.md`: fluxo completo dos 9 passes e critérios objetivos de aprovação.
- `skills/unslop/references/`: sete guias normativos (`signs.md`, `tokens.md`, `visuals.md`, `effects.md`, `rtl.md`, `cjk.md`, `refs.md`).
- `skills/unslop/scripts/`: scripts executáveis ESM (`snapshot.mjs`, `story.mjs`, `story-path.mjs`).

## 2. Tecnologias, Frameworks e Ferramentas

- **Automação & Browser:** Node.js ESM (`.mjs`) e **Playwright** para renderização e captura DOM.
- **Mídia & História Visual:** **ffmpeg** gerando vídeo comparativo de 60fps (`unslop-story.mp4`).
- **Tokens & CSS:** propriedades lógicas CSS (`margin-inline`, `padding-block`), `<bdi>`, `Intl.NumberFormat` e curvas de animação controladas.

## 3. Padrões de Projeto e Fluxo Operacional

1. **Workflow de 9 Passes Estruturados:**
   - Passos sequenciais verificáveis: **Spacing**, **Color**, **Icons**, **Copy**, **Type**, **Layout**, **Details**, **Visuals** e **Motion**.
2. **Sistema Visual Disciplinado:**
   - Grade rígida de **4px**, superfícies neutras em três famílias (`Graphite`, `Warm`, `Ink`), apenas **1 cor de acento** respeitando contraste mínimo **>= 4.5:1**, e movimento padronizado com `cubic-bezier(0.22, 1, 0.36, 1)`.
3. **Suporte RTL & CJK First-Class (`references/rtl.md`, `references/cjk.md`):**
   - Trata bidirecionalidade (árabe e hebraico) com tags `<bdi>`, formatação numérica via `Intl.NumberFormat` e propriedades CSS lógicas em vez de direções físicas (`left`/`right`).
   - `cjk.md` formaliza distinções tipográficas e de pontuação entre chinês simplificado (`“”`, `‘’`) e japonês/chinês tradicional (aspas angulares).
4. **Snapshot Autocontido e Prova Visual (`snapshot.mjs`, `story.mjs`):**
   - Captura o estado antes/depois inlineando recursos (inclusive folhas de estilo `file:`) como `data:` URLs e produz um resumo visual em vídeo `unslop-story.mp4` para revisão rápida, tratando MIME de módulos e validação estrita de diretórios em `story-path.mjs`.

## 4. Controles de Segurança

- **Sanitização de Snapshots HTML:** o capturador remove elementos `<script>` e atributos `srcset` ao montar snapshots portáteis para evitar execução ativa indevida.
- **Anti-Path Traversal / Anti-Symlink Escape (`story-path.mjs`):** `resolveStoryFile` combina `realpathSync` e `path.relative`, bloqueando tanto escapamento por link simbólico quanto ataques de prefixo irmão de diretório.

## 5. Lições Reaproveitáveis

- Transformar "bom gosto visual" em passes enumerados (Spacing → Motion) e tokens restritivos torna a qualidade de UI reproduzível por agentes.
- Validar caminhos em Node.js sempre com `realpathSync` + `path.relative` evita bypasses clássicos de `startsWith()`.
