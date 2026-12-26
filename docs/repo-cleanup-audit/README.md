# Auditoria de limpeza do histórico Git

**Revisão de 20/12/2026 · Base `main` em `d27d95f` · Proposta pendente de aprovação.** A auditoria começou em 19/12. Nenhuma limpeza, reescrita ou publicação foi executada.

**Atualização de 26/12/2026.** A [demonstração independente](../../README.md#standalone-demo) passou nas três cenas sem modelos ou mapas das personagens. Os [ensaios locais](../references.md#demo) também cobriram a restauração privada e a inspeção dos pacotes de exportação. O inventário e as estimativas abaixo continuam referentes à base auditada. A árvore de trabalho e o histórico ainda contêm recursos de terceiros.

**Recomendação para distribuição pública** — preparar uma versão do cenário C que preserve os testes e funcione sem os modelos. Os arquivos em `screenshots/` respondem por 387,63 MiB, cerca de 82% dos 471,42 MiB de blobs de `main`. O maior ganho vem de retirar as capturas de trabalho. O histórico inteiro de `looks/` ocupa apenas 1,01 MiB e contém mapas usados diretamente pelo shader.

**[Plano de limpeza L1–L4](04-plano-de-execucao-sugerido.md).** Etapas [L1 · Preservação](04-plano-de-execucao-sugerido.md#l1), [L2 · Preparação](04-plano-de-execucao-sugerido.md#l2), [L3 · Ensaio](04-plano-de-execucao-sugerido.md#l3) e [L4 · Publicação](04-plano-de-execucao-sugerido.md#l4) concluídas em 26/12/2026. Repositório público filtrado publicado em [Tamicktom/godot-genshin-shader-clone](https://github.com/Tamicktom/godot-genshin-shader-clone) (ver [inventário L2](05-inventario-l2-e-estado-esperado.md) e [relatório da L3](06-relatorio-ensaio-l3.md)).

## Por onde começar

1. [Histórico, branches e cálculo reproduzível](01-historico-git-e-blobs.md) separa os objetos de `main`, os checkpoints locais e o que pode permanecer acessível pelo GitHub.
2. [Modelos, mapas e geradores](02-assets-modelos-e-looks.md) identifica dependências das cenas e documenta a orientação correta da textura do cabelo.
3. [Capturas, testes e documentação](03-screenshots-e-docs.md) mostra quais evidências guardar e quais links migrar.
4. [Plano L1–L4](04-plano-de-execucao-sugerido.md) reúne o estado verificado, as tarefas, os critérios de aceite e a recuperação.
5. [Inventário público e estado esperado (L2)](05-inventario-l2-e-estado-esperado.md) fixa a lista pública aprovada, o recálculo de blobs (`1,27 MiB`), as cinco exceções do filtro da L3 e os resultados do ensaio de restauração.
6. [Relatório do ensaio L3](06-relatorio-ensaio-l3.md) documenta a execução do `git-filter-repo v2.47.0`, o `commit-map`, o tamanho efetivo (`748 KiB` em `.git`) e a validação completa nos dois clones (público e restaurado).

## Duas opções que preservam os testes

| Destino | O que permanece | Blobs únicos | Tamanho estimado dos blobs |
| --- | --- | ---: | ---: |
| Base atual | Todo o histórico de `main` | 1.537 | 471,42 MiB |
| Com modelos | Recursos atuais de `assets/` e conjunto de preservação | 537 | 36,83 MiB |
| **Sem modelos · C revisado** | Conjunto de preservação e modelos fornecidos separadamente | **484** | **6,90 MiB** |

O **conjunto de preservação** inclui código, cenas, materiais, documentos, `looks/` com seus arquivos de importação, as quatro imagens da P3.5, os 16 PNGs históricos de Ganyu e Ayaka e `screenshots/.gdignore`. A distribuição dos mapas e das imagens depende de verificar as permissões aplicáveis. Se necessário, guardar o material restrito em pacote privado e recalcular a estimativa.

Ambas as opções retiram os ZIPs e as texturas antigas de `assets/*/textures/`, as demais capturas e logs de trabalho, o espelho de `docs/images/`, a captura antiga da raiz e resíduos de IDE, Python e Godot. Primeiro, preservar as evidências e corrigir as dependências descritas abaixo.

Os valores somam os blobs únicos comprimidos individualmente na base analisada. Árvores, commits, índices, compactação por diferenças, novos arquivos e o tamanho alocado pelo sistema de arquivos podem mudar o resultado. **8–10 MiB é uma meta de planejamento** para a distribuição sem modelos, com 1–2 MiB reservados para uma galeria. O tamanho final ainda precisa ser medido em clone novo.

## O que precisa acontecer antes de filtrar

| Grupo | Recomendação | Condição para avançar |
| --- | --- | --- |
| Capturas de trabalho | Retirar do histórico e ignorar novas saídas | Migrar as 128 ocorrências do README e demais referências. Manter o marcador `.gdignore` e testar os comandos de captura. |
| Evidências históricas | Preservar os 16 originais de `before_ganyu_ayaka/` sem perdas | Pelo menos 10 caminhos participam dos testes documentados. Verificar a restauração e os controles negativos. |
| Texturas antigas da Raiden | Retirar após adaptar o gerador de brilho | A troca direta de caminho altera 128.007 pixels. Preservar a orientação vertical original e exigir igualdade da máscara. |
| Modelos de `assets/` | Externalizar para distribuição pública enquanto a autorização estiver pendente | Repetir em clones novos os [testes da demonstração e da restauração](02-assets-modelos-e-looks.md#demo) após definir a árvore de distribuição. |
| `looks/` e `materials/` | Manter os mapas e as configurações de importação | Confirmar permissões e preservar a comparação `facemap_old`. |
| Mídias de terceiros e P3.5 | Retirar o espelho de Adrian Mendez e manter o estudo local da P3.5 | Conservar autoria, fonte, conclusões técnicas e imagens usadas nas medições. |
| Configuração local | Retirar `.vscode/settings.json`, bytecode e temporário conhecido | Atualizar regras de exclusão. O caminho da máquina também consta em `AGENTS.md`. |
| Branches antigas | Reescrever as mantidas ou excluir as aprovadas como obsoletas | Conferir novamente os commits exclusivos e os identificadores remotos antes de publicar. |
| Checkpoints T3 | Avaliar separadamente, após backup verificável | Selecionar referências individualmente e preservar as sessões em uso. |

## Três limites da limpeza

- **Disco local.** O diretório `.git` ocupava cerca de 956 MiB na revisão, com cerca de 404 MiB em objetos exclusivos dos checkpoints. A contagem passou de 58 para 60 e depois 62 durante as leituras. Uma reescrita em outro clone deixa esses estados locais intactos.
- **GitHub.** O remoto ainda anuncia `refs/pull/1/head` em `4874e9b`. Essa referência alcança 1.750 dos 1.751 objetos de `main`. Publicar branches filtradas não garante apagar o conteúdo anterior. Um novo repositório pode separar a distribuição futura, mas o antigo continua existindo.
- **Validação.** A demonstração passou em cópias isoladas antes da filtragem. Ainda faltam o ensaio do filtro, a validação dos dois clones resultantes e a conferência do destino publicado.

## Cenários originais para comparação

A estimativa anterior tratava os valores como tamanho final de `.git`. O [cálculo por identificador de objeto](01-historico-git-e-blobs.md#recalculo) corrige as contagens e evita somar o mesmo conteúdo mais de uma vez.

| Cenário original | Exclusões acumuladas em `main` | Blobs mantidos | MiB de blobs |
| --- | --- | ---: | ---: |
| A | Só manutenção local, sem alterar `main` | 1.537 | 471,42 |
| B | Todo `screenshots/` e `assets/`, captura da raiz, temporário, configuração pessoal e bytecode | 523 | 37,57 |
| C | B e `docs/images/` | 472 | 3,78 |
| D | C e os quatro PNGs da P3.5 | 468 | 1,92 |
| E parcial | D e os 25 mapas selecionados no plano inicial, com seus `.import` | 414 | 1,20 |
| E integral | D e todos os PNGs de `looks/`, com seus `.import` | 390 | 0,92 |

B a E removem os originais de regressão. O C revisado recupera os 12 blobs únicos dos 16 PNGs. O marcador vazio já compartilha conteúdo com outro arquivo. O [plano revisado](04-plano-de-execucao-sugerido.md) substitui as instruções anteriores de exclusão em massa.

## Decisões em aberto

- Confirmar a lista pública sem modelos e definir onde preservar os originais, mapas e capturas privados.
- Escolher entre publicar em um repositório separado ou substituir as branches existentes. Definir o destino de cada branch e a janela de publicação.
- Decidir em outra etapa se algum checkpoint local pode ser descartado. A aprovação de uma reescrita não abrange essa manutenção.
