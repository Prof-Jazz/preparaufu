# Critérios de dificuldade — Banco de Questões PREPARA UFU

Cada questão recebe UM nível: **F** (Fácil), **M** (Médio) ou **D** (Difícil), avaliado para um aluno de 3º ano/cursinho que estudou o conteúdo e vai prestar o vestibular da UFU. A régua é a mesma das provas oficiais da UFU já classificadas no banco, que ficam em média: **~15% F, ~65% M, ~20% D** (não é cota obrigatória, é a referência de calibração: um lote de um capítulo pode ter mais ou menos difíceis, mas um lote com quase tudo D ou quase tudo F indica régua errada).

## O que pesa
- **Número de etapas** até a resposta: reconhecer um conceito (1 etapa) × relacionar texto/dado com conceito (2) × encadear vários conceitos, cálculos ou leituras (3+).
- **Cálculo**: conta direta com fórmula conhecida (F/M) × várias passagens, unidades, sistema de equações, gráfico a interpretar antes de calcular (D).
- **Leitura**: o texto-base só contextualiza (não sobe nível) × o aluno precisa interpretar o texto/gráfico/tabela/mapa para responder (sobe).
- **Alternativas**: uma claramente certa e as outras eliminam-se com o conceito básico (F) × distratores plausíveis que exigem domínio fino (M/D) × diferença sutil entre alternativas, "INCORRETA" com nuances, asserções em que cada item exige julgamento delicado (D).
- **Formato asserções (I, II, III, IV)**: não é automaticamente D; é D quando várias asserções exigem conhecimento fino ou cálculo; é M quando as asserções são diretas.
- **Conteúdo pouco usual/autor menos conhecido** cobrado em profundidade sobe o nível; conceito central bem conhecido desce.

## Definições
- **F — Fácil**: conceito direto ou definição; cálculo de uma etapa; a resposta sai do conhecimento básico ou de leitura direta; distratores fáceis de eliminar.
- **M — Médio**: exige relacionar o texto/situação a um conceito, ou cálculo de 2–3 etapas usuais; distratores plausíveis mas um aluno preparado resolve com segurança. É o nível típico da UFU.
- **D — Difícil**: várias etapas encadeadas, cálculo longo ou com armadilha, interpretação exigente de gráfico/tabela/esquema, distinção sutil entre alternativas, conteúdo aprofundado; mesmo alunos bem preparados erram com frequência.

## Exemplos reais da UFU (como estão classificados)
- F (Física): "Na imagem de uma lente sobre a página de um jornal, as letras sob a lente se mostram menores. Qual é o tipo de lente e a natureza da imagem?" → reconhecimento direto.
- F (Biologia): "Frequência do alelo recessivo b = 0,3; frequências genotípicas em equilíbrio?" → aplicação direta de Hardy-Weinberg.
- F (Sociologia): definição de imigração; Montesquieu e freios e contrapesos.
- M (Física): calorímetro — determinar capacidade térmica com dados de água e bloco (balanço térmico de 2–3 etapas).
- M (Química): precipitação de Ca²⁺ com Na₂CO₃ em 500 L de efluente — estequiometria com concentração.
- M (Filosofia): Descartes — exemplos de ideias inatas, adventícias e fictícias.
- M (História): acumulação primitiva de capital (conceito marxista aplicado).
- D (Biologia): gametas formados por mitose em espécie 2n=44 — número de cromossomos em duas gerações (raciocínio encadeado com armadilha).
- D (Física): ciclo de vida de estrelas em asserções com conteúdo aprofundado.
- D (Geografia): deriva continental e tectônica em 5 asserções com eras/períodos.
- D (Filosofia): teoria da iluminação de Agostinho distinguida do Intelecto Agente; Foucault, hipótese repressiva.
- D (Sociologia): fascismo como categoria histórica a partir do materialismo histórico.

## Saída
Para cada questão do lote, grave no arquivo de saída indicado (JSON válido, UTF-8) um objeto:
`{"<id>": ["F"|"M"|"D", "motivo curto (até 15 palavras)"], ...}`
Todas as questões do lote, sem exceção. Use a resolução, quando houver, para avaliar quantas etapas a questão exige.
