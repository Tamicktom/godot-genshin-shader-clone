# Referências do shader

Use este índice para localizar a fonte de uma comparação e entender o que ela permite concluir. O [registro de decisões](decisions.md) explica como aplicamos essas observações no Godot. O [README](../README.md) reúne controles, capturas e comandos de reprodução.

<a id="limpeza-l4"></a>
## Limpeza do histórico · L4 em 26/12/2026

**Publicação e conferência remota.** Antes do envio, `git ls-remote --refs origin` confirmou que `Tamicktom/genshin-like-shader` não sofreu alterações desde a L1. O histórico filtrado (`publish-ready.git`, 26 commits em `main`, `git-filter-repo` v2.47.0) foi enviado com `--atomic` para `https://github.com/Tamicktom/godot-genshin-shader-clone` (`refs/heads/main` = `e88a87b6aef1ba3587a21c534bddcf081451ea0b`), confirmado via `git ls-remote --refs` com exatamente uma referência anunciada. Um clone remoto novo diretamente do GitHub passou em `git fsck --full` (`688` objetos, `size-pack: 557,95 KiB`, `692 KiB` em `.git`, `1,7 MiB` no total), auditoria de histórico (`0` caminhos/OIDs proibidos), `dotnet build` (`0` erros/avisos), `godot --headless --import` (`0` linhas `ERROR:`), `tools/validate_demo.py --godot "$GODOT" --exports` (`Demo: PASS`; `Linux.zip` e `Windows Desktop.zip` com 256 entradas cada), `735/735` links internos válidos e `git status` limpo. Ver [decisão da L4](decisions.md#limpeza-l4) e [aceite da L4](repo-cleanup-audit/04-plano-de-execucao-sugerido.md#l4).

<a id="limpeza-l3"></a>
## Limpeza do histórico · L3 em 26/12/2026

**Filtragem e integridade.** Com `git-filter-repo` v2.47.0 (`a40bce548d2c`) sobre clone bare das 4 branches a partir de `737261988737ab92004e563cb4da1c8aaaa7b556` (lista explícita `literal:` de 983 caminhos), `filtered-trial.git` mapeou 25/25 commits (`main` → `fc124c4443b59fb64202fe03dd4b6af7ff119d30`), passou em `git fsck --full` (`678` objetos, `0` erros), removeu `0` caminhos/OIDs exclusivos proibidos restantes e reproduziu 205/205 arquivos de `HEAD` com SHA-256 idêntico ao manifesto da L2. Em segundo clone novo, `size-pack` foi `551,23 KiB` (`748 KiB` em `.git`, `1,8 MiB` no total).

**Dois clones em Forward+ (Godot 4.7 .NET `5b4e0cb0f`, X11, 1280 × 720, Intel Arc B580, Mesa 26.2.4, Vulkan 1.4.354).** O **Clone 1 (público)** passou em `dotnet build`, `--headless --import` (`0` erros), `validate_demo.py --exports` (`Demo: PASS`; `Linux.zip` e `Windows Desktop.zip` com 256 entradas cada), abertura em janela Forward+ das três cenas, `0` `.import` em `screenshots/`, `718/718` links internos válidos e `git status` limpo. O **Clone 2 (restaurado)** com `looks/`, `model-inbox/`, `assets/*/source/`, controles R1 e `before_ganyu_ayaka/` passou na importação limpa (com exatamente os 5 diagnósticos conhecidos `surfaces.is_empty()` do FBX antigo da Ganyu), preparação Ayaka → Ganyu → Raiden + modos `--*-legacy`, `check_face_neck_plane.gd`, gerador de cabelo (`0` diferenças RGB), `validate_raiden.py --display-driver x11 --compare-r1` (`48/48` R1 idênticos), comparação byte a byte de `48/48` R8 contra o arquivo privado, `check_shade_coverage.py`, `check_face_map.py`, `check_band_separation.py`, A/B `nohairmask` (`6.985` px) e `facemap_old` (`360.629` px), dois controles negativos (exit `2` com causas esperadas) e `git status` limpo. Ver [relatório da L3](repo-cleanup-audit/06-relatorio-ensaio-l3.md) e [decisão da L3](decisions.md#limpeza-l3).

<a id="limpeza-l2"></a>
## Limpeza do histórico · L2 em 26/12/2026

**Cabelo da Raiden e originais históricos.** Em `tools/generate_raiden_hair_highlight.py`, os seis atlas `source/raiden_shogun 2_{0..5}.png` coincidiram byte a byte em RGB com `3f82fd5:assets/raiden-shogun/textures/gltf_embedded_{0..5}.png` após inversão vertical. Na geração da máscara `1024 × 1024`, a leitura direta alterou `128.007` pixels RGB, enquanto `main()` atualizado com `FLIP_TOP_BOTTOM` reproduziu `looks/raiden_hair_highlight.png` (SHA-256 `6522d4279f4ef3bf718627bf4f49922faa27e953883e99b65c0ce2fa9a568ed3`) com `0` pixels diferentes. Contra o pacote privado (`before_ganyu_ayaka/`), `check_face_neck_preservation.py --baseline-dir` passou nas três personagens (4/4 originais idênticos) e os dois controles negativos retornaram saída `2` (`too few face/neck pairs (5)` em Ganyu; `median RGB jump=42.00, baseline=42.00` em Ayaka).

**Cópia separada pública e restauração privada.** Na cópia candidata pública de 204 arquivos (sem `assets/*` exceto `assets/README.md`, sem `looks/`, sem ZIPs, sem `screenshots/*` exceto `.gdignore`, sem `docs/images/`, sem PNGs da P3.5, sem cache `.godot/`), com Godot 4.7 .NET `5b4e0cb0f`, `dotnet build` (`0` erros/avisos), `--headless --import` (`0` linhas `ERROR:`) e `check_demo.gd` (`Demo: PASS` nas três cenas) passaram. Restaurando apenas `looks/` e os 3 ZIPs de `model-inbox/` do pacote privado (sem `assets/*/source/`), a instalação na ordem Ayaka → Ganyu → Raiden passou em `check_ayaka_model.gd`, `check_ganyu_model.gd`, `check_raiden_model.gd` (`main`/`studio`/`outdoor`) e `check_face_neck_plane.gd` nas três personagens (Ayaka `0,05787 m`, Raiden `0,05632 m`, Ganyu `0,05810 m`), com `git status` limpo sob o novo `.gitignore`. O recálculo por OID sobre `main` (`e73d7d6`) estimou `1,27 MiB` comprimidos (478 blobs, 220 caminhos) contra `471,78 MiB` originais. Ver [decisão da L2](decisions.md#limpeza-l2) e [inventário L2](repo-cleanup-audit/05-inventario-l2-e-estado-esperado.md). Estes ensaios não substituem a validação em clone filtrado da L3 nem testes em janela no Windows.

<a id="limpeza-l1"></a>
## Limpeza do histórico · L1 em 26/12/2026

**Levantamento e espelho inicial.** Em 26/12/2026, a verificação local e remota confirmou zero tags, zero stashes, zero commits fora de `main` nas branches e `origin` idêntico ao [levantamento da auditoria](repo-cleanup-audit/01-historico-git-e-blobs.md) (`main` em `d27d95ff52b3744d80a757fd15216a231d9f51fe`, `convert-to-csharp` local `bcb06903c7de3af20997833486bb383b38a0eea1` / remoto `b614cb4714e522978f04a17acec66bf249d57c01`, `prototype-different-organization` `b614cb4714e522978f04a17acec66bf249d57c01`, `experimentation-1` e `refs/pull/1/head` `4874e9ba711333c68436f6eae831fa1405865c6e`). O espelho `mirror-initial.git` criado com `git clone --mirror --no-local` em `~/backups/genshin-like-shader-l1-20261226/` reproduziu as 102 referências locais (incluindo 93 `refs/t3/*`) e passou em `git fsck --full` sobre os 3.414 objetos.

**Manifesto privado e restauração independente.** O pacote `private-bundle/` reuniu 506 arquivos (197.537.040 bytes), todos validados por `sha256sum -c`: os três ZIPs de `model-inbox/` com hashes idênticos aos da [inspeção de procedência](comparacao-modelos-pmx.md#entradas-e-procedência), `assets/` e `looks/` com `.import`, as quatro imagens da P3.5, os 16 PNGs de `before_ganyu_ayaka/`, os 15 logs de `neck_validation/`, sete montagens `_compare_*.png`, os 48 controles de R1 e 48 de R8 (com logs e baselines), a captura `screenshots/scene_loaded.png` (381.914 B, SHA-256 `c28e3af62ace3139bb215ad46b0710945641c01f7b3f78c0d81126806ae1e733`) e o atlas `3f82fd5:assets/raiden-shogun/textures/gltf_embedded_1.png` (490.835 B, SHA-256 `27489d22a111a583fb55ce496beb44d3f15f2d81697c7e60455805b6392df016`, mais `.import`). Um clone temporário independente a partir de `mirror-initial.git` conferiu os OIDs das quatro branches, extraiu o atlas de `3f82fd5` byte a byte e reaplicou `unstaged.patch` mais os arquivos não rastreados com igualdade byte a byte nos 45 modificados e 59 novos.

**Consolidação e limites.** As verificações são testes locais de integridade e recuperação que fundamentam a [decisão da L1](decisions.md#limpeza-l1) e o [plano L1–L4](repo-cleanup-audit/04-plano-de-execucao-sugerido.md#l1). Os três commits consolidados (`0488e26`, `3219715`, `eeb6b89`) e o commit de registro da L1 passam em `git diff --check`; o OID consolidado final e a conferência em clone limpo ficam registrados em `~/backups/genshin-like-shader-l1-20261226/refs/`. Esta etapa não valida filtragem de histórico, redução de tamanho nem publicação remota.

<a id="modelos-oficiais"></a>
## Modelos para a migração

**Fontes preliminares de 20/12/2026.** O [anúncio de distribuição de modelos 3D da HoYoverse](https://genshin.hoyoverse.com/m/ja/news/detail/104561) orienta o download pelos ícones das personagens. O [perfil do Aplaybox indicado para a coleta](https://www.aplaybox.com/u/680828836) é o ponto de partida. A autoria de cada publicação e a revisão dos modelos ainda precisam de confirmação individual.

A [publicação de Yun Jin no Aplaybox](https://www.aplaybox.com/details/model/HsAbrYZUPEgC) motivou a [verificação por pacote](migracao-modelos-oficiais.md#analise) e a [decisão sobre o recebimento local](decisions.md#migracao-modelos).

**Pacotes fornecidos em 21/12/2026.** Os arquivos `readme【一定要看】.txt` dos [três ZIPs identificados por SHA-256](comparacao-modelos-pmx.md#entradas-e-procedência) e os comentários dos PMX de personagem creditam miHoYo e 观海. O texto admite alguns ajustes e pede que não se faça redistribuição ou uso comercial. Não especifica o fluxo GLB/Godot ou a publicação de mapas derivados. As condições registradas vêm dos arquivos locais. Os links das páginas individuais não acompanharam os pacotes.

O [teste local de geometria e atlas](comparacao-modelos-pmx.md#método-e-limites) embasa a [ordem dos ensaios](decisions.md#comparacao-pmx). Mede os arquivos antes da conversão. Não há comparação com capturas do jogo ou renderização dos PMX nesta etapa.

<a id="demo"></a>
## Demonstração sem modelos externos · 26/12/2026

**Origem.** A [auditoria de dependências](repo-cleanup-audit/02-assets-modelos-e-looks.md#demo) identificou as referências obrigatórias e a necessidade de testar sem cache. O projeto gera a [geometria](../scripts/demo/DemoRobot.cs) e as [cores e rampas](../scripts/demo/DemoPalette.cs) em tempo de execução. As observações abaixo vêm de ensaios locais com Godot 4.7 .NET `5b4e0cb0f`, Forward+, X11 e Intel Arc B580. Não usamos capturas do jogo para definir esses robôs.

**Seleção e imagem.** O [validador](../tools/validate_demo.py) compila numa pasta temporária sem `.godot/`, `assets/`, `looks/` ou `model-inbox/`, importa e abre a cena principal. O [teste das cenas](../tools/godot/check_demo.gd) conferiu três variantes, sete slots por robô, rampas, emissão, contornos e 12 câmeras em cada uma das duas cenas individuais. Abrimos as três cenas em janela e geramos 29 capturas a 1280 × 720. A imagem `lineup_tight_ramp` coincidiu byte a byte com a da cópia completa usando `--demo` e as três opções antigas juntas. A captura do F5 revelou a sobreposição do painel no primeiro robô e confirmou o ajuste da câmera.

**Instalações parciais.** Em outra cópia, coexistiram a Ayaka ausente, a Raiden anterior e a Ganyu convertida. Manter somente as conversões sem `looks/` revelou que os dois recursos de aparência locais ainda referenciam as rampas compartilhadas. Após a [verificação das dependências](../scripts/LocalCharacterModel.cs), as três cenas recorreram aos robôs e o log identificou as rampas ausentes. Com `looks/` preservado, foi possível [preparar os três ZIPs](../assets/README.md#preparar-as-personagens) e abrir as cenas sem nenhuma pasta `source/`.

**Exportação e regressão.** O teste `--exports` verificou 256 entradas por plataforma com os modelos instalados. Os únicos recursos em `.godot/imported/` foram ícone, matcap e shader do compositor. Também geramos os dois executáveis em uma cópia sem modelos. O volume FAT com `showexec` bloqueou a execução direta do binário Linux. Extraído do `.tar.gz` em um sistema de arquivos com permissões Unix, ele abriu os três robôs sem opções de seleção e encerrou normalmente após 60 quadros. Não executamos a versão Windows. Em importação limpa com todos os modelos, o [ensaio integrado](migracao-raiden.md#reproduzir-r8) preservou os 48 controles da R1 e os 48 da R8. Repetiram-se os cinco diagnósticos `surfaces.is_empty()` do FBX antigo da Ganyu, ausentes na cópia sem personagens. A [decisão](decisions.md#demo) trata do conteúdo da demonstração. A inspeção do pacote não abrange o histórico Git ou a autorização de publicação.

<a id="raiden-r8"></a>
## R8 · Seleção, regressão e encerramento em 25/12/2026

**Origem dos dados.** A montagem usa o [pacote recebido de Raiden e da espada](comparacao-modelos-pmx.md#raiden), com créditos e procedência descritos no [inventário dos ZIPs](comparacao-modelos-pmx.md#entradas-e-procedência). Os controles vêm do [ensaio local R1](raiden-r1.md#controle) e das verificações de [rosto](#raiden-r5), [íris](#raiden-r6) e [acabamento](#raiden-r7). As imagens são do projeto em Forward+ na Intel Arc B580. Não são capturas do jogo.

**Comparações reproduzíveis.** O [validador](../tools/validate_raiden.py) usa o [carregador das cenas](../scripts/LocalCharacterModel.cs). Em cópias limpas, a seleção antiga explícita e o retorno automático sem conversão reproduziram os 48 controles congelados. A retirada de uma textura da espada em cópia isolada também selecionou o GLB antigo. Outra cópia, sem o GLB e os atlas anteriores, reproduziu as 48 vistas da nova pose. A [comparação com o cache anterior](migracao-raiden.md#reproduzir-r8) distingue a diferença de importação já observada na R5 da diferença de ordem de carga. As duas falhas da [referência antiga](raiden-r1.md#falhas) continuam mensuráveis nas imagens originais. O teste de exportação compara listas de arquivos, sem atestar permissão de publicação.

**Falha ao fechar a cena principal.** Com Godot 4.7 stable mono `5b4e0cb0f`, X11 e `--quit-after 50`, o GDB apontou `SIGSEGV` na thread `.NET Finalizer` durante o descarregamento de bibliotecas na thread principal. O mapa local de métodos do .NET (`DOTNET_PerfMapEnabled=1`) associou a pilha a `Godot.Collections.Array.Finalize`, `Dispose` e `godotsharp_array_destroy`. A cena antiga fechou normalmente. A [decisão da R8](decisions.md#raiden-r8) registra o ajuste e o limite do diagnóstico. Após o ajuste, a cena principal encerrou com código zero após 15, 50, 100 e 600 quadros. Uma cópia sem o modelo antigo passou em mais duas saídas a 100 quadros por cena.

<a id="raiden-r7"></a>
## R7 · Atlas da espada, contato e silhueta em 25/12/2026

**Material fornecido.** O [ZIP identificado pelo hash e creditado a miHoYo e 观海](comparacao-modelos-pmx.md#entradas-e-procedência) contém os [dois PMX da Raiden](comparacao-modelos-pmx.md#raiden). O [teste local de cobertura UV](../tools/check_raiden_finish.py) lê os índices dos grupos da personagem e da espada e rasteriza as ilhas na resolução de cada máscara. Em `刀.png`, a regra antiga cobriu 175.111 dos 176.965 texels de `AL2` com valor ≥ 100/255. Restringir a seleção aos traços claros reduziu a área a 58.053 texels e preservou o detalhe violeta de `AL3`. O atlas separado `刀AL.png` fornece o alfa de `AL1`. A orientação foi conferida no dourado da guarda e na empunhadura fosca.

**Geometria e imagens locais.** Na [pose da R4](migracao-raiden.md#r4), 86 segmentos das faces de `左袖` atingiram `发`. A contagem inclui arestas compartilhadas. O [teste bidirecional no Godot](../tools/godot/check_raiden_pose.gd) deixou de detectar cruzamentos entre manga e trança após o ajuste. No mesmo levantamento de arestas contra `发`, a contagem permaneceu em 12 no laço `蝴蝶结`, 4 no adorno `饰品2` e 32 em `体` nas duas poses. No [ensaio em Forward+](migracao-raiden.md#reproduzir-r7), `noglow` e `noemis` separam a emissão direta do brilho aplicado à imagem. As variantes `nohull`, `nocomp` e `comp_mask` permitem identificar a origem dos contornos. Essas observações fundamentam a [decisão da R7](decisions.md#raiden-r7). Medem o shader do projeto, a pose estática e as câmeras indicadas. Não estabelecem fidelidade ao jogo nem condições de redistribuição.

<a id="raiden-r6"></a>
## R6 · Camadas da íris e oclusão em 25/12/2026

No [pacote fornecido, creditado a miHoYo e 观海](comparacao-modelos-pmx.md#entradas-e-procedência), a superfície `目` de `雷电将军.pmx` usa o atlas `发.png`. O [teste no Godot](../tools/godot/check_raiden_eyes.gd) percorre os índices da [malha rígida da R4](migracao-raiden.md#r4). Com `(U, 1 − V) × 1024`, as regiões de `eye_depth` separam 120 triângulos de disco, 40 de pupila e 36 de cada reflexo. A soma dos produtos vetoriais dos triângulos de cada disco, normalizada após a soma, deu normais locais de `(±0,184156, −0,150388, 0,971324)`. O sinal de X acompanha o lado do disco.

A [referência de Butteruni e as matrizes do Godot](#paralaxe-dos-olhos) orientam o movimento relativo. As amplitudes e os limites de visibilidade vêm do [ensaio local em Forward+](migracao-raiden.md#reproduzir-r6). Na vista alta, o reflexo branco à direita da imagem já aparece parcialmente coberto pela pálpebra em `p433`. A [decisão da R6](decisions.md#raiden-r6) registra como preservar essa cobertura. A medição vale para a pose e as câmeras do estudo. Não mede o shader do jogo.

<a id="raiden-r5"></a>
## R5 · Correspondência facial e continuidade em 24/12/2026

No [PMX local creditado a miHoYo e 观海](comparacao-modelos-pmx.md#entradas-e-procedência), o ponto central mais avançado do nariz em `面` fica perto de (512, 578) em 1024 texels. Com V invertido, chega a (512, 446), dentro da região marcada em `face_relief` no [gerador do projeto](../tools/generate_raiden_details.py). O [medidor da face](../tools/godot/bake_face_map.gd) e o [projetor de pescoço](../tools/godot/bake_face_neck_blend.gd) trabalharam sobre o GLB rígido da R4. A primeira medida usa a superfície facial principal e a segunda usa a borda compartilhada com o atlas corporal.

O [ensaio no Godot](migracao-raiden.md#r5) mediu a resposta angular, o contato da franja, o relevo e a cobertura. Os alvos de 77°, 84°, 100° e 105° vêm da [comparação anterior com o simulador de Butteruni](#butteruni-e-a-sombra-facial), uma reconstrução de outra personagem. A [decisão da R5](decisions.md#raiden-r5) avalia continuidade e preservação no projeto. Essas medidas não estabelecem fidelidade à Raiden no jogo. A [referência histórica da R1](raiden-r1.md#falhas) continua separada das regiões de medição da nova câmera.

<a id="raiden-r4"></a>
## R4 · Pose, empunhadura e câmera em 24/12/2026

Os PMX `雷电将军.pmx` e `武器.pmx` do [pacote local creditado a miHoYo e 观海](comparacao-modelos-pmx.md#entradas-e-procedência) fornecem os pivôs, pesos BDEF, distâncias no repouso e a camada `AL1`. A [mão aberta da R1](raiden-r1.md#controle) é uma referência visual do projeto. O pacote não define o encaixe escolhido para o Godot. A escala relativa e os ângulos da [R4](decisions.md#raiden-r4) são ajustes locais.

O [medidor facial](../tools/godot/bake_face_map.gd) encontrou a base da cabeça a partir da simetria da superfície principal. No Godot 4.7 .NET, o [teste de encaixe](../tools/godot/check_raiden_pose.gd) compara arestas e triângulos importados no espaço da personagem. Em uma conferência independente, agrupei as faces de `Mesh.get_faces()` transformadas nesse espaço em três malhas, sem soldar vértices. Com trimesh 5.2.6 e python-fcl 0.7.0.11, `CollisionManager.min_distance_single` mediu a separação mínima entre a personagem e cada parte da arma. Converti as unidades locais em milímetros multiplicando por 100. A distância mínima ao cabo foi 0,174 mm junto aos dedos. A camada extra ficou a 55,36 mm da personagem. Esses pacotes foram usados só na contraprova.

As [capturas locais](migracao-raiden.md#reproduzir-r4) em Forward+ na Arc B580 isolam a contribuição violeta da camada e o efeito de retirar a espada. Elas avaliam o enquadramento e a pose estática. Não medem fidelidade ao jogo, física ou emissão final.

<a id="raiden-r3"></a>
## R3 · UVs, cobertura e materiais em 24/12/2026

O [pacote local da Raiden](comparacao-modelos-pmx.md#entradas-e-procedência), creditado a miHoYo e 观海, contém os atlas `面`, `发`, `肌` e `衣`. O [conversor](../tools/prepare_raiden_materials.py) compara posição e UV dos três vértices por face e rasteriza a pele exclusiva. A amostra de 87.765 texels dessa região é opaca. A cobertura compartilhada inclui valores intermediários de alfa. A [comparação com o GLB anterior](comparacao-modelos-pmx.md#raiden) orienta a separação dos materiais. O GLB anterior é a referência do projeto, sem equivalência comprovada com a renderização do jogo.

No Godot 4.7 .NET, as UVs lidas de `Mesh.ARRAY_TEX_UV` coincidiram com as coordenadas diretas nas [duas conversões](migracao-raiden.md#r3). O [teste permanente](../tools/godot/check_raiden_materials.gd) confere a orientação em sobrancelhas, íris, manga esquerda e unhas. As [20 capturas locais](migracao-raiden.md#reproduzir-r3) documentam cinco câmeras fixas. A [decisão da R3](decisions.md#raiden-r3) limita a conclusão à pose de repouso.

<a id="raiden-r2"></a>
## R2 · Importação local da Raiden e da espada em 24/12/2026

Os dois PMX e os sete atlas difusos do [pacote recebido](comparacao-modelos-pmx.md#entradas-e-procedência), creditado a miHoYo e 观海, forneceram os dados do [inventário por grupo](migracao-raiden.md#r2). Os intervalos de alfa vêm dos PNGs originais. A inspeção não determina como os efeitos de esfera e as transparências devem aparecer no shader.

No Godot 4.7 .NET `5b4e0cb0f`, o [teste das prévias](../tools/godot/check_raiden_preview.gd) encontrou uma face degenerada de `体` com compressão padrão. Desativar a compressão da malha preservou os 7.004 triângulos do grupo e a orientação das 27.367 faces das duas prévias. A [comparação com a R1](migracao-raiden.md#reproduzir-r2) cobre as cenas antigas. A [decisão da R2](decisions.md#raiden-r2) mantém a seleção das cenas até a integração.

<a id="raiden-r1"></a>
## R1 · Referência local da Raiden em 24/12/2026

A [série de controle](raiden-r1.md#controle) foi renderizada no Godot 4.7 com o [LookdevSweep](../scripts/LookdevSweep.cs), os [enquadramentos do estúdio](../scripts/RaidenStudio.cs) e o [jardim](../scripts/RaidenOutdoor.cs). O GLB anterior mostra a mão aberta junto ao cabo. Os 48 pares repetidos na mesma sequência coincidiram no mesmo equipamento. São imagens do projeto. A pose do PMX e a fidelidade ao jogo permanecem sem avaliação nesta etapa.

Os testes locais de [cobertura](../tools/check_head_shadow.py) e [cor](../tools/check_color_grade.py) produziram três [falhas de contraste reproduzíveis](raiden-r1.md#falhas) em regiões fixas da bochecha. As medições registram o estado anterior e não identificam a causa. A [decisão da R1](decisions.md#raiden-r1) preserva os limites para as próximas comparações.

<a id="raiden-plano"></a>
## Raiden e espada no leitor PMX

**Inspeção local de 24/12/2026.** O [pacote recebido e identificado por SHA-256](comparacao-modelos-pmx.md#entradas-e-procedência) credita miHoYo e 观海. Para repetir a leitura, abrir `model-inbox/raiden-shogun/shogun.zip` com `zipfile.ZipFile` e `metadata_encoding="gb18030"`. Ler os 17 primeiros bytes de cada PMX. Os oito bytes de configuração a partir do deslocamento 9 são `00 00 02 01 01 02 01 02` em `雷电将军.pmx` e `00 00 02 01 01 01 01 01` em `武器.pmx`. Os tamanhos dos índices de osso e de corpo rígido ficam nos deslocamentos 14 e 16, contando de zero.

Antes da [R2](#raiden-r2), a função `read_mesh` do [leitor local](../tools/static_pmx.py) exigia a primeira sequência e pulava os pesos de vértice supondo índices de osso de dois bytes. A leitura do cabeçalho não valida a importação, a pose ou o encaixe da arma. A [cena atual](../scenes/raiden-shogun.tscn) distingue a translação do modelo da orientação de `HeadAxes`. Ver a [decisão sobre a sequência dos testes](decisions.md#raiden-plano).

<a id="ganyu-local"></a>
## Ganyu em pose estática no Godot

**Ensaio local de 21/12/2026.** O [pacote recebido](comparacao-modelos-pmx.md#ganyu) atribui a miHoYo e 观海 o modelo `甘雨.pmx`. A tabela de materiais identifica a Visão e os atlas `tex/肌.png` e `tex/服.png` permitem verificar a cobertura complementar. A [validação no projeto](migracao-ganyu.md#validacao) confronta o GLB gerado com o FBX da cena anterior. O [teste de projeção](../tools/godot/check_face_neck_plane.gd) revelou o compartilhamento de UVs entre pescoço e roupa. O [controle de emissão](../tools/check_ganyu_emission.py) mede a diferença entre duas variantes em vistas isoladas.

Essas observações embasam a [separação dos materiais da Ganyu](decisions.md#ganyu-local). São testes locais de uma pose, sem referência visual do jogo. Não verificam a autoria da publicação individual, os direitos de distribuição ou a aparência em animação.

<a id="ayaka-local"></a>
## Ayaka em pose estática no Godot

**Ensaio local de 21/12/2026.** A entrada foi `神里绫华.pmx` e os quatro atlas de `tex/` do [pacote recebido](comparacao-modelos-pmx.md#ayaka), com créditos a miHoYo e 观海 no aviso do ZIP. O [relatório](migracao-ayaka.md#evidência-local) registra referências de `d27d95f`, versão do motor, GPU, diferenças nas mangas, controles de câmera e resultados de [materiais](../tools/godot/check_ayaka_model.gd), [simetria](../tools/godot/check_face_neck_plane.gd) e [continuidade](../tools/check_face_neck_seam.py). Os [comandos de reprodução](migracao-ayaka.md#reproducao) usam o próprio projeto, sem capturas do jogo. Sustentam a [decisão de carregar a conversão local](decisions.md#ayaka-local) para essa pose. Não demonstram equivalência em animação nem esclarecem as condições de distribuição.

## Butteruni e a sombra facial

**Fonte da P4.3.3.** O [artigo de Butteruni sobre a renderização de Genshin Impact](https://butteruni.github.io/2026/09/27/genshin-rendering-analysis/) inclui um simulador WebGL da Sandrone. A [seção sobre o limiar do mapa facial](https://butteruni.github.io/2026/09/27/genshin-rendering-analysis/#光向怎样决定-sdf-的比较阈值) mostra como a direção da luz se relaciona com os valores gravados na textura.

### Como explorar o simulador

| Controle | Uso |
| --- | --- |
| 着色 | Exibe o resultado iluminado e habilita o controle de luz. |
| 底色 / 法线 | Mostra a cor base ou as normais. A cor base ajuda a identificar detalhes já pintados no nariz. |
| 面部 / 眼部 | Enquadra o rosto ou aproxima a região dos olhos. |
| 主光方向 | Move a luz principal. Com a câmera frontal, 0° ilumina de frente, +90° pela direita da tela e −90° pela esquerda. |
| 描边 / 局部遮蔽 / 后处理 | Liga ou desliga contorno, oclusão local e pós-processamento, respectivamente. |

Para comparar, mantenha a câmera frontal e varie apenas a luz. Em **67°**, observe a pequena sombra no nariz e a bochecha ainda clara. Em **90°**, compare a área sob o olho com a parte inferior da mesma bochecha. Em **115°**, veja até onde a sombra avançou no lado oposto.

### O que o código do simulador confirma

- O [controle de luz](https://butteruni.github.io/peanut/viewer.js) altera o azimute. O [renderizador](https://butteruni.github.io/peanut/renderer.js) obtém a elevação dos dados da personagem. Na versão consultada para a P4.3.3, a elevação era de aproximadamente 35°.
- A função `faceBand` do [shader WebGL](https://butteruni.github.io/peanut/shaders.js) usa a direção horizontal da luz, combina os canais vermelho e alfa do mapa e compara o valor local com `clamp((1 − cos θ) / 2, 0.03, 0.97)`. Uma curva logística de inclinação 100 suaviza a borda. Cada ponto do rosto pode cruzar o limiar em um ângulo diferente.
- O artigo descreve a análise do jogo e o código mostra a implementação do simulador. Os detalhes diferem, inclusive no espelhamento horizontal. Para reproduzir o comportamento do controle interativo, usamos o código do simulador como referência.

**Limite da comparação.** Os ângulos de transição da Sandrone foram estimados em pontos da superfície. O desenho depende do mapa e das proporções de cada rosto. Ainda faltam medições equivalentes da Raiden dentro do jogo. Consulte a [decisão da P4.3.3](decisions.md#p433) para ver a adaptação e as medições locais.

## Paralaxe dos olhos

- Na [seção sobre a profundidade da íris](https://butteruni.github.io/2026/09/27/genshin-rendering-analysis/#先求视线在虹膜里的落点), Butteruni descreve como a direção de observação altera o ponto de leitura da íris e desloca os padrões sobrepostos em proporções diferentes. No simulador, selecione **眼部** e arraste a câmera com a luz parada. A engrenagem faz parte do desenho da Sandrone. O que aproveitamos na [P4.4](decisions.md#p44) foi o movimento relativo entre planos.
- A [referência de shaders espaciais do Godot](https://docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/spatial_shader.html#vertex-built-ins) distingue a câmera principal do ponto de vista de cada passe. Usamos `MAIN_CAM_INV_VIEW_MATRIX` para que o deslocamento acompanhe a câmera mesmo durante a renderização de sombras. A documentação define as matrizes. As distâncias de deslocamento são ajustes locais.
- A inspeção do modelo anterior (`assets/raiden-shogun/source/raiden_shogun 2.glb`, preservado no pacote privado) identificou no material `material_4` quatro partes desconectadas por olho. O disco tem 41 vértices, a pupila tem 21 e cada reflexo tem 19. O [teste local](../tools/check_eye_parallax.py) compara posição e área projetadas no Godot. A validação cobre a pose e o atlas atuais da Raiden.

## Capturas da Raiden no jogo

As publicações do HoYoLAB abaixo embasaram a [análise visual da P3.5](analise-p35/README.md), que identifica as imagens específicas e as vistas correspondentes no Godot.

| Origem | O que comparar | Limite |
| --- | --- | --- |
| [BunnyWifALaptop, missão da Raiden](https://www.hoyolab.com/article/4407952) | Sombra do nariz, franja, argolas e emblema | Os olhos estão fechados. |
| [Lacole, quinta foto](https://www.hoyolab.com/article/908319) | Leitura dos olhos e do nariz em contraluz | O efeito Electro altera a cor e o brilho da borda. |
| [Elli, duas primeiras fotos](https://www.hoyolab.com/article/17873751) | Silhueta e contraste entre as mangas e o céu | Câmera e cenário diferem do estúdio. |
| [ErzaScarleto, Inazuma à noite](https://www.hoyolab.com/article/23760230) | Contraste noturno e relação entre personagem e ambiente | A exposição e a contribuição de cada luz são desconhecidas. |

Essas capturas ajudam a avaliar [materiais](decisions.md#materiais) e [iluminação](decisions.md#ambiente). A direção exata da luz e as fórmulas do jogo permanecem indeterminadas.

## Estudos em Unity URP

- [Adrian Mendez, Genshin Impact Character Shader Breakdown](https://www.artstation.com/artwork/wJZ4Gg) apresenta uma reconstrução em Unity. O [resumo técnico local](genshin-impact-character-shader-breakdown.md) (sem o espelho de mídia `docs/images/`) e a [comparação com Godot](shader-comparison-with-genshin-breakdown.md) ajudam a localizar os estudos de rampa, cabelo, metal, sombra facial e contorno. A comparação retrata uma etapa anterior do projeto.
- O [estudo de divergências](urp-reference-divergence/README.md) compara o projeto à amostra mínima `URPSimpleGenshinShaders`. A [metodologia](urp-reference-divergence/01-reference-baseline.md) delimita o escopo da amostra. Ela ajuda a investigar a direção da luz e a leitura do mapa facial. Recursos ausentes na amostra podem continuar úteis no Godot. Veja as [decisões de base](decisions.md#base).

## Evidências locais

| Investigação | Evidência que vale preservar | Decisão relacionada |
| --- | --- | --- |
| [Cobertura e altura do sol na P3.5](analise-p35/README.md) | Sob cobertura, os 7.425 pixels do recorte facial ficaram idênticos enquanto a roupa escureceu. A mudança de elevação também deixou o recorte inalterado. | [Visibilidade do sol e relevo](decisions.md#relevo) |
| [Continuidade entre rosto e pescoço](face-neck-validation.md) | Registra seleção de malha, pose, escala, projeção e comparação com a mistura desligada. | [Transição no pescoço](decisions.md#pescoco) |
| [Varreduras faciais no estúdio](lookdev-reference.md#raidens-angular-facial-shadow-p433) | As capturas mostram o resultado final. O [teste de ângulos](../tools/check_face_bands.py) mede o sinal de luz em regiões fixas. | [Sombra angular](decisions.md#p433) |

Ao incluir uma fonte, registre a autoria ou origem, o link direto, a seção útil, a observação que influenciou o trabalho e os limites da evidência. Vincule a decisão correspondente quando houver.
