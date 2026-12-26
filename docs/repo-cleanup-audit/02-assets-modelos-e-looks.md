# 02 — Modelos 3D (`assets/`), Mapas (`looks/`), Materiais e Configurações

Voltar ao [índice da auditoria](README.md).

---

## 1. `assets/` — Inventário Completo (52 arquivos rastreados, **44,05 MiB** no HEAD / **46,90 MiB** no histórico)

**Revisão de 20/12/2026, base `d27d95f`.** Os 44,05 MiB somam os arquivos da árvore atual. Os blobs únicos comprimidos ocupam 29,92 MiB nessa árvore e 46,90 MiB em toda a história de `main`.

### Procedência e limites da verificação

A pasta não traz arquivo separado de licença ou instruções de distribuição. A inspeção local identificou os seguintes indícios.

- **Raiden Shogun.** O campo `asset.extras` do GLB identifica `aphc3146original`, o [modelo no Sketchfab](https://sketchfab.com/3d-models/raiden-shogun-10cb6bea8c364c6dba824ac927dd7a7e) e [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Esses campos registram a declaração do upload. A cadeia de autorização dos componentes não foi verificada.
- **Ayaka.** O GLB identifica `Khronos glTF Blender I/O v5.2.40` como exportador. Essa informação, os nomes das texturas e a presença do FBX não comprovam a origem ou a licença de cada arquivo.
- **Ganyu.** Os nomes `Avatar_Girl_Bow_Ganyu_Tex_*_Diffuse.png` identificam as texturas usadas com o FBX. A origem e os termos de redistribuição permanecem pendentes.

**Recomendação técnica.** Enquanto houver dúvida, manter os modelos fora da distribuição pública. Registrar separadamente as permissões aplicáveis aos mapas derivados e às capturas. O inventário identifica dependências e não determina titularidade ou autorização jurídica.

### 1.1 `assets/ayaka/source/` — 30 arquivos (`32,36 MiB`, 15 arquivos + 15 `.import`)

| Arquivo | Tamanho | Especificação | Uso no projeto |
| --- | ---: | --- | --- |
| `Ayaka.glb` (+ `.import`) | 10,56 MiB | GLB (embute 5 PNGs) | **USADO** por `scenes/ayaka.tscn:3`, `inspect_neck_geometry.gd`, `bake_face_neck_blend.gd` |
| `Ayaka.fbx` (+ `.import`) | 10,43 MiB | FBX | **SÓ PARA BAKE** (`bake_face_map.gd`, `AGENTS.md:110`); não entra em nenhuma cena |
| `Ayaka_服.png` (+ `.import`) | 3,06 MiB | 2048² RGBA (extraído do GLB) | **USADO** pelo GLB + `generate_material_id.py:42`, `generate_emission_mask.py:40` |
| `Ayaka_发.png` (+ `.import`) | 1,81 MiB | 2048² RGBA (extraído do GLB) | **USADO** pelo GLB + `generate_material_id.py:41` |
| `Ayaka_面.png` (+ `.import`) | 1,25 MiB | 2048² RGBA (extraído do GLB) | **USADO** pelo GLB + `bake_face_neck_blend.gd` |
| `Ayaka_肌.png` (+ `.import`) | 265,8 KiB | 2048² RGBA (extraído do GLB) | **USADO** pelo GLB + `bake_face_neck_blend.gd` |
| `Ayaka_sph.png` (+ `.import`) | 55,5 KiB | 2048² RGBA (sphere map MMD) | Uso direto não identificado. Duplicata idêntica (SHA-256) de `sph.png` |
| `服.png` (+ `.import`) | 2,45 MiB | 2048² RGBA (textura do FBX) | **NÃO USADO em runtime** (só pelo `Ayaka.fbx`) |
| `发.png` (+ `.import`) | 1,37 MiB | 2048² RGBA (textura do FBX) | **NÃO USADO em runtime** (só pelo `Ayaka.fbx`) |
| `面.png` (+ `.import`) | 888,6 KiB | 2048² RGBA (textura do FBX) | **SÓ PARA BAKE** (`Ayaka.fbx` em `bake_face_map.gd`) |
| `肌.png` (+ `.import`) | 164,1 KiB | 2048² RGBA (textura do FBX) | **NÃO USADO em runtime** (só pelo `Ayaka.fbx`) |
| `sph.png` (+ `.import`) | 55,5 KiB | 2048² RGBA (sphere map MMD) | Uso direto não identificado. Duplicata exata de `Ayaka_sph.png` |
| `hair.bmp`, `skin.bmp`, `toon_defo.bmp` (+ 3 `.import`) | 6,9 KiB | BMPs LUT do MMD | Sem referência explícita identificada no código. Conferir a importação antes de descartar. |

### 1.2 `assets/raiden-shogun/source/` — 14 arquivos (`7,11 MiB`, 7 arquivos + 7 `.import`)

| Arquivo | Tamanho | Especificação | Uso no projeto |
| --- | ---: | --- | --- |
| `raiden_shogun 2.glb` (+ `.import`) | 4,05 MiB | GLB (embute 6 PNGs) | **USADO** por `scenes/raiden-shogun.tscn:3`, bakes de rosto/cabelo/roupa/pescoço |
| `raiden_shogun 2_0.png` (+ `.import`) | 198,5 KiB | 1024² RGB (rosto) | **USADO** pelo GLB + bakes de rosto/pescoço |
| `raiden_shogun 2_1.png` (+ `.import`) | 460,3 KiB | 1024² RGB (cabelo) | **USADO** pelo GLB + `generate_material_id.py:36` |
| `raiden_shogun 2_2.png` (+ `.import`) | 833,6 KiB | 1024² RGB (corpo) | **USADO** pelo GLB + `generate_material_id.py:37`, `generate_emission_mask.py:33` |
| `raiden_shogun 2_3.png` (+ `.import`) | 833,6 KiB | 1024² RGB (vestido) | **DUPLICATA EXATA** (SHA-256) de `2_2.png`; lida por `generate_material_id.py:38` |
| `raiden_shogun 2_4.png` (+ `.import`) | 231,3 KiB | 1024² RGB (pernas) | **USADO** pelo GLB + `generate_material_id.py:39`, `bake_face_neck_blend.gd` |
| `raiden_shogun 2_5.png` (+ `.import`) | 563,0 KiB | 1024² RGB (arma) | **USADO** pelo GLB + `generate_material_id.py:40`, `generate_emission_mask.py:92` |

### 1.3 `assets/ganyu/source/` — 8 arquivos (`4,59 MiB`, 4 arquivos + 4 `.import`)

| Arquivo | Tamanho | Especificação | Uso no projeto |
| --- | ---: | --- | --- |
| `ganyu.fbx` (+ `.import`) | 3,14 MiB | FBX | **USADO** por `scenes/ganyu.tscn:3`, `inspect_neck_geometry.gd`, bakes de rosto/pescoço |
| `Avatar_Girl_Bow_Ganyu_Tex_Body_Diffuse.png` (+ `.import`) | 724,1 KiB | 1024² RGBA (alfa = glow) | **USADO** pelo FBX + `generate_material_id.py:44` + `bake_face_neck_blend.gd` |
| `Avatar_Girl_Bow_Ganyu_Tex_Hair_Diffuse.png` (+ `.import`) | 515,4 KiB | 1024² RGBA | **USADO** pelo FBX + `generate_material_id.py:43` |
| `Avatar_Girl_Bow_Ganyu_Tex_Face_Diffuse.png` (+ `.import`) | 243,6 KiB | 1024² RGBA | **USADO** pelo FBX + bakes de rosto/pescoço |

**Proposta para `assets/`.** Arquivar a estrutura completa com os 26 pares de recursos e `.import`. Na variante com modelos, manter os arquivos atuais e retirar os ZIPs e diretórios históricos `textures/` após validar os geradores. Na variante pública sem modelos, retirar também os arquivos atuais após testar a demonstração descrita na seção 5.2. Não excluir arquivos só por terem conteúdo idêntico. O importador e as ferramentas podem depender dos dois nomes.

---

## 2. `looks/` — Dependências de geração (73 arquivos, **1,00 MiB** no HEAD / **1,01 MiB** em `main`)

Embora `looks/` seja muito leve (`~1 MiB` no total), é importante separar o que é **autorado/procedural** do que é **derivado das malhas/texturas em `assets/`**:

| Grupo | Arquivos | Tamanho | Gerador | Precisa de `assets/`? | Classificação |
| --- | --- | ---: | --- | :---: | --- |
| `looks/*.tres` (`ayaka`, `ganyu`, `raiden_shogun`) | 3 `.tres` | 15,7 KiB | Manual (texto Godot) | Não (mas aponta para os PNGs de `looks/`) | **MANTER** (ou manter como exemplo/template) |
| `looks/ramps/*.png` (+ `.import`) | 3 PNG + 3 `.import` | 5,7 KiB | `tools/generate_shadow_ramps.py` | **NÃO** (100% procedural) | **MANTER** (LUTs geradas em código) |
| `looks/details/` (subconjunto Python: `raiden_{body,cloth_shadow,face,face_light,face_relief,head,weapon}.png`) | 7 PNG + 7 `.import` | 211 KiB | `tools/generate_raiden_details.py` | **NÃO** (polígonos/curvas em código) | **MANTER ou regenerar** (original, mas calibrado para UV da Raiden) |
| `looks/details/` (subconjunto Godot: `raiden_hair_light.png`, `raiden_ao_{body,dress,metal}.png`) | 4 PNG + 4 `.import` | 174 KiB | `bake_raiden_hair.gd`, `bake_raiden_outfit.gd` | **SIM** (`raiden_shogun 2.glb`) | **Derivado de `assets/`** — regenerável |
| `looks/face/*.png` (`*_face_shadow.png` ×3, `*_neck_blend*.png` ×4) | 7 PNG + 7 `.import` | 274 KiB | `bake_face_map.gd`, `bake_face_neck_blend.gd` | **SIM** (GLB/FBX dos 3) | **Derivado de `assets/`** — regenerável |
| `looks/material_id/*.png` (9 máscaras) | 9 PNG + 9 `.import` | 108 KiB | `tools/generate_material_id.py` | **SIM** (9 PNGs de `assets/`) | **Derivado de `assets/`** — regenerável |
| `looks/emission/*.png` (3 máscaras) | 3 PNG + 3 `.import` | 79 KiB | `tools/generate_emission_mask.py` | **SIM** (3 PNGs de `assets/`) | **Derivado de `assets/`** — regenerável |
| `looks/raiden_hair_highlight.png` | 1 PNG + 1 `.import` | 49,5 KiB | [Gerador do cabelo](../../tools/generate_raiden_hair_highlight.py) | Sim | Caminho antigo ausente. A [orientação de entrada](#orientacao) precisa ser preservada. |
| `looks/raiden_face_shadow.png` (raiz) | 1 PNG + 1 `.import` | 103,8 KiB | Sem gerador equivalente confirmado | A verificar | Legado A/B de `facemap_old`. O carregamento ocorre antes da seleção das variantes. |

**Manter `looks/` integralmente** se as permissões forem compatíveis (ou preservá-lo integralmente no pacote privado na distribuição sem modelos). O recurso da Raiden (`looks/raiden_shogun.tres`) referencia os mapas diretamente. Para os mapas de dados, preservar as configurações de importação sem perdas e sem mipmaps descritas nas [instruções do projeto](../../AGENTS.md#lookdev-sweeps). A existência de um gerador não comprova que um novo bake reproduza o PNG atual. O gerador histórico `tools/generate_raiden_face_shadow.py` em `3f82fd5` descreve a própria saída como um teste que não substitui o mapa legado da raiz.

<a id="orientacao"></a>
### 2.1 Evidência local sobre o brilho do cabelo

O [gerador](../../tools/generate_raiden_hair_highlight.py) lê `assets/raiden-shogun/textures/gltf_embedded_1.png`, ausente na ponta de `main`. Comparando os índices 0 a 5 de `3f82fd5` com os respectivos PNGs de `source/` em `d27d95f`, os seis pares coincidiram em RGB após inverter verticalmente o atlas atual. O gerador também exclui uma região pelas coordenadas dos pixels. Por isso, a inversão precisa ocorrer **na entrada, antes da classificação**.

| Entrada para o gerador de `d27d95f` | Pixels RGB diferentes da máscara versionada de 1024 × 1024 |
| --- | ---: |
| `gltf_embedded_1.png` de `3f82fd5` | 0 |
| `raiden_shogun 2_1.png`, substituição direta sugerida em 19/12 | **128.007** |
| `raiden_shogun 2_1.png` com inversão vertical antes do processamento | **0** |

**Correção proposta, ainda não aplicada.** Usar o atlas atual e aplicar `Image.Transpose.FLIP_TOP_BOTTOM` somente no gerador dessa máscara. Manter o atlas compartilhado e os demais geradores intactos. Exigir zero diferenças em RGB e conferir o A/B `ramp` e `nohairmask` no Godot antes de filtrar as entradas antigas.

Para reproduzir na raiz da árvore original com `python3 -B` e Pillow com `get_flattened_data`, executar o trecho abaixo. Ele intercepta a gravação da imagem e a criação de diretórios. A mensagem `wrote` vem do gerador e aparece mesmo sem gravação. Após a correção, testar o fluxo normal em cópia isolada, sem uma segunda inversão.

```python
from io import BytesIO
from pathlib import Path
from subprocess import check_output
from unittest.mock import patch
from PIL import Image, ImageChops
from tools import generate_raiden_hair_highlight as generator

def read_image(rev, path):
    return Image.open(BytesIO(check_output(["git", "show", f"{rev}:{path}"]))).convert("RGB")

for i in range(6):
    old = read_image("3f82fd5", f"assets/raiden-shogun/textures/gltf_embedded_{i}.png")
    current = read_image("d27d95f", f"assets/raiden-shogun/source/raiden_shogun 2_{i}.png")
    flipped = current.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    assert old.size == flipped.size and old.tobytes() == flipped.tobytes()
    if i == 1:
        inputs = (old, current, flipped)

reference = read_image("d27d95f", "looks/raiden_hair_highlight.png")
for label, texture in zip(("original", "direta", "invertida"), inputs):
    with patch.object(Image, "open", return_value=texture), patch.object(Path, "mkdir"), \
            patch.object(Image.Image, "save", autospec=True) as save:
        generator.main()
        result = save.call_args.args[0]
    assert result.size == reference.size
    diff = ImageChops.difference(result.convert("RGB"), reference)
    print(label, sum(any(pixel) for pixel in diff.get_flattened_data()))
```

O teste verifica a reprodução da máscara existente. A equivalência da renderização final ainda precisa ser avaliada em Forward+.

---

## 3. `materials/` — Inventário Completo (9 arquivos, **17,6 KiB**)

**100% genérico, reutilizável e livre de `assets/` — MANTER TUDO.**

- `materials/compositor/toon_outline_effect.tres` (599 B)
- `materials/presets/{cloth,face,hair,iris,metal,weapon}.tres` (6 arquivos, ~4,8 KiB)
- `materials/textures/metal_matcap.png` + `.import` (`12,3 KiB`) — gerado matematicamente por `tools/generate_metal_matcap.py`.

---

## 4. Raiz, Configurações, IDE e Higiene

| Arquivo / Pasta | Situação | Problema / Ação recomendada |
| --- | --- | --- |
| `.gitignore` | Rastreado | Ampliar a cobertura conforme o [plano](04-plano-de-execucao-sugerido.md). Ignorar os modelos apenas na opção sem modelos. |
| `.vscode/settings.json` | Rastreado | Contém caminho pessoal. Retirar e ignorar o arquivo. O [AGENTS.md](../../AGENTS.md) também contém o caminho do executável. Se a meta incluir anonimização, revisar o texto e suas versões históricas à parte. |
| `tools/__pycache__/check_shade_coverage.cpython-314.pyc` | **Rastreado** (4,2 KiB) | Bytecode Python comitado por acidente no commit `2e8d031`. **Remover do histórico** e ignorar `__pycache__/` + `*.pyc`. |
| `export_presets.cfg` | Rastreado (2 KiB) | **Limpo** (sem credenciais ou caminhos absolutos; já exclui `screenshots/*,tools/*,docs/*,builds/*`). Manter. |
| `builds/` | Vazio (ignorado) | Nenhum arquivo rastreado ou não rastreado. OK. |
| `project.godot`, `*.csproj`, `*.sln`, `icon.svg*`, `.editorconfig`, `.gitattributes` | Rastreados | Todos limpos. Manter. |

---

## 5. Dependências das cenas e ferramentas

### 5.1 Referências diretas na base auditada `d27d95f`

A lista abaixo retrata a revisão anterior às conversões. A [situação de 26/12](#demo) substitui o diagnóstico de carregamento das cenas.

- **Cenas (`scenes/`):**
  - `scenes/ayaka.tscn:3` → `res://assets/ayaka/source/Ayaka.glb`
  - `scenes/ganyu.tscn:3` → `res://assets/ganyu/source/ganyu.fbx`
  - `scenes/raiden-shogun.tscn:3` → `res://assets/raiden-shogun/source/raiden_shogun 2.glb`
  - [A cena principal](../../scenes/main.tscn) instancia as três personagens. O [estúdio](../../scenes/raiden_studio.tscn) e o [jardim](../../scenes/raiden_outdoor.tscn) instanciam a Raiden.
- **Scripts C#** dependem dessas cenas, mesmo sem caminhos diretos para `assets/`.
  - [RaidenStudio.cs](../../scripts/RaidenStudio.cs) procura `Characters/RaidenShogun` em `GetNode<ApplyCharacterLook>`. Se a cena falhar, esse nó pode faltar. O comportamento sem os modelos ainda precisa ser testado.
  - [LookdevSweep.cs](../../scripts/LookdevSweep.cs) carrega `res://looks/raiden_face_shadow.png` em `BuildVariants` antes de filtrar as variantes. A ausência do arquivo pode gerar erro mesmo quando `facemap_old` não foi selecionada.
- **Ferramentas (`tools/`):**
  - `tools/generate_material_id.py:36-44`
  - `tools/generate_emission_mask.py:33,40,92`
  - `tools/generate_raiden_hair_highlight.py:15` *(já quebrado)*
  - `tools/godot/bake_raiden_hair.gd:4`, `bake_raiden_outfit.gd:3`, `inspect_neck_geometry.gd:6`
  - `tools/godot/bake_face_map.gd`, `bake_face_neck_blend.gd` (via argumento CLI `model=`)
  - `tools/godot/check_{character_mask,head_shadow,lighting_cycle,face_neck_plane}.gd` (via cenas)

<a id="demo"></a>
### 5.2 Demonstração independente e restauração em 26/12/2026

O [carregador](../../scripts/LocalCharacterModel.cs) agora seleciona modelo e aparência por caminhos opcionais. A [Ayaka](../../scenes/ayaka.tscn) também deixou de exigir `looks/ayaka.tres` ao interpretar a cena. Os nós que o estúdio e o jardim procuram continuam presentes. O [lookdev](../../scripts/LookdevSweep.cs) dispensa o mapa facial antigo na demonstração.

1. O [guia de restauração](../../assets/README.md) identifica pacotes, texturas, importação, bakes e dependências. Conservar os originais e seus `.import` em arquivo privado para reproduzir o controle histórico, inclusive o FBX da Ayaka.
2. A [demonstração](../../README.md#standalone-demo) usa malhas próprias nas três cenas sem `assets/` ou `looks/`. O [validador](../../tools/validate_demo.py) testa uma cópia sem cache e, com `--exports`, inspeciona os pacotes gerados a partir da árvore completa.
3. Os [ensaios](../references.md#demo) incluíram instalação parcial e preparo dos três ZIPs sem os modelos históricos. A restauração das personagens ainda depende de mapas em `looks/`. A exclusão dos mapas nos pacotes dos robôs não resolve a distribuição desses arquivos no repositório.

Repetir os testes em clones do conteúdo final. O [roteiro de execução](04-plano-de-execucao-sugerido.md) mantém separadas a seleção do material a arquivar e a reescrita do histórico.
