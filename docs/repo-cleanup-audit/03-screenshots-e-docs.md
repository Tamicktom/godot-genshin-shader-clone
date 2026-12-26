# 03 — Screenshots (`screenshots/`), Mídias em `docs/` e Higiene Geral

Voltar ao [índice da auditoria](README.md).

---

## 1. Capturas e evidências em `screenshots/`

**Base `d27d95f`, revisão de 20/12/2026.** A árvore versionada tem 675 arquivos (268,76 MiB). Na cópia local, `scene_loaded.png` foi modificado e a soma caiu para 268,40 MiB. Os blobs de todo o histórico de `main` somam 387,63 MiB nessa pasta. Os 790,14 MiB do levantamento de 19/12 incluem checkpoints locais.

Dos 94 caminhos antigos de captura que já saíram da árvore, 37 estavam na raiz e 57 nas subpastas `ambient/`, `debug/`, `face_yaw/`, `metal/` e `outline/`. Juntos somam 20,64 MiB no [histórico original](01-historico-git-e-blobs.md).

### 1.1 Estrutura atual de `screenshots/`

| Subpasta | Arquivos | Tamanho no checkout | Conteúdo |
| --- | ---: | ---: | --- |
| `screenshots/` (raiz) | 2 | 0,35 MiB | `.gdignore` (0 B) + `scene_loaded.png` (363,3 KiB) |
| `screenshots/lookdev/` (diretos) | 642 | 263,28 MiB | 642 PNGs de varreduras e comparações (`raiden_studio_*`: 303 / `117,1 MiB`; `raiden_outdoor_*`: 56 / `45,9 MiB`; `raiden_face_*`: 79 / `24,1 MiB`; `ayaka_face_*`: 54 / `19,3 MiB`; `ganyu_face_*`: 57 / `18,5 MiB`; demais enquadramentos e `_compare_*.png`: 93 / `38,4 MiB`) |
| `screenshots/lookdev/before_ganyu_ayaka/` | 16 | 4,73 MiB | 16 PNGs de baseline histórico de pescoço (Ayaka/Ganyu) |
| `screenshots/lookdev/neck_validation/` | 15 | 0,03 MiB | 15 arquivos `.log` de validação |
| **Total** | **675** | **268,40 MiB** | **659 `.png`, 15 `.log`, 1 `.gdignore`** |

### 1.2 O que preservar

A classificação inicial de 194 arquivos como órfãos foi retirada. Os scripts inferem nomes e alguns documentos apontam para diretórios inteiros. Uma busca literal não identifica todas as dependências.

| Destino proposto | Quantidade | Motivo |
| --- | ---: | --- |
| Manter `screenshots/.gdignore` | 1 | Evita que o Godot importe os resultados das varreduras. |
| Preservar `before_ganyu_ayaka/` completo | 16 | Originais anteriores à implementação, distribuídos em quatro vistas com quatro variantes cada. |
| Retirar do histórico após selecionar evidências e migrar referências | 643 | `scene_loaded.png` e 642 capturas e comparações. Arquivar montagens sem receita de reprodução antes de filtrar. |
| Arquivar `neck_validation/` e retirar os logs de trabalho do Git | 15 | A [validação do pescoço](../face-neck-validation.md) cita esses registros. Preservar resultados e origem em local recuperável. |

O [LookdevSweep](../../scripts/LookdevSweep.cs) produz as capturas de comparação no Godot. [CaptureSceneScreenshot](../../scripts/CaptureSceneScreenshot.cs) grava `scene_loaded.png` fora do modo de varredura. Os programas `tools/check_*.py` leem os resultados. Por exemplo, [check_face_bands.py](../../tools/check_face_bands.py) usa 151 caminhos distintos e 89 deles já faltam em `d27d95f`. Gerar as séries exigidas antes de executar a verificação.

<a id="originais"></a>
### 1.3 Originais de Ganyu e Ayaka

Preservar os **16 PNGs** de `screenshots/lookdev/before_ganyu_ayaka/`. São 12 blobs únicos, 3,12 MiB comprimidos. Os arquivos `ramp` e `noneckblend` de cada vista têm conteúdo idêntico, mas os testes usam os dois nomes.

- [check_face_neck_preservation.py](../../tools/check_face_neck_preservation.py) abre os quatro `{ayaka,ganyu}_face_neck_{l,r}_m120_noneckblend.png` e compara cada um com a captura atual. O diretório de referência deve ser independente.
- Os [dois controles negativos](../face-neck-validation.md) usam os prefixos `ganyu_face_neck_r_m120` e `ayaka_face_neck_l_m120`. Para cada `_ramp.png`, [check_face_neck_seam.py](../../tools/check_face_neck_seam.py) também abre `_rampid.png`, `_neckblend.png` e `_noneckblend.png` na mesma pasta. São seis caminhos adicionais aos quatro anteriores, totalizando **pelo menos dez**.
- Guardar os seis restantes permite repetir os testes dos dois lados. O primeiro commit de `main` com esses originais, `b60294e`, já inclui a implementação. Uma nova varredura não substitui os registros independentes.

**Resultado na revisão de 20/12, usando os arquivos existentes.** O teste de preservação retornou 0 para as três personagens, com quatro originais idênticos pixel a pixel. Os dois controles retornaram 2, como esperado. Ganyu apresentou apenas cinco pares válidos e Ayaka manteve salto mediano de 42,00 nos dois lados da comparação. Verificar as mensagens, pois a ausência de arquivos também pode produzir código 2.

```bash
python3 -B tools/check_face_neck_preservation.py
python3 -B tools/check_face_neck_seam.py screenshots/lookdev/before_ganyu_ayaka/ganyu_face_neck_r_m120_ramp.png
python3 -B tools/check_face_neck_seam.py screenshots/lookdev/before_ganyu_ayaka/ayaka_face_neck_l_m120_ramp.png
```

Se os originais forem movidos para um pacote externo, registrar versão, hashes e instruções de restauração. Passar `--baseline-dir` ao primeiro comando e ajustar os dois caminhos dos controles. Manter as quatro variantes juntas. Não usar JPEG ou WebP com perdas nos testes. A [decisão P4.3.3](../decisions.md#p433) registra divergências em outra comparação histórica. O resultado acima não demonstra igualdade entre GPUs ou drivers.

### 1.4 Referências que precisam migrar

| Documento | Imagens embutidas, ocorrências | Links comuns, ocorrências | Destinos distintos |
| --- | ---: | ---: | --- |
| [README principal](../../README.md) | 37 | 91 | **114 arquivos em 128 ocorrências** |
| [Análise P3.5](../analise-p35/README.md) | 1 | 7 | 7 arquivos também citados no README |
| [Validação do pescoço](../face-neck-validation.md) | 0 | 5 | 3 montagens e 2 diretórios, além dos comandos da seção 1.3 |

No README principal, 35 arquivos distintos aparecem como imagens e 83 como links. Quatro estão nos dois grupos. Os 79 da contagem inicial eram destinos exclusivos de links comuns. Conferir todas as ocorrências, inclusive as repetidas.

O [AGENTS.md](../../AGENTS.md) menciona `scene_loaded.png` em texto. O plano de refatoração, a comparação com o estudo da Unity e o estudo URP também mencionam caminhos e comandos antigos. Sinalizar instruções históricas em vez de apresentá-las como reproduções atuais.

#### Lista dos 35 PNGs embutidos diretamente (`![]()`) no `README.md` (`21,38 MiB`)
- **Cena outdoor (`14` arquivos, `12,69 MiB`):** `raiden_outdoor_bust_{dbg_bounce,night,night_bounce,night_p42,p40,p42,ramp}.png`, `raiden_outdoor_feet_night{,_p41}.png`, `raiden_outdoor_wide_{interior,night,night_p40,sunset,twilight}.png`.
- **Cena studio (`21` arquivos, `8,69 MiB`):** `raiden_studio_face_{dbg_local,interior,interior_bounce,interior_p42,night,night_far,night_nolamp,sunset,sunset_p40}.png`, `raiden_studio_feet_interior{,_p41}.png`, `raiden_studio_turn_{60,90,95}_{p43,p431}.png` e `raiden_studio_turn_{65,115}_{p431,p432}.png` (10 arquivos).

Entre as montagens a revisar estão `_compare_{before_after,metal,neck,outline}.png` e `_compare_neck_{ganyu,ayaka,raiden}.png`. Registrar a receita ou arquivar os originais se a composição for necessária para interpretar os resultados.

---

## 2. `docs/` — Inventário Completo (71 arquivos, **36,00 MiB**)

| Subpasta | Arquivos | Tamanho | Conteúdo | Veredito |
| --- | ---: | ---: | --- | --- |
| `docs/` (raiz) | 6 `.md` | 74,8 KiB | `decisions.md`, `references.md`, `face-neck-validation.md`, `genshin-like-refactor-plan.md`, `shader-comparison-with-genshin-breakdown.md`, `genshin-impact-character-shader-breakdown.md` | **MANTER** *(revisar o espelho de Adrian Mendez se `docs/images/` sair)* |
| `docs/urp-reference-divergence/` | 8 `.md` | 67,0 KiB | Estudo técnico de divergências URP | **MANTER** |
| `docs/analise-p35/` | 1 `.md`, 1 `.gdignore`, **4 `.png`** | **1,88 MiB** | 4 capturas da Raiden no Godot (`sob-cobertura.png`, `rosto-sob-cobertura.png`, `sol-12.png`, `sol-72.png` — `435–508 KiB` cada), todas referenciadas em `docs/analise-p35/README.md` | **Manter os originais** como evidência local da P3.5 |
| **`docs/images/`** | **5 `.gif`, 23 `.jpg`, 23 `.jpg.import`** | **33,99 MiB** | Espelho integral das imagens do artigo ArtStation de Adrian Mendez (usadas **somente** em `docs/genshin-impact-character-shader-breakdown.md`) | Retirar após substituir as imagens e revisar o texto espelhado |

### 2.1 Por que `docs/images/` merece atenção especial (`33,99 MiB`)
1. **86% do peso está em apenas 5 GIFs gigantes (`29,33 MiB`):**
   - `docs/images/adrian-mendez-2.gif` — **6,80 MiB** (1202×715, 20 frames)
   - `docs/images/adrian-mendez-5.gif` — **6,44 MiB** (1202×715, 24 frames)
   - `docs/images/adrian-mendez-4.gif` — **6,26 MiB** (1202×715, 37 frames)
   - `docs/images/adrian-mendez-3.gif` — **5,19 MiB** (1202×715, 26 frames)
   - `docs/images/adrian-mendez-6.gif` — **4,63 MiB** (1202×715, 36 frames)
2. **Origem.** O [artigo de Adrian Mendez na ArtStation](https://www.artstation.com/artwork/wJZ4Gg) descreve uma reconstrução em Unity. Preservar o crédito, a ligação direta, as conclusões e os limites no [registro de fontes](../references.md) e na [comparação local](../shader-comparison-with-genshin-breakdown.md). Revisar os links ao espelho se ele for substituído por um resumo.
3. **Importação.** Os 23 arquivos `.jpg.import` acompanham a remoção das imagens. Manter `.gdignore` nas pastas de documentação que contêm apenas mídia para leitura.

---

## 3. Higiene de `tools/`, `scripts/`, `shaders/` e `.import`

- **`scripts/` (42 arquivos: 21 `.cs` + 21 `.cs.uid`, `217,9 KiB`):** **100% limpo.**
- **`shaders/` (16 arquivos: 5 `.gdshader`, 2 `.gdshaderinc`, 7 `.uid`, `toon_outline.glsl` + `.import`, `69,3 KiB`):** **100% limpo.**
- **`tools/` (45 arquivos, `151,0 KiB`):** 22 `.py` + 11 `.gd` + 11 `.gd.uid` limpos, **EXCETO 1 arquivo indesejado:**
  - `tools/__pycache__/check_shade_coverage.cpython-314.pyc` (`4,2 KiB`) — **remover do histórico e adicionar `__pycache__/` + `*.pyc` ao `.gitignore`.**

### Auditoria dos 87 arquivos `.import` no repositório (0 órfãos atualmente)

| Pasta | Qtd `.import` | Ação vinculada |
| --- | ---: | --- |
| `assets/{ayaka,ganyu,raiden-shogun}/` | 26 | Preservar com os recursos locais, inclusive no pacote externo da opção sem modelos |
| `docs/images/` | 23 | Retirar com as imagens do espelho |
| `looks/` | 35 | Manter os 35 pares de mapas e parâmetros |
| `icon.svg.import`, `materials/textures/metal_matcap.png.import`, `shaders/toon_outline.glsl.import` | 3 | **MANTER** |

---

## 4. Galeria e reprodução

Reservar 1–2 MiB para uma seleção de 6 a 12 imagens autorizadas em `docs/showcase/` com `.gdignore`. Priorizar uma vista geral, iluminação externa e interna, detalhe facial, materiais e contornos. Usar WebP ou JPEG apenas para apresentação. As imagens de referência dos testes e as quatro evidências da P3.5 permanecem sem perdas.

Para os demais exemplos, indicar cena, enquadramento, variante e comando correspondentes no README. Se a distribuição exigir imagens externas, registrar uma URL estável ou manter apenas os dados e as instruções. Verificar os links em clone novo, sem depender de capturas locais ignoradas.
