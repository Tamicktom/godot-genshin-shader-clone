# Ganyu no Godot a partir do pacote PMX

**21/12/2026 · Migração local validada na pose estática.** A [cena](../scenes/ganyu.tscn) usa o GLB e os mapas locais depois do preparo. A nova pose abre mais os braços e muda a posição das mãos e da Visão. Os olhos e a franja também diferem do FBX. Mantivemos o desenho do pacote e o shader compartilhado.

A [análise do ZIP](comparacao-modelos-pmx.md#ganyu) registra os créditos e as condições encontradas. A publicação individual ainda precisa de confirmação. A [decisão](decisions.md#ganyu-local) e as [fontes](references.md#ganyu-local) delimitam o que foi validado.

## Preparar e reverter

Na raiz do projeto, use Python 3.11 ou posterior, Pillow 12.1 ou posterior, o SDK .NET e Godot 4.7 .NET. Defina `GODOT` conforme o [guia local](../AGENTS.md#godot-this-linux). Coloque o ZIP intacto em `model-inbox/ganyu/ganyu.zip`. O [preparo](../tools/prepare_ganyu.py) verifica o [SHA-256 do pacote inspecionado](comparacao-modelos-pmx.md#entradas-e-procedência) antes de escrever.

```bash
dotnet build
python3 tools/prepare_ganyu.py --godot "$GODOT"
timeout -s INT 60 "$GODOT" --headless --path . -s res://tools/godot/check_face_neck_plane.gd
```

O preparo importa o GLB, gera os IDs, recalcula sombra facial e projeção do pescoço, instala a [configuração de materiais](../tools/ganyu_pmx.tres.in) e executa a [verificação da personagem](../tools/godot/check_ganyu_model.gd). As saídas ficam em `assets/ganyu/official/`. Para atualizar o modelo depois de editar a configuração ou o conversor, repita o preparo. Em F5, confira a linha `Ganyu: res://assets/ganyu/official/Ganyu.glb`.

Sem a conversão, o [carregador](../scripts/LocalCharacterModel.cs) seleciona o FBX e a [aparência anterior](../looks/ganyu.tres). Para forçar essa seleção com a conversão instalada, use os comandos abaixo. A opção é independente de `--ayaka-legacy` e da variante de iluminação `legacy`.

```bash
timeout -s INT 30 "$GODOT" --headless --path . -s res://tools/godot/check_ganyu_model.gd -- --ganyu-legacy
"$GODOT" --path . -- --ganyu-legacy
```

## Como a conversão preserva o shader

- **Pose e escala.** O [leitor compartilhado com a Ayaka](../tools/static_pmx.py) preserva UV0, reflete Z, inverte a ordem dos triângulos e normaliza as normais. A Ganyu usa escala uniforme 0,08087721 e deslocamento vertical de −0,02086021 no GLB. Esses valores alinham pés e topo do cabelo com a altura do FBX. A escala na cena continua 1,25. O enquadramento usa os limites de referência, pois a largura dos braços passou de 1,039 para 1,323 m.
- **Pele e roupa.** As máscaras de `肌` e `服` somam 254 ou 255 em cada texel. O alfa da pele pondera a composição em RGB. Os 1.086 triângulos de pele já existem em `服` com as mesmas posições e UVs. A conversão conserva uma superfície e omite a camada de rubor `脸红` de 60 triângulos na expressão neutra. Dos 21.111 triângulos iniciais, restam 19.965 em 17 malhas. Os três atlas têm 2048 × 2048.
- **Olhos e Visão.** Os seis slots separam íris, rosto, cabelo, Visão, corpo e demais peças. O nome `目` tem precedência sobre o atlas de cabelo. Somente `神之眼`, com 20 triângulos, usa `AlbedoAlpha` e intensidade 3. O RGB opaco fornece alfa constante 1, e a própria malha delimita a emissão. Reaproveitar o alfa de cobertura do pacote no corpo acenderia também a roupa.
- **Mapas locais.** O [gerador de IDs](../tools/generate_material_id.py) classifica cabelo e corpo a partir dos atlas preparados. O script avulso grava os IDs locais se a conversão estiver instalada. A opção `--ganyu-legacy` seleciona as entradas e saídas do FBX. O [bake facial](../tools/godot/bake_face_map.gd) com `blend=0.75` encontrou 775 de 775 pares de simetria em torno de U = 0,5. O [bake do pescoço](../tools/godot/bake_face_neck_blend.gd) encontrou 25 vértices comuns e 24 segmentos, com `width=0.048` e `tolerance=0.00016`. Os mapas de dados usam compressão sem perdas e nenhum mipmap.
- **Projeção.** Aplicar a transição a todo o atlas de corpo atingiu 11 amostras distantes em `新規` e `裙摆`, até 53,24 cm do rosto. Essas peças reutilizam UVs da faixa do pescoço. Restringimos a projeção a `服`, que contém a mandíbula do lado do corpo. O teste continuou com os mesmos limites.

<a id="validacao"></a>
## Validação local

> **Atualização de 26/12/2026.** Os resultados de exportação abaixo descrevem o ensaio original. Os [presets atuais](../export_presets.cfg) usam a [demonstração independente](references.md#demo) e excluem também os modelos anteriores e os mapas de personagem.

Referência da árvore de trabalho após a migração da Ayaka, sobre `d27d95f`. Godot 4.7 stable mono `5b4e0cb0f`, Forward+, Intel Arc B580, Mesa 26.2.4, 1280 × 720. O SHA-256 do FBX foi `9accafd0b96c2d8d7bf57a85094d0c1335372d87c32944efee911e33cc45fc62`. O GLB gerado em Python 3.14.4 foi `9f1fe083897e77a8859ff6661a6a01af7a7cc81315b5d3fabe125673082539b0`.

| Verificação | Resultado |
| --- | --- |
| Preparo independente | Passou sem o FBX, os atlas, a configuração de materiais e os quatro mapas antigos da Ganyu. Os IDs regenerados foram idênticos. A rampa de iluminação do projeto continua compartilhada |
| Plano e projeção | 49 amostras da linha central e desvio máximo de 0,000001 m. Das 69.608 amostras da malha habilitada, 2.348 ativas e distância máxima de 5,81 cm |
| Continuidade | 34 casos aprovados. Nos 12 da Ganyu, o salto mediano RGB ficou entre 1,33 e 7,17 |
| Preservação | Albedo idêntico com e sem transição. Na Ganyu, 382 pixels mudaram acima de 3/255, todos na faixa com a margem do teste. As quatro vistas sem mistura coincidiram com capturas independentes dos mesmos modelos |
| Emissão | Em corpo inteiro, entre `emis_locate` e `noglow`, 30 pixels acima de 32/255, todos na Visão. No perfil, zero. No detalhe, 10.044 dentro da região da gema e zero fora |
| Retorno ao FBX | A seleção automática sem conversões e os dois argumentos de retorno passaram. As 48 imagens repetidas com `--ganyu-legacy` coincidiram pixel a pixel com o controle local anterior |
| Ayaka | O GLB continuou com o mesmo SHA-256 após extrair o leitor comum. Os testes dos dois modelos da Ayaka passaram |
| Exportação | Nas duas saídas de teste de `--export-pack` para Linux e Windows Desktop, nenhum caminho local ou artefato importado das duas conversões. Os modelos anteriores ainda fazem parte dos pacotes |

O FBX anterior continua emitindo cinco mensagens `surfaces.is_empty()` na primeira importação. Seus cinco nós sem malha não entram na contagem de superfícies visíveis. A importação sem o FBX não apresentou essas mensagens.

## Reproduzir a comparação visual

Use uma cópia de trabalho para cada versão, pois o [LookdevSweep](../scripts/LookdevSweep.cs) reutiliza os nomes. Para a versão anterior, acrescente `--ganyu-legacy` após `--`. A execução original preservou os pares privados em `screenshots/ganyu-migration/{legacy,official}/`, os quatro controles independentes em `baseline/` e os resultados em `logs/`. Essas pastas são ignoradas.

```bash
"$GODOT" --path . -- --lookdev \
  --lookdev-framings=ganyu_standing,ganyu_profile,ganyu_vision,ganyu_full,ganyu_bust,ganyu_rear,ganyu_back,ganyu_side,ganyu_hip_r,ganyu_face_p60,lineup_tight \
  --lookdev-variants=ramp,albedo,shade,dbg_slot,rampid,emis_locate,noglow
python3 tools/check_ganyu_emission.py
```

O [teste da emissão](../tools/check_ganyu_emission.py) usa as três vistas isoladas e regiões que cobrem as duas poses. Para repetir os 34 casos de continuidade e os testes de preservação, siga o [procedimento da referência independente](migracao-ayaka.md#reproducao) com a mesma seleção de modelos em todas as execuções. Os controles históricos permanecem intactos.

**Limites.** O GLB é rígido, sem animações, expressões ou física do PMX. A validação cobre a cena principal. As capturas comparam duas versões do projeto. Os termos e a origem são os [registrados para o pacote](references.md#modelos-oficiais). Distribuição e limpeza do Git continuam pendentes no [plano geral](migracao-modelos-oficiais.md).
