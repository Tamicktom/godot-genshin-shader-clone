# Decisões técnicas e artísticas do shader

Este registro reúne as escolhas que explicam o comportamento atual e as alternativas que ainda aparecem nas comparações. Consulte as [referências](references.md) para avaliar as fontes e o [README](../README.md) para reproduzir os testes.

O [plano de refatoração](genshin-like-refactor-plan.md#decision-log) preserva o histórico inicial. Algumas decisões daquele plano mudaram. Por exemplo, hoje usamos testes numéricos junto das capturas e a Raiden tem um mapa angular próprio.

<a id="limpeza-l4"></a>
## 26/12/2026 — Etapa L4 publicada em repositório separado

**Escopo e escolha.** Conforme a autorização do mantenedor e a recomendação do [plano L1–L4](repo-cleanup-audit/04-plano-de-execucao-sugerido.md#l4), publicamos o histórico filtrado em um repositório público separado — [Tamicktom/godot-genshin-shader-clone](https://github.com/Tamicktom/godot-genshin-shader-clone) — enviando apenas `refs/heads/main` (26 commits filtrados com `git-filter-repo` v2.47.0 a partir de `497db68`, incluindo o [relatório da L3](repo-cleanup-audit/06-relatorio-ensaio-l3.md)). Deixamos de lado as branches antigas já contidas em `main` e não alteramos o repositório original `Tamicktom/genshin-like-shader`, nem seus backups protegidos em `~/backups/genshin-like-shader-l1-20261226/`.

**Evidências e limites.** A conferência em clone remoto novo diretamente do GitHub aprovou integridade (`688` objetos, `692 KiB` em `.git`), ausência de caminhos/OIDs proibidos, compilação, importação limpa, `validate_demo.py --exports` e links internos ([medições da L4](references.md#limpeza-l4)). O repositório original segue existindo (com `refs/pull/1/head` inalterada) e permanece público até decisão separada do mantenedor de torná-lo privado ou arquivá-lo. Não misturar commits ou merges do histórico original no novo repositório filtrado.

<a id="limpeza-l3"></a>
## 26/12/2026 — Etapa L3 aprovada em clone descartável e dois clones de validação

**Escopo e problema.** Antes de autorizar qualquer publicação na L4, era necessário comprovar que o filtro de histórico elimina todos os caminhos e blobs privados sem corromper o repositório e sem regressão visual ou numérica tanto na árvore pública quanto na restauração privada.

**Escolha e execução.** Executamos `git-filter-repo` v2.47.0 em um clone bare descartável (`~/backups/genshin-like-shader-l3-20261226/filtered-trial.git`) contendo apenas as quatro branches de projeto (`0` `refs/t3/*`, `0` `refs/remotes/*`), usando lista explícita `literal:` de 983 caminhos históricos e preservando as cinco exceções obrigatórias da [L2](#limpeza-l2). Todos os 25 commits foram mantidos sem remoção de merges ou commits vazios; o tamanho em clone novo caiu para `551,23 KiB` em pack (`748 KiB` em `.git`).

**Evidências e limites.** Os dois clones independentes — público (Clone 1) e restaurado com o pacote privado (Clone 2) — passaram em todos os critérios de aceite da L3, incluindo `validate_demo.py --exports`, abertura Forward+ das três cenas na Arc B580, restauração Ayaka → Ganyu → Raiden, `48/48` controles R1 e `48/48` controles R8 idênticos byte a byte, 34 casos de pescoço, preservação, controles negativos, `nohairmask`, `facemap_old` e `0` diferenças RGB na máscara de cabelo. Ver [relatório da L3](repo-cleanup-audit/06-relatorio-ensaio-l3.md) e [medições](references.md#limpeza-l3). A execução do binário `.exe` em Windows continua não testada neste host Linux, e o envio remoto segue bloqueado até aprovação explícita da L4 (destino, visibilidade e branches).

<a id="limpeza-l2"></a>
## 26/12/2026 — Etapa L2 de preparação da árvore pública e restauração privada

**Escopo e problema.** Antes de filtrar o histórico na L3, era preciso corrigir o gerador histórico de brilho do cabelo, migrar todas as referências documentais a capturas e mídia de terceiros, fixar quais arquivos ficam na árvore pública versus no pacote privado e validar em cópia separada tanto o projeto público sem modelos quanto a restauração privada completa.

**Escolhas.**
- **Todo `looks/` no pacote privado (`/looks/` no `.gitignore`).** Manter `looks/*.tres` na árvore pública sem seus PNGs quebraria referências `ext_resource` no importador do Godot, e `export_presets.cfg` / `validate_demo.py` já excluem toda a pasta `looks/`. Manter os 73 arquivos de `looks/` no pacote privado reduz o histórico público estimado de 471,78 MiB para 1,27 MiB (478 blobs) mantendo a importação pública com zero erros. Alternativa descartada: manter `looks/ramps/` no Git (economizaria apenas um passo trivial, pois `generate_shadow_ramps.py` já os regenera sem modelos).
- **Gerador histórico de cabelo (`tools/generate_raiden_hair_highlight.py`).** Alteramos apenas `main()` para ler `assets/raiden-shogun/source/raiden_shogun 2_1.png` com `FLIP_TOP_BOTTOM`, preservando `build(src)` intacto para [prepare_raiden_finish.py](../tools/prepare_raiden_finish.py). A comparação RGB deu zero diferenças contra a máscara de referência (versus 128.007 sem inversão).
- **Documentação pública autossuficiente.** Substituímos o espelho de Adrian Mendez em [genshin-impact-character-shader-breakdown.md](genshin-impact-character-shader-breakdown.md) por um resumo técnico próprio com crédito e links originais (sem `docs/images/`), migramos as 128 ocorrências de `screenshots/` no [README](../README.md), as 8 + 4 PNGs na [P3.5](analise-p35/README.md), as 5 referências na [validação do pescoço](face-neck-validation.md), o link ao GLB em [referências](references.md#paralaxe-dos-olhos) e os demais links diretos a `looks/`.

**Evidências e limites.** O [inventário da L2](repo-cleanup-audit/05-inventario-l2-e-estado-esperado.md) e as [medições locais](references.md#limpeza-l2) registram os testes na cópia separada (público + restauração Ayaka → Ganyu → Raiden com `git status` limpo). Os arquivos privados ainda permanecem no histórico local até o ensaio de filtragem na L3.

<a id="limpeza-l1"></a>
## 26/12/2026 — Etapa L1 de preservação e consolidação local

**Escopo e problema.** Antes da L1, toda a migração dos modelos PMX, a [demonstração independente](#demo), os validadores e a auditoria estavam fora de `HEAD` (`d27d95f`), com 45 arquivos modificados e 59 novos. Filtrar ou alterar o histórico sem backup independente testado e sem consolidação local impediria recuperar tanto o estado original quanto o trabalho pronto para a L2.

**Escolha.** Criamos o backup protegido fora do repositório em `~/backups/genshin-like-shader-l1-20261226/` (sistema de arquivos `ext4` com permissão `700`) em vez de gravar na partição `vfat` do projeto, que não preserva permissões Unix e ignora maiúsculas e minúsculas. Guardamos o espelho inicial (`mirror-initial.git`), os reflogs e `.git/config`, os patches e cópias da árvore pendente e um pacote privado com manifesto SHA-256 (`private-bundle/`). Após testar a restauração independente, consolidamos as 44 modificações revisadas e os 59 arquivos novos em três commits temáticos em `main` (`0488e26`, `3219715`, `eeb6b89`), seguidos pelo commit de registro da L1, e gravamos o espelho consolidado (`mirror-consolidated.git`) ao lado do inicial sem sobrescrevê-lo.

**Alteração mantida fora dos commits e limites.** Deixamos `screenshots/scene_loaded.png` (captura automática modificada) fora dos commits para evitar novas saídas binárias geradas no histórico; o arquivo permanece preservado no backup (`worktree-initial/` e `private-bundle/`) com SHA-256 registrado e será tratado na remoção de capturas da L2/L3. As [evidências da L1](references.md#limpeza-l1) e o [plano](repo-cleanup-audit/04-plano-de-execucao-sugerido.md#l1) documentam o procedimento. Nenhuma exclusão, reescrita de histórico, mudança de visibilidade ou `git push` foi executada nesta etapa.

<a id="demo"></a>
## 26/12/2026 — Demonstração independente nas três cenas

**Escolha.** A [R8](#raiden-r8) ainda dependia de um conjunto anterior para o retorno automático, e a cena da Ayaka exigia `looks/ayaka.tres` ao abrir. Para manter as câmeras, os controles e os passes reais do projeto, escolhemos [robôs procedurais](../scripts/demo/DemoRobot.cs) com [aparência gerada em memória](../scripts/demo/DemoPalette.cs). Uma cena paralela exigiria sincronizar controles e iluminação. Omitir a personagem deixaria o estúdio e o jardim sem alvo. Cada robô reúne as peças em sete malhas, usa a aplicação normal de `CharacterLook` e diferencia visor, juntas, metal e emissão. Os testes de cabelo, olhos humanos e costura do pescoço continuam exclusivos das personagens.

**Seleção e enquadramento.** O [carregador](../scripts/LocalCharacterModel.cs) trata os caminhos como dados opcionais e verifica também as dependências diretas em `assets/` e `looks/`. Em desenvolvimento, tenta conversão preparada, conjunto antigo e robô, por personagem. A opção antiga pula a conversão. `--demo` e as exportações selecionam os robôs antes de consultar modelos. Mantivemos a ordem de carga da R8. A [montagem](../scripts/demo/DemoStage.cs) compensa a escala de cada importação e só reposiciona o trio completo. A [câmera](../scripts/FrameCharacterCamera.cs) reserva espaço para o painel na demonstração. As capturas que contêm robôs ficam em `screenshots/demo/` para preservar os controles anteriores.

**Distribuição.** Os [presets](../export_presets.cfg) excluem também os modelos antigos e toda a pasta `looks/`, inclusive os mapas derivados. Excluir só as conversões conservava recursos privados nos pacotes gerados com `all_resources`. O [teste reproduzível](../README.md#standalone-demo) e os [resultados locais](references.md#demo) cobrem a importação sem modelos, a seleção parcial e a inspeção dos dois pacotes. A verificação de presença não detecta corrupção ou incompatibilidade de UVs. O [guia de restauração](../assets/README.md) continua necessário para reproduzir as personagens. A remoção de arquivos e a revisão do histórico seguem no [plano separado](repo-cleanup-audit/04-plano-de-execucao-sugerido.md).

<a id="raiden-r8"></a>
## 25/12/2026 — R8 seleciona a montagem completa e conserva a reversão

**Aprovada para a pose estática nas três cenas.** A [R7](#raiden-r7) validou o acabamento em memória. Uma referência direta ao GLB antigo na [cena da personagem](../scenes/raiden-shogun.tscn) impediria a abertura sem esse arquivo. Repetir o preparo em cada cena criaria três pontos de manutenção. Escolhemos [empacotar antes de aplicar o shader](../tools/godot/pack_raiden.gd) a geometria, a espada, os marcadores e os materiais de origem. O recurso de aparência guarda os 12 slots. O [recorte de alfa](../scripts/resources/LookSlot.cs) da camada `AL1` é responsabilidade do [material](../scripts/ApplyCharacterLook.cs). Antes, o teste o ativava depois da montagem.

O [instalador](../tools/prepare_raiden.py) invalida o manifesto antes dos bakes. O [carregador comum](../scripts/LocalCharacterModel.cs) confere os arquivos declarados e seleciona a aparência e a pose juntas. A ausência de uma textura obrigatória retorna ao conjunto anterior. Isso pressupõe que ele ainda esteja disponível. A [demonstração de 26/12](#demo) acrescenta uma alternativa quando ambos faltam. O manifesto verifica presença e importação, sem verificar a integridade de cada arquivo já instalado. O ZIP tem conferência própria de SHA-256.

A carga do GLB anterior em `_Ready` alterou 20 pixels na área da Ayaka em `lineup_tight`. Antecipar somente essa carga para `_EnterTree` restaurou as 48 imagens da R1 em importação limpa. Mantivemos a ordem de Ayaka e Ganyu. O [estúdio e o jardim](../scripts/RaidenStudio.cs) compartilham os enquadramentos da pose com o [lookdev](../scripts/LookdevSweep.cs). Isolamos as três vistas `*_full` com a Raiden local porque um pixel da vizinha em `(3,59)` contaminava a medição da Ganyu. Preservamos os limites dos testes e os recortes do GLB anterior.

**Encerramento no Godot 4.7 .NET.** O [diagnóstico local](references.md#raiden-r8) mostrou uma finalização tardia de `Godot.Collections.Array`. Liberar apenas a imagem da captura, os arrays de geometria ou os recursos temporários do compositor em ensaios separados não resolveu. Esperar pelos finalizadores sem solicitar uma coleta também falhou. Registramos uma coleta e espera únicas na saída da janela raiz quando a montagem local está ativa. O custo fica no encerramento, fora da renderização e das mudanças de cena. A causa exata da sobrevivência desse array não foi isolada. Rever a medida ao trocar o motor. A [reprodução](migracao-raiden.md#reproduzir-r8) cobre os dois modelos e os limites do teste de exportação.

<a id="raiden-r7"></a>
## 25/12/2026 — R7 separa o acabamento da roupa e da espada e afasta a trança da manga

**Validada em pose estática no ensaio isolado.** A [medição do PMX](references.md#raiden-r7) revelou dois problemas no reaproveitamento das máscaras. As mangas e o laço compartilham regiões do atlas com o metal do corpo. A cor lilás de quase toda a lâmina satisfaz a regra de emissão anterior. Reduzir a intensidade global manteria as áreas iluminadas indevidas e enfraqueceria os emblemas.

O [material de tecido](../tools/godot/check_raiden_finish.gd) recebe ID sem metal, oclusão própria e emissão desligada. O corpo mantém os emblemas a 3,0. A [máscara da espada](../tools/generate_emission_mask.py) seleciona os traços claros da lâmina e as incrustações a 1,15. A sobreposição `AL1` usa o alfa de `刀AL.png` para o recorte e a emissão a 0,85. A arma fica fora da oclusão da roupa e recebe o contorno do compositor. O [perfil dos bakes](../tools/godot/raiden_bake.gd) conserva as entradas e os destinos anteriores quando executado sem argumentos.

A [pose da R4](#raiden-r4) deixava a trança atravessar a manga esquerda. Mudar a câmera ocultaria a interseção apenas em algumas vistas. O [preparo da R7](../tools/prepare_raiden_finish.py) gira a parte traseira de `发` e `BraidAccessory` ao redor de Z com transição suave de 0° a −17° entre Y = 16 e 14,8 em unidades locais. A mudança fica na cópia da R7. Os mapas faciais da R5 permaneceram idênticos. A [reprodução e os limites](migracao-raiden.md#reproduzir-r7) incluem o teste de interseção e as comparações em contraluz. A [decisão da R8](#raiden-r8) registra a integração e a escolha do modelo padrão.

<a id="raiden-r6"></a>
## 25/12/2026 — R6 usa os planos medidos e reduz o movimento perto das oclusões

**Validada apenas no ensaio isolado.** O [teste da malha importada](references.md#raiden-r6) confirmou as quatro regiões UV da [P4.4](#p44) com V invertido. Reutilizar os planos e o corte em X do GLB posado ignoraria a simetria do PMX. O [material](../scripts/ApplyCharacterLook.cs) recebe a normal do disco em +X por `MirroredIrisAxis`. O [shader](../shaders/genshin_toon.gdshader) espelha X no outro olho. O valor zero conserva os planos do GLB anterior. A conversão de V da [R5](#raiden-r5) se estende à pintura e à classificação da íris. O mapa de detalhes é gerado localmente para manter o preparo independente do PNG histórico.

Na primeira vista alta, a área conjunta dos reflexos no olho à direita da imagem subiu de 862 para 1.009 pixels, acima da tolerância de 10%. Redistribuímos o deslocamento vertical quando a câmera sobe, com fatores de 0,2 no branco e 1,5 no lilás. O resultado foi de 862 para 890 pixels. A −45°, dois pixels do lilás alcançaram a borda suavizada da íris. Reduzimos pela metade o deslocamento horizontal desse reflexo e acrescentamos uma verificação da borda.

A −35° e −40° o movimento expunha parte do reflexo branco do olho distante. A área conjunta aumentava 11,4% e 13,7%. O início da transição de `smoothstep` no produto escalar entre a câmera e a normal do disco passou de 0,42 para 0,70, mantendo o fim em 0,82. A área conjunta se manteve constante nesses dois casos. O [teste ampliado](../tools/check_eye_parallax.py) também mede cada reflexo onde ambos são visíveis e mantém os limites originais. Os [resultados e comandos](migracao-raiden.md#reproduzir-r6) cobrem a pose estática. Revalidar com o acabamento da R7 antes de escolher o modelo padrão na [R8](migracao-raiden.md#r8).

<a id="raiden-r5"></a>
## 24/12/2026 — R5 projeta a iluminação em duas superfícies e preserva os controles de 1024

**Validada na pose da R4.** A [inspeção local](references.md#raiden-r5) encontrou a borda facial no grupo `肌`. Limitar a projeção a essa superfície cortou a máscara junto à gola. A [montagem](../tools/godot/check_raiden_pose.gd) usa o mesmo mapa nos slots Skin e Body com o filtro de pele. As únicas superfícies com amostras ativas foram `肌` e `体`. O modelo anterior continua com Body e Legs e os [mapas originais](#pescoco).

A ponta do nariz corresponde à região dos controles quando se inverte V. O [shader](../shaders/genshin_toon.gdshader) faz essa conversão no espaço pintado da face e da projeção apenas quando `FlipFaceControlV` está ativo. Inverter os atlas inteiros quebraria a correspondência direta validada na [R3](#raiden-r3). Conservamos a curva da [P4.3.3](#p433), a cobertura e o [relevo](#relevo).

Na vista esquerda a −60°, os atlas comprimidos deram um salto mediano de 3,67 contra 6,33 sem mistura. O critério de reduzir o salto à metade falhou. Com os mesmos PNGs importados sem perdas, a mediana caiu para 2,33 contra 5,67. O [preparo](../tools/prepare_raiden_face.py) mantém os mipmaps nos albedos e separa essas cópias do estudo anterior. O custo de memória das texturas maiores deve ser revisto antes da troca padrão. Separar a pasta de albedos também evita a colisão entre `Raiden_Face.png` e `raiden_face.png` em discos que ignoram a caixa dos nomes.

Os [testes e limites da R5](migracao-raiden.md#reproduzir-r5) cobrem esta pose e o enquadramento de teste. A [R6](#raiden-r6) acrescentou a paralaxe. A troca de modelo fica para R8.

<a id="raiden-r4"></a>
## 24/12/2026 — R4 fixa a pose aberta e prende a espada ao pulso direito

**Validada nas três cenas em ensaio isolado.** A [referência do projeto e as medições locais](references.md#raiden-r4) mostram a mão aberta e uma espada comprida demais para apontar para o chão na escala do corpo. Escolhemos [elevar o braço e orientar a manga separadamente](../tools/prepare_raiden_pose.py), preservando a abertura dos dedos. A [montagem no Godot](../tools/godot/check_raiden_pose.gd) reduz a espada a 81% e a prende ao pulso. Inclinar a lâmina para fora mudaria a silhueta. Fechar a mão exigiria outra referência e uma pose nova para os dedos.

Mantivemos a cabeça frontal e os pés do PMX. Usamos a base medida da face, duas solas paralelas e [câmeras fixas](../scripts/LookdevSweep.cs). Reutilizar a translação, o giro e os pontos de contato do GLB anterior deslocaria o modelo, a luz e as sombras no piso. A comparação de `AL1` mostrou detalhes violetas localizados no cabo. Mantemos o recorte de alfa e um slot separado para a arma, sem decidir a emissão nesta etapa.

A [R7](#raiden-r7) substitui a posição de repouso da trança e define o acabamento da espada na candidata. A [reprodução da R4](migracao-raiden.md#reproduzir-r4) confirma o encaixe e a regressão. A pose é estática e a empunhadura é uma escolha visual. A [R5](migracao-raiden.md#r5) usará esta malha para o rosto e o pescoço. A seleção padrão permanece reservada à R8.

<a id="raiden-r3"></a>
## 24/12/2026 — R3 mantém as UVs do PMX e compõe apenas a cobertura necessária

**Validada em estudo isolado.** Os [testes de UV e cobertura](references.md#raiden-r3) mostraram que o Godot mantém as coordenadas da R2. O [preparo da R3](../tools/prepare_raiden_materials.py) conserva os albedos nessa orientação e adapta a convenção de V somente ao calcular os IDs. Inverter todos os atlas deslocaria olhos e detalhes assimétricos. A paralaxe permanece desligada até a revisão dos recortes em R6.

A roupa da Raiden é opaca e 1.984 triângulos de pele só existem em `肌`. Remover esse grupo inteiro abriria lacunas. Manter as duas camadas opacas repetiria 1.204 faces. Usamos o alfa da pele para compor a cor e mantivemos uma superfície por triângulo. A [tabela de materiais](migracao-raiden.md#r3) separa os componentes do vestido e da trança e usa o slot 1 para pele enquanto a espada está ausente.

A [verificação da R3](migracao-raiden.md#reproduzir-r3) usa a cena principal em memória. A seleção de F5 permanece inalterada. As vistas estáticas permitem avançar à pose. A sombra facial, o pescoço e os acabamentos dependentes da pose ainda precisam de validação.

<a id="raiden-r2"></a>
## 24/12/2026 — R2 preserva os grupos e a precisão das duas malhas

**Concluída para inspeção.** A [diferença dos cabeçalhos](references.md#raiden-plano) é localizada. Estendemos o [leitor comum](../tools/static_pmx.py) para as duas combinações medidas, evitando duplicar a leitura da espada. O [preparo](../tools/prepare_raiden.py) cria GLBs independentes em escala 1 com todos os grupos. Fundir camadas ou posicionar a espada agora impediria comparar a cobertura e a pose com o pacote original.

A [importação padrão](references.md#raiden-r2) anulou a área de uma face de `体`. Em vez de descartar a face ou mudar a precisão do projeto inteiro, inicializamos as duas prévias sem compressão de malha. A [verificação de orientação](../tools/godot/check_raiden_preview.gd) passou em todas as faces. A [reprodução da R2](migracao-raiden.md#reproduzir-r2) registra os limites e a regressão dos modelos existentes. O teste valida a geometria rígida. A aparência e a pose em cena dependem de R3 e R4.

<a id="raiden-r1"></a>
## 24/12/2026 — Conservar o estado local e as falhas da referência R1

**R1 concluída.** O commit isolado não contém as migrações locais de Ayaka e Ganyu. Usamos duas cópias limpas de cache com as mesmas entradas da árvore de trabalho e [48 controles repetidos](references.md#raiden-r1). Reaproveitar imagens antigas misturaria seleções de modelos e ordens de captura. Reservamos os caminhos privados no [Git](../.gitignore) e nos [presets de exportação](../export_presets.cfg).

Manter a mão aberta como referência em [R4](migracao-raiden.md#r4). Preservar a sequência do jardim e os testes atuais de contraste. Ajustar seus limites agora esconderia as [falhas anteriores à migração](raiden-r1.md#falhas). A R2 pode avançar de forma independente. Em R5 e R8, comparar os recortes com o GLB anterior e investigar qualquer piora antes da troca. Os pacotes com arquivos de prova validam os filtros. A verificação dos futuros recursos convertidos fica para R8.

<a id="raiden-plano"></a>
## 24/12/2026 — Separar a conversão da Raiden do ajuste da pose e da espada

**Planejada, sem mudança na cena.** Os [dois PMX do pacote](references.md#raiden-plano) exigem leituras diferentes e não definem juntos a empunhadura. Uma troca única dificultaria distinguir erros de UV, sobreposição de superfícies, pose e iluminação. O [plano em oito etapas](migracao-raiden.md) prevê validar primeiro a personagem sem arma e com a paralaxe desligada. Depois, [fixar pose, eixos da cabeça e encaixe da espada](migracao-raiden.md#r4) antes de gerar mapas de contato e recalibrar os olhos.

A [correspondência UV](comparacao-modelos-pmx.md#raiden) permite testar os recortes antigos da íris. Reaproveitar diretamente os planos dos olhos e os mapas da pose antiga poderia deslocar reflexos e sombras. O GLB anterior continua como referência até a [validação nas três cenas e o teste de reversão](migracao-raiden.md#r8). A viabilidade da pega na pose de repouso e a função da camada `AL1` ainda dependem de inspeção visual.

<a id="ganyu-local"></a>
## 21/12/2026 — Ganyu local com cobertura e emissão separadas

**Em uso na pose estática quando preparada.** O [pacote da Ganyu](references.md#ganyu-local) usa o alfa para separar pele e roupa, enquanto o FBX anterior guarda a emissão nesse canal. Sobrepor duas malhas opacas também duplicaria a pele. O [conversor](../tools/prepare_ganyu.py) compõe um atlas RGB e retém uma cópia da geometria. A [aparência local](../tools/ganyu_pmx.tres.in) isola os 20 triângulos da Visão e distingue a íris do cabelo. O shader compartilhado continua igual.

O primeiro teste detectou a projeção do pescoço a 53,24 cm do rosto em peças que compartilham UVs. Habilitar a mistura apenas em `服` reduziu a distância máxima a 5,81 cm. Os [controles de materiais](../tools/godot/check_ganyu_model.gd), [emissão](../tools/check_ganyu_emission.py) e [continuidade](migracao-ganyu.md#validacao) passaram. Mantivemos a pose do pacote, com braços mais abertos, e a altura e a câmera de referência do FBX. A equivalência em movimento permanece sem validação.

O [leitor PMX](../tools/static_pmx.py) e o [carregador](../scripts/LocalCharacterModel.cs) atendem também à [Ayaka](#ayaka-local). A Ganyu instala a própria configuração depois dos bakes, o que permite iniciar sem os arquivos do FBX e retornar com `--ganyu-legacy` quando disponíveis. Preservamos os modelos anteriores para comparação. A publicação e a limpeza do histórico continuam separadas da validação local.

<a id="ayaka-local"></a>
## 21/12/2026 — Ayaka local para a pose estática

**Em uso quando a conversão está instalada.** A [inspeção dos pacotes](#comparacao-pmx) encontrou correspondência de UVs e diferenças na roupa. O [conversor específico](../tools/prepare_ayaka.py) mantém os atlas, a forma das mangas do pacote e os grupos visíveis usados pelo shader. Escolhemos a malha rígida para a pose demonstrada. Importar a cadeia de controles MMD por Blender acrescentaria uma dependência sem testar animação nesta etapa. O [carregador](../scripts/LocalCharacterModel.cs) seleciona um único modelo e permite voltar ao GLB anterior com `--ayaka-legacy`.

Mantivemos o shader e os mapas de controle. Os dois bakes gerados com o GLB novo passaram em cópia isolada. Substituir os mapas versionados agora mudaria a referência por uma diferença visual mínima. O [teste dos materiais](../tools/godot/check_ayaka_model.gd) confirmou os sete slots. A [validação local](migracao-ayaka.md#evidência-local) passou nos 34 casos de emenda. A referência independente usa a mesma malha e a mistura desligada porque a troca de geometria invalida a igualdade com os originais antigos. Preservamos os enquadramentos da [câmera](../scripts/FrameCharacterCamera.cs) e do [lookdev](../scripts/LookdevSweep.cs) para evitar atribuir deslocamentos da câmera ao shader.

Os [limites do pacote](references.md#ayaka-local) motivam a exclusão da conversão do Git e dos dois presets de exportação. A versão anterior continua no histórico e nos pacotes de teste. A validação abrange o uso local e a pose estática. Animação, publicação e limpeza continuam pendentes.

<a id="comparacao-pmx"></a>
## 21/12/2026 — Ordem dos ensaios após a inspeção dos PMX

**Análise estática concluída.** As etapas de [Ayaka](#ayaka-local) e [Ganyu](#ganyu-local) já avançaram. Manter a ordem Ayaka, Ganyu e Raiden do [plano](migracao-modelos-oficiais.md). A [comparação dos pacotes](comparacao-modelos-pmx.md) encontrou UVs correspondentes em todos os triângulos da Ayaka e quatro atlas principais idênticos em RGBA. Ela permite avaliar a conversão antes de alterar o shader. A [origem e os limites dos pacotes](references.md#modelos-oficiais) continuam separados da validação de compatibilidade.

A substituição direta arriscaria interpretar o alfa da roupa da Ganyu como emissão e misturar as camadas da íris da Raiden. Testar primeiro o isolamento da Visão e a orientação de V. A classificação da [P4.4](#p44) separou os 232 triângulos da íris após a inversão de V nos dados brutos. O comportamento do importador e os planos dos olhos ainda precisam ser medidos. Não aplicar uma inversão global antecipada.

O controle definido nesta etapa foi preservar o visual e testar uma cópia isolada. A [matriz de aceitação](migracao-modelos-oficiais.md#4-critérios-de-aceitação) inclui rosto, pescoço, olhos e materiais. A análise não substitui esses testes e não altera o fluxo de execução atual.

<a id="migracao-modelos"></a>
## 20/12/2026 — Recebimento dos modelos para comparação

**Em vigor apenas para o recebimento.** Reservamos `model-inbox/` com [exclusão local do Git](../model-inbox/.gitignore) e [marcador do Godot](../model-inbox/.gdignore). Copiar pacotes sobre `assets/` misturaria entradas ainda não verificadas com as cenas de referência. A pasta separada preserva os nomes originais e permite avaliar cada [fonte e seus limites](references.md#modelos-oficiais) antes de converter.

O [plano de migração](migracao-modelos-oficiais.md) propõe testar Ayaka, Ganyu e Raiden nessa ordem. A [projeção do pescoço](#pescoco) depende da pose e a [paralaxe da Raiden](#p44) depende da distribuição das UVs. As validações posteriores de [Ayaka](#ayaka-local) e [Ganyu](#ganyu-local) cobrem as duas primeiras personagens. Para conferir a exclusão sem criar um arquivo, executar `git check-ignore -v --no-index model-inbox/ayaka/pacote.zip` na raiz. O recebimento não altera as cenas nem inicia a limpeza do histórico.

## P4.4

**Paralaxe dos olhos · Ativa apenas no slot Iris da Raiden.** Na P4.3.3, a profundidade entre pupila e reflexos dependia da geometria original. Para acentuar o movimento relativo observado no [estudo de Butteruni](references.md#paralaxe-dos-olhos), usamos as quatro partes que já existem em cada olho. Isso preserva a pintura da Raiden e dispensa novas texturas.

O [shader](../shaders/genshin_toon.gdshader) identifica as partes pelas ilhas UV do atlas de 1024 pixels. A pupila se desloca em direção ao observador no plano da íris e os dois reflexos se deslocam no sentido contrário, com amplitudes distintas. O disco permanece fixo. O primeiro teste usou um plano comum à cabeça e ocultou parte da pupila distante a −45°. Ajustamos um plano por olho e reduzimos o deslocamento perto do perfil para manter os reflexos dentro do disco.

No [teste do estúdio](../tools/check_eye_parallax.py), com a câmera a +45°, a pupila do olho mais próximo avançou cerca de 7,5 pixels para a direita e o centro dos dois reflexos recuou 6,6 pixels em relação à P4.3.3. A câmera frontal praticamente não mudou. A +25°, trocar apenas a direção do sol preservou as máscaras de pupila e reflexos. Os [comandos e capturas](lookdev-reference.md#raidens-eye-parallax-p44) usam 1280 × 720.

Os valores medidos descrevem o nosso close. A profundidade é uma escolha artística. A calibração pressupõe escala uniforme, pose estática e a mesma distribuição de vértices e UVs. Ao mudar o modelo, rever as regiões de `eye_depth`, os planos e o enquadramento antes de habilitar `EyeParallax`. A pose animada e o movimento independente dos olhos permanecem sem validação.

## P4.3.3

**Sombra angular da Raiden · Em uso no estúdio, no jardim e na cena principal.**

**Problema.** Na P4.3.2, com luz a 67°, a sombra já avançava até perto do nariz. Entre 80° e 100°, o contorno ficava praticamente imóvel. A bochecha inferior e a região sob o olho escureciam juntas. A [referência de Butteruni](references.md#butteruni-e-a-sombra-facial) mostrou que essas regiões podem mudar em momentos diferentes.

**Escolha.** Cada ponto recebe um ângulo de transição no [gerador da Raiden](../tools/generate_raiden_details.py), na função `angular_threshold()`. O canal alfa disponível em `looks/details/raiden_face_light.png` armazena o limiar convertido para cosseno. Isso mantém os canais RGB anteriores e evita outra textura. Os canais vermelho e alfa do simulador foram uma referência para entender o cálculo. O mapa local foi desenhado para as UVs da Raiden.

O [shader](../shaders/genshin_toon.gdshader) espelha a leitura conforme o lado da luz e calcula `clamp((1 − dot_f) / 2, 0.03, 0.97)` a partir da direção horizontal da cabeça. Aplica uma curva logística de inclinação 100 à diferença entre mapa e limiar. A mesma diferença orienta a rampa. A projeção no pescoço usa a mesma leitura. A elevação continua agindo sob o nariz e no queixo.

**Por que abandonar o intervalo fixo.** Adiar toda a sombra também atrasaria a pequena sombra do nariz. Um limiar por região permite manter a luz sob o olho depois que o maxilar escurece. A divisão vertical ainda pode aparecer na parte inferior do rosto.

### Evidência e limites

Com câmera frontal, elevação de 35° e resolução de 1280 × 720, medimos o primeiro ângulo em que a média do canal verde da vista `shade` caiu abaixo de 188 em cada recorte de 7 × 7 pixels. Esse valor representa aproximadamente meia luz linear na saída sRGB.

| Região | Referência estimada na Sandrone | Raiden P4.3.3 no Godot |
| --- | ---: | ---: |
| Bochecha inferior | 77° | 78° |
| Ao lado do nariz | 84° | 86° |
| Sob o olho | 100° | 98° |
| Bochecha oposta | 105° | 106° |

O [teste de regressão](../tools/check_face_bands.py) aceita até 3° de diferença por ponto e verifica se a luz volta a aparecer durante o avanço da sombra. Essa tolerância é do projeto. Uma troca de modelo, pose, câmera ou resolução exige conferir os recortes antes de interpretar os números.

- A série `raiden_studio_angle_*` percorre 55° a 125° em passos de 1°. Valores positivos iluminam a direita da imagem frontal. A série anterior `raiden_studio_turn_*` usa 24° de elevação e sinal oposto.
- Para reproduzir, use as [capturas comparativas e os comandos do estúdio](lookdev-reference.md#raidens-angular-facial-shadow-p433). A tecla **vírgula** alterna com a P4.3.2. As variantes `p432` e `shade_p432` preservam a comparação.
- Na validação da P4.3.3, os 34 casos de continuidade passaram. Quatro capturas históricas de Ganyu e Ayaka divergiram na comparação pixel a pixel. Renderizar a P4.3.2 e a P4.3.3 na mesma máquina produziu imagens idênticas nos quatro casos. A causa da diferença histórica ficou em aberto.

### Como chegamos aqui

| Etapa | Escolha e motivo | Situação atual |
| --- | --- | --- |
| P4.3.1 | Manter o corte central entre 80° e 100° e inverter a leitura na contraluz estabilizou o desenho lateral. | O intervalo fixo foi substituído na [P4.3.3](#p433). A variante `p431` preserva o desenho anterior. |
| P4.3.2 | Suavizar os arcos da bochecha evitou repetir a forma do nariz ao longo da sombra. Removemos o ponto especular adicional porque o albedo já traz um brilho pintado. | A P4.3.3 preserva a remoção do brilho extra. O arco antigo continua em `p432`. O [teste de relevo](../tools/check_face_relief.py) separa a marca pintada da resposta especular. |

<a id="relevo"></a>
## P3.6 e P3.7 — Visibilidade do sol e relevo

**Em uso na Raiden.** Os [experimentos da P3.5](analise-p35/README.md) mostraram que bloquear a sombra geométrica do próprio rosto também impedia a resposta a um teto. Reativar todas as sombras traria de volta os recortes irregulares do cabelo e do nariz.

Na P3.6, o [HeadSunProbe](../scripts/HeadSunProbe.cs) passou a estimar a cobertura da cabeça com 21 segmentos contra o cenário, excluindo personagens. A área de transição no pescoço acompanha essa cobertura. O método pressupõe um sol direcional e tem limitações com recortes alfa, deformações e instâncias. Verifique com o [teste de cobertura](../tools/check_head_shadow.py).

Na P3.7, preservamos a direção horizontal para as bochechas e usamos a elevação para aprofundar a sombra sob a ponta do nariz e estender o contato no queixo. A P4.3.2 retirou o brilho especular adicional. Na P4.3.3 aproximamos a sombra móvel da ponta para preservar a resposta a 12°, 42° e 72°. Consulte o [teste de relevo](../tools/check_face_relief.py).

<a id="pescoco"></a>
## Continuidade entre rosto e pescoço

**Em uso na Raiden, Ganyu e Ayaka.** A iluminação facial e a iluminação do corpo divergiam na mandíbula. Projetamos as UVs faciais no alto do pescoço e misturamos a sombra, a rampa e a contribuição do cenário até voltar ao material do corpo. Isso preserva o albedo e limita a alteração à região da emenda.

O cálculo original da Ayaka considera os ossos e a pose importada do GLB. O mapa do rosto vem do FBX. A [conversão local](#ayaka-local) preserva esses mapas e usa a geometria rígida na pose equivalente. A [Ganyu local](#ganyu-local) usa uma malha rígida com novos mapas. O FBX anterior mantém a projeção original. Mudanças de pose, escala ou UVs exigem revalidar a projeção. A [investigação da emenda](face-neck-validation.md) reúne causas, imagens, testes e limites.

<a id="ambiente"></a>
## P4.0 a P4.3 — Iluminação e ambiente

| Etapa e escopo | Decisão e motivo | Como conferir |
| --- | --- | --- |
| P4.0 · Estúdio e jardim | Reservamos as faixas de sombra e os reflexos para a luz direcional. As lanternas acrescentam luz difusa contínua, com resposta comum no rosto e pescoço, para preservar o desenho ao entrar em ambientes internos. | [Teste de ambiente](../tools/check_environment.py) e vista 26. |
| P4.1 · Cor | A correção atua em HDR depois dos contornos e antes do brilho. A máscara protege a personagem da vinheta e da perspectiva aérea. As vistas de diagnóstico ignoram a correção para preservar as medições. | [Teste de cor](../tools/check_color_grade.py) e tecla **G**. |
| P4.2 · Sombras locais | A lanterna projeta a sombra da personagem no ambiente. Uma luz correspondente ilumina a personagem sem projetar sombras sobre a franja e o rosto. O contato sob os pés tem controle independente. | [Teste de sombras e contato](../tools/check_ground_shadows.py), teclas **S** e **A**. |
| P4.3 · Luz indireta | Estimamos a luz refletida com cores das superfícies, altura e orientação. A aproximação pressupõe o piso em Y = 0 e as superfícies conhecidas das prévias. Na cena principal, a intensidade começa em zero. | [Teste de luz indireta](../tools/check_indirect_light.py), vista 27 e tecla **Q**. |

<a id="materiais"></a>
## Materiais e contornos da Raiden

- **P3.1 a P3.3.** A projeção da franja acompanha a direção da luz. Mapas de contato do cabelo e da roupa preservam detalhes entre mechas e dobras. Os mapas dependem da pose e das UVs fornecidas. Consulte os [testes do estúdio](../tools/check_raiden_studio.py).
- **P3.4.** A malha expandida controla a silhueta e a espessura das linhas. O compositor usa a máscara da personagem para tratar os contatos e reduzir traços duplicados. As variantes `nohull` e `nocomp` isolam cada contribuição. Veja o [estudo de contornos](urp-reference-divergence/04-outline-and-post-process-divergences.md).
- **P3.5, P3.8 e P3.9.** As máscaras de acabamento separam seda, tecido fosco e ouro. O mapa de dobras desloca o limiar difuso sem mudar a emissão. Os reflexos de ouro combinam uma resposta ampla com um brilho estreito para reduzir o contraste entre facetas. Confira os testes de [tecido](../tools/check_cloth_shadow.py) e [reflexos](../tools/check_reflections.py).

<a id="base"></a>
## Base do projeto

**Materiais configuráveis por personagem.** Os recursos de aparência e os slots selecionam mapas e materiais. Os presets agrupam parâmetros de iluminação compartilhados. Isso permite testar uma mudança na Raiden sem presumir que as UVs da Ganyu e da Ayaka sejam equivalentes. Consulte [CharacterLook](../scripts/resources/CharacterLook.cs), [ApplyCharacterLook](../scripts/ApplyCharacterLook.cs) e os [estudos em URP](references.md#estudos-em-unity-urp).

**Validação visual e numérica.** Comparamos a imagem final e as vistas de diagnóstico com câmera, pose e luz controladas pelo [LookdevSweep](../scripts/LookdevSweep.cs). Um enquadramento de corpo inteiro pode ocultar uma diferença de poucos pixels no rosto. Por isso os testes faciais usam closes. Os [procedimentos de captura](../AGENTS.md#lookdev-sweeps) explicam como repetir as comparações.

## Como registrar a próxima decisão

Identifique a etapa, o escopo e o estado da escolha. Descreva o problema observado, o motivo da solução e as alternativas consideradas. Vincule a fonte, a implementação e a forma de verificar o resultado. Registre incertezas e limites. Se outra decisão substituir a anterior, preserve o histórico e acrescente um link para a nova entrada.
