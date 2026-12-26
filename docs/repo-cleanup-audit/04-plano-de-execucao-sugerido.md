# 04 — Plano de limpeza do histórico Git · L1 a L4

[Índice da auditoria](README.md) · Revisão de 26/12/2026 · Base inicial `main` em `d27d95ff52b3744d80a757fd15216a231d9f51fe` · Consolidação L1 a partir de `eeb6b89a456595ac70a859dfcf219689a35dc96c`

**Parecer técnico.** As quatro etapas **L1–L4** foram concluídas em 26/12/2026. O histórico filtrado foi publicado em um repositório público separado ([Tamicktom/godot-genshin-shader-clone](https://github.com/Tamicktom/godot-genshin-shader-clone)) e validado em clone remoto novo. O repositório original (`Tamicktom/genshin-like-shader`) e os backups protegidos permanecem intactos; a visibilidade do original fica a critério do mantenedor.

**Objetivo.** Preparar uma distribuição pública com o shader, as três cenas, os robôs procedurais, os conversores e os testes. Manter em armazenamento privado os modelos, os derivados sem autorização confirmada e as referências necessárias para reproduzir os ensaios.

| Etapa | Situação | Resultado necessário para avançar |
| --- | --- | --- |
| [L1 · Preservação](#l1) | Concluída (26/12/2026) | Backup restaurado com sucesso e trabalho consolidado em commits locais revisados |
| [L2 · Preparação](#l2) | Concluída (26/12/2026) | Pacote privado verificado, dependências corrigidas e lista de arquivos públicos aprovada |
| [L3 · Ensaio](#l3) | Concluída (26/12/2026) | Histórico filtrado em cópia descartável e dois clones de validação aprovados |
| [L4 · Publicação](#l4) | Concluída (26/12/2026) | Destino e referências autorizados, publicação conferida em novo clone e recuperação documentada |

## Ponto de partida

### Já verificado antes da filtragem

- [x] Ayaka, Ganyu e Raiden com espada passaram nos [ensaios em pose estática](../migracao-modelos-oficiais.md). O preparo a partir dos três ZIPs dispensou os modelos anteriores ao preservar `looks/`.
- [x] A [demonstração independente](../../README.md#standalone-demo) abriu a cena principal, o estúdio e o jardim sem `assets/`, `looks/`, `model-inbox/` ou cache prévio. A seleção parcial e a opção `--demo` também foram testadas.
- [x] Os [ensaios locais](../references.md#demo) preservaram byte a byte os 48 controles da R1 e os 48 da R8. As verificações da pose não cobrem animações.
- [x] Os dois pacotes de teste tinham 256 entradas cada, sem modelos ou mapas privados. O executável Linux abriu após extração em sistema de arquivos com permissões Unix. O executável Windows foi gerado e ainda não foi executado.

### Estado que a L1 precisa preservar

No levantamento de 26/12, antes da consolidação, havia **45 arquivos modificados, 59 novos e nenhuma alteração no índice**. A auditoria, os conversores, o carregador e os robôs ainda estavam fora de `HEAD`. Um clone de `main` nessa revisão não inclui a demonstração. Os ZIPs recebidos, as conversões e as capturas locais ignoradas também precisam de cópia separada.

| Referência | Local | Remoto observado em 26/12 |
| --- | --- | --- |
| `main` | `d27d95f` | `d27d95f` |
| `convert-to-csharp` | `bcb0690` | `b614cb4` |
| `prototype-different-organization` | `b614cb4` | `b614cb4` |
| `experimentation-1` | `4874e9b` | `4874e9b` |
| `refs/pull/1/head` | Referência do GitHub | `4874e9b` |

A branch local `convert-to-csharp` estava dois commits à frente da correspondente remota. A consulta de branches locais e remotas encontrou zero commits fora de `main`. Isso não inclui os [checkpoints locais](#checkpoints). Os identificadores abreviados servem para comparação visual. Registrar os completos antes de executar.

A [estimativa histórica](01-historico-git-e-blobs.md#recalculo) era de 471,42 MiB de blobs em `main`, dos quais 387,63 MiB estavam em `screenshots/`. Os 6,90 MiB do cenário C revisado pressupunham manter mapas e capturas selecionadas. Recalcular após a L2. A meta de 8–10 MiB com galeria é indicativa.

<a id="l1"></a>
## L1 — Preservação e consolidação

Na máquina original, levantar o estado local e o remoto no início da janela de trabalho.

```bash
git status --short --branch --untracked-files=all
git diff --stat
git diff --cached --stat
git rev-parse HEAD
git for-each-ref --format='%(objectname) %(refname)'
git ls-remote --refs origin
git rev-list --branches --remotes --not main --count
git count-objects -vH
```

- [x] Guardar a lista completa de referências e identificadores (OIDs) locais e remotos fora do projeto. Registrar separadamente os destinos de `main`, `convert-to-csharp`, `prototype-different-organization` e `experimentation-1`. Reavaliar qualquer mudança desde o [levantamento](01-historico-git-e-blobs.md), inclusive tags e branches novas.
- [x] Com as gravações suspensas, preparar um backup independente fora do repositório, em armazenamento protegido. Para um espelho Git local, usar `git clone --mirror --no-local`, conferir todas as referências, inclusive `refs/t3/`, e validar o espelho com `git fsck --full`. Guardar separadamente os reflogs e a configuração local se forem necessários à recuperação. Um espelho Git sozinho não preserva esses dados nem as alterações pendentes.
- [x] Copiar também as alterações do índice e da árvore, os arquivos não rastreados e os recursos locais necessários. Na revisão, isso inclui `screenshots/scene_loaded.png` modificado e os cinco documentos desta auditoria ainda fora de `main`. Guardar os modelos com seus `.import`, os originais de regressão, os logs e as montagens selecionadas.
- [x] Testar uma restauração independente. Conferir os OIDs, o conteúdo dos arquivos e o acesso às texturas antigas. Não usar o backup como cópia de trabalho ou como fonte de um envio em espelho.
- [x] Criar um manifesto privado com caminhos, tamanhos e SHA-256 dos arquivos externos. Conferir os [ZIPs inspecionados](../comparacao-modelos-pmx.md#entradas-e-procedência), os 16 PNGs históricos, as quatro imagens da P3.5, os 48 controles de cada etapa R1 e R8 e o atlas antigo do cabelo recuperado da revisão histórica.
- [x] Depois de testar a recuperação, consolidar em commits locais as mudanças revisadas de migração, demonstração, testes e documentação. Selecionar os caminhos explicitamente. Preservar a captura automática modificada no backup e evitar incluir saídas geradas, ZIPs e conversões nos novos commits.
- [x] Conferir a diferença de cada commit, executar `git diff --check`, registrar o novo OID de partida e atualizar a cópia de recuperação sem sobrescrever o estado inicial. Confirmar que um clone desse OID contém os scripts, os arquivos `.uid`, as regras de exclusão e os guias.

**Aceite da L1.** É possível recuperar tanto o estado original quanto a revisão consolidada. O manifesto confere e cada alteração que permanecer fora dos commits tem destino registrado.

**Registro da execução da L1 (26/12/2026).** Ver [decisão](../decisions.md#limpeza-l1) e [medições](../references.md#limpeza-l1).

- **Backup protegido fora do repositório:** `~/backups/genshin-like-shader-l1-20261226/` (partição `ext4`, permissão `700`), com `mirror-initial.git` (3.414 objetos, 102 referências incluindo 93 `refs/t3/*`, `git fsck --full` sem erros), `git-metadata/` (reflogs, `.git/config`, `exclude`), `worktree-initial/` (patches binários e cópia dos 45 modificados e 59 novos) e `private-bundle/` (506 arquivos, 197.537.040 bytes, `private-manifest.tsv` / `private-manifest.sha256` validados com `sha256sum -c`).
- **Estado inicial confirmado:** zero tags, zero stashes, zero commits fora de `main` nas branches/remotes e `origin` inalterado (`main` `d27d95ff52b3744d80a757fd15216a231d9f51fe`, `convert-to-csharp` local `bcb06903c7de3af20997833486bb383b38a0eea1` / remoto `b614cb4714e522978f04a17acec66bf249d57c01`, `prototype-different-organization` `b614cb4714e522978f04a17acec66bf249d57c01`, `experimentation-1` e `refs/pull/1/head` `4874e9ba711333c68436f6eae831fa1405865c6e`).
- **Consolidação em `main`:** `0488e2646f093603edef79c71af94a3adcf0baa7` (shader, cenas, carregador, demonstração, `.gitignore`, `export_presets.cfg`, `model-inbox/`), `3219715e1c12d032f0ad48e7ba42c8d56bb0a3a7` (conversores, bakes e testes em `tools/`) e `eeb6b89a456595ac70a859dfcf219689a35dc96c` (guias de migração, auditoria e documentação), seguidos pelo commit deste registro.
- **Fora dos commits:** apenas `screenshots/scene_loaded.png` (381.914 bytes, SHA-256 `c28e3af62ace3139bb215ad46b0710945641c01f7b3f78c0d81126806ae1e733`), preservado em `worktree-initial/` e `private-bundle/` para não adicionar captura automática gerada ao histórico; o destino final segue a remoção de capturas da L2/L3.
- **Cópia de recuperação pós-L1:** o espelho consolidado (`mirror-consolidated.git`) e os OIDs finais ficam salvos ao lado de `mirror-initial.git` em `~/backups/genshin-like-shader-l1-20261226/`, sem sobrescrever o estado inicial.

**Parar se** faltar algum estado a preservar, se o backup não puder ser restaurado ou se outra pessoa ou processo tiver alterado as referências em avaliação.

<a id="l2"></a>
## L2 — Preparação em cópia separada

**Proposta para a árvore pública.** Usar o cenário sem modelos e decidir o destino dos derivados por arquivo. A recomendação de 20/12 de manter todas as referências em Git pressupunha que pudessem ser distribuídas. Enquanto a autorização estiver pendente, preservar esses arquivos no pacote privado. A [decisão da demonstração](../decisions.md#demo) já permite testar o projeto sem eles.

| Grupo | Manter na distribuição | Preservar fora da distribuição |
| --- | --- | --- |
| Modelos | [Guia de restauração](../../assets/README.md), conversores, `model-inbox/.gitignore` e `.gdignore` | ZIPs, PMX, GLB, FBX, atlas, arquivos `.import` e montagens locais |
| Materiais | Shaders, presets, matcap e recursos próprios revisados | Cópia completa de `looks/` para recuperar as personagens, inclusive mapas, rampas e `.import` |
| Capturas | `screenshots/.gdignore` e seleção opcional de imagens dos robôs | Originais sem perdas, comparações, controles e logs necessários aos testes |
| Documentação | Autoria, fontes, conclusões, comandos e instruções de restauração | Espelho de terceiros e capturas sem permissão confirmada |

### Tarefas

1. **Cabelo da Raiden.** O [gerador antigo](../../tools/generate_raiden_hair_highlight.py) ainda procura `assets/raiden-shogun/textures/gltf_embedded_1.png`, ausente em `HEAD`. Comparar com a cópia de `3f82fd5`. Adaptar apenas o fluxo histórico para inverter verticalmente `source/raiden_shogun 2_1.png` antes da classificação. A substituição direta altera 128.007 pixels. Repetir a [comparação RGB](02-assets-modelos-e-looks.md#orientacao) com o original e guardar a máscara de referência.
2. **Originais históricos.** Manter juntos os [16 PNGs de regressão](03-screenshots-e-docs.md#originais) com nomes e conteúdo intactos. Preservar as quatro capturas da P3.5 e os mapas de `looks/` com os respectivos `.import`. Se a distribuição exigir um pacote externo, registrar hashes, versão e caminho de restauração. Validar o pacote antes de retirar os arquivos e recalcular o cenário.
3. **Distribuição sem modelos.** A [demonstração](02-assets-modelos-e-looks.md#demo) e o [guia de restauração](../../assets/README.md) foram verificados em cópias isoladas em 26/12. Antes de publicar, repetir o teste no clone candidato, conferir o pacote privado e revisar a presença de derivados e capturas na árvore e no histórico.
4. **Documentação.** Migrar as 128 ocorrências no README, as oito da [P3.5](../analise-p35/README.md) e as referências a montagens, logs e diretórios na [validação do pescoço](../face-neck-validation.md). Revisar o link direto ao GLB em [referências](../references.md#paralaxe-dos-olhos), o espelho do artigo de Adrian Mendez e seus links de entrada. Manter crédito e conclusões. Registrar as escolhas efetivamente implementadas em [decisões](../decisions.md) e atualizar as instruções de reprodução em [AGENTS.md](../../AGENTS.md).
5. **Estado esperado.** Registrar os arquivos desejados após a migração, seus hashes e os testes de referência. Manter as mudanças preparatórias fora dos caminhos a filtrar ou reaplicá-las depois. Um filtro sobre `assets/` também removeria um README recém-adicionado nessa pasta.
6. **Restauração.** Testar a instalação privada na ordem Ayaka, Ganyu e Raiden. Conferir se as rampas compartilhadas e os mapas da Ayaka continuam disponíveis. Registrar o que pode ser regenerado e o que depende do arquivo privado. Atualizar o [plano de migração](../migracao-modelos-oficiais.md) conforme a seleção final.

**Aceite da L2 (concluída em 26/12/2026).** O [inventário público e estado esperado](05-inventario-l2-e-estado-esperado.md), o manifesto privado (`~/backups/genshin-like-shader-l1-20261226/private-manifest.tsv`) e as cinco exceções do filtro estão revisados. O gerador histórico (`tools/generate_raiden_hair_highlight.py`) reproduz a máscara com `0` diferenças RGB (vs. `128.007` sem inversão). A documentação pública funciona com zero links quebrados para arquivos privados e explica como restaurá-los. A cópia separada passou tanto no modo público sem modelos (`Demo: PASS`, `0` erros de importação) quanto na restauração privada **Ayaka → Ganyu → Raiden** (`git status` limpo sob o `.gitignore` com `/looks/`). Ver [decisão da L2](../decisions.md#limpeza-l2) e [medições](../references.md#limpeza-l2).

### Regras aplicadas ao `.gitignore` na L2

Aplicado para o cenário em que todos os modelos (`assets/*`, exceto `assets/README.md`), toda a pasta `looks/`, as capturas (`screenshots/*`, exceto `.gdignore`), as quatro imagens da P3.5 e `docs/images/` ficam no pacote privado. Mantém as regras internas de [model-inbox](../../model-inbox/.gitignore). Validado com `git check-ignore -v --no-index` e em cópia separada após a restauração privada.

```gitignore
.godot/
/android/
/builds/
*.tmp
/.vscode/settings.json
.vs/
bin/
obj/
*.user
*.suo
__pycache__/
*.py[cod]
.DS_Store
Thumbs.db

/screenshots/*
!/screenshots/.gdignore
/assets/*
!/assets/README.md
/looks/
/docs/analise-p35/*.png
/docs/analise-p35/*.png.import
/docs/images/
```

O arquivo `.gitignore` só evita novas inclusões acidentais. Verificar as exceções com `git check-ignore -v --no-index` e confirmar os arquivos versionados com `git ls-files`. Se algum controle puder permanecer público, liberar apenas os caminhos aprovados, incluindo os diretórios intermediários. Conferir que os arquivos restaurados do pacote privado continuam ignorados.

<a id="l3"></a>
## L3 — Ensaio em clone descartável

Usar um clone novo e independente da origem escolhida. Reservar o espelho de recuperação. Conferir a versão e a disponibilidade de [git-filter-repo](https://github.com/newren/git-filter-repo) antes do ensaio. A ferramenta ainda não estava no `PATH` em 26/12. Prepará-la no ambiente de ensaio e registrar a versão utilizada. Confirmar que as referências escolhidas estão presentes no clone e que o ensaio não inclui checkpoints ou referências de recuperação.

**Construir uma lista explícita de caminhos históricos para excluir.** Enumerar todas as árvores, preservando nomes em UTF-8 e espaços, conforme o [cálculo reproduzível](01-historico-git-e-blobs.md#recalculo). Conferir a lista antes de aplicar o filtro inverso. Os conjuntos abaixo partem da base `d27d95f`. Atualizar a lista para o OID consolidado na L1 e para os destinos definidos na L2.

| Grupo | Caminhos candidatos à exclusão |
| --- | --- |
| Modelos | Histórico de `assets/`, incluindo os ZIPs antigos e as pastas `textures/`. Excluir do filtro o novo `assets/README.md` ou reaplicá-lo depois. |
| Mapas | Caminhos de `looks/` definidos como privados na L2, com seus `.import`. Conferir também nomes antigos e cópias em outros diretórios. |
| Capturas | Histórico de `screenshots/` preservando `.gdignore` e somente as exceções públicas aprovadas. Incluir `screenshot.png` e `screenshot.png.import` da raiz. |
| Espelho externo e P3.5 | `docs/images/` após migrar o artigo. Retirar imagens privadas da P3.5 preservando o estudo escrito e o marcador de importação. |
| Resíduos conhecidos | `scenes/raiden-shogun.tscn7632012164.tmp`, `.vscode/settings.json`, bytecode e conteúdo de `__pycache__/`. |

O filtro do histórico ignora as regras do `.gitignore`. Conferir as exceções em cada diretório antes de filtrar. Comparar também os identificadores dos blobs para detectar conteúdo mantido sob outro nome.

Aplicar as mudanças preparatórias restantes ao clone de ensaio. Revisar a diferença da árvore final contra o estado esperado. Guardar o mapeamento entre commits antigos e novos produzido pela ferramenta. O filtro pode eliminar commits vazios e alterar a estrutura dos merges. Conferir os remotos configurados antes de qualquer publicação.

### Validação em dois clones novos do resultado

**Clone público.** Sem cache nem recursos privados, compilar, importar e abrir o projeto. Com o SDK .NET 8, Godot 4.7 .NET e os templates de exportação instalados, definir `GODOT` conforme o [guia do projeto](../../AGENTS.md#godot-this-linux) e executar na raiz.

```bash
dotnet build
"$GODOT" --headless --path . --import
python3 tools/validate_demo.py --godot "$GODOT" --exports
```

Abrir pelo F5 sem argumentos e testar o estúdio e o jardim. Conferir as capturas do [modo independente](../../README.md#standalone-demo). Registrar a execução do Windows separadamente da inspeção do pacote.

**Clone de restauração.** Recuperar o pacote privado antes da primeira importação. Seguir o [guia de instalação](../../assets/README.md) e restaurar as referências independentes antes de gerar novas capturas. Executar os [controles integrados](../migracao-raiden.md#reproduzir-r8) na mesma configuração de GPU e driver. Usar `--compare-r1` somente com os originais da R1 e os recursos anteriores disponíveis.

```bash
python3 tools/validate_raiden.py --godot "$GODOT" --display-driver x11 --compare-r1
```

Comparar também os 48 PNGs de `r8/control/` com a cópia independente da R8. Verificar as causas dos [dois controles negativos](03-screenshots-e-docs.md#originais). Arquivos ausentes podem produzir o mesmo código de saída. Registrar separadamente os cinco diagnósticos já conhecidos do FBX anterior da Ganyu e as [duas falhas históricas de contraste da R1](../raiden-r1.md#falhas).

### Critérios de aceitação da L3

| Verificação | Resultado exigido antes de publicar |
| --- | --- |
| Histórico das branches escolhidas | Nenhum caminho proibido em qualquer árvore. Conferir também os OIDs exclusivos a retirar. Explicar duplicatas preservadas por outros caminhos. |
| Integridade e tamanho | `git fsck --full` sem falhas de integridade. Medir `git count-objects -vH` e o espaço efetivo em um segundo clone novo. Comparar com os cenários sem exigir tamanho idêntico. |
| Importação limpa | Compilar o projeto C# e importar com Godot 4.7 Mono sem cache `.godot` prévio. Na opção sem modelos, abrir a demonstração por F5 sem dependências ausentes. |
| Modelos restaurados | Restaurar o pacote em outro clone sem cache, importar e abrir a cena principal, o estúdio e o jardim. Conferir os bakes, os UIDs e a variante `facemap_old`. |
| Regressão visual | Máscara de cabelo com zero diferenças RGB. Capturar `ramp` e `nohairmask` e repetir as varreduras de pescoço e corpo inteiro em Forward+ com câmera, resolução, GPU e driver registrados. |
| Regressão numérica | Rodar os [testes indicados no projeto](../../AGENTS.md#lookdev-sweeps), incluindo os 34 casos de continuidade, preservação e controles negativos. Conferir os motivos das falhas esperadas. |
| Documentação e novas saídas | Conferir links e comandos no clone limpo. Garantir que o Godot não importe as capturas e que novas saídas, caches e modelos externos não apareçam para inclusão no Git. |

**Validação da L3 concluída em 26/12/2026.** O [relatório dos dois clones](06-relatorio-ensaio-l3.md) registra os OIDs filtrados (`main` em `fc124c4443b59fb64202fe03dd4b6af7ff119d30`), o `commit-map` (25/25 commits), o tamanho efetivo (`551,23 KiB` em pack / `748 KiB` em `.git`), os resultados completos do Clone 1 público (`validate_demo.py --exports`, Forward+ nas 3 cenas, 718 links válidos) e do Clone 2 restaurado (`48/48` R1 + `48/48` R8 byte a byte, 34 casos de pescoço, preservação, controles negativos, `nohairmask`, `facemap_old` e `0` diferenças RGB na máscara de cabelo). Ver [decisão da L3](../decisions.md#limpeza-l3) e [medições](../references.md#limpeza-l3).

<a id="l4"></a>
## L4 — Publicação e recuperação

**Decisões pendentes.** Antes de qualquer envio, aprovar o relatório da L3, o destino, a visibilidade de cada repositório, as branches e tags que serão publicadas ou retiradas e a janela de manutenção. Revalidar os OIDs do remoto. Uma divergência exige nova conferência.

**Repositório separado.** Recomendamos publicar o resultado filtrado em um repositório novo e manter o original privado, caso essa mudança de visibilidade seja aprovada. Enviar apenas as referências filtradas escolhidas. O repositório original e suas cópias continuarão existindo.

**Substituição no mesmo remoto.** No início da janela de publicação, conferir novamente `git ls-remote --refs origin` contra os OIDs completos registrados antes do ensaio. Se houver mudança, interromper para reconciliar o trabalho novo. Para cada branch antiga, publicar a versão filtrada ou excluir somente a que teve remoção aprovada. Uma branch antiga intacta pode manter os blobs alcançáveis.

Proteger cada atualização ou exclusão com `--force-with-lease=<ref>:<OID-esperado>` usando o OID remoto original verificado. Preferir uma transação `--atomic` com referências explícitas e simulação prévia. Se o servidor recusar a operação atômica ou houver proteção de branch, rever a estratégia antes de prosseguir. A [documentação de git push](https://git-scm.com/docs/git-push) explica as garantias e os limites dessas opções.

A referência `refs/pull/1/head` é controlada pelo GitHub. Ela ainda alcançava todos os objetos de `main` exceto o merge na consulta de 20/12. **Não prometer apagamento integral** de PRs, forks, caches ou clones. O [GitHub limita a remoção por suporte](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository#fully-removing-the-data-from-github) a casos elegíveis de dados sensíveis.

Depois da publicação, comparar as referências anunciadas com o plano aprovado, repetir as verificações em um clone remoto novo e orientar colaboradores a evitar merges do histórico anterior. Se for necessário reverter, suspender novas gravações, preservar mudanças posteriores e planejar a restauração das referências afetadas a partir do backup, com nova conferência dos OIDs e autorização específica.

**Aceite da L4 (concluída em 26/12/2026).** Ver [decisão da L4](../decisions.md#limpeza-l4) e [medições](../references.md#limpeza-l4).

- **URL de destino:** `https://github.com/Tamicktom/godot-genshin-shader-clone` (repositório público novo na conta `Tamicktom`).
- **Referência publicada e conferida:** apenas `refs/heads/main`, publicada inicialmente em `e88a87b6aef1ba3587a21c534bddcf081451ea0b` (26 commits filtrados a partir de `497db681494574f0d19f465f1e165d350366e72a`, 206 arquivos públicos verificados por SHA-256), seguida apenas pelo commit deste registro final. Nenhuma branch legada (`experimentation-1`, `convert-to-csharp`, `prototype-different-organization`) ou `refs/t3/*` foi publicada.
- **Clone remoto novo (`https://github.com/Tamicktom/godot-genshin-shader-clone.git`):** `git fsck --full` limpo (`688` objetos), `size-pack: 557,95 KiB`, `.git` com `692 KiB` (`1,7 MiB` total), `0` caminhos/OIDs proibidos no histórico, `dotnet build` (`0` erros/avisos), `godot --headless --import` (`0` linhas `ERROR:`), `validate_demo.py --exports` (`Demo: PASS`; `Linux.zip` e `Windows Desktop.zip` com 256 entradas cada), `735/735` links internos válidos e `git status` limpo.
- **Backup protegido e recuperação:** mantidos fora do repositório em `~/backups/genshin-like-shader-l1-20261226/` (`mirror-initial.git`, `mirror-consolidated.git`, `private-bundle/` com 506 arquivos e manifesto SHA-256, `worktree-initial/`), além dos artefatos de filtragem (`commit-map.txt`, `exclude-paths.txt`, `publish-ready.git`) em `~/backups/genshin-like-shader-l3-20261226/` e `~/backups/genshin-like-shader-l4-20261226/`.
- **Limitações no serviço de hospedagem:** o repositório original `https://github.com/Tamicktom/genshin-like-shader` não foi reescrito nem excluído (permanece `PUBLIC` até eventual alteração manual de visibilidade pelo mantenedor) e mantém `refs/pull/1/head` (`4874e9ba711333c68436f6eae831fa1405865c6e`), que não pode ser apagada por push comum; clones, forks ou caches antigos do repositório original também não são afetados pela criação do novo repositório. Evitar merges entre históricos do repositório original e do novo repositório filtrado.

<a id="checkpoints"></a>
## Fora da L1–L4 — Manutenção local opcional

A distribuição filtrada não exige apagar checkpoints do ambiente de trabalho. A contagem de `refs/t3/` variou durante a revisão. O checkpoint `fb8c6f1` já continha documentos que não estavam em `main`.

Se houver uma decisão posterior de liberar espaço local, identificar sessões encerradas, rever os estados exclusivos e testar a recuperação. Fixar a lista aprovada de nomes completos e OIDs. Preservar sessões ativas e referências novas. Interromper se a lista ou os identificadores mudarem. Preferir o mecanismo de retenção da ferramenta, quando disponível.

A proposta anterior de apagar o namespace inteiro, expirar todos os reflogs e podar imediatamente foi retirada. Ela eliminaria também formas de recuperação de outras branches. O [manual de git gc](https://git-scm.com/docs/git-gc) alerta sobre o risco de corrupção com poda imediata durante gravações concorrentes. Preservar o período de proteção normal do Git e medir o resultado dessa manutenção separadamente.
