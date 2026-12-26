# Modelos opcionais e restauração local

A [demonstração com robôs](../README.md#standalone-demo) usa geometria, paletas e rampas geradas em memória. Pode abrir o projeto sem `assets/`, `looks/` e `model-inbox/`. Use `-- --demo` para obter o mesmo resultado numa instalação completa. As exportações Linux e Windows Desktop usam os robôs. Não copie os modelos para a pasta de distribuição.

## Preparar as personagens

Use Godot 4.7 .NET, SDK .NET 8, Python 3.11+ e Pillow 12.1+. Defina `GODOT` com o caminho do executável. Guarde os três ZIPs intactos nas pastas abaixo. Cada conversor verifica a [versão pelo SHA-256](../docs/comparacao-modelos-pmx.md#entradas-e-procedência). O Git ignora os pacotes e as saídas `official/`. Guarde uma cópia privada fora da árvore.

| ZIP em `model-inbox/` | Instalação em `assets/` | Texturas e aparência |
| --- | --- | --- |
| `ayaka/ayaka.zip` | `ayaka/official/Ayaka.glb` | `Ayaka_{发,服,肌,面}.png`. O slot da íris usa o atlas de cabelo. Preservar `looks/ayaka.tres` e seus mapas de ID, emissão, rosto e pescoço. |
| `ganyu/ganyu.zip` | `ganyu/official/Ganyu.glb` e `Ganyu.tres` | `Ganyu_{Face,Hair,Body}_Diffuse.png`. O conversor combina pele e roupa, gera os IDs e calcula os mapas de rosto e pescoço. |
| `raiden-shogun/shogun.zip` | `raiden-shogun/official/r2/` a `r8/` | O instalador monta a pose e a espada. Preservar toda a árvore. `r8/ready.txt` enumera `Raiden.scn`, 31 texturas e `Raiden.res`. |

Para reproduzir as personagens, mantenha `looks/` com os arquivos `.import` da mesma revisão. As três usam `looks/ramps/`. A Ayaka ainda depende dos mapas de referência já preparados. O ensaio sem os modelos anteriores preservou esses recursos. Os ZIPs por si só não reconstituem toda a árvore de referência.

Na raiz do projeto, prepare primeiro Ayaka e Ganyu. A validação integrada da Raiden confere o plano do pescoço das três.

```bash
dotnet build
python3 tools/prepare_ayaka.py
"$GODOT" --headless --path . --import
timeout -s INT 30 "$GODOT" --headless --path . -s res://tools/godot/check_ayaka_model.gd
python3 tools/prepare_ganyu.py --godot "$GODOT"
python3 tools/prepare_raiden.py --godot "$GODOT"
```

Sem `--godot`, o preparo da Raiden gera apenas prévias. Verifique o caminho de cada modelo no log. Um robô indica que a personagem não foi carregada. Os [testes da Ayaka](../docs/migracao-ayaka.md#reproducao), [da Ganyu](../docs/migracao-ganyu.md#preparar-e-reverter) e [da Raiden](../docs/migracao-raiden.md#reproduzir-r8) exigem as conversões corretas.

## Importação e bakes

- Guarde os pares recurso e `.import` com os UIDs originais. Restaure-os antes de importar numa cópia sem `.godot/`. Respeite caixa, espaços e caracteres Unicode. Preserve as escalas das instâncias de cena. Os GLBs locais entram como `PackedScene`, escala de raiz 1, tangentes, LODs e malhas de sombra habilitados.
- O [conversor comum](../tools/static_pmx.py) configura os mapas de dados sem perdas (`compress/mode=0`), sem mipmaps e com `detect_3d/compress_to=0`. O albedo usa mipmaps, em geral com `compress/mode=2`. Os albedos de precisão da Raiden usam `0` com mipmaps. O gerador respeita configurações existentes.
- Os bakes dependem da pose, dos UVs e dos nomes de textura. Para a [Ayaka local](../docs/migracao-ayaka.md#reproduzir-as-comparações), use `Ayaka_面` e `Ayaka_肌` e compare saídas temporárias. Para Ganyu e Raiden, execute novamente os instaladores. Conserve separadas as referências antigas.

## Restaurar os controles antigos

Para reproduzir os controles da [base histórica](../docs/repo-cleanup-audit/02-assets-modelos-e-looks.md), use uma cópia privada da mesma revisão com `looks/` e **todos** os arquivos das pastas `source/`, incluindo importações e texturas auxiliares. Não misture arquivos entre `source/` e `official/`.

| Pasta em `assets/` | Modelo e identificadores | Seleção depois de `--` |
| --- | --- | --- |
| `ayaka/source/` | `Ayaka.glb` e atlas prefixados por `Ayaka_`. O bake facial histórico usa `Ayaka.fbx` e `面`. Conserve também os PNGs sem prefixo e os BMPs. | `--ayaka-legacy` |
| `ganyu/source/` | `ganyu.fbx` e `Avatar_Girl_Bow_Ganyu_Tex_{Face,Hair,Body}_Diffuse.png` | `--ganyu-legacy` |
| `raiden-shogun/source/` | `raiden_shogun 2.glb` e `raiden_shogun 2_0.png` até `2_5.png`. Conserve `2_2` e `2_3` mesmo quando idênticos. | `--raiden-legacy` |

Depois de `dotnet build` e da importação, execute `tools/godot/check_{ayaka,ganyu,raiden}_model.gd` individualmente, com a opção correspondente. Para a reversão visual completa, siga o [controle da R8](../docs/migracao-raiden.md#reproduzir-r8). A [auditoria](../docs/repo-cleanup-audit/README.md) separa a preparação da demonstração da remoção dos arquivos e da decisão de publicação.
