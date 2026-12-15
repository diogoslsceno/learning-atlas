# Créditos e Atribuições (Upstream Attributions)

O **Learning Atlas** é um índice técnico independente com análises autorais, playbooks e ferramentas de consulta/visualização próprias.
A licença MIT em [`LICENSE`](LICENSE) aplica-se ao código do pacote `atlas/`, aos testes, ao gerador do dashboard e aos textos originais de síntese em português. Todos os nomes, marcas, arquiteturas e projetos listados abaixo pertencem aos seus respectivos autores e organizações, sob suas próprias licenças originais.

## Repositórios Analisados

| Projeto | Autor / Organização | Licença | Repositório Oficial | Versão Analisada | Ficha Técnica |
| --- | --- | --- | --- | --- | --- |
| **Understand-Anything** | KnowifyLab / Egonex-AI (Yuxiang Lin / Infinite Universe, Inc.) | `MIT` | [KnowifyLab/Understand-Anything](https://github.com/KnowifyLab/Understand-Anything) | `2.10.1` | [docs/repos/understand-anything.md](docs/repos/understand-anything.md) |
| **CLI-Anything** | HKUDS (Yuhao Yang, Tianyu Fan, Chao Huang) | `Apache-2.0` | [HKUDS/CLI-Anything](https://github.com/HKUDS/CLI-Anything) | `namespace-packages` | [docs/repos/cli-anything.md](docs/repos/cli-anything.md) |
| **Serena** | Oraios AI | `GPL-3.0-or-later (SolidLSP: MIT)` | [oraios/serena](https://github.com/oraios/serena) | `2.1.1.dev0` | [docs/repos/serena.md](docs/repos/serena.md) |
| **Context7** | Upstash, Inc. | `MIT` | [upstash/context7](https://github.com/upstash/context7) | `mcp-4.9.10` | [docs/repos/context7.md](docs/repos/context7.md) |
| **Unslop** | Damir Sokolovsky (@heydamir) | `CC-BY-4.0` | [heydamir/unslop](https://github.com/heydamir/unslop) | `cc-by-4.0` | [docs/repos/unslop.md](docs/repos/unslop.md) |
| **Gstack** | Garry Tan | `MIT` | [garrytan/gstack](https://github.com/garrytan/gstack) | `1.111.7.0` | [docs/repos/gstack.md](docs/repos/gstack.md) |
| **Spec-Kit** | GitHub, Inc. | `MIT` | [github/spec-kit](https://github.com/github/spec-kit) | `1.5.2.dev0` | [docs/repos/spec-kit.md](docs/repos/spec-kit.md) |
| **Superpowers** | Jesse Vincent (@obra) | `MIT` | [obra/superpowers](https://github.com/obra/superpowers) | `7.1.0` | [docs/repos/superpowers.md](docs/repos/superpowers.md) |
| **UI-UX-Pro-Max-Skill** | Next Level Builder | `MIT` | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | `2.5.0 / plugin-2.15.0` | [docs/repos/ui-ux-pro-max-skill.md](docs/repos/ui-ux-pro-max-skill.md) |
| **Ponytail** | DietrichGebert | `MIT` | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | `5.4.0` | [docs/repos/ponytail.md](docs/repos/ponytail.md) |
| **Strix** | Strix | `Apache-2.0` | [usestrix/strix](https://github.com/usestrix/strix) | `1.8.1` | [docs/repos/strix.md](docs/repos/strix.md) |
| **Mobbin Skills** | Mobbin | `MIT` | [mobbin/skills](https://github.com/mobbin/skills) | `1.5.0` | [docs/repos/skills.md](docs/repos/skills.md) |
| **Supabase** | Supabase, Inc. | `Apache-2.0` | [supabase/supabase](https://github.com/supabase/supabase) | `monorepo-2026` | [docs/repos/supabase.md](docs/repos/supabase.md) |
| **Darkmode.js** | Sandoche Adittane | `MIT` | [sandoche/Darkmode.js](https://github.com/sandoche/Darkmode.js) | `1.5.8` | [docs/repos/darkmode-js.md](docs/repos/darkmode-js.md) |
| **dark-mode-toggle** | GoogleChromeLabs (Thomas Steiner) | `Apache-2.0` | [GoogleChromeLabs/dark-mode-toggle](https://github.com/GoogleChromeLabs/dark-mode-toggle) | `0.18.0` | [docs/repos/dark-mode-toggle.md](docs/repos/dark-mode-toggle.md) |
| **next-themes** | Paco Coursey | `MIT` | [pacocoursey/next-themes](https://github.com/pacocoursey/next-themes) | `0.4.6` | [docs/repos/next-themes.md](docs/repos/next-themes.md) |

## Política para Novos Repositórios

Todo repositório adicionado futuramente em [`catalog/repositories.json`](catalog/repositories.json) deve declarar obrigatoriamente `author`, `upstream_url` (`https://...`) e `license` (identificador SPDX). A integridade e a ausência de drift deste arquivo são verificadas automaticamente por `python3 -m atlas.cli build-credits --check` e `python3 -m atlas.cli verify`.
