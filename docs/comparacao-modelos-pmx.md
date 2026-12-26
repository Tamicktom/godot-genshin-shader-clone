# Compatibilidade dos pacotes PMX com o shader atual

**21/12/2026 · Etapa 1 do [plano de migração](migracao-modelos-oficiais.md) · Base `d27d95f`.** Inspeção estática dos três ZIPs fornecidos e dos arquivos que alimentam as cenas e os bakes. Os modelos continuam em suas pastas originais. Esta etapa antecede a conversão. Os ensaios posteriores de [Ayaka](migracao-ayaka.md) e [Ganyu](migracao-ganyu.md) registram os resultados no Godot.

**Começar pela Ayaka.** É possível testar a conversão com quatro texturas de referência idênticas e correspondência completa de UVs. A Ganyu precisa separar cobertura de emissão. A Raiden preserva o desenho UV dos olhos, mas a pose, a orientação e as exigências dos geradores impedem uma troca direta.

| Personagem | O que vale testar primeiro | Principal condição para avançar |
| --- | --- | --- |
| [Ayaka](#ayaka) | Reusar as máscaras de ID e emissão e o mapa facial como controles | Confirmar pose, projeção no pescoço e diferenças da roupa |
| [Ganyu](#ganyu) | Usar o material da Visão para isolar a emissão | Resolver pele e roupa sobrepostas sem duplicar a malha na renderização |
| [Raiden](#raiden) | Reusar as regiões UV dos olhos com uma convenção explícita para V | Recalibrar os planos dos olhos e adaptar os bakes para a pose e os novos materiais |

## Entradas e procedência

Os três ZIPs passaram no teste de CRC. Todas as texturas indicadas nas tabelas dos quatro PMX existem nos respectivos pacotes. Os nomes abaixo são relativos a `model-inbox/`. Os hashes identificam exatamente o que foi inspecionado.

| Arquivo | Bytes | SHA-256 |
| --- | ---: | --- |
| `ayaka/ayaka.zip` | 5.979.365 | `80c7f4910ccb91ebaffe5ab8fd815cc43a36a5a6d9b773d27741d7b5ea73089b` |
| `ganyu/ganyu.zip` | 5.016.184 | `b99414a35cc5cf2c43255717fb03f786c9267358ce3644964c3fa9715120dcef` |
| `raiden-shogun/shogun.zip` | 11.748.649 | `14a3cdc510ebfccea584e71a30488332246cb82afa616a75da61e307ffbb845c` |

Os três arquivos `readme【一定要看】.txt` são idênticos. O comentário de cada PMX de personagem repete o texto. A espada não tem esse comentário. O aviso dos pacotes credita o fornecimento a **miHoYo** e a adaptação a **观海** (BiliBili **观海子**). Prevê ajustes como correção de pesos e expressões, alterações moderadas de roupa e adição de efeitos toon. Pede que não se redistribua o modelo, não se retirem partes para modificar outros modelos e não se faça uso comercial, entre outras restrições.

Não encontrei indicação expressa sobre exportar para GLB, publicar mapas derivados ou distribuir builds do Godot. Manter esses itens fora da publicação até esclarecer o uso pretendido. O [registro de fontes](references.md#modelos-oficiais) distingue o texto recebido da autenticação das publicações. Faltam links individuais, data de obtenção, identificação formal de edição e figurino. **2.0 é a versão do formato PMX**, não a revisão de cada personagem.

## Inventário de geometria

| Modelo | Vértices armazenados | Triângulos | Partes¹ | Esqueleto² | Morphs de vértices |
| --- | ---: | ---: | ---: | --- | ---: |
| Ayaka · GLB da cena | 77.025 | 25.675 | 25 | 407 juntas | 0 |
| Ayaka · FBX do mapa facial | 77.025 | 25.675 | 25 | 407 nós de osso | 0 |
| Ayaka · `神里绫华.pmx` | 19.123 | 25.675 | 26 | 283 / 222 | 62 |
| Ganyu · FBX da cena | 15.576 | 20.011 | 6 | Rígido | 0 |
| Ganyu · `甘雨.pmx` | 16.589 | 21.111 | 19 | 275 / 187 | 60 |
| Raiden · GLB sem a espada | 19.518 | 27.826 | 13 | Rígido | 0 |
| Raiden · `雷电将军.pmx` | 20.614 | 25.517 | 23 | 309 / 225 | 64 |
| Espada · parte do GLB da Raiden | 1.697 | 1.808 | 1 | Rígida | 0 |
| Espada · `武器.pmx` | 1.566 | 1.850 | 4 | 1 / 1 | 0 |

¹ Primitivas do GLB, malhas não vazias do FBX e grupos de material do PMX. O GLB da Ayaka armazena um vértice por canto de triângulo. A redução do número de registros no PMX não indica perda de detalhe.

² Nos PMX, a primeira contagem inclui todos os ossos e a segunda conta os que têm peso positivo em pelo menos um vértice. As personagens usam uma ou duas influências por vértice. Juntas exportadas e ossos de controle não são diretamente comparáveis. A contagem de morphs descreve dados presentes, sem testar expressões.

**Eixos e escala.** Nos PMX em repouso, a altura segue Y, o rosto aponta para a região de Z negativo e os pulsos estão simétricos em X. A extensão vertical bruta é 20,066 na Ayaka, 19,905 na Ganyu e 21,734 na Raiden. Os valores atuais de escala na [cena principal](../scenes/main.tscn) são respectivamente 10,5, 1,25 e 0,1. Não aplicar esses fatores aos dados PMX brutos. Conferir a transformação da raiz, a altura dos pés e a orientação da cabeça após conversão. Na [cena da Raiden](../scenes/raiden-shogun.tscn), o nó `Sketchfab_Scene` tem base identidade e translação de 32,64212 em X. Medir separadamente a orientação de `HeadAxes` e as transformações internas do GLB.

**Normais e simetria.** Os PMX têm normais e uma camada UV, sem tangentes explícitas. Os GLBs atuais também não fornecem o atributo de tangente. Os menores comprimentos das normais das três personagens ficam entre 0,972 e 0,986. Conferir normalização e contornos após importação. Com `|U − 0,5| < 0,001`, há 42 vértices centrais em `面1` da Ayaka, 49 em `面1` da Ganyu e 90 em `面` da Raiden, todos com `|X| < 0,000001` no PMX. Isso favorece testar o eixo 0,5. A [verificação na pose importada](../tools/godot/check_face_neck_plane.gd) continua necessária.

<a id="ayaka"></a>
## Ayaka — melhor ponto de partida

**Reutilizar como controle.** Os 25.675 triângulos do PMX têm correspondência UV tanto no GLB quanto no FBX. A comparação por grupo também fecha ao reunir `服` (7.550) e `新規` (674) no grupo atual `服` (8.224). Os quatro PNGs de `tex/` para cabelo, roupa, pele e rosto (`发`, `服`, `肌`, `面`) são idênticos em bytes aos arquivos sem prefixo de `assets/ayaka/source/`. Os PNGs com prefixo `Ayaka_` também coincidem pixel a pixel em RGBA, a 2048 × 2048. A exceção é `sph.png`, que tem diferenças de cor e alfa.

**Remapear.** Na comparação conjunta de posição e UV, 25.071 de 25.675 triângulos coincidem após normalização dos eixos e da escala. Os 604 restantes estão em `新規` (582) e `服` (22). A pele e a superfície principal do rosto coincidem por completo nesse teste local. A raiz do GLB inclui escala 0,01 e rotação de aproximadamente 90° em X. Os dados comparados são anteriores à aplicação da pose. Manter a distinção entre FBX facial e GLB do pescoço até validar um substituto para ambos.

**Atenção às camadas.** Os 2.015 triângulos de `髮spa+` e os 272 de `前髮spa+` repetem posição e UV dos grupos de cabelo. O PMX usa `sph.png` nas duas camadas. No GLB atual, `髮spa+` usa o atlas de cabelo. Testar essas camadas isoladamente antes de aplicar o toon e o contorno. Preservar a precedência de `目` sobre os padrões mais amplos de rosto e cabelo em [ayaka.tres](../looks/ayaka.tres).

**Ensaio proposto na etapa 1.** Conferir `albedo`, `dbg_slot`, `rampid` e `emis_locate`, depois a cintura, os ombros e a emenda do pescoço. Comparar o mapa facial atual com um bake novo. Regenerar a projeção do pescoço se pose, escala ou correspondência de superfície mudarem. Não há motivo demonstrado para alterar o shader compartilhado nesta etapa.

<a id="ganyu"></a>
## Ganyu — separar a transparência da emissão

**Atualização após a inspeção.** A [migração local](migracao-ganyu.md) resolveu a sobreposição dos atlas e a emissão na pose rígida. A proposta de validar deformações com esqueleto continua pendente para animação.

**Remapear a cobertura.** O FBX atual usa três atlas de 1024 × 1024. O PMX traz `面.png` e `发.png` RGB, `服.png` e `肌.png` RGBA a 2048 × 2048, além de `表情.png` RGBA a 4096 × 4096 para `脸红`. Os 1.086 triângulos de `肌` têm cópias com as mesmas posições e UVs em `服`. Nos dois mapas, nenhum pixel tem alfa acima de 128 simultaneamente. Isso indica que a separação depende da cobertura das camadas.

**Bloqueio de uma troca direta.** [ganyu.tres](../looks/ganyu.tres) usa `AlbedoAlpha` no corpo, com intensidade 3. O [aplicador](../scripts/ApplyCharacterLook.cs) desliga o recorte por alfa e o [shader](../shaders/genshin_toon.gdshader) usa o alfa para emissão quando `emission_source == 1`. Comparei a amostra no centro UV de cada triângulo, com limiar de 128 em 255.

| Entrada | Centros acima do limiar | Leitura |
| --- | ---: | --- |
| FBX atual, `Body_1` + `Body_2` | 20 / 12.693 | Emissão concentrada |
| PMX, todos os grupos de `服.png` | 11.721 / 12.695 | Risco de acender quase toda a roupa |
| PMX, `肌.png` | 974 / 1.086 | O mesmo risco se a pele herdar o preset do corpo |
| PMX, `神之眼` | 20 / 20 | Grupo candidato para isolar a Visão, já incluído na linha de roupa |

O teste mede centros de triângulos, sem ponderar área. Não mede luminância de uma renderização. A cobertura dos dois mapas deve ser resolvida antes de projetar o pescoço. Avaliar composição local das camadas numa superfície única ou tratamento de cobertura por material. Manter emissão desligada em pele e roupa comuns e validar máscara própria da Visão com `emis_locate`.

**Regenerar.** Após normalizar a convenção de V do FBX, 12.171 dos 21.111 triângulos PMX encontram um par UV único no FBX. O cabelo e os chifres compartilham o atlas com a íris `目`. O nome da textura sozinho não identifica cada parte. Refazer o mapeamento dos seis grupos do FBX para os 19 materiais, conferir IDs, selecionar a superfície facial e recalcular o pescoço na pose com esqueleto. O mapa de rosto atual serve como comparação visual. Evitar presumir equivalência geométrica.

<a id="raiden"></a>
## Raiden — preservar a leitura dos olhos e rever os bakes

**Remapear a orientação.** Sem a espada, 25.115 de 25.517 triângulos PMX encontram pares UV no GLB com `V' = 1 − V`. Sem a inversão, nenhum encontra par nessa tolerância. O resultado inclui sobreposições e não determina o material de cada triângulo. No rosto principal, os 1.730 triângulos de `面` coincidem com o conjunto facial antigo.

Os PNGs de 2048 × 2048 em uso também indicam essa orientação. A tabela mostra o erro absoluto médio em RGB de 0 a 255 após reduzir o atlas à resolução atual de 1024 × 1024. Valores menores indicam maior semelhança.

| PMX | PNG atual, sufixo | Direto | Com inversão vertical |
| --- | --- | ---: | ---: |
| `面.png` | `2_0` | 40,92 | 0,26 |
| `发.png` | `2_1` | 39,38 | 0,53 |
| `衣.png` | `2_2` e `2_3` | 67,66 | 1,04 |
| `刀.png` | `2_5` | 61,15 | 0,46 |

O PMX da personagem referencia as versões sem o sufixo `1`. Não escolher automaticamente `发1.png`, `肌1.png` ou `面1.png`. O mapa de pele inclui transparência e não foi tratado como substituto RGB direto. Dos 3.188 triângulos de `肌`, 1.204 coincidem em posição e UV com grupos de `衣.png`. Os 2.943 de `发sph+` coincidem com o cabelo. A [R3](migracao-raiden.md#r3) resolveu a cobertura da pele e as camadas sobrepostas antes das máscaras de oclusão.

**Olhos.** Todos os 232 triângulos de `目` coincidem em UV com `material_4` após ajustar V. O PMX tem 240 índices de vértice distintos em 200 posições, contra 200 vértices no GLB. O disco de cada olho se divide em dois componentes por índice no PMX. A [função eye_depth](../shaders/genshin_toon.gdshader) classifica os cantos dos triângulos da seguinte forma.

| Entrada | Triângulos com mais de uma profundidade | Disco / pupila / reflexo branco / reflexo lilás |
| --- | ---: | --- |
| GLB atual | 0 | 120 / 40 / 36 / 36 |
| PMX, UV bruta | 60 | Classificação inconsistente dentro do disco |
| PMX, V invertido | 0 | 120 / 40 / 36 / 36 |

**Reutilizar a separação UV como hipótese de trabalho.** A função opera em coordenadas normalizadas multiplicadas por 1024. Dobrar as constantes para 2048 alteraria os recortes. Medir as UVs efetivamente entregues pelo importador. Se o albedo já estiver correto, aplicar a transformação necessária apenas às leituras que dependem da convenção antiga, sem inverter o albedo por engano. O [teste anterior do brilho do cabelo](repo-cleanup-audit/02-assets-modelos-e-looks.md#orientacao) tratava outro par de arquivos.

**Recalibrar a paralaxe.** O PMX liga os olhos aos ossos `左目` e `右目`. O GLB é rígido e a [P4.4](decisions.md#p44) usa eixos ajustados à pose anterior. O [slot Iris](../looks/raiden_shogun.tres) ainda exige `SourceMaterialName = "material_4"`. Verificar nome de material, planos, escala e separação dos olhos antes de reativar a paralaxe. Repetir os closes frontais e a ±45° e o [teste de paralaxe](../tools/check_eye_parallax.py).

**Regenerar os mapas de contato.** O cabelo `发` recebe pesos de 40 ossos. O [bake do cabelo](../tools/godot/bake_raiden_hair.gd) rejeita cabelo com skin e procura `material_7`. O [bake da roupa](../tools/godot/bake_raiden_outfit.gd) exige superfícies rígidas únicas com nomes específicos. Preparar, se permitido, uma cópia estática na pose escolhida para os bakes ou adaptar as ferramentas para avaliar a pose. Remapear os IDs, confirmar o limiar facial, a franja, as dobras e a projeção do pescoço antes de reutilizar os detalhes pintados.

**Espada.** O PMX separado tem quatro grupos. Os três que usam `刀.png` somam 1.808 triângulos, o mesmo total da espada atual. Os 42 restantes são `AL1`, com `刀AL.png`. Só 232 dos 1.808 triângulos principais casam em UV a 0,0001 e 1.286 a 0,001. Apesar da textura semelhante, ainda é preciso validar triangulação, orientação, encaixe na mão, recorte e emissão. O eixo mais longo do PMX da espada é Z. A posição da arma na cena não está definida por esse arquivo isolado.

**Revisão de 24/12/2026.** A [inspeção dos cabeçalhos](references.md#raiden-plano) mostrou que os índices de osso ocupam um byte na espada e dois na personagem. A [etapa R2](migracao-raiden.md#r2) corrigiu a rejeição da espada pelo leitor anterior e a [R4](migracao-raiden.md#r4) trata do encaixe na pose escolhida.

## Método e limites

1. Ler os ZIPs em memória com nomes legados em GB18030, verificar CRC, ler os textos em UTF-8 e interpretar o cabeçalho, as tabelas e os intervalos de faces dos PMX 2.0. Verificar os hashes com `sha256sum model-inbox/*/*.zip`. Os três avisos têm SHA-256 `78b25e862eb859b14db9cc20b14c09972c0a9f02c541e9a9f6dc18793b717b60`.
2. Ler os acessores de posição, normal, UV0, índices e pesos nos dois GLBs. Nos FBXs, usar as listas de polígonos e os índices UV por canto, com `V = 1 − V_FBX`. Comparar a espada separadamente. Para a Ayaka, comparar posições locais do PMX multiplicadas por `(0,01, 0,01, −0,01)` com as do GLB, e as do FBX multiplicadas por 0,01. Os dois arquivos atuais coincidem nos 25.675 triângulos em posição e UV.
3. Cada triângulo pode casar com apenas um do outro conjunto. Buscar centroides próximos em norma máxima, testar as seis permutações dos cantos e encontrar o emparelhamento bipartido de cardinalidade máxima. Usar erro máximo por coordenada de 0,0001 para UV e 0,00001 para a comparação conjunta XYZ + UV. Esse procedimento preserva multiplicidade, mas ignora a ordem das faces, o sentido de enrolamento e, nos totais globais, o material. Não demonstra equivalência de rig, pose ou sombreamento.
4. Para alfa, usar o texel da média dos três pares UV, multiplicada pelas dimensões e arredondada para baixo. Para a tabela RGB, usar redução BOX do Pillow, sem correção de gama, e comparar os canais em valor absoluto. Para os olhos, aplicar os três testes de `eye_depth` na ordem do shader a cada canto, nas duas orientações. A análise local usou Python 3.13, NumPy 2.5.5, SciPy 1.18.1 e Pillow 13.0.0 em ambiente temporário.
5. A [resolução de slots](../scripts/resources/LookSlot.cs) verifica o nome exato do material quando exigido e depois os padrões de nó ou textura. [CharacterLook](../scripts/resources/CharacterLook.cs) usa a primeira correspondência. Os nomes do PMX ainda podem mudar na conversão. Conferir `dbg_slot` e `rampid` depois da importação.

**Limite da conclusão.** Não foi avaliada a imagem final, a pose deformada no Godot, a orientação efetiva das normais após conversão, a física ou a animação. A próxima etapa do [plano](migracao-modelos-oficiais.md) é registrar a referência com os modelos atuais. A [decisão técnica](decisions.md#comparacao-pmx) mantém a migração e a limpeza do Git separadas.
