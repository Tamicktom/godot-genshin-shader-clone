# 06 — Relatório do ensaio de filtragem e validação em dois clones (L3)

[Índice da auditoria](README.md) · [Plano L1–L4](04-plano-de-execucao-sugerido.md#l3) · [Inventário L2](05-inventario-l2-e-estado-esperado.md) · Executado em 26/12/2026

**Conclusão.** Todos os critérios de aceitação da etapa **L3** passaram no clone descartável filtrado e nos dois clones independentes (público e de restauração). O repositório original e o backup L1 não foram alterados; nenhuma publicação (`git push`) ou alteração no remoto `origin` foi realizada. A etapa **L4** aguarda decisão sobre destino, visibilidade e referências.

## 1. Ambiente, ferramenta e entrada do ensaio

- **Base filtrada:** clone bare descartável (`~/backups/genshin-like-shader-l3-20261226/filtered-trial.git`) a partir de `main` em `737261988737ab92004e563cb4da1c8aaaa7b556` (25 commits, 4 branches: `main`, `convert-to-csharp`, `prototype-different-organization`, `experimentation-1`; `0` tags, `0` `refs/t3/*`, `0` `refs/remotes/*`).
- **Ferramenta:** `git-filter-repo` **v2.47.0** (`a40bce548d2c`, tarball SHA-256 `4662cbe5918196a9f1b5b3e1211a32e61cff1812419c21df4f47c5439f09e902`, script SHA-256 `67447413e273fc76809289111748870b6f6072f08b17efe94863a92d810b7d94`).
- **Motor e hardware (Forward+):** Godot `4.7.stable.mono.official.5b4e0cb0f`, .NET 8 SDK, templates `4.7.stable.mono`, `DISPLAY=:0` (`--display-driver x11`), `1280 × 720`, **Intel(R) Arc(tm) B580 Graphics (BMG G21)**, **Mesa 26.2.4-1ubuntu1~26.04.1** (`Vulkan 1.4.354`).
- **Lista explícita de exclusão:** 983 caminhos históricos com prefixo `literal:` (`~/backups/genshin-like-shader-l3-20261226/exclude-paths.txt`), preservando as cinco exceções obrigatórias da L2 (`assets/README.md`, `screenshots/.gdignore`, `docs/analise-p35/.gdignore`, `model-inbox/.gitignore`, `model-inbox/.gdignore`).

## 2. Resultado da filtragem, OIDs e tamanho medido

| Branch | OID original (pré-L3) | OID filtrado (`filtered-trial.git`) |
| --- | --- | --- |
| `main` | `737261988737ab92004e563cb4da1c8aaaa7b556` | `fc124c4443b59fb64202fe03dd4b6af7ff119d30` |
| `experimentation-1` | `4874e9ba711333c68436f6eae831fa1405865c6e` | `1a6c093ac9f0e2c905e58faa16cc7da83f555e2b` |
| `convert-to-csharp` | `bcb06903c7de3af20997833486bb383b38a0eea1` | `12df6ec6ea581df95db42b24d2683b3f07394af6` |
| `prototype-different-organization` | `b614cb4714e522978f04a17acec66bf249d57c01` | `d8c2b6eaed1b66316b2c270249230c933558e8d8` |

- **Mapeamento de commits:** todos os 25 commits foram preservados sem remoção de commits vazios (`~/backups/genshin-like-shader-l3-20261226/commit-map.txt`). Remotos configurados após o filtro: `0`.
- **Auditoria de histórico:** `0` caminhos proibidos e `0` OIDs exclusivos proibidos em todas as árvores de todas as 4 branches (`25` commits, `484` blobs únicos totais no histórico filtrado incluindo L2). A única duplicata entre caminho excluído e mantido (`scenes/raiden-shogun.tscn7632012164.tmp`, OID `aebd666a`, 415 B) corresponde a uma revisão anterior de `scenes/raiden-shogun.tscn`.
- **Conferência da árvore final (`main`):** **205/205** arquivos idênticos por SHA-256 ao manifesto [expected-public-tree-l2.tsv](05-inventario-l2-e-estado-esperado.md) (`~/backups/genshin-like-shader-l1-20261226/expected-public-tree-l2.tsv`).
- **Integridade e tamanho em segundo clone novo (`size-check-clone`):**
  - `git fsck --full`: limpo (`678` objetos, `0` erros, `0` lixo).
  - `git count-objects -vH`: `in-pack: 678`, `packs: 1`, **`size-pack: 551.23 KiB`** (contra `955,34 MiB` no `.git` original e `471,78 MiB` de blobs em `main`).
  - Espaço efetivo em disco: **`748 KiB`** (`615.413` bytes) em `.git` e **`1,8 MiB`** na cópia completa com árvore de trabalho.

## 3. Validação no Clone 1 (público, sem cache nem recursos privados)

Clone novo de `filtered-trial.git` (`fc124c4443b59fb64202fe03dd4b6af7ff119d30`):

| Verificação | Resultado |
| --- | --- |
| `dotnet build` | PASS (`0 Warning(s), 0 Error(s)`) |
| `godot --headless --import` (sem `.godot/`) | PASS (`0` linhas `ERROR:`) |
| `tools/validate_demo.py --godot "$GODOT" --exports` | PASS (`Demo: PASS`; `Linux.zip`: 256 entradas; `Windows Desktop.zip`: 256 entradas) |
| Abertura em janela Forward+ sem argumentos (`main.tscn`), `raiden_studio.tscn` e `raiden_outdoor.tscn` | PASS nas três cenas na Arc B580 (`screenshots/demo/scene_loaded.png` gerado com 339 KiB) |
| Varredura `--demo --lookdev` (`lineup_tight`: `ramp,shade,metalmask`) | PASS (`screenshots/demo/lookdev/`, 3 PNGs) |
| Reimportação pós-capturas (`screenshots/.gdignore`) | PASS (`0` arquivos `.import` em `screenshots/`) |
| Links internos na documentação pública | PASS (**718 links**, `0` quebrados) |
| `git status` final | PASS (`100%` limpo) |

*Nota sobre Windows:* o pacote `Windows Desktop.zip` foi gerado e inspecionado (256 entradas, sem recursos privados); a execução do binário `.exe` em Windows permanece registrada à parte como ainda não executada neste host Linux.

## 4. Validação no Clone 2 (restauração do pacote privado em clone limpo)

Clone novo de `filtered-trial.git` (`fc124c4443b59fb64202fe03dd4b6af7ff119d30`) com restauração de `looks/`, `model-inbox/*/*.zip`, `assets/*/source/`, `screenshots/raiden-migration/r1/control/` (48 PNGs) e `screenshots/lookdev/before_ganyu_ayaka/` (16 PNGs) antes da primeira importação:

| Verificação | Resultado |
| --- | --- |
| `git status` após restauração e após todos os bakes/sweeps | PASS (`100%` limpo; `0` `.import` em `screenshots/`) |
| `dotnet build` + primeira importação limpa | PASS (`0` erros inesperados; **5/5** diagnósticos conhecidos `surfaces.is_empty()` do FBX anterior da Ganyu registrados em `clone2-first-import.log`) |
| Instalação na ordem Ayaka → Ganyu → Raiden + modos `--*-legacy` | PASS (`check_ayaka_model.gd`, `check_ganyu_model.gd`, `check_raiden_model.gd` oficial e legado) |
| Planos de simetria e projeção (`check_face_neck_plane.gd`) | PASS nas três (Ayaka `0,05787 m`, Raiden `0,05632 m`, Ganyu `0,05810 m`) |
| Gerador histórico do cabelo (`generate_raiden_hair_highlight.py`) | PASS (`0` pixels RGB diferentes contra `looks/raiden_hair_highlight.png`) |
| `validate_raiden.py --display-driver x11 --compare-r1` | PASS (**48/48** controles R1 idênticos byte a byte; `environment`, `color_grade`, `ground_shadows`, `indirect_light`, `eye_parallax`, `face_bands`, `face_relief`, `head_shadow`, **34/34** casos de pescoço e preservação PASS) |
| Comparação de `r8/control/` contra cópia privada independente da R8 | PASS (**48/48** PNGs idênticos byte a byte) |
| Controles gerais (`check_shade_coverage.py`, `check_face_map.py`, `check_band_separation.py`) | PASS (cobertura `10,2%` / `1,6%` sombra profunda; separação `0,308`) |
| Comparações visuais A/B em Forward+ (`ramp` vs `nohairmask`, `ramp` vs `facemap_old`) | PASS (`6.985` pixels diferentes em `nohairmask`; `360.629` pixels diferentes em `facemap_old`) |
| Dois controles negativos históricos (`before_ganyu_ayaka/`) | PASS: ambos retornaram exit `2` pelas causas esperadas (`too few face/neck pairs (5)` em Ganyu; `median RGB jump=42.00, baseline=42.00` em Ayaka) |

*Notas históricas preservadas separadamente:* os cinco avisos `surfaces.is_empty()` na importação do FBX antigo da Ganyu (ausentes no Clone 1 público) e as duas falhas históricas de contraste da R1 em [raiden-r1.md](../raiden-r1.md#falhas) continuam registrados como comportamento anterior conhecido.

## 5. Observação para a L4

Ao aprovar a L4, reexecutar a filtragem a partir do `HEAD` final de `main` (incluindo este relatório L3) usando exatamente o mesmo procedimento e `exclude-paths.txt`, ou aplicar o commit deste relatório sobre `filtered-trial.git`, antes de enviar ao destino aprovado.
