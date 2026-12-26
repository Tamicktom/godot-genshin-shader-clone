# Migração para os modelos oficiais de Ayaka, Ganyu e Raiden

**26/12/2026 · Demonstração independente e três conversões validadas em pose estática · Base de comparação `d27d95f`.** O [relatório de compatibilidade](comparacao-modelos-pmx.md) registra os quatro PMX dos três pacotes e os limites dos termos encontrados. As conversões locais de [Ayaka](migracao-ayaka.md) e [Ganyu](migracao-ganyu.md) passaram nos controles da pose estática. As [prévias da Raiden e da espada](migracao-raiden.md#r2) passaram na validação geométrica. O [estudo isolado de materiais](migracao-raiden.md#r3) passou na pose de repouso. A [pose com a espada](migracao-raiden.md#r4) passou nas três cenas em um ensaio isolado. A [sombra facial e a continuidade no pescoço](migracao-raiden.md#r5) foram validadas nessa pose. A [paralaxe dos olhos](migracao-raiden.md#r6) passou no estúdio com a mesma pose. O [acabamento da personagem e da espada](migracao-raiden.md#r7) passou no estúdio com a trança ajustada. A [R8](migracao-raiden.md#r8) integrou a pose e a arma nas três cenas e validou o retorno ao GLB anterior. As três conversões têm preferência quando preparadas. Ainda faltam as publicações individuais e a revisão da distribuição.

**Objetivo** — permitir que outra pessoa prepare localmente os modelos a partir dos pacotes de origem, reproduza o visual no Godot 4.7 .NET com Forward+ e abra uma demonstração sem instalar os modelos. Avaliar a [limpeza do histórico](repo-cleanup-audit/README.md) em uma etapa separada, depois da validação.

## Onde baixar e onde colocar os arquivos

Baixe os pacotes MMD/PMX diretamente nos canais oficiais indicados em [referências](references.md#modelos-oficiais): o [anúncio oficial da HoYoverse](https://genshin.hoyoverse.com/m/ja/news/detail/104561) e o [perfil oficial no Aplaybox](https://www.aplaybox.com/u/680828836) (ver [assets/README.md](../assets/README.md#onde-baixar-os-modelos-oficiais) e os [hashes SHA-256 inspecionados](comparacao-modelos-pmx.md#entradas-e-procedência)).

Copie o pacote original de cada personagem para [model-inbox/](../model-inbox/) na raiz do projeto. Pode enviar uma personagem por vez. Se houver um pacote único com várias personagens, deixe-o na raiz dessa pasta.

| Personagem | Pasta local |
| --- | --- |
| Ayaka | `model-inbox/ayaka/` |
| Ganyu | `model-inbox/ganyu/` |
| Raiden Shogun | `model-inbox/raiden-shogun/` |

- **Pode deixar os arquivos compactados**, com os nomes originais e todas as partes de um arquivo dividido. Se já estiverem extraídos, copie a pasta completa, incluindo texturas, textos de uso, créditos e subpastas.
- Se houver versões ou figurinos diferentes, use uma subpasta por versão. Se possível, inclua um `origem.txt` com o link direto da publicação e a data de download. Não é necessário converter ou renomear nada.
- A [regra local do Git](../model-inbox/.gitignore) ignora o conteúdo recebido e o [marcador do Godot](../model-inbox/.gdignore) mantém a pasta fora da importação. Conserve os dois arquivos. Em um clone novo, recrie as subpastas vazias conforme necessário. Guarde uma cópia dos pacotes fora do checkout, pois arquivos ignorados não têm backup pelo Git.

<a id="analise"></a>
## 1. Analisar os pacotes antes de converter

Os resultados da primeira inspeção estão nas seções de [Ayaka](comparacao-modelos-pmx.md#ayaka), [Ganyu](comparacao-modelos-pmx.md#ganyu) e [Raiden e espada](comparacao-modelos-pmx.md#raiden). O [registro de fontes](references.md#modelos-oficiais) distingue a página indicada dos termos de cada pacote. Para novas versões, manter os originais intactos e repetir a comparação abaixo.

| Aspecto | Evidência a levantar | Decisão que depende dela |
| --- | --- | --- |
| Identificação | Publicação, autor e adaptador, versão, figurino, nome, tamanho e SHA-256 do pacote | Qual arquivo outra pessoa precisa obter para reproduzir o teste |
| Termos | Arquivo ou seção com créditos e condições de uso, adaptação, conversão e redistribuição | O que pode ser usado localmente e o que pode acompanhar o código, inclusive mapas e capturas |
| Geometria | Formato, superfícies, vértices, triângulos, normais, tangentes, UV0, peças dos olhos e do pescoço | Se a malha é equivalente, precisa de conversão ou exige nova calibração |
| Texturas e materiais | Nomes, dimensões, canais, transparência, orientação vertical, ilhas UV e correspondência entre superfície e textura | Quais slots de material, máscaras e mapas podem ser reaproveitados |
| Pose | Unidade, eixos, escala da raiz, ossos, pesos, pose de repouso e pose exibida | Como alinhar câmera, cabeça e projeção do pescoço |

Para cada diferença, registrar o valor atual, o valor observado no pacote, o efeito esperado e a ação proposta. Classificar cada recurso como **reutilizar**, **remapear**, **regenerar** ou **pendente**. Se a origem ou as condições de uso forem incertas, registrar a dúvida e suspender a etapa afetada. O download disponível por si só não comprova autorização para republicar o arquivo.

## 2. Fixar a referência visual e isolar a experiência

A lista acompanha a migração completa. Os relatórios de [Ayaka](migracao-ayaka.md), [Ganyu](migracao-ganyu.md) e [Raiden](migracao-raiden.md#r8) registram o isolamento, a conversão, os testes e o retorno à referência. O exercício local não substitui o backup privado antes de qualquer limpeza.

- [x] Preservar uma cópia privada dos recursos atuais, dos `.import`, dos mapas, das cenas e dos 16 [originais históricos de Ganyu e Ayaka](repo-cleanup-audit/03-screenshots-e-docs.md#originais). Registrar commit e hashes. Preservar também as alterações locais ainda fora do Git. *(Concluído na [L1](repo-cleanup-audit/04-plano-de-execucao-sugerido.md#l1) e validado na [L2](repo-cleanup-audit/05-inventario-l2-e-estado-esperado.md).)*
- [x] Reproduzir a cena principal, o estúdio e o jardim com os modelos atuais. Anotar versão do Godot, GPU, driver, resolução de 1280 × 720, câmera, pose, escala, direção da luz e variantes. Registrar falhas preexistentes antes de atribuí-las à migração.
- [x] Usar duas cópias isoladas do projeto, uma de referência e outra de avaliação. Em ambas, gerar as imagens com [LookdevSweep](../scripts/LookdevSweep.cs) conforme o [guia de captura](../AGENTS.md#lookdev-sweeps). Guardar cada série em separado, pois o programa reutiliza os nomes dos arquivos. A variante `legacy` muda o visual e não troca a malha.
- [x] Na cópia de avaliação, reservar uma área importável ignorada pelo Git para os arquivos convertidos. Conferir as regras antes de copiar. A pasta de recebimento continua fora da importação. Separar os mapas novos dos atuais, inclusive saídas de geradores que usam caminhos fixos.

**Condição para avançar** — conseguir repetir a referência e identificar, sem ambiguidade, qual modelo, pose e conjunto de mapas produziu cada captura.

## 3. Preparar uma personagem por vez

A [análise estática de 21/12](decisions.md#comparacao-pmx) sustenta a ordem proposta. A Ayaka permite controlar a conversão com quatro atlas idênticos. Na Ganyu, separar emissão e cobertura. Na Raiden, verificar a orientação de V, os planos dos olhos, os bakes e a espada separada.

| Ordem | Referência atual | Primeira verificação |
| --- | --- | --- |
| 1. Ayaka (`looks/ayaka.tres`) | A cena prefere o GLB local quando preparado. O modelo anterior permanece disponível. | [Validado na pose estática](migracao-ayaka.md). O novo GLB atende à cena e aos dois bakes. Os mapas em uso ainda são os de controle. |
| 2. [Ganyu](../tools/ganyu_pmx.tres.in) | O GLB local usa seis slots e mapas próprios. O FBX anterior continua disponível. | [Validado na pose estática](migracao-ganyu.md). Cobertura composta, emissão isolada na Visão e projeção restrita à superfície do pescoço. |
| 3. Raiden (`looks/raiden_shogun.tres`) | A cena local reúne corpo, arma, marcadores e aparência. O GLB anterior permanece disponível. | [Validada nas três cenas](migracao-raiden.md#reproduzir-r8), incluindo a paralaxe, os contatos e a reversão. |

Para cada personagem, seguir a mesma sequência.

1. **Importação.** Se o pacote já tiver um formato adequado, testar a importação direta. Se vier em PMX/MMD e a conversão for permitida, avaliar Blender para GLB em uma cópia. Registrar versões, extensões, eixos, unidades e parâmetros. Comparar a malha convertida com o pacote para localizar perdas antes de ajustar o shader.
2. **Materiais.** Conferir primeiro o albedo e a pose. Preparar uma configuração de [CharacterLook](../scripts/resources/CharacterLook.cs) separada e revisar a ordem dos slots em [ApplyCharacterLook](../scripts/ApplyCharacterLook.cs). Conferir cada superfície com `dbg_slot` e `rampid`. Investigar qualquer atribuição genérica inesperada.
3. **Mapas.** Reutilizar mapas apenas com correspondência verificada de UVs, orientação e pose. Refazer, quando necessário, sombra facial, projeção do pescoço, IDs, emissão e contatos de cabelo e roupa. Conferir os parâmetros de importação dos mapas de dados. Na Raiden, revisar também o limiar angular, o relevo e as regiões de `eye_depth` no [shader](../shaders/genshin_toon.gdshader).
4. **Ajustes específicos.** Preferir ajustar o recurso da personagem antes de alterar o shader compartilhado. A [inversão vertical verificada no cabelo antigo](repo-cleanup-audit/02-assets-modelos-e-looks.md#orientacao) vale para os atlas anteriores. Medir a orientação do pacote novo antes de aplicar qualquer transformação.
5. **Revisão.** Registrar as comparações da seção 4 e repetir os controles das personagens já aprovadas se houver uma mudança compartilhada. Se faltar uma peça, como a geometria separada da pupila, documentar a limitação e manter o efeito pendente até decidir como adaptá-lo.

## 4. Critérios de aceitação

Executar as varreduras em janela com Forward+ e os testes numéricos sobre as imagens da mesma execução. Os comandos existentes estão na [referência de lookdev](lookdev-reference.md#face--neck-continuity) e no [guia de captura](../AGENTS.md#lookdev-sweeps).

| Escopo | Verificação futura | Aceite |
| --- | --- | --- |
| Três personagens | Corpo inteiro, frente, costas e perfil com `albedo`, `ramp`, `shade`, `dbg_slot` e `rampid` | Sem texturas ausentes, UVs invertidas, materiais trocados ou contornos interrompidos pela conversão |
| Rosto e pescoço | [Plano e projeção](../tools/godot/check_face_neck_plane.gd), [34 casos de continuidade](../tools/check_face_neck_seam.py), [preservação](../tools/check_face_neck_preservation.py) e vistas baixas da Raiden | Projeção válida, sem lacunas, sem mudança no albedo e sem alterações distantes da faixa de transição |
| Raiden em close | [Sombra angular](../tools/check_face_bands.py), [relevo](../tools/check_face_relief.py) e [olhos](../tools/check_eye_parallax.py) | Sombra avança sem reabrir, nariz responde à elevação e pupila e reflexos permanecem dentro da íris |
| Acabamento e iluminação | [Estúdio](../tools/check_raiden_studio.py), [tecido](../tools/check_cloth_shadow.py), [reflexos](../tools/check_reflections.py) e [ambiente](../tools/check_environment.py). Comparar dia, noite, contraluz e interior | Cabelo, tecido, metal, emissão, sombras e contornos mantêm o comportamento esperado sob a mesma iluminação |

**Como interpretar divergências.** Exigir igualdade pixel a pixel somente em controles equivalentes. Para uma malha diferente, comparar regiões anatômicas e comportamento da luz. Registrar as novas coordenadas dos recortes e a justificativa antes de repetir a medição. Conservar os limites antigos para o modelo anterior. Se a geometria tornar uma medição inválida, registrar o caso como pendente e definir um controle substituto antes da aprovação.

O teste de preservação compara quatro vistas históricas de Ganyu e Ayaka. Usar esses originais para conferir a versão anterior. Para o modelo novo, produzir uma referência independente com a mesma malha e mistura desligada antes de ajustar a transição. Apontar `--baseline-dir` para esse conjunto. Nunca substituir os originais nem comparar uma captura com ela mesma.

## 5. Encerramento e retorno à versão anterior

Na [R8](migracao-raiden.md#r8), os pacotes ainda continham as versões anteriores. A [demonstração independente](../README.md#standalone-demo) de 26/12 alterou a seleção e os dois [presets](../export_presets.cfg). As verificações abaixo usaram cópias temporárias da árvore de trabalho. Repetir em clone novo após definir o conteúdo da distribuição.

- [x] Registrar por personagem pacote, transformações, mapas, resultados e limites da pose estática. Animação e expressões exigem validação própria.
- [x] Compilar e abrir as três cenas sem modelos, mapas de personagem, ZIPs ou cache prévio. Verificar também `--demo` com os modelos presentes.
- [x] [Preparar os três pacotes](../assets/README.md) sem os modelos anteriores, preservando `looks/`, e abrir as três cenas. A Ayaka ainda requer mapas de referência dessa pasta.
- [x] Verificar a exclusão de `assets/`, `looks/` e `model-inbox/` nos pacotes Linux e Windows Desktop. Executar a versão Linux. Registrar [evidências](references.md#demo) e [decisões](decisions.md#demo).
- [x] Revisar os arquivos rastreados, migrar a documentação pública, definir o cenário sem modelos nem `looks/`, atualizar o `.gitignore`, recalcular as estimativas e testar a restauração privada na ordem Ayaka → Ganyu → Raiden em cópia separada ([inventário L2](repo-cleanup-audit/05-inventario-l2-e-estado-esperado.md), [decisão L2](decisions.md#limpeza-l2)).
- [x] Executar o ensaio de filtragem com `git-filter-repo` em clone descartável e validar os clones público e restaurado em Forward+ (L3 — [relatório](repo-cleanup-audit/06-relatorio-ensaio-l3.md)).
- [x] Publicar o histórico filtrado em repositório público separado ([Tamicktom/godot-genshin-shader-clone](https://github.com/Tamicktom/godot-genshin-shader-clone)) e validar em clone remoto novo (L4 — [aceite](repo-cleanup-audit/04-plano-de-execucao-sugerido.md#l4)).
- [ ] Testar o executável no Windows, confirmar a procedência individual das publicações dos pacotes PMX e decidir eventual alteração de visibilidade do repositório original.

Para reverter uma personagem em uma execução, acrescentar `--ayaka-legacy`, `--ganyu-legacy` ou `--raiden-legacy` aos argumentos do projeto depois de `--`. Os três parâmetros podem ser combinados. Se uma etapa falhar, manter a configuração anterior ativa e isolar a candidata com seus resultados. Se já houver troca local, restaurar em conjunto cena, configurações, mapas e recursos da cópia de referência. Repetir os controles antes de retomar. **Nenhuma aprovação de compatibilidade autoriza automaticamente a remoção de arquivos, a reescrita do Git ou a publicação.**
