# Migração da Raiden e da espada

**25/12/2026 · R1 a R8 concluídas para a pose estática.** O projeto usa a Raiden e a espada do [pacote recebido](comparacao-modelos-pmx.md#raiden) na cena principal, no estúdio e no jardim quando o preparo local está completo. Use `--raiden-legacy` para voltar ao GLB anterior. O primeiro aceite cobre uma pose estática. Animação, física, publicação e limpeza do histórico ficam fora deste plano.

**Marcos visuais.** A R3 conferiu as cores de frente e de costas sem a espada. A R4 fixou a pose e a empunhadura para gerar os mapas dependentes da geometria. A R5 validou a iluminação do rosto e do pescoço. A R6 validou a paralaxe dos olhos no estúdio. A R7 ajustou a trança e validou o acabamento da personagem e da espada. A [R8](#r8) integrou o conjunto e conferiu a reversão. As etapas anteriores descrevem o estado de cada ensaio na época.

| Etapa | Entrega verificável | Depende de |
| --- | --- | --- |
| [R1](#r1) | [Referência e testes das três cenas](raiden-r1.md) | Concluída em 24/12 |
| [R2](#r2) | Duas prévias rígidas e inventário das superfícies | Concluída em 24/12 |
| [R3](#r3) | Raiden com albedo, cobertura e materiais conferidos | Concluída em 24/12 |
| [R4](#r4) | Pose, cabeça, câmera e espada alinhadas | Concluída em 24/12 |
| [R5](#r5) | Rosto e pescoço sob luz variável | Concluída em 24/12 |
| [R6](#r6) | Íris, pupilas e reflexos com paralaxe | Concluída em 25/12 |
| [R7](#r7) | Cabelo, roupa, metal, contornos e acabamento da arma | Concluída em 25/12 |
| [R8](#r8) | Preparo reproduzível, regressão e troca reversível | Concluída em 25/12 |

A [decisão sobre a ordem](decisions.md#raiden-plano) e a [inspeção dos dois PMX](references.md#raiden-plano) registram o ponto de partida. Cada etapa deve deixar uma comparação, o resultado dos testes e uma decisão de avanço no relatório. Se a pose mudar depois de R4, rever os enquadramentos, os planos dos olhos, a empunhadura e todos os mapas dependentes da pose. Preservar a referência de R1.

<a id="r1"></a>
## R1 · Registrar a referência e isolar o ensaio

**Concluída em 24/12/2026.** Os [48 controles](raiden-r1.md#controle) se repetiram sem diferença de pixels. Duas verificações de contraste facial já falham com o GLB anterior. Preservar os valores e limites [registrados na R1](raiden-r1.md#falhas) para R5 e R8. A R2 usou essas imagens como controle das cenas existentes.

- Preservar o estado de trabalho, inclusive as mudanças locais de [Ayaka](migracao-ayaka.md) e [Ganyu](migracao-ganyu.md). Registrar commit, diferenças locais, hashes de modelos e mapas, seleção de personagens, versão do motor, GPU e driver. Usar duas cópias privadas porque o [LookdevSweep](../scripts/LookdevSweep.cs) reutiliza nomes.
- Capturar em Forward+ a 1280 × 720. Na [cena principal](../scenes/main.tscn), incluir grupo, corpo, costas, obi e mandíbula. No [estúdio](../scenes/raiden_studio.tscn), incluir rosto, olhos, perfil, trança e contraluz. No [jardim](../scenes/raiden_outdoor.tscn), incluir pés, palma, guarda e lâmina sob sol e luz local. Conservar os comandos, os resultados originais e eventuais falhas anteriores.
- Manter as exclusões de `assets/raiden-shogun/official/` e `screenshots/raiden-migration/` no Git e conferir os [dois presets](../export_presets.cfg). O ZIP original permanece em `model-inbox/raiden-shogun/shogun.zip`.

**Aceite.** Conseguir repetir a referência, distinguir um problema anterior de uma regressão e identificar a configuração que gerou cada imagem. A variante `legacy` altera a iluminação, sem selecionar outro modelo.

<a id="r2"></a>
## R2 · Ler personagem e arma separadamente

**Concluída em 24/12/2026.** O [preparo local](../tools/prepare_raiden.py) verifica o [SHA-256 do ZIP](comparacao-modelos-pmx.md#entradas-e-procedência) antes de ler os dois PMX. O [leitor estático](../tools/static_pmx.py) aceita as duas combinações de cabeçalho verificadas. Cada BDEF1 ocupa um índice de osso e cada BDEF2 ocupa dois índices e um peso de quatro bytes. Em ambos os casos, a escala de borda ocupa outros quatro bytes.

| Prévia | Vértices PMX | BDEF1 / BDEF2 | Bytes por índice de osso | Grupos | Triângulos no Godot |
| --- | ---: | ---: | ---: | ---: | ---: |
| `Raiden.glb` | 20.614 | 9.125 / 11.489 | 2 | 23 | 25.517 |
| `Sword.glb` | 1.566 | 1.566 / 0 | 1 | 4 | 1.850 |

**Geometria.** Preservamos a origem e a pose de repouso, com escala 1, Y para cima, Z refletido e ordem dos vértices de cada triângulo invertida para compensar a reflexão. A altura da personagem é 21,734 unidades. A espada mede 22,809 unidades no eixo Z. Essas medidas são locais. O posicionamento relativo, a escala na cena e a empunhadura ficam para R4. Os GLBs não incluem esqueleto, física ou expressões. Cada grupo mantém seu nome e seus índices locais, inclusive quando compartilha vértices com outro grupo no PMX. Por isso a soma dos vértices dos grupos difere do total de origem.

**Inventário.** Em `assets/raiden-shogun/official/r2/`, o arquivo `inventory.json` registra o primeiro triângulo de cada grupo a partir de zero, contagens, faixas de UV0, comprimento das normais originais, alfa de material, texturas e parâmetros auxiliares de esfera e toon. As normais foram normalizadas e a UV0 foi copiada sem inverter V. Os sete PNGs difusos foram copiados byte a byte. Todos medem 2048 × 2048. O alfa varia de 0 a 186 em `sph.png`, de 0 a 255 em `肌.png` e `刀AL.png` e vale 255 nos outros quatro. O alfa difuso dos 27 materiais vale 1. Os materiais opacos de inspeção preservam sobreposições, incluindo `发sph+` e os 42 triângulos de `AL1`. O efeito das camadas, os mapas de esfera e a cobertura final ainda não foram reproduzidos.

**Precisão de importação.** Na primeira importação, a compressão padrão do Godot fez dois vértices de `体` coincidirem. A menor aresta do triângulo 5.799 desse grupo, contando de zero, mede aproximadamente 0,000000209 unidade no PMX. A prévia manteve o triângulo. Desativar a compressão das malhas nas duas prévias eliminou a degeneração sem alterar as configurações globais. O preparo inicializa `meshes/force_disable_compression=true` somente quando o arquivo de importação ainda não existe. Se uma importação anterior usar compressão, marcar **Force Disable Compression** para cada GLB e reimportar.

<a id="reproduzir-r2"></a>
### Reproduzir a R2

Com o ZIP em `model-inbox/raiden-shogun/shogun.zip`, Python 3.11+, Pillow e `GODOT` apontando para o Godot 4.7 .NET, executar na raiz.

```bash
python3 tools/prepare_raiden.py
dotnet build
"$GODOT" --headless --path . --import
timeout -s INT 30 "$GODOT" --headless --path . -s res://tools/godot/check_raiden_preview.gd
```

O [teste no Godot](../tools/godot/check_raiden_preview.gd) carrega os dois GLBs diretamente. Verifica os grupos, texturas, contagens, índices, UVs finitas, normais unitárias e orientação de cada face pelo produto escalar entre a normal geométrica em ordem horária e a soma das normais dos vértices. Os 27.367 triângulos passaram. Os arquivos gerados em duas cópias tiveram os mesmos hashes.

| Arquivo | SHA-256 |
| --- | --- |
| `Raiden.glb` | `88e051f5026f6faf485b78741f689c52ca944a775b28997fbe0f2f15b5799fb1` |
| `Sword.glb` | `c0265f9c7fd96ba252e5060edfb9ed0cac35e1b81622e826de3009431bacdd20` |

**Regressão e isolamento.** Em cópia privada, repetimos os preparos de [Ayaka](migracao-ayaka.md) e [Ganyu](migracao-ganyu.md). Os 14 arquivos de modelos, texturas, mapas e aparência coincidiram por SHA-256 com os anteriores. Passaram as versões locais e antigas de ambas e o teste de plano e projeção das três personagens. As [48 imagens de controle](raiden-r1.md#reproducao) coincidiram byte a byte com a R1 na Arc B580. Para as séries do jardim e da preservação usamos `--display-driver x11 --disable-vsync`. Os dois ZIPs de `--export-pack` continham 381 entradas cada, sem as prévias ou seus recursos importados. O Git ignora a pasta inteira.

**Decisão de avanço.** A [R3](#r3) pode começar pela personagem isolada. A cena principal, o estúdio e o jardim continuam usando a Raiden anterior. As capturas de regressão verificam essas cenas. A [R3](#r3) registra a validação visual posterior com o shader. Ver [evidências](references.md#raiden-r2) e [decisão](decisions.md#raiden-r2).

<a id="r3"></a>
## R3 · Resolver albedo, UVs e camadas

**Concluída em 24/12/2026 para a pose estática.** A [conversão de materiais](../tools/prepare_raiden_materials.py) lê o ZIP conferido na R2 e grava o estudo em `assets/raiden-shogun/official/r3/`. A [cena de teste](../tools/godot/check_raiden_materials.gd) usa a luz, o chão e o compositor da cena principal. Antes de entrar na árvore, ela isola a Raiden, substitui a malha e a aparência em memória e mantém a escala externa de 0,1. A espada fica fora do estudo. A R2 continua disponível para inspeção.

**UVs e atlas.** Comparei os três pares UV de cada triângulo, sem depender da ordem dos índices e agrupando por superfície. Na R2, os 25.517 triângulos importados coincidiram com o PMX a quatro casas decimais. A inversão de V não encontrou pares. Nos 21.306 triângulos da R3, a correspondência direta se manteve a cinco casas decimais. A [inversão identificada na análise inicial](comparacao-modelos-pmx.md#raiden) relaciona o PMX ao GLB antigo. O material novo mantém as UVs do PMX e os PNGs de 2048 × 2048 na orientação original.

- `Raiden_Face.png` e `Raiden_Hair.png` são cópias de `面.png` e `发.png`. A íris usa o segundo atlas, com paralaxe desligada. Em R6, adaptar a leitura dos recortes antigos de `eye_depth` sem girar o albedo.
- `Raiden_Body.png` é RGB. A roupa `衣.png` é totalmente opaca. O alfa de `肌.png` pesa a pele sobre a roupa. Dos 3.188 triângulos de pele, 920 coincidem com `体` e 284 com `下身` em posição e UV. Os 1.984 restantes cobrem 87.765 texels na rasterização local, todos com alfa 255. Mantivemos essa geometria exclusiva e retiramos apenas as cópias de pele.
- Os 2.943 triângulos de `发sph+` repetem `发`. O efeito de esfera fica fora da malha opaca. Os 64 de `星目` foram omitidos na expressão neutra. Nenhum dos 21.306 triângulos restantes repete os três pares de posição e UV de outro.
- Os mapas `body_id.png`, `dress_id.png` e `hair_id.png` usam as [regiões revisadas de 1024 × 1024](../tools/generate_material_id.py). Para classificá-las, reduzimos e invertemos verticalmente uma cópia do albedo, depois invertemos o mapa de IDs para voltar às UVs da candidata. Importação sem perdas e sem mipmaps. Os mapas de sombra facial, transição do pescoço, emissão, contato e acabamento da pose anterior continuam desligados.

### Correspondência dos materiais

A [configuração local](../tools/raiden_pmx.tres.in) seleciona cada superfície pelo nome. A numeração preserva os [slots anteriores](../looks/raiden_shogun.tres) da personagem. O índice 1 identifica pele neste estudo sem arma. A [R4](#r4) conserva esse índice e acrescenta a espada no slot 9.

| Slot | Superfícies | Atlas | Fonte da linha da rampa |
| --- | --- | --- | --- |
| 0 · Face | `面`, `面2`, `二重`, `白目`, `睫`, `眉`, `口舌`, `齒` | Face | Preset de rosto |
| 1 · Skin | `肌` exclusiva, `指甲` | Body | 0, pele |
| 2 · HairAccessory | `发饰`, `BraidAccessory` | Hair | hair_id |
| 3 · Metal | `饰品2` | Hair | hair_id |
| 4 · Iris | `目` | Hair | Preset de íris |
| 5 · Hair | Restante de `发` | Hair | hair_id |
| 6 · Dress | `发饰2`, `花`, `Dress` | Body | dress_id |
| 7 · Body | Restante de `体`, `蝴蝶结`, `左袖`, `右袖` | Body | body_id |
| 8 · Legs | `下身` | Body | body_id |

Os componentes conectados com UVs de `Hair_Accs` e `Dress` no modelo anterior orientaram duas separações. Em `发`, os intervalos [0, 170) e [2827, 2933) formam os 276 triângulos de `BraidAccessory`. Em `体`, [5209, 5806) forma os 597 de `Dress`. Os números são locais ao grupo, começam em zero e excluem o último índice. Valem apenas para o SHA-256 verificado.

<a id="reproduzir-r3"></a>
### Reproduzir a R3

Usar as dependências da [R2](#reproduzir-r2). O preparo lê diretamente o pacote e dispensa gerar as prévias brutas primeiro.

```bash
python3 tools/prepare_raiden_materials.py
dotnet build
"$GODOT" --headless --path . --import
timeout -s INT 30 "$GODOT" --headless --path . -s res://tools/godot/check_raiden_materials.gd
timeout -s INT 90 "$GODOT" --path . --display-driver x11 --disable-vsync --resolution 1280x720 \
  -s res://tools/godot/check_raiden_materials.gd -- --lookdev
```

O [LookdevSweep](../scripts/LookdevSweep.cs) grava em `screenshots/raiden-migration/r3/`. O último comando repete as mesmas 20 imagens. Omitir `--display-driver x11` fora do Linux. Os filtros opcionais continuam disponíveis, por exemplo `--lookdev-framings=front,face --lookdev-variants=albedo,rampid` após `--lookdev`.

**Aceite visual.** Em `front`, `back`, `profile`, `face` e `obi`, as variantes `albedo` e `ramp` mostraram a pinta abaixo do olho, a franja, o adorno, o desenho do obi, as mangas assimétricas e a trança orientados corretamente. Não observei furos ou contornos duplicados nessas vistas. `dbg_slot` separou íris e cabelo, vestido e corpo. `rampid` distinguiu pele, tecido e detalhes metálicos. O teste verificou os 23 grupos, nove slots, três atlas, mapas de ID e limites de V de quatro ilhas assimétricas. Duas execuções independentes em Forward+ na Arc B580 geraram 20 pares idênticos. O resultado cobre câmeras estáticas. Cintilação em movimento permanece sem avaliação.

**Regressão e próximos passos.** Os 48 controles da [R1](raiden-r1.md#controle) continuaram idênticos. Passaram a R2, Ayaka, Ganyu e o teste de projeção das cenas atuais. Os pacotes de teste Linux e Windows mantiveram as mesmas 381 entradas da R1. As prévias e capturas continuam privadas. A candidata tem os braços baixos e abertos, cabeça de frente e trança inclinada para trás. Na referência, o braço direito está estendido junto à espada e a cabeça está girada. [R4](#r4) pode partir dessa comparação. A sombra na mandíbula e a continuidade com o pescoço ficam para R5. Ver [fontes](references.md#raiden-r3) e [decisão](decisions.md#raiden-r3).

<a id="r4"></a>
## R4 · Fechar a pose e encaixar a espada

**Concluída em 24/12/2026 no ensaio isolado.** A candidata usa a personagem da [R3](#r3) com o braço direito elevado e a espada separada da [R2](#r2). O F5, o estúdio, o jardim e as varreduras normais continuam com o GLB anterior. O ensaio troca a instância em memória antes de aplicar os materiais.

**Pose.** O [conversor](../tools/prepare_raiden_pose.py) parte do repouso e usa os pesos BDEF1 e BDEF2 do pacote conferido por SHA-256. No referencial Y para cima depois da reflexão de Z, gira o braço em −38° sobre Z ao redor de `右腕` (59). Os pesos dos ossos 59–90 e 282–302 controlam a transição no ombro. Em torno de `右手首` (69) já elevado, o antebraço distal e a mão giram +90° sobre X. A manga direita e seus adornos giram −58° sobre X para cair em direção ao chão. As normais acompanham a pose e voltam a comprimento unitário. Os dedos mantêm a abertura original, como na [referência de mão aberta](raiden-r1.md#controle). O lado esquerdo, as pernas, a trança e a cabeça permanecem em repouso. A [R7](#r7) ajusta a trança em uma cópia dessa pose. O resultado é uma malha rígida de 21.306 triângulos. Não houve edição manual de rig.

**Raiz e cabeça.** Removemos da instância de ensaio a compensação antiga de +32,64212 em X. Uma elevação de 0,00343711 unidade local traz a sola direita a Y = 0. Com escala externa de 0,1 nas três cenas, a esquerda fica 0,60 mm acima. No estúdio e no jardim, o [contato do chão](../shaders/ground_contact.gdshaderinc) usa duas solas paralelas somente quando o [estúdio](../scripts/RaidenStudio.cs) recebe essa indicação. O contato assimétrico continua ativo na pose anterior.

O [medidor facial](../tools/godot/bake_face_map.gd) encontrou 878 de 878 pares, 1.730 triângulos principais e eixo UV em 0,5000. Para `HeadAxes`, o centro local é `(0, 19.30639, 1.438287)`, a frente é `(0, -0.099231, 0.995064)` e a direita é +X. A cabeça olha para a frente, cerca de 5,7° para baixo. O mapa temporário usado para medir a base ficou fora do projeto. A R5 ainda precisa gerar e validar os mapas de produção.

**Empunhadura.** A espada mede 2,281 m na escala externa da personagem. Na vertical, a ponta passaria pelo chão mesmo com o braço erguido. Adotamos escala uniforme de 0,81 para a arma, chegando a 1,848 m no eixo longo. A [montagem](../tools/godot/check_raiden_pose.gd) mantém o eixo longo +Z da prévia apontado para −Y, com +X para −X e +Y para −Z. A curvatura volta em direção à personagem. O centro de referência do cabo fica entre o pomo e a guarda. As coordenadas abaixo usam ponto decimal e unidades locais.

| Ponto | X | Y | Z |
| --- | ---: | ---: | ---: |
| Pulso na personagem | −6.758949 | 17.097679 | −0.032136 |
| Centro do cabo na espada | −0.17 | 0 | −1.9 |
| Centro do cabo em relação ao pulso | −1.44 | 0 | −0.428 |

O teste percorre as arestas contra os triângulos em ambas as direções. Não encontrou interseção da personagem com os 1.808 triângulos principais ou com os 42 de `AL1`. Deslocar a arma 0,30 mm em +Z produz contato, o que detecta uma folga excessiva. A [medição independente](references.md#raiden-r4) encontrou 0,174 mm até a pele e 55,36 mm até a camada adicional. A ponta fica 96,08 mm acima do piso. O centro do cabo e a frente da cabeça acompanharam giros de 0°, 60° e 180° nas três cenas.

**Material da espada.** Mantivemos o slot 1 para pele e acrescentamos o slot 9 para a arma. `材质1`, `AL2` e `AL3` usam `刀.png`. A camada `AL1` usa `刀AL.png` com recorte de alfa em 0,5. Ela troca os pequenos detalhes rosados do cabo por violeta, inclusive as duas marcas circulares junto à guarda. Em `*_guard`, 2.981 pixels no estúdio e 3.032 no jardim mudaram pelo menos dez níveis de cinza, medidos com a diferença absoluta RGB convertida em L pelo Pillow. As vistas de rosto e pés ficaram idênticas com a camada ligada e desligada. Mantivemos a camada para a avaliação de emissão, metal e contornos da [R7](#r7).

<a id="reproduzir-r4"></a>
### Reproduzir a R4

Usar o mesmo pacote e as dependências da [R2](#reproduzir-r2). Se R2 e R3 estiverem prontas, começar no terceiro comando. O GLB em `assets/raiden-shogun/official/r4/` referencia os atlas da R3 por caminhos relativos.

```bash
python3 tools/prepare_raiden.py
python3 tools/prepare_raiden_materials.py
python3 tools/prepare_raiden_pose.py
dotnet build
"$GODOT" --headless --path . --import
timeout -s INT 30 "$GODOT" --headless --path . -s res://tools/godot/check_raiden_pose.gd
for scene in '' --studio --outdoor; do
  for mode in '' --no-al1 --no-sword; do
    timeout -s INT 90 "$GODOT" --path . --display-driver x11 --disable-vsync --resolution 1280x720 \
      -s res://tools/godot/check_raiden_pose.gd -- --lookdev $scene $mode
  done
done
```

Omitir `--display-driver x11` fora do Linux. Para repetir apenas a medição dos eixos, usar o comando abaixo com uma saída temporária.

```bash
timeout -s INT 60 "$GODOT" --headless --path . -s res://tools/godot/bake_face_map.gd -- \
  model=res://assets/raiden-shogun/official/r4/Raiden.glb tex=Raiden_Face "out=$(mktemp -d)/measure.png" blend=0.75
```

**Capturas.** O [LookdevSweep](../scripts/LookdevSweep.cs) grava em `screenshots/raiden-migration/r4/`. As pastas `al1`, `blade` e `bare` correspondem à espada completa, à espada sem a camada e à mão vazia. As câmeras `raiden_{main,studio,outdoor}_{full,rear,face,feet,palm,guard,sword}` usam limites fixos centrados na raiz, com altura local de 21,73409. A cena principal isola a Raiden. As três vistas de rosto se repetiram pixel a pixel com e sem arma. No estúdio e no jardim, a inspeção de corpo inteiro, mão, guarda, lâmina e pés mostrou os dedos abertos junto ao cabo, a manga caindo atrás da guarda e a ponta livre do piso.

**Regressão e avanço.** Em duas cópias do projeto, os 63 pares de imagens de 1280 × 720 coincidiram, assim como o GLB gerado. Os 48 controles da [R1](raiden-r1.md#controle) permaneceram idênticos. Passaram R2, R3, Ayaka, Ganyu e o plano de simetria das cenas atuais. Os pacotes de teste Linux e Windows mantiveram a lista de 381 entradas de cada plataforma. A [decisão da R4](decisions.md#raiden-r4) libera a [R5](#r5) para esta pose estática. O teste de simetria anterior ainda usa a Raiden antiga. A candidata continua sem sombra facial específica, mistura no pescoço e paralaxe dos olhos.

<a id="r5"></a>
## R5 · Recalcular rosto e pescoço

**Concluída em 24/12/2026 no ensaio isolado.** A [montagem da R5](../tools/godot/check_raiden_pose.gd) conserva o GLB rígido, o pulso, a arma e os eixos da R4. O modelo selecionado no F5 continua sendo o anterior. A [decisão](decisions.md#raiden-r5) e as [medições locais](references.md#raiden-r5) delimitam o resultado à pose estática.

**Mapas e orientação.** O [preparo](../tools/prepare_raiden_face.py) seleciona `Raiden_Face` e `Raiden_Body` nos atlas da R3 referenciados pela R4. O [bake facial](../tools/godot/bake_face_map.gd) encontrou oito superfícies, 1.730 triângulos na principal, 878 pares de simetria e eixo U = 0,5000. Usamos mistura de 0,75 com a aproximação elipsoidal. A [projeção](../tools/godot/bake_face_neck_blend.gd) identificou 22 vértices do lado facial e 20 segmentos comuns. A largura de 0,6 unidade local corresponde a 6 cm.

Os cinco mapas de dados em `assets/raiden-shogun/official/r5/` usam 1024 × 1024, sem perdas e sem mipmaps. Os dois primeiros vêm da geometria. Os outros três vêm do [gerador de detalhes](../tools/generate_raiden_details.py), que agora aceita `--face-only --output <pasta>`.

| Arquivo | Uso e orientação |
| --- | --- |
| `raiden_face_shadow.png` | Limiar geométrico para as comparações anteriores à sombra angular. UV do PMX |
| `raiden_neck_blend.png` | Peso em R e UV facial projetada em GB, com o lado recuperado pelo plano da cabeça |
| `raiden_face.png` | Contorno e mistura com a geometria nas versões anteriores |
| `raiden_face_light.png` | Franja em R, contato em G, limiar anterior em B e limiar angular atual em A |
| `raiden_face_relief.png` | Bochecha, brilho anterior, sombra sob o nariz e perfil anterior |

O [shader](../shaders/genshin_toon.gdshader) converte V para `1 − V` antes de ler controles pintados e aplicar os deslocamentos de franja, nariz e queixo. A conversão vale também na faixa projetada. Albedos, IDs e mapas geométricos continuam no referencial do PMX. O [look](../scripts/resources/CharacterLook.cs) deixa `FlipFaceControlV` desligado por padrão.

**Transição e importação.** A superfície `肌` toca a face diretamente. Ao ativar apenas o slot Skin, os saltos entre pixels da máscara chegaram a 77 e 103 junto à gola, acima do limite de 64. O slot Body completa a faixa. No [teste de projeção](../tools/godot/check_face_neck_plane.gd), 1.984 amostras de `肌` e 84 de `体` ficaram ativas entre 71.778 avaliadas. A mais distante ficou a 5,632 cm da face. Nenhuma outra superfície recebeu peso entre as amostras. Nas 90 amostras centrais, o desvio máximo do plano foi 0,000000 m na precisão impressa.

O ensaio com compressão de textura para a GPU falhou em `raiden_face_neck_l_m60`. Importar cópias dos mesmos albedos de 2048 × 2048 sem perdas e com mipmaps reduziu o salto mediano de 3,67 para 2,33. Guardamos essas cópias em `r5/albedo/` para preservar a R3 e separar `Raiden_Face.png` do controle `raiden_face.png` em volumes que ignoram maiúsculas. O custo adicional de memória ainda precisa de avaliação na integração.

<a id="reproduzir-r5"></a>
### Reproduzir a R5

Concluir a [R4](#reproduzir-r4) e preparar Ayaka e Ganyu na seleção local. Usar Pillow 12.1 ou superior. A opção `--validate` abre janelas Forward+ em 1280 × 720 e executa os testes numéricos. Omitir `--display-driver x11` em outros sistemas. Sem `--validate`, o comando prepara os mapas e confere a geometria em modo headless.

```bash
dotnet build
python3 tools/prepare_raiden_face.py --godot "$GODOT" --validate --display-driver x11
```

O [LookdevSweep](../scripts/LookdevSweep.cs) grava em `screenshots/raiden-migration/r5/`. A primeira execução carrega a Raiden sem associar o mapa de pescoço aos materiais e grava seis referências de `noneckblend` em `baseline/`. A segunda usa o mesmo modelo e desliga a mistura pela variante. Para repetir os testes com as imagens existentes, usar

```bash
d=screenshots/raiden-migration/r5
timeout -s INT 60 "$GODOT" --headless --path . -s res://tools/godot/check_face_neck_plane.gd -- --raiden-r5
python3 tools/check_face_map.py assets/raiden-shogun/official/r5/raiden_face_shadow.png
python3 tools/check_face_neck_seam.py --captures-dir "$d"
python3 tools/check_face_neck_preservation.py --captures-dir "$d" --baseline-dir "$d/baseline" --include-raiden
python3 tools/check_face_bands.py --raiden-r5
python3 tools/check_face_relief.py --raiden-r5
python3 tools/check_head_shadow.py --raiden-r5
```

**Câmeras e resultados.** A vista frontal angular usa azimute de câmera 0° e elevação solar de 35°. A vista de três quartos do estúdio usa −11,34° e conserva o ângulo relativo do sol. Os recortes dos testes acompanham os olhos, nariz e bochechas da nova câmera. Os limites históricos continuam em vigor. Os perfis do pescoço usam ±100°. As vistas baixas `m47` e `m51` conservam os nomes da R1, agora com câmera alinhada à cabeça e sol a −78° e −82°.

| Verificação | Resultado na Arc B580 com Godot 4.7 .NET |
| --- | --- |
| [Continuidade](../tools/check_face_neck_seam.py) | 34 casos aprovados. Nos dez da Raiden, salto mediano RGB de 0 a 2,67. Nas duas vistas baixas adicionais não observei uma linha vertical sob o queixo |
| [Preservação](../tools/check_face_neck_preservation.py) | Seis referências idênticas. Albedo idêntico nas três personagens. Na Raiden, 193 pixels mudaram acima de 3/255 e nenhum fora da faixa com margem |
| [Avanço da sombra](../tools/check_face_bands.py) | Na série de 55° a 125°, meia-sombra a 78° na bochecha inferior, 84° junto ao nariz, 101° sob o olho e 107° na bochecha oposta. Sem reabertura |
| [Relevo e franja](../tools/check_face_relief.py) | A 12°, 42° e 72°, o verde médio sob o nariz caiu de 205,9 para 201,5 e 188,9. Na mandíbula caiu de 207,9 para 189,4 e 177,3. Sem brilho especular extra. A franja mudou 4.230 pixels da janela da testa e zero nessa janela em contraluz |
| [Cobertura da cabeça](../tools/check_head_shadow.py) | Em dia aberto, cobertura parcial e total, a bochecha passou de 200,5 para 181,4 e 159,5. Ao pôr do sol passou de 179,9 para 171,5 e 154,5 |

**Regressão e limites.** Os sete PNGs da R5 e as 426 capturas coincidiram byte a byte entre o projeto e a cópia limpa. Os 48 controles da [R1](raiden-r1.md#controle) coincidiram em uma importação limpa. A primeira cópia, com cache de importação reaproveitado, divergiu nas 44 imagens com a Raiden anterior. Os arquivos importados do GLB e das texturas antigas eram diferentes. Repetimos o procedimento de importação limpa da R1 sem apagar o cache do usuário. Reapareceram os cinco erros de superfície vazia do FBX antigo da Ganyu já registrados em R1. Passaram as verificações das R2, R3 e R4 e do plano da cena padrão. Os pacotes Linux e Windows mantiveram as mesmas 381 entradas por plataforma.

A [falha de contraste sob cobertura da R1](raiden-r1.md#falhas) continua registrada para o modelo anterior. A candidata passou nos recortes próprios. Na janela histórica de contraste da [correção de cor](../tools/check_color_grade.py), as médias verdes da candidata foram 212,68 e 170,54, uma diferença de 42,14 para o limite de 40. A câmera mudou. Esse dado isolado não comprova equivalência das duas poses. A validação completa da correção de cor e do ambiente continua na R8. A paralaxe permaneceu desligada na R5 para a comparação da [R6](#r6).

<a id="r6"></a>
## R6 · Recalibrar os olhos

**Concluída em 25/12/2026 no estúdio.** A [montagem isolada](../tools/godot/check_raiden_pose.gd) com `--raiden-r6` conserva a pose e a iluminação da R5. Só a superfície `目` recebe a paralaxe. O [slot Iris da R3](../tools/raiden_pmx.tres.in) já filtra pelo nome exato. O filtro por `material_4` continua no modelo anterior. F5 e as cenas padrão permanecem como estavam.

O [teste de geometria](../tools/godot/check_raiden_eyes.gd) encontrou 60 triângulos de disco, 20 de pupila, 18 de reflexo branco e 18 de reflexo lilás em cada olho. Nenhum dos 232 triângulos mistura olhos ou profundidades. As [normais medidas](references.md#raiden-r6) substituem os planos da [P4.4](decisions.md#p44) somente na candidata. O [shader](../shaders/genshin_toon.gdshader) lê a profundidade, o diagnóstico e a pintura da íris com V invertido. O albedo preserva as UVs da malha.

<a id="reproduzir-r6"></a>
### Reproduzir a R6

Com [R2 a R5 preparadas](#reproduzir-r5), Godot 4.7 .NET, Python 3.11+ e Pillow 12.1+, execute na raiz do projeto. A opção `--display-driver x11` reproduz o ambiente Linux usado no ensaio.

```bash
dotnet build
python3 tools/prepare_raiden_eyes.py --godot "$GODOT" --validate --display-driver x11
```

Sem `--validate`, o [preparo](../tools/prepare_raiden_eyes.py) gera `assets/raiden-shogun/official/r6/raiden_head.png` com a função `head()` do [gerador de detalhes](../tools/generate_raiden_details.py), importa o controle de 1024 × 1024 sem perdas e sem mipmaps e verifica a cena em modo headless. O mapa e as capturas ficam em pastas ignoradas. Para repetir uma comparação depois do preparo e reavaliar a série completa já gravada, use

```bash
"$GODOT" --path . --resolution 1280x720 -s res://tools/godot/check_raiden_pose.gd -- \
  --raiden-r6 --studio --lookdev --lookdev-framings=raiden_studio_eyes_45 \
  --lookdev-variants=ramp,p433,dbg_eyes,dbg_eyes_p433
python3 tools/check_eye_parallax.py --raiden-r6
```

**Comparação.** O [enquadramento](../scripts/LookdevSweep.cs) usa centro a 89,55% da altura, deslocamento de 0,13 m em Z, raio de 0,066 m e câmera frontal a 5,695° de inclinação. As [18 vistas](../scripts/RaidenStudio.cs) cobrem frente, ±25°, ±30°, ±35°, ±40°, ±45°, ±50°, ±60°, câmera alta, câmera baixa e +25° com outro sol. As 72 capturas em `screenshots/raiden-migration/r6/` comparam `ramp` a `p433` e `dbg_eyes` a `dbg_eyes_p433`. Cada par muda apenas a paralaxe. No diagnóstico, vermelho identifica disco, verde identifica pupila e azul identifica reflexos.

| Vista | Deslocamento horizontal da pupila | Deslocamento horizontal do centro dos reflexos |
| --- | ---: | ---: |
| Frontal, ambos os olhos | 0,00 px | 0,00 px |
| −45°, olho próximo | −7,41 px | +6,03 px |
| +45°, olho próximo | +7,39 px | −5,06 px |
| ±60°, olho visível | 0,00 px | 0,00 px |

O [teste de paralaxe](../tools/check_eye_parallax.py) passou nas **207 verificações** a 1280 × 720. A +25°, mudar o sol alterou a iluminação e preservou as máscaras de pupila e reflexos. As camadas permaneceram dentro da silhueta inicial e a área visível variou menos de 10% nos recortes medidos. A vista alta ainda mostra a oclusão natural pela pálpebra. A ±45° e ±50° só um reflexo do olho distante fica visível, por isso o teste usa a área conjunta nesse olho. A ±60° a face oculta o olho distante. A [decisão da R6](decisions.md#raiden-r6) registra as tentativas e os ajustes.

**Regressão e avanço.** O controle pintado e as 72 capturas coincidiram byte a byte entre o projeto e uma cópia com importação limpa. Os 48 [controles da R1](raiden-r1.md#controle) ficaram idênticos na cópia. Passaram as 72 verificações dos olhos do GLB anterior, os testes headless da R6 nas três cenas, os da R3 a R5, o plano facial da R5, Ayaka e Ganyu. A importação limpa repetiu os cinco erros conhecidos de superfície vazia no FBX antigo da Ganyu. Os pacotes de teste Linux e Windows mantiveram a lista de 381 entradas por plataforma. A [R7](#r7) pode prosseguir. Repetir a comparação com os materiais finais na [R8](#r8). A validação cobre a pose estática e as câmeras medidas.

<a id="r7"></a>
## R7 · Finalizar materiais e arma

**Concluída em 25/12/2026 no estúdio isolado.** A candidata usa a espada da R2, os atlas da R3, a pose da R4 com a trança corrigida, o rosto da R5 e a paralaxe da R6. O [preparo](../tools/prepare_raiden_finish.py) grava um GLB rígido e 18 PNGs em `assets/raiden-shogun/official/r7/`. F5 continua com a Raiden anterior. Ver [fontes e medições](references.md#raiden-r7) e [decisão](decisions.md#raiden-r7).

**Trança e contato.** A manga esquerda atravessava a trança em repouso. A correção gira o cabelo de trás e o laço em torno de Z, de 0° na nuca até −17° abaixo dela. O [teste da pose](../tools/godot/check_raiden_pose.gd) passou nas três cenas. Percorreu as arestas em ambos os sentidos sem detectar interseção da trança com a manga ou da arma com a personagem. Os [cruzamentos locais já presentes](references.md#raiden-r7) entre cabelo, laço, adorno e corpo mantiveram as contagens da R4. A ponta da espada ficou a 96,08 mm do piso. As duas íris conservaram seus planos. Repetimos os bakes de sombra facial e transição do pescoço da [R5](#reproduzir-r5) com o GLB da R7 e obtivemos os mesmos dois PNGs byte a byte.

**Materiais.** O [perfil de bake](../tools/godot/raiden_bake.gd) seleciona malha, grupos, escala de 0,1 m por unidade, eixo da cabeça e destino. O [cabelo](../tools/godot/bake_raiden_hair.gd) recebe oclusão do próprio cabelo e dos adornos até 3,8 cm. A [roupa](../tools/godot/bake_raiden_outfit.gd) considera roupa, pele, pernas e unhas até 4,6 cm. A espada e o cabelo ficam fora desse cálculo. O [rasterizador](../tools/godot/uv_occlusion.gd) usa 28 raios por amostra em 512 × 512 e acumula as superfícies que compartilham um mapa antes de calcular a média.

A [configuração](../tools/godot/check_raiden_finish.gd) combina esses cinco mapas com seis [IDs](../tools/generate_material_id.py), quatro [controles de detalhe e dobras](../tools/generate_raiden_details.py), [reflexos do cabelo](../tools/generate_raiden_hair_highlight.py) e duas [máscaras de emissão](../tools/generate_emission_mask.py). Para usar as regiões pintadas a 1024 × 1024, o preparo inverte V ao entrar no espaço da pintura e restaura a orientação do PMX ao gravar. A emissão do corpo usa o atlas de 2048 × 2048. O controle da íris conserva a conversão da R6.

| Região | Resultado medido sobre os UVs do PMX |
| --- | --- |
| Lâmina `AL2` em `刀.png` | A regra anterior cobria 175.111 de 176.965 texels (99,0%). A nova cobre 58.053 (32,8%), sem metal. |
| Guarda e cabo | O detalhe violeta `AL3` emite por inteiro. Em `材质1`, 13.231 de 430.456 texels emitem. O recorte dourado da guarda recebe metal e o do punho permanece fosco. |
| Corpo | A máscara cobre 16.765 de 1.855.068 texels do grupo de origem `体`, medido antes da separação do vestido. |
| Mangas e laço | Zero texels de emissão ou metal nos três grupos. O material `Fabric` mantém o controle de dobras e tem oclusão própria. |

O [teste da R7](../tools/check_raiden_finish.py) rasteriza os triângulos do ZIP e conta valores de máscara ≥ 100/255. Essa fração do atlas difere da área visível em perspectiva. No recorte da lâmina identificado por `dbg_slot`, 3.284 de 7.430 pixels mudaram mais de 5/255 entre `noglow` e `noemis`. Ambos desligam o brilho difuso da cena. O segundo também zera a emissão. A palma e a manga ficaram estáveis.

<a id="reproduzir-r7"></a>
### Reproduzir a R7

Com [R2 a R6 preparadas](#reproduzir-r6), o ZIP conferido, Godot 4.7 .NET, Python 3.11+ e Pillow 12.1+, execute na raiz. O ensaio usou Forward+ na Intel Arc B580 com X11. Omitir `--validate` limita o preparo à geração, importação e verificação headless no estúdio.

```bash
dotnet build
python3 tools/prepare_raiden_finish.py --godot "$GODOT" --validate --display-driver x11
```

O [teste de máscara](../tools/godot/check_character_mask.gd) requer uma janela para verificar a troca de câmera. O [lookdev](../scripts/LookdevSweep.cs) grava 121 imagens distintas de 17 enquadramentos em `screenshots/raiden-migration/r7/`. Para inspecionar a silhueta, compare `raiden_studio_braid_backlight_ramp.png` e `raiden_studio_guard_backlight_ramp.png` com as variantes `nohull`, `nocomp` e `comp_mask`. Para repetir as medições nas capturas salvas e conferir a montagem fora do estúdio, use

```bash
python3 tools/check_raiden_studio.py --raiden-r7
python3 tools/check_cloth_shadow.py --raiden-r7
python3 tools/check_reflections.py --raiden-r7
timeout -s INT 60 "$GODOT" --headless --path . -s res://tools/godot/check_raiden_pose.gd -- --raiden-r7
timeout -s INT 60 "$GODOT" --headless --path . -s res://tools/godot/check_raiden_pose.gd -- --raiden-r7 --outdoor
```

**Aceite.** Passaram as 72 verificações em Python e o teste de máscara no Godot.

- [Estúdio](../tools/check_raiden_studio.py), 38 verificações. A trança mantém o contorno da malha e do compositor em contraluz. A guarda usa apenas o compositor. A máscara acompanha as duas câmeras e seus deslocamentos.
- [Tecido](../tools/check_cloth_shadow.py), 19 verificações. A proporção de tons intermediários na manga caiu de 69,8% para 12,8%. A dobra escureceu e o painel clareou de dia e ao pôr do sol. Sob cobertura total, as duas variantes coincidiram.
- [Reflexos](../tools/check_reflections.py), 15 verificações. Com os reflexos ligados, os pixels claros do ouro no obi passaram de 2.744 para 8.955 de dia e de 1.937 para 7.275 ao pôr do sol. O teste preservou as íris, a bochecha e o emblema nos recortes medidos.

**Regressão.** O GLB, os 18 mapas e as 121 imagens coincidiram byte a byte em duas preparações independentes. Uma importação limpa com os mapas históricos preservou os 48 [controles da R1](raiden-r1.md#controle) e as listas de 381 entradas dos pacotes Linux e Windows. Os três testes sem `--raiden-r7` passaram sobre a referência antiga. Passaram também os testes de montagem das R3 a R6, o plano de simetria da R5 e as verificações locais de Ayaka e Ganyu. A importação repetiu os cinco erros conhecidos de superfície vazia no FBX antigo da Ganyu.

**Limite do controle antigo.** Em cópia descartável, os scripts de bake anteriores e os parametrizados geraram os mesmos quatro PNGs para o GLB antigo. Os três mapas de contato coincidiram com os versionados. No cabelo, 751 pixels diferiram do arquivo versionado em até 1/255 nos canais verde e azul. Regenerar esse arquivo altera o controle visual. Preservamos o original. A [R8](#r8) ainda precisa repetir as séries completas da R5 e da R6 com o acabamento final e testar a troca e a reversão nas três cenas. O aceite é restrito à pose estática.

<a id="r8"></a>
## R8 · Integrar, testar a reversão e decidir a troca

> **Atualização de 26/12/2026.** Os resultados de exportação abaixo descrevem o ensaio original. Os [presets atuais](../export_presets.cfg) usam a [demonstração independente](references.md#demo) e excluem também os modelos anteriores e os mapas de personagem.

**Troca local aprovada em 25/12/2026.** Na [cena compartilhada](../scenes/raiden-shogun.tscn), F5, estúdio, jardim e lookdev preferem a instalação local completa. A [decisão](decisions.md#raiden-r8) e as [fontes locais](references.md#raiden-r8) registram as alternativas e os limites. A pose conserva a mão aberta, a espada presa ao pulso e a trança da R7. A seleção é independente das opções de Ayaka e Ganyu.

<a id="reproduzir-r8"></a>
### Preparo e reprodução

Use Godot 4.7 .NET, Python 3.11+, Pillow 12.1+, o SDK .NET e o [arquivo conferido](comparacao-modelos-pmx.md#entradas-e-procedência) em `model-inbox/raiden-shogun/shogun.zip`. Com `GODOT` apontando para o executável, execute na raiz.

```bash
dotnet build
python3 tools/prepare_raiden.py --godot "$GODOT"
```

O [instalador](../tools/prepare_raiden.py) verifica o ZIP, prepara R2 a R7, importa, gera os mapas e testa a seleção nas três cenas e o plano do pescoço. Sem `--godot`, gera apenas as prévias da R2. O [empacotador local](../tools/godot/pack_raiden.gd) grava a montagem rígida em `r8/Raiden.scn` e a aparência em `r8/Raiden.res`. O manifesto `r8/ready.txt` lista esses dois recursos e 31 texturas. Manter a pasta inteira `assets/raiden-shogun/official/`. Regenerar o conjunto após alterar qualquer entrada.

O [carregador](../scripts/LocalCharacterModel.cs) retorna ao modelo anterior se o manifesto ou algum arquivo necessário faltar. Para forçar a reversão numa execução ou verificar a seleção sem abrir janela, use

```bash
"$GODOT" --path . -- --raiden-legacy
timeout -s INT 60 "$GODOT" --headless --path . -s res://tools/godot/check_raiden_model.gd
timeout -s INT 60 "$GODOT" --headless --path . -s res://tools/godot/check_raiden_model.gd -- --studio --raiden-legacy
timeout -s INT 60 "$GODOT" --headless --path . -s res://tools/godot/check_raiden_model.gd -- --outdoor
```

O [teste da montagem](../tools/godot/check_raiden_model.gd) espera o modelo novo por padrão. Com `--expect-legacy` ele verifica o retorno automático sem interferir na seleção. A variante de shader `legacy` é independente da escolha da malha.

Para a série visual completa, preparar também [Ayaka](migracao-ayaka.md) e [Ganyu](migracao-ganyu.md) e executar com uma janela Forward+. O ensaio usou Intel Arc B580, Vulkan 1.4.354, X11 e 1280 × 720.

```bash
python3 tools/validate_raiden.py --godot "$GODOT" --display-driver x11
```

O [validador](../tools/validate_raiden.py) escreve em `screenshots/raiden-migration/r8/`. As 48 vistas curtas ficam em `control/` e os seis controles independentes do pescoço em `baseline/`. Para comparar também a reversão em `legacy/`, usar uma cópia com importação limpa e as 48 capturas preservadas da [R1](raiden-r1.md#controle). Por exemplo, com as três conversões já preparadas, a partir da raiz do projeto no Linux

```bash
set -eu
base=$(mktemp -d)
mkdir -p "$base/screenshots/raiden-migration/r1"
touch "$base/screenshots/.gdignore"
rsync -a --exclude=__pycache__ assets looks scripts materials scenes shaders tools project.godot *.csproj *.sln icon.svg* export_presets.cfg "$base/"
cp -r screenshots/raiden-migration/r1/control "$base/screenshots/raiden-migration/r1/"
(
  cd "$base"
  dotnet build
  timeout -s INT -k 5 180 "$GODOT" --headless --path . --import
  python3 tools/validate_raiden.py --godot "$GODOT" --display-driver x11 --compare-r1
)
```

### Resultados

| Controle | Resultado |
| --- | --- |
| Montagem | 21.306 triângulos na personagem e 1.850 na espada. Ponta a 96,08 mm do piso. Sem cruzamento da espada com a personagem ou da trança com a manga. Verificados os oito atalhos de detalhe nas duas cenas interativas com os dois modelos. |
| [Ambiente](../tools/check_environment.py) | 12 verificações. Vermelho médio na bochecha à noite de 198,0 com a lanterna a 1,15 m, 166,0 a 2,25 m e 119,6 desligada. |
| [Cor](../tools/check_color_grade.py) | 11 verificações. Verde médio de 213,2 na luz e 172,0 na sombra. Ao pôr do sol o recorte de pele passou de 100% a 0% de saturação do canal vermelho. |
| [Sombras no chão](../tools/check_ground_shadows.py) | 15 verificações. Contato nas duas solas e duas sombras projetadas separadas no estúdio e no jardim. |
| [Luz indireta](../tools/check_indirect_light.py) | 19 verificações. Azul médio na sombra de 159,5, 163,1 e 166,1 com 0%, 50% e 100% de contribuição. |
| [Rosto e pescoço](../tools/prepare_raiden_face.py) | 34 casos de continuidade, seis controles independentes idênticos e zero pixels acima de 3/255 fora da transição nas três personagens. O albedo ficou idêntico. Passaram também o mapa facial, 61 verificações de bandas, 15 de relevo e 14 de cobertura. |
| [Olhos](../tools/check_eye_parallax.py) | 207 verificações em 18 vistas, com os materiais finais. |

Os testes de luz e rosto aceitam `--raiden-r8` para ler as novas capturas. Os recortes anteriores continuam disponíveis sem essa opção. Na imagem do rosto, medimos a bochecha clara em `(695,418)–(732,446)`, a sombreada em `(775,430)–(799,451)`, a íris em `(657,347)–(682,367)` e a manga em `(34,648)–(205,702)`. O canto do fundo interno passou a `(8,14)–(80,86)` para medir a borda da vinheta no enquadramento fechado. No jardim, o tecido sombreado fica em `(685,412)–(700,440)`. As amostras das duas solas ficam junto às pontas dos calçados nos novos [enquadramentos](../scripts/LookdevSweep.cs). Mantivemos os limites anteriores. As [falhas históricas de contraste](raiden-r1.md#falhas) reaparecem com os recortes e imagens do GLB anterior.

### Reversão, isolamento e limites

- **Sem a Raiden anterior.** Uma cópia sem o GLB, as texturas e os mapas antigos da personagem conservou a rampa compartilhada. Preparada do ZIP, reproduziu as 48 capturas locais byte a byte. A variante opcional `facemap_old` só carrega o mapa histórico quando ele está disponível. As três cenas também abriram fora do modo lookdev.
- **Sem conversão.** Outra cópia sem a pasta local reproduziu os 48 controles da R1. Retirar apenas `weapon_id.png` numa cópia em teste fez as três cenas voltarem ao modelo anterior com aviso. Repor o arquivo reativou a instalação. Os testes de Ayaka e Ganyu passaram para as duas versões de cada personagem.
- **Reversão explícita.** Em importação limpa, `--raiden-legacy` reproduziu as 48 imagens da R1 byte a byte. O cache já existente na árvore de trabalho difere da R1 em 44 imagens, como na R5. Repetimos o teste com a cena anterior e o mesmo cache e os 48 pares coincidiram. Não apagamos o cache do projeto. A importação limpa repetiu os cinco erros conhecidos de superfície vazia do FBX antigo da Ganyu.
- **Repetibilidade.** A execução completa com reversão gravou 668 PNGs distintos. Dos 620 da candidata nas duas preparações, 618 coincidiram byte a byte. Na vista ampla do jardim, oito pixels variaram em até 6/255 ao pôr do sol e três em até 1/255 no crepúsculo. Ambos os conjuntos passaram nas verificações de iluminação.
- **Encerramento.** Na cena principal com a conversão, o processo chegou a sair com código 139 após salvar a imagem. O [ajuste de finalização](decisions.md#raiden-r8) foi verificado com saídas automáticas de 15, 50, 100 e 600 quadros. Para repetir sem alterar a captura normal do projeto, usar a cópia isolada e executar `"$GODOT" --path . --display-driver x11 --quit-after 100`.
- **Privacidade.** O Git ignora o ZIP, os arquivos locais e as capturas do ensaio. Os [pacotes de teste](../export_presets.cfg) de Linux e Windows Desktop conservaram as listas de 381 entradas da R1. Ambos ainda incluem os modelos anteriores. Não testamos um executável Windows. A remoção desses arquivos, a demonstração sem modelos de terceiros, a revisão da distribuição e a [limpeza do histórico](repo-cleanup-audit/README.md) continuam separadas. O aceite cobre apenas a pose estática.
