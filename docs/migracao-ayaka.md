# Ayaka no Godot a partir do pacote PMX

**21/12/2026 · Validada para a pose estática da cena principal.** A [cena](../scenes/ayaka.tscn) prefere a conversão local quando preparada. As mangas do pacote são mais curtas. O rosto, a emenda do pescoço e os materiais passaram nos controles sem alteração do shader. Para comparar com a versão anterior, acrescente `--ayaka-legacy` depois de `--`. Sem a conversão, o [carregador](../scripts/LocalCharacterModel.cs) usa o GLB anterior.

O [plano geral](migracao-modelos-oficiais.md) continua aberto. A origem atribuída a miHoYo e 观海 vem do texto do pacote. Faltam o link da publicação individual e a confirmação das condições de distribuição. Consulte as [fontes](references.md#ayaka-local) e a [decisão](decisions.md#ayaka-local).

## Preparar e conferir

Use Python 3.11 ou posterior, o SDK .NET do projeto e Godot 4.7 .NET. Na raiz, com `GODOT` apontando para o executável e o [ZIP identificado por SHA-256](comparacao-modelos-pmx.md#entradas-e-procedência) em `model-inbox/ayaka/ayaka.zip`, execute

```bash
python3 tools/prepare_ayaka.py
dotnet build
"$GODOT" --headless --path . --import
timeout -s INT 30 "$GODOT" --headless --path . -s res://tools/godot/check_ayaka_model.gd
timeout -s INT 60 "$GODOT" --headless --path . -s res://tools/godot/check_face_neck_plane.gd
```

Em F5, confira a linha `Ayaka: res://assets/ayaka/official/Ayaka.glb`. O [teste de materiais](../tools/godot/check_ayaka_model.gd) exige os atlas locais por padrão. Para testar os antigos, repita o primeiro teste com `-- --ayaka-legacy`. Essa seleção é independente da variante de iluminação `legacy`.

O [conversor](../tools/prepare_ayaka.py) aceita apenas o pacote inspecionado. Outra revisão requer nova análise. O script lê o PMX em memória e escreve um GLB com quatro referências externas em `assets/ayaka/official/`. Preserve os PNGs ao lado dele. O primeiro preparo configura compressão de VRAM e mipmaps. Repetir o preparo preserva as configurações de importação existentes. Uma entrada ausente ou com hash divergente interrompe a operação antes de escrever.

## O que mudou

- **Geometria.** A posição passa de `(x, y, z)` para `0,01 × (x, y, −z)`. A conversão normaliza as normais, reflete Z, inverte a ordem dos triângulos e mantém UV0. A escala na cena continua 10,5. O GLB é rígido. Ossos, pesos, expressões e física permanecem no PMX.
- **Materiais.** Os grupos de roupa `服` e `新規` compartilham o mesmo atlas. Juntos somam 8.224 triângulos. As camadas `髮spa+` e `前髮spa+` repetem 2.287 triângulos que a cena antiga já ocultava. Restam 23.388 triângulos em 23 malhas visíveis. As duas versões passaram na verificação dos sete slots de [ayaka.tres](../looks/ayaka.tres), incluindo `目` como íris no atlas de cabelo e `神之眼` como metal.
- **Mapas.** Os geradores de [IDs](../tools/generate_material_id.py) e [emissão](../tools/generate_emission_mask.py) usam os atlas locais quando o GLB está presente. Os dois IDs e a máscara da Visão coincidiram pixel a pixel com os controles. Mantivemos também os mapas faciais e de pescoço existentes. O novo GLB permite recalcular ambos, com pequenas diferenças descritas abaixo.
- **Câmera.** A câmera anterior dependia dos limites do esqueleto para Ayaka e das malhas em espaço de repouso para o grupo. A troca deslocava até as outras personagens na imagem. Os valores locais de `framing_bounds` em [Ayaka](../scenes/ayaka.tscn) e [Characters](../scenes/main.tscn) conservam os enquadramentos medidos em `d27d95f`. O marcador `FaceFocus` recupera o centro do close na ausência do osso da cabeça. Na repetição de `lineup` e `lineup_tight` em `ramp`, as diferenças ficaram restritas à região da Ayaka. Recalibrar se a escala ou a disposição do grupo mudar.

## Evidência local

Referência em `d27d95f` e cópias isoladas com e sem `assets/ayaka/source/`. Godot 4.7 stable mono `5b4e0cb0f`, Forward+, Vulkan 1.4.354, Intel Arc B580, Mesa 26.2.4, 1280 × 720. O SHA-256 do GLB gerado com Python 3.14.4 foi `d127b3f83a08cc93a484285197ba56aa9cbd1136abc2e435d701c0ada3fd4e4c`. Os originais de referência foram `Ayaka.glb` (SHA-256 `2a0d50fdc543e8d4be4ca3f007d05d2c6c0f391d7b65c0f25798246cf382790c`) e `Ayaka.fbx` (`c26df7c92abf660f6c97a4d98bdb5994a33ce9b4ff76602f8d41d91f525d2693`).

| Controle | Resultado |
| --- | --- |
| Cena sem a pasta antiga da Ayaka | Importação local, 43 materiais toon no grupo, dois bakes, geradores e testes executados |
| Plano e projeção | 42 amostras centrais, afastamento máximo de 0,000002 m. Das 21.826 amostras do corpo, 2.270 ativas, a mais distante a 0,05787 m do rosto |
| Continuidade | 34 casos aprovados, 12 da Ayaka. Salto mediano RGB de 2,33 a 3,00 na Ayaka. Dois casos tinham pouco contraste de partida para demonstrar melhora |
| Preservação na mesma malha | Albedo idêntico com a mistura ligada e desligada. Na Ayaka, 341 pixels mudaram acima de 3/255 e nenhum ficou fora da faixa com a margem do teste |
| Referência independente | As quatro vistas com mistura desligada coincidiram com outra execução na mesma máquina e com os mesmos modelos. Os quatro originais históricos divergiram. As duas vistas da Ayaka antiga também já divergiam desses originais antes da troca |
| Retorno ao GLB anterior | Sem conversão, o carregamento automático e o teste do plano passaram. Com `--ayaka-legacy`, as vistas `full`, `rear`, `chest` e `face_p60` em `ramp` reproduziram a referência local pixel a pixel |
| Importação limpa | Cinco mensagens `surfaces.is_empty()` durante a importação de `ganyu.fbx`, também presentes na referência. Nenhuma na importação isolada da conversão da Ayaka |

Em `ramp`, a diferença média absoluta por canal RGB no quadro inteiro, em escala de 0 a 255, foi 0,436 de frente (`ayaka_standing`), 0,711 de costas, 0,091 no perfil e 0,156 no rosto com luz a +60°. O fundo entra na média. A inspeção das mangas explica a principal diferença de silhueta e é coerente com a [diferença de geometria da roupa](comparacao-modelos-pmx.md#ayaka). Essas médias não medem fidelidade ao jogo.

O bake facial encontrou 779 de 779 pares simétricos e eixo 0,5. A projeção encontrou 25 vértices comuns e 24 segmentos. Nos mapas de 1024 × 1024, o canal R diferiu em 6.066 pixels no rosto e 399 no pescoço, com diferenças máximas de 255. Os testes da tabela usam os mapas antigos. Em outra cópia, trocamos apenas os dois mapas pelos bakes do novo GLB. O plano, os 12 casos de emenda da Ayaka e a preservação passaram. Das 93 capturas comparadas, 40 coincidiram pixel a pixel. Em `ramp`, a maior diferença média por canal de um quadro foi 0,00061 ou menos na escala de 0 a 255. Essa reprodução permite dispensar o FBX para bakes futuros. Mantivemos as imagens versionadas para preservar o controle anterior.

<a id="reproducao"></a>
## Reproduzir as comparações

Use cópias de trabalho separadas, pois o [LookdevSweep](../scripts/LookdevSweep.cs) reutiliza os nomes em `screenshots/lookdev/`. A primeira execução deste ensaio deixou pares privados em `screenshots/ayaka-migration/{legacy,official}/` e os quatro controles independentes em `baseline/`. Os resultados numéricos locais ficam em `logs/` ao lado desses diretórios. Essas pastas são ignoradas. Para repetir o A/B, execute nas duas cópias, adicionando `--ayaka-legacy` após `--` em uma delas.

```bash
"$GODOT" --path . -- --lookdev \
  --lookdev-framings=ayaka_standing,ayaka_profile,ayaka_full,ayaka_chest,ayaka_side,ayaka_rear,ayaka_face_p0,ayaka_face_p60,ayaka_face_m60 \
  --lookdev-variants=ramp,albedo,shade,dbg_slot,rampid,emis_locate
```

Para validar a preservação da versão local, capture primeiro as quatro referências sem mistura em uma execução separada. Guarde-as fora do diretório de saída antes das varreduras. Os verificadores de imagens usam Pillow.

```bash
base=$(mktemp -d)
"$GODOT" --path . -- --lookdev \
  --lookdev-framings=ayaka_face_neck_r_m120,ayaka_face_neck_l_m120,ganyu_face_neck_r_m120,ganyu_face_neck_l_m120 \
  --lookdev-variants=noneckblend
mv screenshots/lookdev/{ayaka,ganyu}_face_neck_{r,l}_m120_noneckblend.png "$base/"
"$GODOT" --path . -- --lookdev '--lookdev-framings=raiden_face_neck_*,ganyu_face_neck_*,ayaka_face_neck_*' \
  --lookdev-variants=ramp,noneckblend,neckblend,rampid
"$GODOT" --path . -- --lookdev --lookdev-framings=raiden_full,ganyu_full,ayaka_full \
  --lookdev-variants=ramp,noneckblend,neckblend,albedo,albedo_noneckblend
python3 tools/check_face_neck_seam.py
python3 tools/check_face_neck_preservation.py --baseline-dir "$base"
```

Para conferir os bakes sem sobrescrever os mapas da cena, use saídas temporárias.

```bash
dest=$(mktemp -d)
model=res://assets/ayaka/official/Ayaka.glb
timeout -s INT 60 "$GODOT" --path . --headless -s res://tools/godot/bake_face_map.gd -- \
  "model=$model" tex=面 "out=$dest/face.png" blend=0.75
timeout -s INT 60 "$GODOT" --path . --headless -s res://tools/godot/bake_face_neck_blend.gd -- \
  "model=$model" face=Ayaka_面 body=Ayaka_肌 "out=$dest/neck.png" width=0.005714 tolerance=0.000019
```

## Limites de distribuição

> **Atualização de 26/12/2026.** Os resultados de exportação abaixo descrevem o ensaio original. Os [presets atuais](../export_presets.cfg) usam a [demonstração independente](references.md#demo) e excluem também os modelos anteriores e os mapas de personagem.

Os [presets](../export_presets.cfg) excluem `assets/ayaka/official/*`. A inspeção dos ZIPs temporários de `--export-pack` para Linux e Windows Desktop confirmou a ausência dos cinco recursos convertidos e de seus arquivos importados. **Os pacotes ainda incluem a Ayaka anterior e os demais modelos.** Manter a distribuição suspensa. Não houve publicação, remoção de originais ou reescrita do Git. A demonstração sem modelos de terceiros, o estúdio e o jardim ficam fora do aceite desta etapa.
