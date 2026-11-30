"""Classifica as inéditas nos tópicos/subtópicos que já existem no Banco.
Cada capítulo tem (tópico, subtópico padrão) e regras opcionais [(regex, tópico, subtópico)]:
vence a regra com mais ocorrências no enunciado; sem ocorrência, fica o padrão."""
import json, re, sys, collections, unicodedata

def nrm(s):
    s = unicodedata.normalize('NFD', s); return ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()

TAX = {
 'Filosofia': {'Filosofia antiga': ['Origem da filosofia', 'Platão', 'Aristóteles', 'Sócrates e os sofistas', 'Sócrates', 'Parmênides', 'Heráclito'],
   'Filosofia contemporânea': ['Peter Singer', 'Foucault', 'Beauvoir', 'Marx', 'Escola de Frankfurt', 'Nietzsche', 'Mbembe', 'Arendt', 'Sartre', 'Hegel'],
   'Filosofia medieval': ['Agostinho', 'Tomás de Aquino', 'Querela dos universais', 'Fé e razão'],
   'Filosofia moderna': ['Descartes', 'Rousseau', 'Hume', 'Maquiavel', 'Kant', 'Hobbes', 'Contratualistas', 'Locke']},
 'Sociologia': {'Antropologia e cultura': ['Povos indígenas', 'Cultura, etnocentrismo e alteridade', 'Parentesco e família', 'Migrações', 'Os parceiros do Rio Bonito', 'Memória e apagamento histórico', 'Juventude e cultura digital', 'Futebol e identidade social', 'Mercantilização da cultura'],
   'Cidadania e direitos': ['Cidadania e direitos', 'Comissão Nacional da Verdade'],
   'Ciência política': ['Fascismo', 'Montesquieu', 'Categorias políticas brasileiras', 'Sistema político e partidos', 'Democracia e participação', 'Soberania estatal e OMS na pandemia'],
   'Desigualdade e estratificação': ['Desigualdade e estratificação', 'Cidadania e direitos', 'Bourdieu', 'Socialização e imaginação sociológica'],
   'Gênero e sexualidade': ['Gênero e sexualidade', 'Racismo e relações étnico-raciais'],
   'Movimentos sociais e participação': ['Movimentos sociais', 'Gênero e sexualidade', 'Democracia e participação', 'Povos indígenas'],
   'Raça e etnia': ['Racismo e relações étnico-raciais'],
   'Sociologia clássica e conceitos': ['Migrações', 'Weber', 'Durkheim', 'Juventude e cultura digital', 'Norbert Elias', 'Socialização e imaginação sociológica', 'Marx'],
   'Trabalho e economia': ['Neoliberalismo', 'Trabalho e precarização', 'Marx', 'Cidadania e direitos', 'Sociedade em rede'],
   'Violência e segurança': ['Violência e controle social']},
 'História': {'América': ['Independência dos EUA', 'Revoluções e ditaduras na América Latina', 'Mundo contemporâneo', 'América pré-colombiana', 'Colonização da América'],
   'História contemporânea': ['Mundo contemporâneo', 'Totalitarismos e Holocausto', 'Segunda Guerra Mundial', 'Revolução Russa', 'Revolução Industrial e trabalho', 'Europa no século XIX', 'Crise de 1929', 'Descolonização e apartheid'],
   'História da África': ['Organização política africana antes da expansão europeia', 'História da África'],
   'História medieval': ['Feudalismo e Idade Média', 'Transição do feudalismo para o capitalismo', 'Cultura medieval', 'Crise do século XIV', 'Renascimento comercial e urbano'],
   'História moderna': ['Transição do feudalismo para o capitalismo', 'Revolução Francesa', 'Reformas religiosas', 'Revolução Industrial e trabalho', 'Expansão marítima', 'Absolutismo e Revoluções Inglesas', 'Iluminismo', 'Renascimento']},
 'Biologia': {'Fisiologia humana': ['Sistema reprodutor', 'Sistema digestório', 'Sistema nervoso', 'Sistema endócrino', 'Mecanismos fisiológicos diversos', 'Sistema circulatório e sangue'],
   'Genética e evolução': ['Genética de populações', 'Evolução', 'Herança ligada ao sexo', 'Interação gênica', 'Linkage e mapas genéticos', 'Origem da vida', 'Leis de Mendel e heredogramas', 'Sistemática e filogenia'],
   'Citologia e bioquímica': ['Ácidos nucleicos e código genético', 'Divisão celular', 'Citologia: organelas', 'Bioquímica', 'Membrana e transporte'],
   'Microbiologia e saúde': ['Viroses', 'Vacinas e imunidade', 'Bactérias', 'Parasitoses e doenças tropicais']},
 'Física': {'Mecânica': ['Gravitação universal', 'Atrito', 'Leis de Newton', 'Trabalho, energia e potência', 'Cinemática', 'Hidrostática', 'Movimento circular', 'Impulso e quantidade de movimento', 'Estática'],
   'Ondulatória': ['Ondas eletromagnéticas', 'Fenômenos ondulatórios', 'Velocidade e propagação das ondas', 'MHS e pêndulo'],
   'Termologia': ['Calorimetria', '2ª lei da Termodinâmica e máquinas térmicas', 'Propagação do calor', 'Gases e 1ª lei da Termodinâmica', 'Mudanças de estado', 'Termometria', 'Termologia aplicada ao ambiente'],
   'Óptica': ['Lentes e instrumentos ópticos', 'Refração da luz', 'Princípios da óptica geométrica', 'Espelhos']},
 'Química': {'Cinética e equilíbrio': ['Equilíbrio químico', 'Cinética química'], 'Eletroquímica': ['Oxirredução', 'Pilhas e potenciais de redução'],
   'Estequiometria': ['Cálculo estequiométrico', 'Balanceamento de equações'],
   'Química ambiental': ['Poluição por mineração e metais', 'Química na agricultura', 'Poluição da água', 'Ciclos biogeoquímicos', 'Química e saúde', 'Efeito estufa e acidificação'],
   'Química geral': ['Alotropia', 'Modelos atômicos', 'Tabela periódica', 'Radioatividade', 'Misturas e separação', 'Leis ponderais', 'Densidade', 'Ligações e propriedades dos materiais', 'Mudanças de estado'],
   'Química inorgânica': ['Funções inorgânicas'],
   'Química orgânica': ['Propriedades físicas dos compostos orgânicos', 'Reações orgânicas', 'Funções orgânicas', 'Isomeria', 'Polímeros', 'Bioquímica'],
   'Soluções e propriedades coligativas': ['Propriedades coligativas', 'pH e pOH', 'Concentração e diluição'],
   'Termoquímica': ['Entalpia e diagramas de energia']},
 'Geografia': {'Cartografia': ['Projeções cartográficas', 'Fusos horários', 'Escalas', 'Curvas de nível'],
   'Geografia agrária e social': ['Trabalho no campo', 'Modernização agrícola', 'Estrutura fundiária', 'Agropecuária brasileira'],
   'Geografia econômica': ['Meio técnico-científico-informacional e globalização', 'Fontes de energia', 'Industrialização', 'Economia brasileira', 'Transportes e logística'],
   'Geografia física': ['Clima', 'Biomas e vegetação', 'Hidrografia', 'Solos', 'Relevo e domínios morfoclimáticos', 'Estrutura geológica'],
   'Geografia urbana e população': ['Urbanização e problemas urbanos', 'Estrutura e dinâmica populacional', 'Migrações', 'Rede e hierarquia urbana'],
   'Geopolítica e globalização': ['Geopolítica dos países', 'Conflitos no Oriente Médio', 'Blocos econômicos e comércio internacional', 'Estado, nação e conflitos territoriais'],
   'Questões ambientais': ['Degradação ambiental', 'Recursos hídricos', 'Legislação ambiental', 'Poluição e desastres ambientais', 'Mudanças climáticas e conferências ambientais', 'Resíduos sólidos']}}

# ---- regras reutilizáveis ----
R_SOC = [
 (r'durkheim|anomia|fato social|solidariedade (mecanica|organica)|consciencia coletiva', 'Sociologia clássica e conceitos', 'Durkheim'),
 (r'weber|acao social|tipo ideal|dominacao (legal|carism|tradic)|desencantamento|burocraci', 'Sociologia clássica e conceitos', 'Weber'),
 (r'\bmarx|mais-valia|luta de classes|alienacao|materialismo historico|meios de producao|gramsci|hegemonia', 'Sociologia clássica e conceitos', 'Marx'),
 (r'norbert elias|processo civilizador', 'Sociologia clássica e conceitos', 'Norbert Elias'),
 (r'bauman|liquid|sociedade de risco|\bbeck\b|simmel|giddens|blase|socializacao|imaginacao sociologica|wright mills|\bself\b|mead|comte|positivis|spencer|martineau|quetelet|senso comum|bacon', 'Sociologia clássica e conceitos', 'Socialização e imaginação sociológica'),
 (r'bourdieu|capital cultural|habitus|violencia simbolica', 'Desigualdade e estratificação', 'Bourdieu'),
 (r'racis|racia|negr[oa]s?\b|pret[oa]s?\b|escraviz|quilomb|afro|branquitude|cotas', 'Raça e etnia', 'Racismo e relações étnico-raciais'),
 (r'genero|feminis|mulheres|machis|sexualidade|lgbt|homofob|transfob|patriarc', 'Gênero e sexualidade', 'Gênero e sexualidade'),
 (r'indigena|aldeia|krenak|terra indigena|povos originarios|yanomami|guarani', 'Antropologia e cultura', 'Povos indígenas'),
 (r'etnocentr|alteridade|relativismo cultural|etnograf|malinowski|levi-strauss|antropofag|decolonial|colonialidade|colonialis', 'Antropologia e cultura', 'Cultura, etnocentrismo e alteridade'),
 (r'parentesco|famili', 'Antropologia e cultura', 'Parentesco e família'),
 (r'industria cultural|cultura de massa|adorno|horkheimer|consumo|mercadoria cultural|publicidade', 'Antropologia e cultura', 'Mercantilização da cultura'),
 (r'internet|redes sociais|algoritm|digital|inteligencia artificial|plataforma', 'Trabalho e economia', 'Sociedade em rede'),
 (r'neoliberal|consenso de washington|estado minimo|privatiza', 'Trabalho e economia', 'Neoliberalismo'),
 (r'trabalh|emprego|uberiza|precariza|fordis|toyotis|taylor|sindica|informalidade', 'Trabalho e economia', 'Trabalho e precarização'),
 (r'desigualdade|pobreza|estratifica|mobilidade social|exclusao social|renda', 'Desigualdade e estratificação', 'Desigualdade e estratificação'),
 (r'cidadania|direitos (civis|politicos|sociais)|marshall|constituicao de 1988', 'Cidadania e direitos', 'Cidadania e direitos'),
 (r'comissao nacional da verdade', 'Cidadania e direitos', 'Comissão Nacional da Verdade'),
 (r'democracia|participacao|eleitor|voto|plebiscito|referendo|conselhos', 'Ciência política', 'Democracia e participação'),
 (r'partido|presidencialismo|parlamentaris|sistema eleitoral|coaliz', 'Ciência política', 'Sistema político e partidos'),
 (r'patrimonialis|coronelis|clientelis|homem cordial|sergio buarque|faoro|populismo', 'Ciência política', 'Categorias políticas brasileiras'),
 (r'fascis|totalitar', 'Ciência política', 'Fascismo'),
 (r'montesquieu|separacao dos poderes', 'Ciência política', 'Montesquieu'),
 (r'movimentos? socia|acao coletiva|mst|greve|protesto|manifestac', 'Movimentos sociais e participação', 'Movimentos sociais'),
 (r'violencia|criminal|policia|encarcera|prisao|punic|seguranca publica|controle social', 'Violência e segurança', 'Violência e controle social'),
 (r'migra|refugiad|imigra', 'Antropologia e cultura', 'Migrações'),
 (r'parceiros do rio bonito|caipira|antonio candido', 'Antropologia e cultura', 'Os parceiros do Rio Bonito'),
 (r'juventude|jovens', 'Antropologia e cultura', 'Juventude e cultura digital'),
 (r'memoria|apagamento', 'Antropologia e cultura', 'Memória e apagamento histórico'),
]
R_BIO_FIS = [
 (r'respirat|pulm|hematose|ventila|alveol|pleur|traqueia|bronqu|diafragma', 'Fisiologia humana', 'Mecanismos fisiológicos diversos'),
 (r'\brim\b|rins|renal|nefr|urina|excre|angiotensina|aldosteron|antidiuret|glomerul', 'Fisiologia humana', 'Mecanismos fisiológicos diversos'),
 (r'digest|figado|bile|biliar|pancrea(s|tico)|estomag|intestin|duoden|enzima digest|absor[cç]ao de nutr|colecist|esofag|saliv', 'Fisiologia humana', 'Sistema digestório'),
 (r'coracao|cardi|sangue|sanguine|arteri|veia|venos|capilar|circula|hemacia|hemoglobin|plaqueta|coagula|pressao arterial|linf', 'Fisiologia humana', 'Sistema circulatório e sangue'),
 (r'neuron|nervos|sinap|encefal|medula espinhal|cerebr|reflexo|neurotransmissor|potencial de acao|cerebelo', 'Fisiologia humana', 'Sistema nervoso'),
 (r'hormon|insulina|glucagon|tireo|tiroxina|hipofis|hipotalam|adrenal|cortisol|glandula|diabetes|endocrin', 'Fisiologia humana', 'Sistema endócrino'),
 (r'reprodut|ovari|testicul|menstru|ovula|esperm|gamet|gestac|placenta|utero|contracep|fecunda', 'Fisiologia humana', 'Sistema reprodutor'),
 (r'anticorpo|vacina|imun|linfocito|antigeno', 'Microbiologia e saúde', 'Vacinas e imunidade'),
]
R_GEN = [
 (r'hardy|weinberg|frequencia(s)? (allelica|alelica|genotipica)|frequencias? do alelo|populacao em equilibrio|pool genico|deriva', 'Genética e evolução', 'Genética de populações'),
 (r'ligad[ao]s? ao (sexo|x)|cromossomo x|daltonis|hemofili|holandric|restrita ao sexo|influenciada pelo sexo|x\^|xa ?y|duchenne', 'Genética e evolução', 'Herança ligada ao sexo'),
 (r'epistasi|epistatic|interacao genica|poligen|heranca quantitativa|aditiv|complementar', 'Genética e evolução', 'Interação gênica'),
 (r'linkage|ligacao genica|ligados no mesmo cromossomo|permuta|crossing|recombina|mapa genetico|centimorgan|\bcm\b|unidades de recombinacao|cis|trans\b', 'Genética e evolução', 'Linkage e mapas genéticos'),
 (r'\bdna\b|\brna\b|transcri|traduc|codon|anticodon|replica[cç]|ribossom|nucleotid|codigo genetico|crispr|pcr|transgen', 'Citologia e bioquímica', 'Ácidos nucleicos e código genético'),
 (r'meiose|mitose|nao disjuncao|aneuploid|trissomi|cariotipo', 'Citologia e bioquímica', 'Divisão celular'),
 (r'selecao natural|especiacao|evolu|darwin|lamarck', 'Genética e evolução', 'Evolução'),
]

C = {}  # (arq, cap) -> (tópico, subtópico, regras)
def cap(arq, n, t, s, regras=None): C[(arq, n)] = (t, s, regras or [])
# Filosofia
cap('FIL', 1, 'Filosofia antiga', 'Origem da filosofia', [(r'socrat|apologia|maiêutica|maieutica|ironia', 'Filosofia antiga', 'Sócrates'), (r'sofist|protagoras|gorgias|retorica', 'Filosofia antiga', 'Sócrates e os sofistas'), (r'parmenides', 'Filosofia antiga', 'Parmênides'), (r'heraclit', 'Filosofia antiga', 'Heráclito')])
for n, s in [(2, 'Platão'), (3, 'Aristóteles')]: cap('FIL', n, 'Filosofia antiga', s)
cap('FIL', 4, 'Filosofia medieval', 'Fé e razão', [(r'agostinh', 'Filosofia medieval', 'Agostinho'), (r'tomas|aquino|tomis', 'Filosofia medieval', 'Tomás de Aquino'), (r'universais|nominalis|ockham|abelardo|roscelin', 'Filosofia medieval', 'Querela dos universais')])
for n, s in [(5, 'Descartes'), (6, 'Hume'), (7, 'Kant'), (8, 'Maquiavel')]: cap('FIL', n, 'Filosofia moderna', s)
cap('FIL', 9, 'Filosofia moderna', 'Contratualistas', [(r'hobbes|leviat', 'Filosofia moderna', 'Hobbes'), (r'locke', 'Filosofia moderna', 'Locke'), (r'rousseau|vontade geral', 'Filosofia moderna', 'Rousseau')])
for n, s in [(10, 'Arendt'), (11, 'Nietzsche'), (12, 'Escola de Frankfurt'), (13, 'Beauvoir'), (14, 'Foucault'), (15, 'Peter Singer'), (16, 'Mbembe')]: cap('FIL', n, 'Filosofia contemporânea', s)
# Sociologia (padrão do capítulo + regras gerais)
cap('SOC', 1, 'Sociologia clássica e conceitos', 'Socialização e imaginação sociológica', R_SOC)
cap('SOC', 2, 'Sociologia clássica e conceitos', 'Durkheim')
cap('SOC', 3, 'Sociologia clássica e conceitos', 'Weber')
cap('SOC', 4, 'Sociologia clássica e conceitos', 'Marx')
cap('SOC', 5, 'Trabalho e economia', 'Trabalho e precarização', [r for r in R_SOC if r[1] == 'Trabalho e economia'])
cap('SOC', 6, 'Desigualdade e estratificação', 'Desigualdade e estratificação', [r for r in R_SOC if r[2] in ('Bourdieu', 'Racismo e relações étnico-raciais', 'Gênero e sexualidade', 'Cidadania e direitos')])
cap('SOC', 7, 'Sociologia clássica e conceitos', 'Socialização e imaginação sociológica', R_SOC)
cap('SOC', 8, 'Ciência política', 'Categorias políticas brasileiras', [r for r in R_SOC if r[2] in ('Racismo e relações étnico-raciais', 'Os parceiros do Rio Bonito', 'Povos indígenas', 'Desigualdade e estratificação', 'Trabalho e precarização', 'Migrações')])
cap('SOC', 9, 'Antropologia e cultura', 'Cultura, etnocentrismo e alteridade', [r for r in R_SOC if r[1] == 'Antropologia e cultura' or r[2] == 'Racismo e relações étnico-raciais'])
cap('SOC', 10, 'Antropologia e cultura', 'Mercantilização da cultura', [r for r in R_SOC if r[2] in ('Juventude e cultura digital', 'Sociedade em rede', 'Democracia e participação')])
cap('SOC', 11, 'Cidadania e direitos', 'Cidadania e direitos', [r for r in R_SOC if r[2] in ('Cidadania e direitos', 'Comissão Nacional da Verdade', 'Racismo e relações étnico-raciais', 'Gênero e sexualidade', 'Povos indígenas', 'Violência e controle social')])
cap('SOC', 12, 'Ciência política', 'Democracia e participação', [r for r in R_SOC if r[1] == 'Ciência política' or r[2] == 'Movimentos sociais'])
cap('SOC', 13, 'Movimentos sociais e participação', 'Movimentos sociais', [r for r in R_SOC if r[2] in ('Movimentos sociais', 'Violência e controle social', 'Racismo e relações étnico-raciais', 'Gênero e sexualidade', 'Povos indígenas')])
# História
cap('HIS1', 1, 'História medieval', 'Feudalismo e Idade Média', [(r'feuda|servo|servidao|suseran|vassal|senhorio|corveia|talha|manso', 'História medieval', 'Feudalismo e Idade Média'), (r'peste|fome|seculo xiv|jacquerie|cem anos|crise', 'História medieval', 'Crise do século XIV'), (r'festa|universidade|catedra|gotic|escolast|cultura|clero|igreja|heresia|inquisic', 'História medieval', 'Cultura medieval'), (r'comerci|feira|burgo|burgues|cidade|mercad|moeda|dinheiro|corporac|liga hanseatica', 'História medieval', 'Renascimento comercial e urbano')])
cap('HIS1', 2, 'História moderna', 'Absolutismo e Revoluções Inglesas', [(r'mercantil|metalis|balanca comercial|colbert|pacto colonial', 'História moderna', 'Transição do feudalismo para o capitalismo')])
cap('HIS1', 3, 'História moderna', 'Absolutismo e Revoluções Inglesas')
cap('HIS1', 4, 'História moderna', 'Expansão marítima')
cap('HIS1', 5, 'América', 'Colonização da América', [(r'astec|inca|maia|pre-colombian|tenochtitlan|cuzco|mexica', 'América', 'América pré-colombiana')])
cap('HIS1', 6, 'História moderna', 'Renascimento')
cap('HIS1', 7, 'História moderna', 'Reformas religiosas')
cap('HIS1', 8, 'História moderna', 'Absolutismo e Revoluções Inglesas')
cap('HIS1', 9, 'História moderna', 'Revolução Industrial e trabalho')
cap('HIS1', 10, 'História moderna', 'Iluminismo')
cap('HIS1', 11, 'América', 'Independência dos EUA')
cap('HIS1', 12, 'História moderna', 'Revolução Francesa')
cap('HIS1', 13, 'História contemporânea', 'Europa no século XIX')
cap('HIS1', 14, 'América', 'Revoluções e ditaduras na América Latina')
cap('HIS1', 15, 'História contemporânea', 'Europa no século XIX')
cap('HIS1', 16, 'História contemporânea', 'Europa no século XIX')
cap('HIS1', 17, 'História contemporânea', 'Europa no século XIX', [(r'operari|socialis|anarquis|marx|proletar|sindica', 'História contemporânea', 'Revolução Industrial e trabalho')])
cap('HIS1', 18, 'História contemporânea', 'Europa no século XIX', [(r'africa|berlim|congo|partilha|zulu|etiop|ashanti', 'História da África', 'História da África')])
cap('HIS1', 19, 'América', 'Mundo contemporâneo')
cap('HIS1', 20, 'História contemporânea', 'Mundo contemporâneo')
cap('HIS1', 21, 'História contemporânea', 'Revolução Russa')
cap('HIS1', 22, 'História contemporânea', 'Crise de 1929')
cap('HIS1', 23, 'História contemporânea', 'Totalitarismos e Holocausto')
cap('HIS1', 24, 'História contemporânea', 'Segunda Guerra Mundial', [(r'holocausto|campos? de (concentracao|exterminio)|auschwitz|judeus', 'História contemporânea', 'Totalitarismos e Holocausto')])
# Biologia
cap('BIO4', 1, 'Fisiologia humana', 'Mecanismos fisiológicos diversos', R_BIO_FIS)
cap('BIO4', 2, 'Fisiologia humana', 'Mecanismos fisiológicos diversos', R_BIO_FIS)
for n in (1, 2, 3, 4): cap('BIO3', n, 'Genética e evolução', 'Leis de Mendel e heredogramas', R_GEN)
# Química
cap('QUI2', 1, 'Química geral', 'Modelos atômicos')
cap('QUI2', 2, 'Química geral', 'Radioatividade')
cap('QUI2', 3, 'Soluções e propriedades coligativas', 'Propriedades coligativas')
cap('QUI2', 4, 'Termoquímica', 'Entalpia e diagramas de energia')
cap('QUI2', 5, 'Cinética e equilíbrio', 'Cinética química')
cap('QUI2', 6, 'Eletroquímica', 'Pilhas e potenciais de redução', [(r'numero de oxidacao|\bnox\b|agente (oxidante|redutor)|balancea', 'Eletroquímica', 'Oxirredução')])
cap('QUI2', 7, 'Química geral', 'Misturas e separação')
cap('QUI2', 8, 'Soluções e propriedades coligativas', 'Concentração e diluição', [(r'\bph\b|\bpoh\b', 'Soluções e propriedades coligativas', 'pH e pOH')])
cap('QUI13', 1, 'Química geral', 'Tabela periódica')
for n in (2, 3, 4, 13): cap('QUI13', n, 'Química geral', 'Ligações e propriedades dos materiais')
C[('QUI13', 4)] = ('Química geral', 'Ligações e propriedades dos materiais', [(r'ponto de ebulicao.{0,80}(alcool|etanol|metanol|alcan|hidrocarbon|organic|acido carboxil)|organic', 'Química orgânica', 'Propriedades físicas dos compostos orgânicos')])
C[('QUI13', 13)] = ('Química geral', 'Ligações e propriedades dos materiais', [(r'polimer|monomer|plastic|polietileno|pvc|nylon|borracha', 'Química orgânica', 'Polímeros'), (r'alotrop|grafite|diamante|grafeno|fulereno', 'Química geral', 'Alotropia'), (r'densidade', 'Química geral', 'Densidade')])
cap('QUI13', 5, 'Estequiometria', 'Cálculo estequiométrico', [(r'balancea|coeficientes? estequiometric', 'Estequiometria', 'Balanceamento de equações')])
for n in (6, 7, 8): cap('QUI13', n, 'Química orgânica', 'Funções orgânicas')
cap('QUI13', 9, 'Química orgânica', 'Isomeria')
for n in (10, 11, 12): cap('QUI13', n, 'Química orgânica', 'Reações orgânicas')
cap('QUI13', 14, 'Química inorgânica', 'Funções inorgânicas')
cap('QUI13', 15, 'Química inorgânica', 'Funções inorgânicas')
cap('QUI13', 16, 'Cinética e equilíbrio', 'Cinética química')
cap('QUI13', 17, 'Cinética e equilíbrio', 'Equilíbrio químico', [(r'\bph\b|\bpoh\b', 'Soluções e propriedades coligativas', 'pH e pOH')])
# Física
for n, s in [(1, 'Cinemática'), (2, 'Cinemática'), (3, 'Cinemática'), (4, 'Movimento circular'), (5, 'Leis de Newton'), (6, 'Leis de Newton'), (7, 'Atrito'), (8, 'Movimento circular'), (9, 'Trabalho, energia e potência'), (10, 'Trabalho, energia e potência'), (11, 'Impulso e quantidade de movimento'), (12, 'Hidrostática'), (13, 'Gravitação universal'), (14, 'Estática')]:
    cap('FIS2', n, 'Mecânica', s)
cap('FIS1', 1, 'Termologia', 'Propagação do calor', [(r'termometr|escala|kelvin|fahrenheit|celsius|°z|°x|zero absoluto', 'Termologia', 'Termometria')])
cap('FIS1', 2, 'Termologia', 'Calorimetria', [(r'calor latente|fusao|solidifica|vaporiza|ebulicao|condensa|mudanca de (estado|fase)|sublima', 'Termologia', 'Mudanças de estado')])
cap('FIS1', 3, 'Termologia', 'Termometria')
cap('FIS1', 4, 'Termologia', 'Gases e 1ª lei da Termodinâmica', [(r'segunda lei|2a lei|entropia|rendimento|carnot|maquina termica|refrigerador', 'Termologia', '2ª lei da Termodinâmica e máquinas térmicas')])
cap('FIS1', 5, 'Termologia', '2ª lei da Termodinâmica e máquinas térmicas')
cap('FIS1', 6, 'Óptica', 'Princípios da óptica geométrica', [(r'espelho', 'Óptica', 'Espelhos')])
cap('FIS1', 7, 'Óptica', 'Espelhos')
cap('FIS1', 8, 'Óptica', 'Refração da luz')
cap('FIS1', 9, 'Óptica', 'Refração da luz')
cap('FIS1', 10, 'Óptica', 'Lentes e instrumentos ópticos')
cap('FIS1', 11, 'Óptica', 'Lentes e instrumentos ópticos')
cap('FIS1', 12, 'Ondulatória', 'Velocidade e propagação das ondas', [(r'pendulo|\bmhs\b|movimento harmonico|massa-mola|sistema massa', 'Ondulatória', 'MHS e pêndulo'), (r'eletromagnetic|raios x|micro-ondas|ultravioleta|infravermelho|radio', 'Ondulatória', 'Ondas eletromagnéticas')])
for n in (13, 14, 15, 16): cap('FIS1', n, 'Ondulatória', 'Fenômenos ondulatórios')
# Geografia
cap('GEO1', 1, 'Geografia urbana e população', 'Estrutura e dinâmica populacional')
cap('GEO1', 2, 'Geografia urbana e população', 'Estrutura e dinâmica populacional')
cap('GEO1', 3, 'Geografia urbana e população', 'Migrações')
cap('GEO1', 4, 'Geografia urbana e população', 'Migrações')
cap('GEO1', 5, 'Geografia urbana e população', 'Urbanização e problemas urbanos')
cap('GEO1', 6, 'Geografia urbana e população', 'Rede e hierarquia urbana')
cap('GEO1', 7, 'Geografia urbana e população', 'Rede e hierarquia urbana')
cap('GEO1', 8, 'Geografia urbana e população', 'Urbanização e problemas urbanos')
cap('GEO1', 9, 'Geografia econômica', 'Industrialização')
cap('GEO1', 10, 'Geografia econômica', 'Industrialização')
cap('GEO1', 11, 'Geografia agrária e social', 'Modernização agrícola', [(r'trabalhador|boia-fria|escravo|assalaria|camponês|campones', 'Geografia agrária e social', 'Trabalho no campo')])
cap('GEO1', 12, 'Geografia agrária e social', 'Agropecuária brasileira')
cap('GEO1', 13, 'Geografia agrária e social', 'Estrutura fundiária', [(r'trabalho escravo|boia-fria|assalaria|condicoes analogas', 'Geografia agrária e social', 'Trabalho no campo')])
cap('GEO1', 14, 'Geografia econômica', 'Transportes e logística', [(r'energia|petrole|hidreletr|eolic|solar|biocombust|gas natural|carvao|nuclear|pre-sal', 'Geografia econômica', 'Fontes de energia'), (r'internet|telecomunica|cabo submarino|fibra|satelit|5g|dados', 'Geografia econômica', 'Meio técnico-científico-informacional e globalização'), (r'ferrovi|rodovi|hidrovi|porto|aeroporto|logistic|frete|transport', 'Geografia econômica', 'Transportes e logística')])
cap('GEO1', 15, 'Geopolítica e globalização', 'Geopolítica dos países', [(r'oriente medio|israel|palestin|siria|ira\b|iraque|golfo', 'Geopolítica e globalização', 'Conflitos no Oriente Médio'), (r'separatis|autonomi|nacionalis|fronteir|etnic|iugosl|kosovo|caxemira|curdo', 'Geopolítica e globalização', 'Estado, nação e conflitos territoriais')])
cap('GEO1', 16, 'Geopolítica e globalização', 'Geopolítica dos países', [(r'oriente medio|israel|palestin|siria|ira\b|iraque|golfo', 'Geopolítica e globalização', 'Conflitos no Oriente Médio'), (r'brics|rota da seda|comercio|exporta|importa', 'Geopolítica e globalização', 'Blocos econômicos e comércio internacional')])
cap('GEO1', 17, 'Geografia econômica', 'Meio técnico-científico-informacional e globalização')
cap('GEO1', 18, 'Geografia econômica', 'Meio técnico-científico-informacional e globalização')
cap('GEO1', 19, 'Geopolítica e globalização', 'Blocos econômicos e comércio internacional')
cap('GEO1', 20, 'Geografia econômica', 'Industrialização')
cap('GEO1', 21, 'Geografia econômica', 'Meio técnico-científico-informacional e globalização', [(r'cafe|proalcool|brasil', 'Geografia econômica', 'Economia brasileira'), (r'petrole|opep|choque do petroleo', 'Geografia econômica', 'Fontes de energia')])
cap('GEO1', 22, 'Geografia econômica', 'Economia brasileira')
cap('GEO2', 1, 'Cartografia', 'Projeções cartográficas', [(r'escala', 'Cartografia', 'Escalas'), (r'fuso', 'Cartografia', 'Fusos horários'), (r'curvas? de nivel|perfil topograf', 'Cartografia', 'Curvas de nível')])
cap('GEO2', 2, 'Cartografia', 'Fusos horários', [(r'estac(ao|oes) do ano|solsticio|equinocio|translacao|inclinacao do eixo', 'Geografia física', 'Clima')])
cap('GEO2', 3, 'Cartografia', 'Escalas', [(r'projec', 'Cartografia', 'Projeções cartográficas'), (r'fuso', 'Cartografia', 'Fusos horários'), (r'curvas? de nivel|perfil topograf', 'Cartografia', 'Curvas de nível')])
cap('GEO2', 4, 'Geografia física', 'Estrutura geológica')
cap('GEO2', 5, 'Geografia física', 'Estrutura geológica')
cap('GEO2', 6, 'Geografia física', 'Solos')
cap('GEO2', 7, 'Geografia física', 'Solos')
cap('GEO2', 8, 'Geografia física', 'Relevo e domínios morfoclimáticos')
for n in (9, 10, 11): cap('GEO2', n, 'Geografia física', 'Clima')
cap('GEO2', 12, 'Geografia física', 'Clima', [(r'poluic|inversao termica|smog|chuva acida', 'Questões ambientais', 'Poluição e desastres ambientais')])
cap('GEO2', 13, 'Questões ambientais', 'Mudanças climáticas e conferências ambientais')
cap('GEO2', 14, 'Questões ambientais', 'Mudanças climáticas e conferências ambientais', [(r'codigo florestal|snuc|unidades? de conservacao|lei n', 'Questões ambientais', 'Legislação ambiental'), (r'residuo|lixo|reciclag', 'Questões ambientais', 'Resíduos sólidos')])
for n in (15, 16, 17): cap('GEO2', n, 'Geografia física', 'Biomas e vegetação')
cap('GEO2', 18, 'Questões ambientais', 'Degradação ambiental', [(r'codigo florestal|snuc|unidades? de conservacao|lei n|licenciamento', 'Questões ambientais', 'Legislação ambiental'), (r'residuo|lixo|reciclag|aterro', 'Questões ambientais', 'Resíduos sólidos'), (r'poluic|desastre|mariana|brumadinho|rompimento|contamina', 'Questões ambientais', 'Poluição e desastres ambientais')])
cap('GEO2', 19, 'Questões ambientais', 'Recursos hídricos', [(r'ciclo (hidrologico|da agua)|evapotranspira|infiltra|escoamento', 'Geografia física', 'Hidrografia')])
cap('GEO2', 20, 'Geografia física', 'Hidrografia')
cap('GEO2', 21, 'Geografia física', 'Hidrografia')

def classifica(x):
    t, s, regras = C[(x['arq'], x['cap'])]
    tx = nrm(x['txt'])
    i = re.search(r'(^|\n)\s*A\)', tx); cm = tx[:i.start()] if i else tx
    cm = cm.strip().split('\n')[-1][-400:]  # comando: último parágrafo antes das alternativas
    melhor = None; mx = 0
    for rx, tt, ss in regras:
        n = len(re.findall(rx, tx)) + 8 * len(re.findall(rx, cm))
        if n > mx: mx = n; melhor = (tt, ss)
    if melhor: t, s = melhor
    assert s in TAX[x['d']][t], (x['d'], t, s)
    return t, s

if __name__ == '__main__':
    Q = json.load(open(sys.argv[1]))
    falt = [k for k in {(x['arq'], x['cap']) for x in Q} if k not in C]
    assert not falt, falt
    cont = collections.Counter()
    for x in Q:
        x['t'], x['s'] = classifica(x); cont[(x['d'], x['t'], x['s'])] += 1
    json.dump(Q, open(sys.argv[1], 'w'), ensure_ascii=False)
    for k, v in sorted(cont.items()): print(k, v)
