# 01 — Auditoria do Histórico do Git, Branches, Checkpoints e Blobs

Voltar ao [índice da auditoria](README.md).

---

## 1. Referências locais e remotas

**Base fixa em 20/12/2026** — `main` e `origin/main` apontavam para `d27d95f`. As tabelas das seções 2 a 6 preservam o levantamento de **19/12/2026**. Os valores de `--all` mudam a cada checkpoint. Não usar as contagens históricas como lista de exclusão.

| Leitura | Refs T3 | Commits em `--all` | Objetos em `--all` | Observação |
| --- | ---: | ---: | ---: | --- |
| 19/12, inventário inicial | 58 | 77 | 3.035 | Cerca de 955 MiB em `.git` |
| 20/12, parecer | 60 | 79 | 3.045 | O checkpoint `fb8c6f1` contém os cinco documentos novos e a captura local modificada |
| 20/12, início da revisão dos documentos | 62 | 81 | 3.047 | Cerca de 956 MiB em `.git`, 964 blobs exclusivos dos checkpoints |

Na última leitura, `git rev-list --objects --all --not main` incluiu 699 blobs identificados em `screenshots/`, 130 em `scripts/`, 31 em `tools/` e 19 em `shaders/`, além de outros diretórios. São versões de conteúdo, inclusive estados de trabalho ainda fora das branches. A [manutenção local](04-plano-de-execucao-sugerido.md#checkpoints) fica separada da reescrita.

### Inventário original de 19/12

- **Tags:** `0`
- **Stashes:** `0`
- **Objetos inacessíveis:** nenhum entre os 3.035 objetos válidos. O Git também sinalizou `.git/objects/a7/tmp_obj_sgBHJO` (202,81 KiB) como arquivo avulso. A origem e a integridade desse arquivo não foram verificadas.
- **Packfiles:** `0` (`3.035` objetos soltos em sistema de arquivos `msdos` com blocos de `32 KiB`, gerando `+66,28 MiB` de folga de alocação).

### Branches locais e remotas (`origin` = `https://github.com/Tamicktom/genshin-like-shader.git`)

| Ref | Commits | Tip | Commits exclusivos fora de `main` | Situação |
| --- | ---: | --- | ---: | --- |
| `main` / `origin/main` | 19 | `d27d95f` | — | **Contém 100% dos commits de todas as branches** (Merge PR #1 de `experimentation-1`). |
| `experimentation-1` / `origin/experimentation-1` | 18 | `4874e9b` | **0** | 1 commit atrás de `main`; árvore de arquivos **idêntica byte a byte** a `main`. |
| `convert-to-csharp` (local) | 5 | `bcb0690` | **0** | 14 commits atrás de `main`. |
| `origin/convert-to-csharp` | 3 | `b614cb4` | **0** | 2 commits atrás da branch local `convert-to-csharp`. |
| `prototype-different-organization` / `origin/...` | 3 | `b614cb4` | **0** | 16 commits atrás de `main`. |
| **`refs/t3/orchestration-v2/checkpoints/*`** | **58** | *(9 threads)* | **58 commits locais** | **Refs locais ocultas de checkpoints.** Não existem no remoto `origin`. |

### O que a consulta ao remoto confirmou em 20/12

`git ls-remote --refs origin` retornou as quatro branches acima com os mesmos identificadores remotos e também `refs/pull/1/head` em `4874e9b`. O GitHub não anunciou referências T3. `git rev-list --objects main --not 4874e9b` devolveu apenas o commit de merge `d27d95f`. Assim, **1.750 dos 1.751 objetos** permanecem alcançáveis pela referência do [PR #1](https://github.com/Tamicktom/genshin-like-shader/pull/1). As duas árvores têm o mesmo identificador `dacc9a9`.

O [GitHub, na seção sobre remoção completa](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository#fully-removing-the-data-from-github), explica que as referências de PR são somente leitura e que o suporte não remove dados não sensíveis por esse procedimento. Clones e forks também podem reter cópias. A publicação de uma nova história deve ser avaliada separadamente do apagamento de dados antigos.

Para conferir a situação antes de qualquer decisão, executar apenas consultas na raiz do repositório.

```bash
git status --short --branch
git for-each-ref --format='%(objectname) %(refname)' refs/heads/ refs/remotes/ refs/tags/ refs/t3/
git ls-remote --refs origin
git rev-list --branches --remotes --not main --count
git rev-list --objects --disk-usage main
git rev-list --objects --disk-usage --all --not main
git rev-list --objects main --not 4874e9b
git count-objects -vH
```

A diferença `--all --not main` só representa os checkpoints neste levantamento porque as demais referências locais não acrescentavam objetos. A consulta ao GitHub não importa as referências de PR para o clone.

---

## 2. Mapa de Alcançabilidade dos Objetos em `.git`

| Conjunto | Objetos totais | Disco real (`st_size`) | Blobs | Blobs descomprimidos | Blobs em disco |
| --- | ---: | ---: | ---: | ---: | ---: |
| Somente blobs da árvore de `HEAD` | 929 | 310,87 MiB | 929 | 325,15 MiB | 310,87 MiB |
| `main` inteiro (19 commits) | 1.751 | 471,53 MiB | 1.537 | 494,50 MiB | 471,42 MiB |
| `--branches --remotes` (19 commits) | 1.751 | 471,53 MiB | 1.537 | 494,50 MiB | 471,42 MiB |
| `--all` (77 commits, incl. `refs/t3/*`) | 3.035 | **875,81 MiB** | 2.496 | 901,17 MiB | **875,39 MiB** |
| **Exclusivo de `refs/t3/*`** | **1.284** | **404,28 MiB** | **959** | **406,67 MiB** | **403,97 MiB** |
| **Exclusivo do histórico de `main` (`main` − `HEAD`)** | — | — | **608** | **169,35 MiB** | **160,55 MiB** |
| **Exclusivo de outras branches/remotes** | **0** | **0,00 MiB** | **0** | **0,00 MiB** | **0,00 MiB** |

### Detalhamento das 58 Refs Ocultas `refs/t3/orchestration-v2/checkpoints/*`

Essas 58 refs locais foram geradas por 9 sessões/threads de orquestração e prendem **959 blobs exclusivos (`403,97 MiB` em disco)**, dos quais **99,6% (`402,51 MiB`)** são screenshots sobrescritos durante iterações de lookdev:

| Período | Prefixo da thread | Refs | Commit(s) pai | Blobs fora de `main` | Disco fora de `main` | Principal peso |
| --- | --- | ---: | --- | ---: | ---: | --- |
| 2026-10-31..11-01 | `N2M1MDg3Mzhj..` | 8 | `3f82fd5` | 201 | 46,51 MiB | `screenshots/`: 46,26 MiB |
| 2026-11-02 | `N2FmMGY4Yzk0..` | 7 | `3f82fd5` | 69 | 14,65 MiB | `screenshots/`: 14,56 MiB |
| 2026-11-02 | `YjI2ZTk4ZDIy..` | 2 | `3f82fd5` | 43 | 10,21 MiB | `screenshots/`: 10,18 MiB |
| 2026-11-02 | `ZjRlNWE2NGIw..` | 1 | `3f82fd5` | 47 | 11,69 MiB | `screenshots/`: 11,66 MiB |
| 2026-11-06..11-07 | `MmUzMWUwMWI2..` | 4 | `b60294e` | 2 | 0,68 MiB | `screenshots/`: 0,68 MiB |
| 2026-12-14 | `NTYyM2ZkYjFi..` | 13 | `b60294e`, `af791f6` | 235 | **105,15 MiB** | `screenshots/`: 104,66 MiB |
| 2026-12-14 | `YjI2YWE3Yzdk..` | 2 | `af791f6` | 22 | 11,48 MiB | `screenshots/`: 11,43 MiB |
| 2026-12-16..17 | `ZThmNzQ5NWU2..` | 20 | `af791f6`, `8a6ffb1`, `c4b3a2e` | 495 | **249,76 MiB** | `screenshots/`: 249,02 MiB |
| 2026-12-19 | `NTczZWJhNjY1..` | 1 | `d27d95f` | 1 | 0,35 MiB | `screenshots/`: 0,35 MiB |
| **Total deduplicado** | **9 threads** | **58** | — | **959** | **403,97 MiB** | `screenshots/`: 402,51 MiB (99,6%) |

---

## 3. Distribuição Histórica por Diretório e Extensão

### 3.1 Por diretório de topo — `main` (19 commits reais) vs. `--all` (77 commits)

| Diretório | `main`: Caminhos / Blobs | `main`: Disco total | `HEAD`: Disco | `main`: Só histórico | `--all`: Disco total (incl. T3) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `screenshots/` | 769 / 932 | **387,63 MiB** | 244,12 MiB | 143,51 MiB | **790,14 MiB** |
| `assets/` | 82 / 79 | **46,90 MiB** | 29,92 MiB | 16,98 MiB | **46,90 MiB** |
| `docs/` | 71 / 89 | **35,82 MiB** | 35,72 MiB | 0,10 MiB | **35,86 MiB** |
| `looks/` | 73 / 96 | **1,01 MiB** | 0,89 MiB | 0,12 MiB | **1,05 MiB** |
| `(raiz)` | 13 / 43 | **0,84 MiB** | 0,03 MiB | 0,80 MiB | **1,27 MiB** |
| `scripts/` | 56 / 140 | **0,32 MiB** | 0,07 MiB | 0,25 MiB | **0,96 MiB** |
| `shaders/` | 16 / 38 | **0,11 MiB** | 0,03 MiB | 0,09 MiB | **0,33 MiB** |
| `tools/` | 46 / 64 | **0,11 MiB** | 0,07 MiB | 0,04 MiB | **0,19 MiB** |
| `scenes/` | 7 / 23 | **0,03 MiB** | 0,01 MiB | 0,02 MiB | **0,03 MiB** |
| `materials/` | 10 / 35 | **0,02 MiB** | 0,01 MiB | 0,01 MiB | **0,03 MiB** |
| `.vscode/` | 1 / 2 | **0,00 MiB** | 0,00 MiB | 0,00 MiB | **0,00 MiB** |
| **Total deduplicado** | **1.144 / 1.537** | **471,42 MiB** | **310,87 MiB** | **160,55 MiB** | **875,39 MiB** |

Os 675 caminhos de `screenshots/` somam **268,76 MiB** na árvore de `d27d95f`. Na cópia local, `scene_loaded.png` estava modificado e o total era **268,40 MiB**. Os 244,12 MiB da tabela consideram blobs únicos comprimidos. Os totais por pasta podem se sobrepor, pois três PNGs da P3.5 também existem em `screenshots/`.

### 3.2 Por extensão de arquivo

| Extensão | `main`: Blobs | `main`: Disco (MiB) | `HEAD`: Disco (MiB) | `main`: Só histórico | `--all`: Disco (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `.png` | 990 | **411,24** | 261,71 | 149,53 | **813,75** |
| `.gif` | 5 | **29,25** | 29,25 | 0,00 | **29,25** |
| `.glb` | 2 | **11,12** | 11,12 | 0,00 | **11,12** |
| `.zip` | 2 | **10,37** | 0,00 | 10,37 | **10,37** |
| `.jpg` | 23 | **4,53** | 4,53 | 0,00 | **4,53** |
| `.fbx` | 2 | **3,94** | 3,94 | 0,00 | **3,94** |
| `.cs` | 103 | **0,31** | 0,07 | 0,24 | **0,95** |
| `.md` | 55 | **0,31** | 0,10 | 0,21 | **0,79** |
| `.gdshader` | 24 | **0,10** | 0,02 | 0,08 | **0,32** |
| `.py` | 40 | **0,09** | 0,05 | 0,04 | **0,15** |
| `.import` | 106 | **0,05** | 0,04 | 0,01 | **0,05** |
| `.tres` | 51 | **0,03** | 0,01 | 0,03 | **0,07** |
| `.gd` | 20 | **0,03** | 0,02 | 0,01 | **0,05** |
| `.tscn` | 23 | **0,03** | 0,01 | 0,02 | **0,03** |
| `.glsl` / `.log` / outros | 91 | **0,03** | 0,02 | 0,01 | **0,03** |

**Confirmado ausente de todo o histórico (0 ocorrências):** `.godot/`, `builds/`, `bin/`, `obj/`, `.mono/`, `.dll`, `.exe`, `.pck`, `.blend`, `.psd`, `.mp4`, `.webm`.

---

## 4. Arquivos Já Deletados do `HEAD` que Ainda Ocupam Espaço no Histórico

### 4.1 Caminhos ausentes da ponta de `main`

Os **143 caminhos** reúnem 138 blobs únicos de 39,76 MiB comprimidos e 47,45 MiB descomprimidos. **134 blobs, ou 38,32 MiB, são exclusivos desses caminhos.** As três texturas da Ganyu também aparecem em `assets/ganyu/source/` e o temporário da cena compartilha conteúdo com uma versão de `scenes/raiden-shogun.tscn`. Filtrar os caminhos antigos preserva essas cópias.

Há 94 caminhos antigos em `screenshots/` (37 na raiz e 57 nas subpastas), 30 em `assets/` e 19 nos demais grupos. Os 16 caminhos de código e materiais legados devem permanecer. Antes de retirar os atlas antigos, verificar a [orientação do cabelo](02-assets-modelos-e-looks.md#orientacao). A soma abaixo não representa economia adicional aos cenários que já excluem esses caminhos.

| Disco (MiB) | Descomp. (MiB) | Caminhos | Blobs | Adicionado em | Removido em | Caminho / Grupo |
| ---: | ---: | ---: | ---: | --- | --- | --- |
| **8,055** | 15,343 | 1 | 1 | `2051119` (2026-09-11) | `b60294e` (2026-11-06) | `assets/ayaka/source/Ayaka.zip` **[ARQUIVO ZIP]** |
| **5,362** | 5,447 | 37 | 36 | `3f82fd5` (2026-10-04) | `b60294e` (2026-11-06) | `screenshots/(raiz)` (37 PNGs soltos antigos) |
| **4,827** | 4,837 | 24 | 16 | `3f82fd5` (2026-10-04) | `b60294e` (2026-11-06) | `screenshots/face_yaw/` |
| **4,551** | 4,563 | 14 | 14 | `3f82fd5` (2026-10-04) | `b60294e` (2026-11-06) | `screenshots/outline/` |
| **3,854** | 3,856 | 8 | 8 | `3f82fd5` (2026-10-04) | `b60294e` (2026-11-06) | `screenshots/metal/` |
| **2,320** | 2,322 | 1 | 1 | `2051119` (2026-09-11) | `b60294e` (2026-11-06) | `assets/ganyu/source/ganyu.zip` **[ARQUIVO ZIP]** |
| **2,168** | 2,234 | 2 | 2 | `2051119` (2026-09-11) | `b60294e` (2026-11-06) | `assets/ayaka/textures/服.png` (+ `.import`) |
| **1,409** | 1,425 | 8 | 8 | `3f82fd5` (2026-10-04) | `b60294e` (2026-11-06) | `screenshots/debug/` |
| **1,213** | 1,278 | 2 | 2 | `2051119` (2026-09-11) | `b60294e` (2026-11-06) | `assets/ayaka/textures/发.png` (+ `.import`) |
| **0,848** | 0,848 | 2 | 2 | `eadf7c4` (2026-09-11) | `b60294e` (2026-11-06) | `assets/raiden-shogun/textures/gltf_embedded_3.png` (+ `.import`) |
| **0,848** | 0,848 | 2 | 2 | `eadf7c4` (2026-09-11) | `b60294e` (2026-11-06) | `assets/raiden-shogun/textures/gltf_embedded_2.png` (+ `.import`) |
| **0,743** | 0,818 | 2 | 2 | `2051119` (2026-09-11) | `b60294e` (2026-11-06) | `assets/ayaka/textures/面.png` (+ `.import`) |
| **0,707** | 0,707 | 2 | 2 | `2051119` (2026-09-11) | `b60294e` (2026-11-06) | `assets/ganyu/textures/Avatar_Girl_Bow_Ganyu_Tex_Body_Diffuse.png` (+ `.import`) |
| **0,687** | 0,690 | 2 | 3 | `eadf7c4` (2026-09-11) | `d7f5148` (2026-09-13) | `screenshot.png` (+ `screenshot.png.import`) |
| **0,639** | 0,642 | 3 | 3 | `3f82fd5` (2026-10-04) | `b60294e` (2026-11-06) | `screenshots/ambient/` |
| **0,556** | 0,556 | 2 | 2 | `eadf7c4` (2026-09-11) | `b60294e` (2026-11-06) | `assets/raiden-shogun/textures/gltf_embedded_5.png` (+ `.import`) |
| **0,503** | 0,503 | 2 | 2 | `2051119` (2026-09-11) | `b60294e` (2026-11-06) | `assets/ganyu/textures/Avatar_Girl_Bow_Ganyu_Tex_Hair_Diffuse.png` (+ `.import`) |
| **0,468** | 0,468 | 2 | 2 | `eadf7c4` (2026-09-11) | `b60294e` (2026-11-06) | `assets/raiden-shogun/textures/gltf_embedded_1.png` (+ `.import`) |
| **0,237** | 0,238 | 2 | 2 | `2051119` (2026-09-11) | `b60294e` (2026-11-06) | `assets/ganyu/textures/Avatar_Girl_Bow_Ganyu_Tex_Face_Diffuse.png` (+ `.import`) |
| **0,227** | 0,232 | 2 | 2 | `eadf7c4` (2026-09-11) | `b60294e` (2026-11-06) | `assets/raiden-shogun/textures/gltf_embedded_4.png` (+ `.import`) |
| **0,210** | 0,210 | 2 | 2 | `eadf7c4` (2026-09-11) | `b60294e` (2026-11-06) | `assets/raiden-shogun/textures/gltf_embedded_0.png` (+ `.import`) |
| **0,144** | 0,160 | 2 | 2 | `2051119` (2026-09-11) | `b60294e` (2026-11-06) | `assets/ayaka/textures/肌.png` (+ `.import`) |
| **0,015** | 0,018 | 2 | 2 | `2051119` (2026-09-11) | `b60294e` (2026-11-06) | `assets/ayaka/textures/sph.png` (+ `.import`) |
| **0,0004** | 0,001 | 1 | 1 | `eadf7c4` (2026-09-11) | `b614cb4` (2026-09-12) | `scenes/raiden-shogun.tscn7632012164.tmp` **[TEMP DO GODOT]** |
| **0,011** | 0,033 | 16 | 17 | `eadf7c4`–`d7f5148` | `ffdc054`–`b60294e` | Código legado (GDScripts pré-C#, `generate_raiden_face_shadow.py`, `gold_metallic_gradient.tres`) — *pode manter no histórico* |

### 4.2 Caminhos exclusivos dos checkpoints T3

Em 19/12, 82 caminhos de `screenshots/lookdev/` não tinham entrado em `main`. Reuniam 81 blobs (31,16 MiB). O restante do volume exclusivo incluía versões intermediárias de capturas **e de código**. A revisão de 20/12 encontrou também os documentos da auditoria em checkpoints fora de `main`. A ausência de um caminho na branch não basta para classificá-lo como descartável.

---

## 5. Top 30 Maiores Arquivos Cumulativos no Histórico

### 5.1 Em `main` (19 commits reais)

| # | Disco cumul. (MiB) | `HEAD` (MiB) | Versões | No HEAD? | Caminho |
| ---: | ---: | ---: | ---: | :---: | --- |
| 1 | **8,055** | 0,000 | 1 | Não | `assets/ayaka/source/Ayaka.zip` |
| 2 | **7,494** | 7,494 | 1 | Sim | `assets/ayaka/source/Ayaka.glb` |
| 3 | **6,772** | 6,772 | 1 | Sim | `docs/images/adrian-mendez-2.gif` |
| 4 | **6,439** | 6,439 | 1 | Sim | `docs/images/adrian-mendez-5.gif` |
| 5 | **6,244** | 6,244 | 1 | Sim | `docs/images/adrian-mendez-4.gif` |
| 6 | **5,184** | 5,184 | 1 | Sim | `docs/images/adrian-mendez-3.gif` |
| 7 | **4,609** | 4,609 | 1 | Sim | `docs/images/adrian-mendez-6.gif` |
| 8 | **3,628** | 3,628 | 1 | Sim | `assets/raiden-shogun/source/raiden_shogun 2.glb` |
| 9 | **3,268** | 1,080 | 3 | Sim | `screenshots/lookdev/raiden_outdoor_wide_ramp.png` |
| 10 | **3,204** | 1,064 | 3 | Sim | `screenshots/lookdev/raiden_outdoor_wide_sunset.png` |
| 11 | **3,186** | 3,186 | 1 | Sim | `assets/ayaka/source/Ayaka.fbx` |
| 12 | **3,099** | 1,031 | 3 | Sim | `screenshots/lookdev/raiden_outdoor_ramp.png` |
| 13 | **3,062** | 3,062 | 1 | Sim | `assets/ayaka/source/Ayaka_服.png` |
| 14 | **3,038** | 1,014 | 3 | Sim | `screenshots/lookdev/raiden_outdoor_sunset.png` |
| 15 | **2,936** | 0,982 | 3 | Sim | `screenshots/lookdev/raiden_outdoor_back_ramp.png` |
| 16 | **2,922** | 0,979 | 3 | Sim | `screenshots/lookdev/raiden_outdoor_braid_ramp.png` |
| 17 | **2,906** | 0,976 | 3 | Sim | `screenshots/lookdev/raiden_outdoor_back_sunset.png` |
| 18 | **2,899** | 0,972 | 3 | Sim | `screenshots/lookdev/raiden_outdoor_bust_ramp.png` |
| 19 | **2,894** | 0,972 | 3 | Sim | `screenshots/lookdev/raiden_outdoor_braid_sunset.png` |
| 20 | **2,837** | 0,955 | 3 | Sim | `screenshots/lookdev/raiden_outdoor_bust_sunset.png` |
| 21 | **2,703** | 0,913 | 3 | Sim | `screenshots/lookdev/raiden_outdoor_cover_ramp.png` |
| 22 | **2,455** | 2,455 | 1 | Sim | `assets/ayaka/source/服.png` |
| 23 | **2,450** | 0,827 | 3 | Sim | `screenshots/lookdev/raiden_outdoor_profile_ramp.png` |
| 24 | **2,405** | 0,814 | 3 | Sim | `screenshots/lookdev/raiden_outdoor_profile_sunset.png` |
| 25 | **2,320** | 0,000 | 1 | Não | `assets/ganyu/source/ganyu.zip` |
| 26 | **2,268** | 0,713 | **6** | Sim | `screenshots/scene_loaded.png` |
| 27 | **2,179** | 0,565 | 4 | Sim | `screenshots/lookdev/raiden_studio_nometal.png` |
| 28 | **2,178** | 0,564 | 4 | Sim | `screenshots/lookdev/raiden_studio_ramp.png` |
| 29 | **2,168** | 0,000 | 1 | Não | `assets/ayaka/textures/服.png` |
| 30 | **2,145** | 0,559 | 4 | Sim | `screenshots/lookdev/raiden_studio_nocomp.png` |

### 5.2 Impacto dos checkpoints (`--all`, 77 commits)
Quando incluímos `refs/t3/*`, capturas individuais chegaram a acumular **15 a 21 versões** no `.git` (ex.: `raiden_outdoor_ramp.png` com 15 versões = `15,51 MiB`; `raiden_outdoor_sunset.png` com 15 versões = `15,21 MiB`; `screenshots/scene_loaded.png` com **21 versões** = `7,32 MiB`).

---

## 6. Linha do tempo dos 19 commits de `main`

As colunas A/M/D indicam caminhos adicionados, modificados e removidos em relação ao primeiro pai. Nas linhas 13 a 18, a coluna final conta caminhos PNG adicionados ou modificados em `screenshots/`, incluindo `scene_loaded.png`. Cada conteúdo compartilhado ocupa um único blob.

| # | Hash | Data | Novos blobs (disco) | A / M / D | Mensagem e mudanças relevantes |
| ---: | --- | --- | ---: | --- | --- |
| 1 | `eadf7c4` | 2026-09-11 | **+8,40 MiB** | 46/0/0 | `ok` — `assets/raiden-shogun/` (`8,17 MiB`), `screenshot.png` (`0,21 MiB`), `scenes/raiden-shogun.tscn7632012164.tmp` |
| 2 | `2051119` | 2026-09-11 | **+16,60 MiB** | 19/8/0 | `ok` — `Ayaka.zip` (`8,06 MiB`), `ganyu.zip` (`2,32 MiB`), `assets/{ayaka,ganyu}/textures/*` (`5,73 MiB`), `screenshot.png` (`0,48 MiB`), `.vscode/settings.json` |
| 3 | `b614cb4` | 2026-09-12 | +0,01 MiB | 16/5/1 | `ok` — Refatoração de código; removeu `.tmp` |
| 4 | `ffdc054` | 2026-09-12 | +0,02 MiB | 16/10/14 | `Add .NET project files and update shader application scripts` — Limpo |
| 5 | `bcb0690` | 2026-09-12 | **+33,80 MiB** | 54/0/0 | `ok` — `docs/images/` (**29,25 MiB** em 5 GIFs + **4,53 MiB** em 23 JPGs + 23 `.import`) |
| 6 | `d7f5148` | 2026-09-13 | +0,14 MiB | 7/19/2 | `ok` — Adicionou `looks/` (`0,10 MiB`), removeu `screenshot.png` |
| 7 | `9175372` | 2026-09-13 | +0,09 MiB | 8/15/0 | `ok` — Código e looks |
| 8 | `85a04ac` | 2026-09-13 | +0,04 MiB | 0/13/0 | `Implement terminator dithering and enhance shader parameters` — Limpo |
| 9 | `935bbf5` | 2026-09-13 | +0,03 MiB | 8/0/0 | `ok` — Limpo |
| 10 | `2e8d031` | 2026-09-13 | +0,05 MiB | 3/21/0 | `Enhance shader functionality and documentation` — Comitou `tools/__pycache__/check_shade_coverage.cpython-314.pyc` |
| 11 | `41987ac` | 2026-09-13 | +0,06 MiB | 3/21/0 | `Refactor shader and documentation for improved character rendering` — Limpo |
| 12 | `956397b` | 2026-09-13 | **+22,64 MiB** | 42/5/0 | `Update character lineup and screenshot functionality` — Descompactou `Ayaka.glb`, `Ayaka.fbx`, `ganyu.fbx` e texturas em `assets/*/source/` mantendo os `.zip`s antigos |
| 13 | `3f82fd5` | 2026-10-04 | **+20,81 MiB** | 96/5/0 | `ok` — Primeiras 95 capturas em `screenshots/` e um marcador `.gdignore`. |
| 14 | `b60294e` | 2026-11-06 | **+87,38 MiB** | 377/32/126 | `changes` — 300 PNGs adicionados ou modificados e 15 logs. Saíram 94 capturas antigas, os ZIPs e `assets/*/textures/*`. |
| 15 | `af791f6` | 2026-12-14 | **+8,95 MiB** | 34/21/0 | `ok` — 21 PNGs, dos quais 20 em `screenshots/lookdev/`. |
| 16 | `8a6ffb1` | 2026-12-16 | **+59,17 MiB** | 168/43/0 | `ok` — 125 PNGs. Também adicionou quatro imagens em `docs/analise-p35/`, três delas com conteúdo compartilhado com as capturas. |
| 17 | `c4b3a2e` | 2026-12-17 | **+39,36 MiB** | 39/74/0 | `feat(raiden): add day-night lighting and refined reflections` — 86 PNGs. |
| 18 | `4874e9b` | 2026-12-19 | **+173,87 MiB** | 208/231/0 | `show` — 404 PNGs, dos quais 403 em `screenshots/lookdev/`. Maior acréscimo de blobs do histórico. |
| 19 | `d27d95f` | 2026-12-19 | +0,00 MiB | 973/8/37 | `Merge pull request #1 from Tamicktom/experimentation-1` — Árvore idêntica à do segundo pai, `4874e9b`. |

<a id="recalculo"></a>
## 7. Como reproduzir os cenários sem reescrever o histórico

Executar na raiz com Python 3 e o commit original disponível. O código percorre todas as árvores dos 19 commits, inclusive caminhos com espaços e caracteres não ASCII. Para cada cenário, soma cada identificador mantido uma vez, mesmo que ele também apareça em caminhos excluídos. A tabela do [índice](README.md) usa os objetos soltos do levantamento. Em outro clone, o empacotamento pode mudar `objectsize:disk`. O cálculo não prevê deltas futuros, metadados, novos commits ou espaço alocado no volume.

```python
from collections import defaultdict
from subprocess import check_output

def git(*args, data=None):
    return check_output(["git", *args], input=data)

base = "d27d95ff52b3744d80a757fd15216a231d9f51fe"
paths = defaultdict(set)
for rev in git("rev-list", base).splitlines():
    for row in git("ls-tree", "-rz", rev).split(b"\0")[:-1]:
        header, path = row.split(b"\t", 1)
        _, kind, oid = header.split()
        if kind == b"blob":
            paths[path.decode()].add(oid)

oids = set().union(*paths.values())
sizes = git("cat-file", "--batch-check=%(objectname) %(objectsize:disk)",
            data=b"\n".join(oids) + b"\n")
size = {oid: int(n) for oid, n in (line.split() for line in sizes.splitlines())}

def report(label, excluded):
    kept = set().union(*(ids for p, ids in paths.items() if not excluded(p)))
    print(label, len(kept), round(sum(size[i] for i in kept) / 2**20, 4))

def common(p):
    return p in {"screenshot.png", "screenshot.png.import",
                 "scenes/raiden-shogun.tscn7632012164.tmp",
                 ".vscode/settings.json"} or p.endswith(".pyc") or "__pycache__" in p.split("/")

def revised(p, external):
    if p.startswith("screenshots/"):
        return p != "screenshots/.gdignore" and not p.startswith("screenshots/lookdev/before_ganyu_ayaka/")
    if p.startswith("assets/"):
        return external or "/textures/" in p or p.endswith(".zip")
    return common(p) or p.startswith("docs/images/")

def scenario_b(p):
    return common(p) or p.startswith(("screenshots/", "assets/"))

def scenario_c(p):
    return scenario_b(p) or p.startswith("docs/images/")

def scenario_d(p):
    return scenario_c(p) or (p.startswith("docs/analise-p35/") and p.endswith(".png"))

report("main", lambda p: False)
report("B", scenario_b)
report("C", scenario_c)
report("D", scenario_d)
report("E parcial", lambda p: scenario_d(p) or p.startswith((
    "looks/face/", "looks/emission/", "looks/material_id/", "looks/details/raiden_ao_",
    "looks/details/raiden_hair_light.png", "looks/raiden_face_shadow.png",
    "looks/raiden_hair_highlight.png")))
report("E integral", lambda p: scenario_d(p) or
       (p.startswith("looks/") and p.endswith((".png", ".png.import"))))
report("Com modelos", lambda p: revised(p, False))
report("Sem modelos", lambda p: revised(p, True))
```

O cenário E integral inclui os dois PNGs da raiz de `looks/` e seus `.import`. Os padrões anteriores `looks/**/*.png` e `looks/**/*.png.import` exigem uma barra adicional e deixam esses quatro caminhos de fora. A [implementação do git-filter-repo](https://github.com/newren/git-filter-repo/blob/main/git-filter-repo) compara os padrões com `fnmatch.fnmatch`. Os testes de prefixo e sufixo acima descrevem a intenção do cenário. Nenhuma das variantes E é recomendada.
