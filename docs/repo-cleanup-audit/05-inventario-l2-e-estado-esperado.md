# 05 — Inventário público, pacote privado e estado esperado (L2)

[Índice da auditoria](README.md) · [Plano L1–L4](04-plano-de-execucao-sugerido.md#l2) · Revisão de 26/12/2026 · Consolidado L1 em `e73d7d6d8c023a3e243cce143495963c56d0e00d`

Este documento fixa o **estado esperado após a filtragem (L3)**, o **inventário da árvore pública**, o **manifesto do pacote privado** e as **regras de exclusão e exceções** validadas em cópia separada na etapa L2.

## 1. Cenário público aprovado (sem modelos e sem `looks/`)

A árvore pública mantém o shader, os presets, o matcap procedural, as três cenas com robôs procedurais, os conversores PMX, os scripts de validação, as regras de exclusão e a documentação migrada sem links quebrados. Toda a pasta `looks/` (incluindo `.tres`, mapas derivados, rampas e `.import`) acompanha o pacote privado para manter a distribuição alinhada a [export_presets.cfg](../../export_presets.cfg), [validate_demo.py](../../tools/validate_demo.py) e importação limpa sem `ext_resource` ausente.

| Grupo | Mantido na árvore pública | Excluído do histórico na L3 (preservado no pacote privado / backup L1) |
| --- | --- | --- |
| Modelos (`assets/`) | Apenas [assets/README.md](../../assets/README.md) | Todo o restante de `assets/` (GLB, FBX, PNG, BMP, ZIP antigos, pastas `textures/`, `.import` e saídas `official/`) |
| Pacotes recebidos (`model-inbox/`) | [model-inbox/.gitignore](../../model-inbox/.gitignore) e `model-inbox/.gdignore` | Os 3 ZIPs inspecionados (já fora do Git) |
| Aparência e mapas (`looks/`) | Nenhum arquivo (ignorado por `/looks/`) | Todos os 73 arquivos de `looks/` (3 `.tres`, 35 `.png`, 35 `.png.import`), incluindo rampas e `raiden_face_shadow.png` (`facemap_old`) |
| Materiais (`materials/`) | Todos (compositor, 6 presets, `metal_matcap.png` + `.import`) | Nenhum |
| Capturas (`screenshots/`) | Apenas `screenshots/.gdignore` | Todas as capturas de `screenshots/`, `screenshot.png` + `.import` na raiz, `before_ganyu_ayaka/` (16 PNGs), `neck_validation/` (15 logs), `_compare_*.png` e `scene_loaded.png` |
| Documentação (`docs/`, raiz) | `README.md`, `AGENTS.md`, `docs/*.md`, `docs/urp-reference-divergence/*.md`, `docs/repo-cleanup-audit/*.md`, `docs/analise-p35/README.md` e `.gdignore` | `docs/images/` (espelho ArtStation: 5 GIFs, 23 JPGs, 23 `.import`) e os 4 PNGs de `docs/analise-p35/` (+ eventuais `.import`) |
| Código, cenas e ferramentas | `project.godot`, `*.csproj`, `*.sln`, `icon.svg*`, `.editorconfig`, `.gitattributes`, `.gitignore`, `export_presets.cfg`, `scenes/*.tscn` (exceto `.tmp`), `scripts/**`, `shaders/**`, `tools/**` (exceto `__pycache__/`) | `.vscode/settings.json`, `scenes/raiden-shogun.tscn7632012164.tmp` e `tools/__pycache__/*.pyc` |

## 2. Recálculo reproduzível de blobs a partir da base L1 (`e73d7d6`)

Medido por identificador de objeto (OID) sobre os 23 commits alcançáveis por `main` em `e73d7d6d8c023a3e243cce143495963c56d0e00d`:

| Conjunto | Caminhos históricos | Blobs únicos | Comprimido (MiB) | Descomprimido (MiB) |
| --- | ---: | ---: | ---: | ---: |
| `main` completo (L1 `e73d7d6`) | 1.203 | 1.643 | 471,78 | 495,39 |
| **Cenário L2 público (todo `looks/` privado)** | **220** | **478** | **1,27** | **3,26** |
| Comparação: mantendo `looks/ramps/` público | 226 | 484 | 1,27 | 3,27 |
| Somente árvore `HEAD` pública (L2, antes deste doc) | 204 | 202 | 0,46 | 1,09 |

**Duplicatas entre caminhos excluídos e mantidos.** Apenas **1** blob aparece nos dois lados: `scenes/raiden-shogun.tscn7632012164.tmp` (`aebd666a`, 415 B), cópia de uma revisão anterior de `scenes/raiden-shogun.tscn`. Nenhum modelo, textura, captura ou imagem de terceiros sobrevive sob outro caminho.

## 3. Lista de exclusão e exceções para o filtro da L3

Ao executar `git-filter-repo` em um clone descartável na L3, construir a lista explícita de caminhos a remover respeitando **cinco exceções obrigatórias** que não podem ser apagadas junto aos diretórios pais:

- **Exceções que devem permanecer na árvore filtrada:**
  1. `assets/README.md` *(um filtro amplo em `assets/` apagaria este arquivo se não houver exceção ou reaplicação)*
  2. `screenshots/.gdignore`
  3. `docs/analise-p35/.gdignore`
  4. `model-inbox/.gitignore`
  5. `model-inbox/.gdignore`
- **Padrões/caminhos a remover de todo o histórico na L3:**
  - `assets/` exceto `assets/README.md`
  - `looks/`
  - `screenshots/` exceto `screenshots/.gdignore`
  - `screenshot.png` e `screenshot.png.import`
  - `docs/images/`
  - `docs/analise-p35/*.png` e `docs/analise-p35/*.png.import`
  - `.vscode/settings.json`
  - `scenes/raiden-shogun.tscn7632012164.tmp`
  - `tools/__pycache__/` e qualquer `*.pyc` / `*.pyo`

As mudanças preparatórias da L2 (`tools/generate_raiden_hair_highlight.py`, `.gitignore`, documentação migrada, `docs/genshin-impact-character-shader-breakdown.md`, `assets/README.md`, `AGENTS.md`, `docs/decisions.md`, `docs/references.md`, `docs/migracao-modelos-oficiais.md` e este inventário) estão todas fora dos caminhos a remover, exceto `assets/README.md`, sinalizado acima como exceção explícita.

## 4. Pacote privado, manifesto e restauração

- **Localização e versão:** `~/backups/genshin-like-shader-l1-20261226/private-bundle/` (partição `ext4`, permissão `700`), indexado por `private-manifest.tsv` e `private-manifest.sha256` (**506 arquivos**, 197.537.040 bytes, validados com `sha256sum -c`).
- **Itens críticos verificados por SHA-256:**
  - `model-inbox/ayaka/ayaka.zip` — `80c7f4910ccb91ebaffe5ab8fd815cc43a36a5a6d9b773d27741d7b5ea73089b` (5.979.365 B)
  - `model-inbox/ganyu/ganyu.zip` — `b99414a35cc5cf2c43255717fb03f786c9267358ce3644964c3fa9715120dcef` (5.016.184 B)
  - `model-inbox/raiden-shogun/shogun.zip` — `14a3cdc510ebfccea584e71a30488332246cb82afa616a75da61e307ffbb845c` (11.748.649 B)
  - `looks/raiden_hair_highlight.png` (máscara de referência do gerador histórico) — `6522d4279f4ef3bf718627bf4f49922faa27e953883e99b65c0ce2fa9a568ed3`
  - `historical/3f82fd5/assets/raiden-shogun/textures/gltf_embedded_1.png` — `27489d22a111a583fb55ce496beb44d3f15f2d81697c7e60455805b6392df016` (490.835 B) + `.import`
  - `screenshots/lookdev/before_ganyu_ayaka/` — 16 PNGs originais (testes de preservação e 2 controles negativos validados diretamente contra o pacote)
  - `docs/analise-p35/` — 4 PNGs (`sob-cobertura.png`, `rosto-sob-cobertura.png`, `sol-12.png`, `sol-72.png`)
  - `screenshots/raiden-migration/r1/control/` (48 PNGs + `captures.sha256` + `logs/`) e `r8/control/` (48 PNGs + `baseline/`)
  - `screenshots/lookdev/neck_validation/` (15 logs), `_compare_*.png` (7 montagens) e `screenshots/scene_loaded.png` (381.914 B, SHA-256 `c28e3af62ace3139bb215ad46b0710945641c01f7b3f78c0d81126806ae1e733`)
- **O que regenera vs. o que depende do arquivo privado:** detalhado em [assets/README.md](../../assets/README.md#o-que-pode-ser-regenerado-vs-o-que-exige-o-pacote-privado).

## 5. Validações executadas na L2 (26/12/2026)

1. **Gerador histórico de brilho do cabelo (`tools/generate_raiden_hair_highlight.py`):** adaptado apenas `main()` para ler `assets/raiden-shogun/source/raiden_shogun 2_1.png` com inversão vertical (`FLIP_TOP_BOTTOM`), mantendo `build(src)` intacto para a R7/R8. Comparação RGB contra `looks/raiden_hair_highlight.png`: `3f82fd5` original = `0` pixels diferentes; substituição direta sem inversão = `128.007`; `main()` atualizado ponta a ponta = **`0` pixels diferentes**.
2. **Originais históricos no pacote privado:** `check_face_neck_preservation.py --baseline-dir` passou para Raiden, Ganyu e Ayaka (`original baseline identical=True` nos 4 originais); os dois controles negativos (`ganyu_face_neck_r_m120_ramp.png` e `ayaka_face_neck_l_m120_ramp.png`) retornaram código `2` pelos motivos esperados (`too few face/neck pairs (5)` e `median RGB jump=42.00, baseline=42.00`).
3. **Cópia separada pública (204 arquivos, sem cache):** `dotnet build` (`0 Warning(s), 0 Error(s)`), `godot --headless --import` (`0` linhas `ERROR:`) e `check_demo.gd` (`Demo: PASS` nas três cenas).
4. **Restauração privada na mesma cópia separada (`looks/` + 3 ZIPs de `model-inbox/`, sem `assets/*/source/`):** instalação na ordem **Ayaka → Ganyu → Raiden** passou em `check_ayaka_model.gd`, `check_ganyu_model.gd`, `check_raiden_model.gd` (`main`/`studio`/`outdoor`) e `check_face_neck_plane.gd` nas três personagens (Ayaka `0.05787 m`, Raiden `0.05632 m`, Ganyu `0.05810 m`). Rampas compartilhadas e mapas da Ayaka permaneceram intactos, e `git status` ficou vazio antes e depois da instalação sob o novo `.gitignore`.
5. **Regras do `.gitignore` e links públicos:** `git check-ignore -v --no-index` confirmou os caminhos privados ignorados e as cinco exceções preservadas; varredura em todos os `.md` confirmou zero links para arquivos privados (`assets/*`, `looks/`, `screenshots/`, `docs/images/`, `docs/analise-p35/*.png`).
