# R1 · Referência da Raiden antes da conversão

**24/12/2026.** A [etapa R1](migracao-raiden.md#r1) registra o comportamento do GLB atual nas três cenas. A referência serve para localizar regressões durante a migração. A igualdade de pixels só foi testada entre execuções do mesmo modelo neste ambiente.

## Estado reproduzido

Duas cópias independentes da árvore de trabalho sobre `d27d95ff52b3744d80a757fd15216a231d9f51fe`, com as alterações locais de Ayaka e Ganyu. Cada cópia começou sem cache do Godot e sem imagens anteriores. Godot 4.7 stable mono `5b4e0cb0f`, Vulkan 1.4.354, Forward+, Intel Arc B580, Mesa 26.2.4, 1280 × 720. SDK .NET 10.0.116, Python 3.14.4 e Pillow 12.1.1.

| Modelo carregado | SHA-256 do GLB |
| --- | --- |
| Raiden anterior, com espada | `9e5449ab6a01e58aaa543856ec5e6f8a98a0e3e933a39663e32cad66ce3e64c4` |
| [Ayaka local](migracao-ayaka.md) | `d127b3f83a08cc93a484285197ba56aa9cbd1136abc2e435d701c0ada3fd4e4c` |
| [Ganyu local](migracao-ganyu.md) | `9f1fe083897e77a8859ff6661a6a01af7a7cc81315b5d3fabe125673082539b0` |

O [ZIP da Raiden](comparacao-modelos-pmx.md#entradas-e-procedência) continua intacto e fora das cópias de renderização. O [LookdevSweep](../scripts/LookdevSweep.cs) encontrou 54 materiais toon no grupo e 14 nas cenas isoladas. Usamos `ramp` para o visual atual. A variante `legacy` mudaria a iluminação.

<a id="controle"></a>
## Controle repetido

Os 48 pares de PNGs coincidiram em RGB, com diferença máxima de zero por canal.

| Cena | Controle | Imagens por cópia |
| --- | --- | ---: |
| [Principal](../scenes/main.tscn) | Grupo em duas distâncias, corpo, lado na sombra, costas, obi e duas vistas baixas da mandíbula | 8 |
| [Estúdio](../scenes/raiden_studio.tscn) | Rosto, corpo, contraluz, olhos de frente e a ±45°, trança, perfil, palma, guarda, lâmina e pés | 12 |
| [Jardim](../scenes/raiden_outdoor.tscn) | Corpo, contraluz, pés, palma, guarda e lâmina de dia, ao pôr do sol, à noite com e sem luz local | 24 |
| Principal, preservação | Ayaka e Ganyu dos dois lados sob luz a −120°, sem mistura do pescoço | 4 |

**Para R4.** Em `raiden_outdoor_palm_night` os dedos aparecem abertos atrás do cabo. Em `raiden_outdoor_sword_ramp` o braço direito da personagem está estendido e a ponta da lâmina aponta para baixo. Usar essas vistas para separar a posição da arma da flexão dos dedos. Fechar a mão seria uma mudança de pose. Uma imagem isolada não prova contato físico.

## Verificações

| Controle | Resultado da referência |
| --- | --- |
| [Plano e projeção](../tools/godot/check_face_neck_plane.gd) | Raiden com 36 amostras centrais, desvio máximo de 0,000164 m e 3.984 de 103.726 amostras ativas. Distância máxima de 0,06074 m |
| [Continuidade](../tools/check_face_neck_seam.py) | 34 casos aprovados, dez da Raiden com salto mediano RGB de 1,00 a 3,67 |
| [Preservação](../tools/check_face_neck_preservation.py) | Albedo idêntico. Na Raiden, 398 pixels mudaram acima de 3/255, zero fora da faixa com margem. As quatro imagens independentes coincidiram |
| [Olhos](../tools/check_eye_parallax.py) | 72 verificações aprovadas. A +45°, a pupila visível deslocou +7,51 px e os reflexos −6,62 px em relação a `p433` |
| [Cobertura](../tools/check_shade_coverage.py) e [separação](../tools/check_band_separation.py) | 11,8% das amostras em sombra profunda no corpo. Diferença de luminância média de 0,306 no lado em sombra |
| [Máscara](../tools/godot/check_character_mask.gd) | Acompanhou a troca de câmera e o retorno em janela. Em modo headless, o teste aguardou o desenho do quadro até o limite de tempo. Usar o comando em janela do [README](../README.md) |

As duas compilações terminaram sem erros ou avisos. Cada importação inicial registrou cinco erros `surfaces.is_empty()` ao ler o FBX antigo da Ganyu, já [documentados](migracao-ganyu.md#validacao). A seleção efetiva foi o GLB local. Manter essa ocorrência separada de erros novos da Raiden.

Também passaram as verificações do estúdio, avanço da sombra facial, relevo, duas vistas do pescoço sob cobertura, tecido, reflexos, luz indireta, contato com o chão, ambiente, mapa facial, seleção de Ayaka e Ganyu e emissão da Ganyu.

<a id="falhas"></a>
## Falhas anteriores à migração

Repetimos os dois testes em outra cópia limpa com os comandos do [README](../README.md). Os valores do canal verde, em escala de 0 a 255, foram os mesmos nas duas execuções.

| Teste | Medida | Limite atual |
| --- | --- | --- |
| [Sombra sobre a cabeça](../tools/check_head_shadow.py) | Sob cobertura total, a diferença média entre os dois recortes da bochecha foi 1,09 em `ramp` e 0,88 em `sunset` | Acima de 3 em cada imagem |
| [Correção de cor](../tools/check_color_grade.py) | Em `raiden_studio_face_ramp`, a média na região clara foi 214,59 e na sombra 199,46. Diferença de 15,13 | Acima de 40 |

Os três resultados são anteriores à conversão. A causa pode envolver o visual atual ou as regiões de medição. Reavaliar os recortes em R5 e R8 antes de concluir que o shader mudou. Os limites originais permanecem em vigor.

**Ordem de captura.** Ao repetir `raiden_outdoor_feet_night` na série mais longa de sombras no chão, 144 de 921.600 pixels diferiram, com desvio máximo de 5/255. A segunda execução da série longa reproduziu a diferença. Repetir a sequência curta do jardim restaurou os 48 hashes originais. Manter o mesmo conjunto de variantes e a mesma ordem nas comparações. A causa da diferença permanece em aberto.

## Isolamento

O [Git](../.gitignore) ignora `assets/raiden-shogun/official/` e `screenshots/raiden-migration/`. Os [presets](../export_presets.cfg) excluem a conversão e todas as capturas. Em uma terceira cópia, usamos recursos de prova na raiz e em uma subpasta da futura conversão, além de um GLSL em capturas. Os ZIPs de `--export-pack` para Linux e Windows Desktop continham 381 entradas cada, sem as provas nem seus recursos importados. Ambos mantiveram o GLB antigo. A [R8](migracao-raiden.md#r8) repetiu a verificação com os arquivos reais. Este teste não autoriza distribuição.

<a id="reproducao"></a>
## Repetir a referência

Na máquina do ensaio, `screenshots/raiden-migration/r1/` guarda `reference/` com 827 imagens, incluindo os controles e os diagnósticos, `control/` com as 48 repetições, `logs/` com os resultados e `replay/` com os comandos usados. A vista alternativa dos pés fica em `extra/`. Conferir os PNGs com `sha256sum -c captures.sha256` dentro da pasta da R1. O manifesto `logs/sources.sha256` cobre os 287 arquivos de entrada, inclusive mapas, modelos e configurações anteriores à edição dos presets. O estado inicial está em `logs/status.before`, `logs/worktree.patch` e `logs/untracked.tar.gz`. Preservar esse diretório privado e usar outra saída para a candidata.

Com `GODOT` apontando para o executável .NET e as duas conversões locais instaladas, executar na raiz da árvore de referência. Na árvore integrada da R8, anexar `--raiden-legacy` aos quatro comandos de captura e conferir a seleção no log. O [validador](../tools/validate_raiden.py) também reproduz a sequência com `--compare-r1`. Os comandos abaixo reproduzem os 48 controles sem tocar nas capturas da árvore de trabalho.

```bash
set -eu
base=$(mktemp -d)
for run in a b; do
  dir="$base/$run"
  mkdir -p "$dir/screenshots"
  touch "$dir/screenshots/.gdignore"
  rsync -a --exclude=__pycache__ assets looks scripts materials scenes shaders tools project.godot *.csproj *.sln icon.svg* export_presets.cfg "$dir/"
  (
    cd "$dir"
    dotnet build -p:NuGetAudit=false
    timeout -s INT -k 10 120 "$GODOT" --headless --path . --import
    "$GODOT" --path . --resolution 1280x720 -- --lookdev \
      --lookdev-framings=lineup,lineup_tight,raiden_full,raiden_back,raiden_rear,raiden_obi,raiden_face_neck_front_low_m47,raiden_face_neck_front_low_m51 --lookdev-variants=ramp
    "$GODOT" --path . --resolution 1280x720 res://scenes/raiden_studio.tscn -- --lookdev \
      --lookdev-framings=raiden_studio_face,raiden_studio_full,raiden_studio_back,raiden_studio_eyes,raiden_studio_eyes_45,raiden_studio_eyes_-45,raiden_studio_braid,raiden_studio_profile,raiden_studio_palm,raiden_studio_sword,raiden_studio_guard,raiden_studio_feet --lookdev-variants=ramp
    "$GODOT" --path . --resolution 1280x720 res://scenes/raiden_outdoor.tscn -- --lookdev \
      --lookdev-framings=raiden_outdoor,raiden_outdoor_back,raiden_outdoor_feet,raiden_outdoor_palm,raiden_outdoor_guard,raiden_outdoor_sword --lookdev-variants=ramp,sunset,night,night_nolamp
    "$GODOT" --path . --resolution 1280x720 -- --lookdev \
      --lookdev-framings=ayaka_face_neck_r_m120,ayaka_face_neck_l_m120,ganyu_face_neck_r_m120,ganyu_face_neck_l_m120 --lookdev-variants=noneckblend
  )
done
test "$(find "$base/b/screenshots/lookdev" -name '*.png' | wc -l)" -eq 48
diff -qr "$base/a/screenshots/lookdev" "$base/b/screenshots/lookdev"
```

A comparação acima usa os arquivos inteiros. Se a codificação PNG variar, comparar os canais RGB decodificados. Para a suíte adicional, gerar as variantes do [README](../README.md) na cópia A e passar `--baseline-dir "$base/b/screenshots/lookdev"` ao teste de preservação. Os limites e recortes dependem da câmera e da pose. Ver [fontes](references.md#raiden-r1) e [decisão](decisions.md#raiden-r1).
