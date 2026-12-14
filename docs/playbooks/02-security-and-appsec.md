# Playbook 02 — AppSec, Sandboxing & Supply-Chain Hardening

Compilado dos mecanismos concretos de defesa, isolamento de sandbox, validação de filesystem e proteção da cadeia de suprimentos observados nos repositórios estudados.

## 1. Isolamento de Filesystem e Prevenção de Path Traversal / TOCTOU

- **Descritores e Handles Nativos ([Spec-Kit](../repos/spec-kit.md)):** `FileHelper` usa `dir_fd` no POSIX e handles nativos no Windows para confinar leituras/escritas ao projeto, negando symlinks por padrão em arquivos críticos de metadados (`.specify/integration.json`, `init-options.json`).
- **Canonicalização & Anti-Prefixo Irmão ([Unslop](../repos/unslop.md), [Serena](../repos/serena.md)):**
  - `resolveStoryFile` combina `realpathSync` e `path.relative`, derrotando truques de symlink escape e diretórios com prefixo semelhante (`/app` vs `/app-secret`).
  - `Serena` verifica explicitamente limites de projeto com `Project.is_trusted()` e `_is_symlink_escaping_project_trust_boundary()`.
- **Gravação Atômica Concorrente ([UI-UX-Pro-Max-Skill](../repos/ui-ux-pro-max-skill.md), [CLI-Anything](../repos/cli-anything.md), [Ponytail](../repos/ponytail.md)):**
  - Combinar arquivo temporário + `os.fsync()` + `os.replace()` ou `os.link()` exclusivo (`design_system.py`), usar `fcntl.flock` (`_locked_save_json`) e aplicar `chmod 0o644` antes de `renameSync` elimina corrupção entre processos concorrentes.

## 2. Defesa contra Prompt Injection, Armadilhas de Repositório e Conteúdo Não Confiável

- **Scanner Estático Pré-Abertura ([Gstack](../repos/gstack.md)):** `gstack-doctor --scan-repo` (`lib/repo-trap-scan.ts`, `lib/repo-trap/*`) inspeciona repositórios não confiáveis antes de abri-los ou executá-los, detectando hooks/configs Git maliciosos, tasks automáticas de VS Code, mounts/comandos host de Dev Container, configs locais de MCP/Claude/Codex e Unicode invisível/bidi spoofing.
- **Delimitadores Aleatórios & Limpeza de Terminal ([Context7](../repos/context7.md)):** conteúdo externo é sanitizado via `stripVTControlCharacters` e isolado com `<untrusted-data-${randomUUID()}>`.
- **Classificador Dedicado & Integridade de Egresso ([Gstack](../repos/gstack.md)):** listeners TCP isolados em `browse/src/server.ts`, sidecar ONNX (`security-sidecar-entry.ts`), remoção de substitutos inválidos (`stripLoneSurrogates`) e recibos encadeados por hash (`egress-receipt.ts`).
- **Prevenção de CSS/Style-Block Breakout ([UI-UX-Pro-Max-Skill](../repos/ui-ux-pro-max-skill.md)):** `_css_font()` em `preview.py` aplica allowlist estrita (`[^\w \-]`) para impedir quebra de string CSS ou fechamento de `</style>` com injeção de `<script>`.
- **Aprovação de Ações & SQL Branded Types ([Strix](../repos/strix.md), [Supabase](../repos/supabase.md)):**
  - `ActionApprovalGuard` intercepta comandos críticos e checa `test_objects` em pentests autônomos.
  - `Supabase` distingue `SafeSqlFragment` de `UntrustedSqlFragment` (exigindo `acceptUntrustedSql()` explícito) + parsing via `libpg-query`.

## 3. Segurança Web Local, Autenticação e XSS

- **Servers Locais Protegidos ([Understand-Anything](../repos/understand-anything.md), [Superpowers](../repos/superpowers.md), [Context7](../repos/context7.md), [Serena](../repos/serena.md)):**
  - Vincular apenas em `127.0.0.1` + token aleatório (`crypto.randomBytes(16)`) ou chave em cookie (`?key=`) mitigando DNS rebinding.
  - Comparar credenciais em tempo constante (`secrets.compare_digest` / `hmac.compare_digest`) e selar asserções MCP com `aes-256-gcm` ou JWT/JWKS multi-emissor via `jose` (RFC 9728).
- **Prevenção de XSS e ReDoS ([Mobbin Skills](../repos/skills.md), [Ponytail](../repos/ponytail.md), [UI-UX-Pro-Max-Skill](../repos/ui-ux-pro-max-skill.md)):**
  - Escapar `</` como `<\/` ou `<` como `\u003c` em `<script type="application/json">` e usar `textContent` em vez de `innerHTML`.
  - Executar expressões regulares fornecidas por usuário dentro de `vm.runInNewContext(..., { timeout: 100 })` (`Ponytail`).

## 4. Higiene de Cadeia de Suprimentos e CI Estático

- **Janela de Cooldown para Dependências ([Context7](../repos/context7.md), [Supabase](../repos/supabase.md), [Strix](../repos/strix.md)):** configurar `minimumReleaseAge` no `pnpm` (`10080` min = 7 dias; `4320` min = 72h) ou `exclude-newer = "5 days"` no `uv`, somado a `blockExoticSubdeps: true`.
- **Análise Estática, Execução sem Shell e OIDC ([Spec-Kit](../repos/spec-kit.md), [Strix](../repos/strix.md), [Ponytail](../repos/ponytail.md)):**
  - Proibir `shell=True` via Ruff (`S602`, `S604`, `S605`) e preferir `execFileSync`; combinar `mypy --strict`, `pyright` strict, `bandit`, `CodeQL` e `pip-audit`; publicar pacotes via OIDC Trusted Publishing sem tokens estáticos.
