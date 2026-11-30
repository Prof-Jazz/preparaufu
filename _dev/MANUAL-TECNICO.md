# PREPARA UFU — Manual técnico da plataforma

Plataforma do Prof. Jazz (preparação para o vestibular da UFU). Este manual existe para que **qualquer conversa nova com o Claude** (ou qualquer pessoa técnica) entenda o site sem depender do histórico. Leia tudo antes de mexer.

- Site: **https://preparaufu.com.br** (GitHub Pages, arquivo `CNAME`, `.nojekyll`)
- Repositório: **github.com/Prof-Jazz/preparaufu** (branch `main`; o push publica em ~1 min)
- Banco de dados e login: **Supabase**, projeto `banco-questoes-ufu`, ref `ygdlbhoqyqjsqoyyfizk` (conta do Prof. Jazz, plano Pro)
- Administrador: o e-mail do Prof. Jazz (está fixo nas funções `is_admin()` e no front como `ADMIN`)
- Tudo em português do Brasil. Comunicações oficiais sem emojis.

---

## 1. Como o site é feito

- **Sem build.** Cada área é um `index.html` único (HTML + CSS + JS no mesmo arquivo), com `supabase-js` carregado da CDN.
- Chave pública do Supabase (publishable) fica no próprio HTML: é pública por natureza; **a segurança está nas regras RLS** do banco.
- Arquivos JS compartilhados em `/js/`:
  - `menu.js` — menu híbrido de todas as páginas (ver seção 4).
  - `presenca.js` — "online/estudando agora", avisos de mensagens e de dúvidas. O aviso de mensagem leva a `/estudos/#mensagens/<uid>/<nome>`, que abre direto a conversa (`abreDoHash` em estudos).
  - `estatisticas.js` — `bancoSessoes(R)`: transforma respostas do Banco de Questões em "sessões de estudo" para dashboards e Comportamento da turma.
- `versao.txt` + `var V='...'` em cada página: aviso de versão nova / recarga automática.

### Páginas

| Pasta | O que é |
|---|---|
| `/` (index.html) | Login e página de entrada (escolha entre áreas). |
| `/estudos/` | **Sala de Estudos** (cronômetro, tipos de estudo, Estudos Extras, "Hoje"), **Meu Dashboard**, **Caderno de Erros**, Dashboard dos alunos (equipe), Denúncias (admin), Ver como aluno, mensagens entre alunos. |
| `/bancodequestoes/` | **Banco de Questões UFU** 2011–2026 (2011-2, 2012-2, 2013-2 e 2015–2026): filtros, responder A–D (escolhe, pode riscar alternativas com ✕ e clica em "Confirmar resposta"; corrige na hora, grava em `banco_resp`, erro vai ao Caderno), "Minha lista" com questões de várias matérias (salva no navegador, `localStorage bqufu-lista-<email>`) para baixar em PDF/Word ou **resolver ali** ("Resolver a lista aqui", com Embaralhar), Análise de Incidência. Ferramentas em cada questão: Caneta e Marca-texto (paleta de 5 cores cada), Borracha, Desfazer, Limpar (traços em canvas sobre a imagem, coordenadas 0–1) e Post-it; aba **Post-its** = mural de revisão ("Ver questão" abre a questão). **Bancas** (filtro "Banca": Todas / UFU / Inéditas): `banco.json` = provas oficiais (`bc` = "U" ao carregar); `ineditas.json` = questões inéditas no modelo UFU feitas a partir dos cadernos CAD1 AO 3 (campos iguais, mais `bc:"I"`, `a:0`, `p:"Inéditas"`, `n:"M"`, id `I-<caderno>-<cap>-<nº>`, pacotes `docx/ined_<caderno>_<cap>.json` com `x` enunciado, `r` resolução comentada e `img`; print em `q/<id>.jpg` gerado com o próprio qtexto). **Provas antigas** (`antigas.json`, desde 30/11/2026): questões oficiais de 2011-2, 2012-2 (prova cancelada e reaplicada, gabarito definitivo) e 2013-2, só das provas completas (dois dias + gabarito oficial Tipo 1); entram como `bc:"U"` (rótulo "UFU 2013"), **em texto** como as demais: pacotes `docx/<prova>_<DISC>.json` (ex. `2013-2D2_ESP`), gerados com o mesmo extrator das provas 2015–2026 e revisados questão a questão contra a prova (duas revisões independentes; fórmulas, tabelas, linhas numeradas e referências refeitas à mão em blocos `mathx`); `q/<id>.jpg` é o recorte do PDF, usado só como reserva. Ficaram de fora anuladas, Francês, discursivas, assuntos fora do programa 2027 sem ocorrência recente, desatualizadas, figura/enunciado com defeito, gabarito duvidoso e Literatura que depende de obra das listas antigas (304 de 354 entraram). A Análise de Incidência usa só `a>=2015`. Ferramentas (recorte por PDF com texto-base comum, leitura do gabarito, triagem por agentes A/B + desempate de nível) ficaram fora do repositório. Inéditas: rótulo "Inédita", botão "Ver resolução", ficam fora da Análise de Incidência e do filtro de anos. Ferramentas da importação (extração do Word com estilos resolvidos, classificação por capítulo + palavras-chave do comando, prints, envio cifrado) ficaram fora do repositório; para lançar novos cadernos, refazer o mesmo fluxo. Identificação da questão em toda a plataforma: **só banca e ano** (`label(o)` = "UFU 2025"), nunca número da questão nem dia da prova (regra do Prof. Jazz). Botão **Reportar erro** em cada questão: tipo + descrição → tabela `banco_erros` (nome automático por `meu_nome()`); o aluno vê o status no cartão (em análise / corrigido / não é erro + resposta). Professor: botão "Erros reportados pelos alunos" no Banco (ou `/bancodequestoes/#erros`) com Corrigido / Não é erro e resposta; aviso na tela por `banco_erros_alertas()` em presenca.js (aluno recebe aviso quando o professor responde). Questões aparecem **em texto** (desde 29/11): `/js/qtexto.js` converte a versão editável `docx/<prova>_<disc>.json` (WordprocessingML + equações OMML → HTML + MathML; quadros, tabelas-imagem e figuras ficam como imagem) numa "folha" de largura fixa ampliada/reduzida com CSS zoom: 642px no computador (`tw`) e 340px no celular (`tn`); sem botão "Ver original" (pedido do Prof. Jazz); o print (`i`) só aparece se a versão em texto não carregar. **Linhas numeradas** de textos-base (tab direita com o número + tab esquerda no recuo deslocado, ex. 2023-2 Português) viram `<p class="ln">` com o número numa coluna `.lnum` à esquerda e a linha sem quebra (`white-space:pre`, como na prova); `encaixaLinhas(f)` reduz a fonte dessas linhas até caberem na largura (no celular elas quebram normalmente). Alinhamento: o do arquivo (`w:jc`); parágrafo sem alinhamento definido fica **justificado** (padrão da prova UFU). Nas linhas numeradas, `justificaLinhas` justifica cada linha com ≥70% da largura que continua na seguinte (a seguinte não tem recuo maior); última linha do parágrafo, poemas e equações ficam sem justificar. Com Caneta/Marca-texto/Borracha ativos, o ponteiro do mouse vira a ferramenta, na cor escolhida (`cursorFer`). **Desenho em tablet (iPad/Safari com Apple Pencil, Android com S Pen), regras validadas pelo Prof. Jazz em 30/11:** (1) a posição/tamanho do canvas vem de `geoAlvo(box,alvo)` = `offsetWidth/offsetHeight × zoom` da folha, nunca do `getBoundingClientRect` da folha (o Safari divide o rect de elemento com CSS zoom pelo zoom e o canvas ia parar em cima dos botões); (2) a barra `.ferr` tem `z-index` acima do canvas; (3) os botões de ferramenta agem no `pointerdown` de caneta/dedo (click nativo seguinte ignorado por `__ferTap`); (4) traço usa `getCoalescedEvents`, `touchstart/touchmove` com `preventDefault` no canvas e, se o navegador cancelar o ponteiro (`pointercancel`), o traço segue pelos eventos de toque; (5) dois dedos (pinça/zoom) ou palma nunca viram traço: com 2+ toques o traço de toque em andamento é descartado (`aborta`), e depois que a caneta é usada (`FER.pen`) o dedo não desenha até recarregar; com ferramenta ativa não há zoom sobre a questão (desligar a ferramenta ou fazer o gesto fora); (6) a borracha mede a distância até os SEGMENTOS do traço mais metade da espessura (marca-texto é grosso), não só até os pontos. Teste: `_dev/ferramentas/teste_caneta.py` (Playwright + CDP: caneta, toque, pinça de dois dedos, borracha em marca-texto longo; `pen` ou `touch`). Safari não é testável aqui (sem WebKit): confirmar com aluno no iPad. Cada traço guarda a visão (`v`: tw/tn/i) e só aparece nela. Erro de texto se corrige no próprio `docx/*.json` (admin pode gravar no bucket `banco`); isso corrige também o Word. Tudo em `banco_anot` (email, questao, tracos jsonb, nota, riscadas) só do próprio aluno; o post-it aparece também no Caderno de Erros. Menu da plataforma fica no cabeçalho só aqui. |
| `/assessoria/` | Área das turmas: **Perfil de estudos**, **Cronograma Semanal** (gerador automático + edição), **Plano de Estudos** (reagendar), Dúvidas; para a equipe: Comportamento da turma, Alunos, Cadastro (liberar alunos, recursos, assessores, zerar senha), Plano da turma. |
| `/mentoria/` | Mentoria individual: o mentorado tem Início, Dashboard, Plano individual (`m_plano`), Cronograma, Encontros, Materiais próprios, Perfil, Dúvidas; o admin gerencia mentorados, cobranças, raio-x. |
| `/aulas/` | **Agenda** (aulas ao vivo da turma + planejamento do aluno, `agenda_estudos`) e **Materiais** (pastas e subpastas com capa 1080×1920; a liberação é por documento: `arquivos.turmas`, escolhida na janela "Quem vai ver" que abre ao enviar e mudável em cada arquivo; a opção "Mentoria individual" liga o mesmo arquivo (m_arquivos origem 'materiais') numa pasta para todos os mentorados com o nome da pasta das turmas; a pasta só aparece para a turma que tem documento liberado nela ou nas subpastas — `ve_pasta`). |
| `/minhasaulas/` | **Minhas Aulas**: videoaulas do YouTube com player próprio (sem marca), seções com capa 1280×720, grupos renomeáveis, links "Conteúdo da aula", estrelas, fórum "Dúvidas e comentários". |
| `/atendimentos/` | **Atendimentos** (só equipe: admin e assessores, `is_staff`): agenda de mentorias. Calendário do mês (bolinhas por responsável), linha do tempo do dia (clique num horário livre = reservar), lista dos próximos com status do aviso. Reserva: aluno opcional (busca com rolagem, `atend_alunos()` = Assessoria + mentoria individual; "Sem aluno" = **horário livre**, `email` null, tracejado na agenda, para montar a disponibilidade e atribuir o aluno depois — ao atribuir, o aluno é avisado), dia, início, fim, link, quem atende (Prof. Jazz ou assessor), observação interna; aviso de choque de horário; alterar, cancelar (avisa o aluno) ou excluir (não avisa). Encontros cadastrados direto na mentoria individual aparecem listrados, só leitura. |
| `/img/exemplo/` | Questões fictícias usadas no aluno exemplo. |

## 2. Papéis e o que cada um acessa

| Papel | Como o banco sabe | Acessa |
|---|---|---|
| Admin (Prof. Jazz) | `is_admin()` | Tudo. |
| Assessor(a) (ex.: Manu) | tabela `assessores`, `is_assessor()` | Comportamento, Alunos, Plano da turma, Dashboard dos alunos, Ver como aluno; mexe no Cronograma dos alunos. Não cadastra, não vê mensagens/denúncias nem mentoria. |
| Aluno Assessoria completa | `allowed_emails.assessoria = true` | Tudo das turmas: Sala, Banco, Caderno, Minhas Aulas, Agenda, Materiais, Perfil, Cronograma, Plano, Dashboard, Dúvidas. |
| Aluno Curso de Matemática | `allowed_emails.assessoria = false` | Sala, Banco, Caderno, Minhas Aulas, Agenda, Materiais. Recursos extras **só se liberados um a um** em `allowed_emails.recursos` (`plano`, `crono`, `dash`), pela aba Cadastro. |
| Mentorado (mentoria individual) | tabela `mentorados`, `is_mentorado()` | Todas as ferramentas (Sala, Banco, Caderno, Minhas Aulas, Agenda) + área própria da mentoria. Não vê aulas ao vivo nem pastas das turmas (tem as dele). |
| Aluno exemplo | `exemplo@preparaufu.com.br` | Conta fictícia para "Ver como aluno"; tem dados fictícios (`_dev/sql/exemplo_dados_ficticios.sql`). Fica fora das estatísticas da turma. |

Regras fixas do Prof. Jazz: toda melhoria para as turmas vale também para a mentoria individual; toda mudança precisa aparecer no "Ver como aluno"; testar se o aluno consegue **salvar** (RLS) antes de entregar.

## 3. Banco de dados (Supabase)

Funções-chave (SQL, `security definer`): `is_admin`, `is_assessor`, `is_staff` (admin ou assessor), `is_assessoria`, `is_mentorado`, `is_allowed`, `eu_email()`, `staff_ve(email)` (equipe pode ver aquele aluno), `meu_papel`, `minhas_areas`, `meus_recursos`, `tem_recurso(r)`, `minha_turma`, `nome_curto`, `admin_lista`, `m_lista`, `turma_ao_vivo`, `quem_online`, `ping`, mensagens (`enviar_msg`, `conversa`, `minhas_conversas`, `nao_lidas`, `bloqueio`, `denunciar`), Minhas Aulas (`va_ve`, `va_forum`, `va_alertas`, `va_duvidas_prof`, `va_medias`, `va_vi_respostas`), materiais (`ve_arquivo`, `ve_pasta`, `ve_turmas`, `m_ve_pasta`, `m_ve_arquivo`), `m_copiar_plano`, `uid_aluno`.

Tabelas principais:

| Tabela | Conteúdo |
|---|---|
| `allowed_emails` | alunos liberados (`nome`, `assessoria`, `recursos text[]`). |
| `assessores`, `mentorados` | equipe e mentorados (mentorados têm valor, vencimento, WhatsApp). |
| `checkup` | Perfil de estudos (`respostas jsonb`). Perguntas novas: `horas_dia` {Seg..Dom}, `rev_tempo`. Perfis antigos são migrados no formulário (`migraPerfil`). |
| `cronograma` | blocos do Cronograma Semanal (`blocos jsonb`: `{id,d,ini,fim,tipo,k,label}` em minutos). |
| `plano_itens` / `plano_feito` / `plano_remarcado` / `plano_reag_hist` | Plano da turma, assuntos estudados, reagendamentos. `plano_remarcado.semana` NULL (e `m_plano_remarcado`) = assunto **fora do plano** (cortado por incidência). |
| `incidencia` | (materia, assunto, valor) de cada assunto do plano: número = questões da UFU 2020–2026 no Banco; `n` = novo no edital 2027 (prioridade, nunca corta); `b` = base/pré-requisito (nunca corta); `p` = nunca corta (revisão, Redação, obras, língua estrangeira). Leitura para todos; edição só admin. Assunto sem linha = nunca corta. |
| `m_plano` / `m_plano_feito` / `m_plano_remarcado` | Plano individual da mentoria. |
| `sessoes` | sessões da Sala de Estudos (`segundos`, `tipo`, `materia`, `questoes`, `acertos`, `erros`, `detalhe jsonb` p/ simulado e Estudos Extras). |
| `banco_resp` | respostas do Banco de Questões (`questao`, `escolha`, `correta`). |
| `caderno_erros` | Caderno de Erros (`materia`, `assunto`, `motivo`, `fonte`, `obs`, `img`, `questao`, `gabarito` A–E, `tentativas` jsonb, `revisada`). "Resolver de novo" (dentro do cartão, `ligaResolver` em estudos; sem janela pop-up, a pedido do Prof. Jazz): refaz a questão; foto exige gabarito ao anotar; registro antigo sem gabarito pede o gabarito na 1ª revisão e guarda; acerto marca revisada; questão do Banco também grava em `banco_resp`. `img`: caminho no bucket `caderno`, `banco:q/<id>.jpg` (foto do próprio banco) ou `/img/...`. |
| `atendimentos` | mentorias marcadas pela equipe (`email` do aluno, `inicio`/`fim` timestamptz, `link`, `responsavel`, `obs` interna, `cancelado`, `visto_em`). RLS: só `is_staff()`. Aluno lê por `meus_atendimentos(p_email)` (sem `obs`; equipe pode passar o e-mail no Ver como aluno) e recebe aviso por `atend_alertas()` em presenca.js (canto inferior esquerdo, "Ver na agenda" / "Ok, vi" → `atend_visto(ids)`). Mudar horário, link, responsável ou cancelar zera `visto_em` (trigger `atend_touch`) e o aluno é avisado de novo. Trigger `atend_sync` copia para `m_encontros` (coluna `atend`) quando o aluno é mentorado — aparece em Encontros/Início da mentoria; cancelar ou excluir remove de lá. Na Agenda (`/aulas/`) aparece como evento "Mentoria" + cartão "Sua mentoria agendada" com "Clique aqui para entrar". Não entra no Cronograma Semanal. Aluno exemplo tem um atendimento fictício. SQL: `_dev/sql/atendimentos.sql`. |
| `agenda_estudos` | planejamento do aluno na Agenda (`origem` manual/crono). |
| `aulas`, `pastas`, `arquivos`, `m_pastas`, `m_arquivos`, `m_encontros`, `m_pagamentos` | Agenda/Materiais das turmas e da mentoria. `pastas.parent` e `m_pastas.parent` = subpastas. `arquivos.turmas` = para quem o documento está liberado. `m_arquivos.origem` = `'mentoria'` (arquivo no bucket `mentoria`) ou `'materiais'` (documento das turmas usado na mentoria sem cópia: mesmo `path` do bucket `materiais`; tirar da pasta ou excluir a pasta nunca apaga o arquivo; excluir o documento nas turmas mantém o arquivo se a mentoria ainda usa). |
| `va_cursos`, `va_aulas`, `va_links`, `va_feito`, `va_aval`, `va_duvidas` | Minhas Aulas. |
| `presenca`, `acessos`, `mensagens`, `bloqueios`, `denuncias` | online/estudando, acessos diários, chat entre alunos. |

Buckets de arquivos: `banco` (privado: `banco.json`, `q/*.jpg`, `docx/*`), `caderno` (privado, fotos do Caderno, pasta = e-mail do aluno), `capas`, `materiais`, `mentoria`.

**Fotos do Caderno:** câmera (`capture`) ou galeria/arquivo; ficam 2 meses — `limpaFotos()` em estudos apaga as vencidas do próprio aluno ao abrir o caderno e todas quando o admin entra (1×/dia); a questão fica, sem a imagem.

**Uso do Supabase:** `admin_uso()` alimenta o cartão "Uso do Supabase (plano Pro)" no Comportamento da turma (só admin), com aviso a partir de 70% (limites Pro: 8 GB banco, 100 GB arquivos, 100 mil usuários; egress 250 GB/mês só no painel Usage do Supabase).

**Histórico do SQL aplicado:** pasta `_dev/sql/` (cada arquivo = uma mudança). **Estado exato atual** (sempre mais confiável que os arquivos), rodar no SQL Editor do Supabase:

```sql
-- funções
select pg_get_functiondef(p.oid) from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and p.prokind='f' order by p.proname;
-- regras de acesso (RLS)
select tablename, policyname, cmd, qual, with_check from pg_policies where schemaname in ('public','storage') order by tablename, policyname;
-- colunas
select table_name, column_name, data_type from information_schema.columns where table_schema='public' order by table_name, ordinal_position;
```

### Testar permissões como um aluno (sem login)
Dentro de um `do $$ ... $$`: `perform set_config('request.jwt.claims', json_build_object('email','EMAIL','role','authenticated')::text, true); perform set_config('role','authenticated',true);` faça a consulta/insert dentro de `begin ... raise exception 'desfaz'; exception when others then ... end;` (desfaz a gravação) e volte com `set_config('role','postgres',true)`.

## 4. Menu híbrido (`/js/menu.js`)

- Lateral com abas **Estudar · Organizar · Progresso · Equipe** (Equipe só para admin/assessora; some no "Ver como aluno"). Recolhível (« / »). No celular vira gaveta (☰). No Banco de Questões o menu vai para o cabeçalho (botões com lista).
- Itens apontam para `pagina/#hash`; dentro da página o item **clica na aba que a página já tem** (`btn`), por isso cada página mantém seus botões de aba (escondidos com `.mn-esc`). Para incluir uma área nova: adicionar `I('Grupo','icone','Nome','/pasta/#hash','pasta','idDoBotao')` em `itens()`.
- Papel lido por RPC e guardado 10 min em `sessionStorage` (`bqufu-menu-<email>`).

## 5. Regras do Cronograma Semanal (gerador `gerar` / `gerar0`, em assessoria e mentoria — manter iguais)

- Ordem de prioridade: Matemática > Física > Química > Biologia > História > Geografia > Língua Portuguesa > Literatura > Filosofia > Sociologia > Língua estrangeira (`ORDP`).
- Difíceis/muito difíceis primeiro (exatas na frente), depois peso no curso.
- Matemática nunca menos vezes que Física ou Química; Biologia logo depois das exatas; Matemática e Física no mesmo dia só em último recurso; no máximo 2 exatas por dia.
- **Redação sempre 1×/semana com 1h30**, garantida logo após a 1ª rodada das exatas.
- Toda matéria pelo menos 1×; se faltar tempo, reduz repetições e avisa; se o tempo livre real (trabalho/escola/aulas) for curto, tenta blocos de 1h antes de deixar matéria de fora.
- Revisão diária seg–sáb; domingo = simulado/provas antigas. Aulas ao vivo do PREPARA (seg e qui 18h45–20h45) bloqueadas.

## 5b. Reagendar o Plano de Estudos (assessoria e mentoria — manter iguais; lógica compartilhada em `/js/incidencia.js`)

- Redistribui os atrasados marcados da próxima semana até a última, mantendo a ordem (`planejaDisc`), no máximo `MAXSEM`=5 assuntos da mesma disciplina por semana (Português separado em Português, Literatura e Redação).
- Se não couber, `cortaDisc` tira, um por vez, o assunto não estudado (atrasado ou futuro) de **menor incidência** (empate: o que vem mais tarde) até caber. Nunca corta `n`, `b`, `p`.
- O aluno vê a lista do que sai, marca "Estou ciente" e confirma; os cortados vão para a área **Fora do plano** (abaixo do plano), onde pode marcar como estudado. A equipe tem "Devolver ao plano". "Desfazer último reagendamento" e "Voltar ao plano original" devolvem tudo.
- Só se nem com cortes couber aparece a mensagem para falar com o Prof. Jazz ou a assessora.

## 5c. Visualizar e baixar com marca d'água (`/js/visor.js`, bibliotecas em `/js/vendor/`: pdf.js 3.11 e pdf-lib 1.17)

- Todo arquivo dos Materiais (turmas, mentoria) e os PDFs das videoaulas têm o olhinho (abre embaixo do arquivo, na própria página: PDF desenhado página a página em canvas, imagem em canvas) e a seta (download).
- Visualizar no site: sem marca d'água. Download: marca d'água = nome (`meu_nome()`: mentorados → allowed_emails → assessores → perfil) + e-mail de quem baixou, UMA vez em diagonal no meio da página + rodapé "Material exclusivo de …" (pedido do Prof. Jazz: marca demais atrapalha). No download: PDF carimbado com pdf-lib; imagem regravada com a marca. Outros tipos (Word, Excel, vídeo) não têm como receber marca: baixam como estão.
- Minhas Aulas: tabela `va_pdfs` (aula, nome, path no bucket `materiais`, pasta `videoaula/<aula>/`). No "Editar aula", bloco "Material em PDF". Na aula, os PDFs aparecem abertos embaixo de "Dúvidas e comentários" (até 3 abertos de início) e entram no "Conteúdo da aula". `ve_arquivo` libera esses arquivos para quem vê o curso (`va_ve`).

## 6. Publicar e testar

```bash
git clone https://github.com/Prof-Jazz/preparaufu && cd preparaufu
python3 _dev/ferramentas/versao.py .            # atualiza a versão (obrigatório antes de cada commit)
git add -A && git -c user.name=Prof-Jazz commit -m "..." && git push origin HEAD:main
```
- Não usar `-c user.email` (bloqueado pelo plugin de privacidade).
- Teste local: `python3 -m http.server 8765` na raiz + Playwright/Chrome, trocando o supabase-js pelo simulador `_dev/ferramentas/mock_supabase.js` (`window.__RPC` sobrescreve RPCs, `window.__EMAIL` define o usuário, `window.__DB` guarda as tabelas).
- SQL no Supabase: SQL Editor no navegador integrado (conta do Prof. Jazz).

## 6b. Como o Claude trabalha neste projeto (ambiente de uma conversa nova)
- **O contêiner do Claude não alcança o Supabase** (proxy bloqueia `*.supabase.co`). Tudo que é banco de dados ou Storage passa pelo **navegador integrado** do Mac do Prof. Jazz (ele autorizou usar por conta própria):
  - **SQL:** aba do SQL Editor do projeto `ygdlbhoqyqjsqoyyfizk`. Ler o estado real antes de mudar função/RLS; salvar todo SQL novo em `_dev/sql/`. Para ver um aluno: `checkup` (perfil, `respostas` jsonb), `cronograma` (blocos), `sessoes`, `banco_resp`, `allowed_emails`.
  - **Storage (bucket privado `banco`):** abrir `preparaufu.com.br/bancodequestoes/` logado como admin; a página expõe `SB` (cliente supabase). Ler: `await SB.storage.from('banco').download('antigas.json')`. Gravar arquivos gerados no contêiner: **envio cifrado** — `_dev/ferramentas/banco/ineditas/cifra.py` (ou o equivalente em `antigas/`) junta os arquivos em blocos AES-GCM de ~20 MB + `indice.json`; publicar os blocos num ramo temporário `tmp-envio` do repositório; na aba do banco, rodar o trecho JS que baixa de `raw.githubusercontent.com/Prof-Jazz/preparaufu/tmp-envio/`, decifra com a chave (WebCrypto) e faz `SB.storage.from('banco').upload(caminho, blob, {upsert:true})` (6 em paralelo, 3 tentativas, contador em `window.__ENV`). Depois esvaziar o ramo (`git push -f origin <ramo vazio>:tmp-envio`); o proxy não deixa apagar ramos. **Atenção:** publicar uma versão nova do site recarrega a aba e interrompe o envio — publique antes ou depois, nunca durante.
- **Arquivos do Mac:** pastas Mesa (Desktop) e Downloads pelas ferramentas do dispositivo (listar, `stage` para `/mnt/user-data/uploads/...`). Downloads feitos pelo navegador caem em ~/Downloads.
- **Ferramentas do banco de questões** (fora do site, guardadas em `_dev/ferramentas/banco/`):
  - `oficiais/` — `extract.py` (PDF → WordprocessingML + figuras, por questão, a partir de `segs` = arquivo, margens X0/X1 e trechos página/topo/base), `mathx.py` (mini-LaTeX → OMML e montagem manual em blocos `p/pi/alt/item/ref/cap/ctr/eq/fig/tbl/nl`), `band.py` (recorte de figura entre dois trechos de texto), `exemplo_lote_manual.py` (como as questões com fórmula foram refeitas à mão).
  - `ineditas/` — pipeline dos cadernos CAD1 AO 3 (`extrai.py` Word → fragmentos, `classifica.py` tópicos/subtópicos, `pacotes.py`, `prints.py`/`shot.py` render com o próprio qtexto, `cifra.py` envio).
  - `antigas/` — provas 2011–2013: `recorta.py` (recorte por questão com texto-base compartilhado, filetes e rodapés), `gab.py`/`junta.py` (gabarito Tipo 1 e ordem das línguas), `conv.py` (texto automático), `aplica.py` (aplica as correções em blocos dos revisores), `monta.py`, prompts dos agentes de triagem (A), auditoria cega (B), desempate de nível (C), revisão do texto (T) e auditoria final (F), `programa.md` (regras de triagem pelo programa 2027).
  - `criterios_nivel.md` (régua F/M/D) e `render.html` (página que renderiza um pacote com `qtexto.js` para conferência lado a lado).
  - Os caminhos dentro dos scripts são os do contêiner da época (`/home/claude/...`); ajuste antes de rodar.
- **Padrão de qualidade exigido pelo Prof. Jazz para questões:** toda questão no banco em TEXTO (o aluno risca, sublinha e marca), nunca só imagem; conferência lado a lado com a prova por revisores independentes; nível por dupla avaliação cega + desempate; nenhuma questão com gabarito duvidoso; identificação só "UFU 2025".

## 7. Padrões visuais do Prof. Jazz
- Etiquetas/cartões de menu sempre em grade de colunas, do mesmo tamanho e alinhados.
- Gosta de análises visuais (cartões, gráficos, painéis).
- Sem emojis em comunicações oficiais.
- Identidade: azul `#3A8CCB`, amarelo `#DDDD24`/`#F2C811`, verde `#1BAF7A`, laranja `#EB6834`, grafite; logos em `/bancodequestoes/logo/`.

## 8. Histórico resumido (nov./2026)
- 28/11: Materiais com subpastas (turmas e mentoria); liberação por documento (Assessoria / Curso de Matemática); mentoria pode "Usar documento das turmas" sem subir de novo (`_dev/sql/materiais_subpastas.sql`).
- 29/11 (noite): Banco — linhas numeradas dos textos-base (12 questões, ex. UFU 2023 Português) formatadas como na prova; varredura de todas as 1.306 questões sem texto estourando a largura. Gabarito UFU 2023-2 Q50 conferido com o definitivo oficial (Tipo 1 = D, site correto).
- 29/11: Estatísticas — respostas do Banco dadas durante uma sessão aberta da Sala de Estudos (entre `inicio` e `fim`) não somam tempo e, se a sessão é da mesma matéria, as primeiras N (N = questões informadas ao encerrar) não contam de novo; `bancoSessoes(R, S)` recebe as sessões reais (Hoje, Dashboard, mentoria, Assessoria). Na lista do dia aparecem como "na sessão".
- 29/11: Banco — banca "Inéditas": 2.317 questões inéditas dos cadernos CAD1 AO 3 (Filosofia, Sociologia, História 1, Biologia 3 e 4, Química 1/3 e 2, Física 1 e 2, Geografia 1 e 2), classificadas nos tópicos/subtópicos existentes, com gabarito e resolução comentada (História 1 só tem gabarito); questões oficiais "(UFU 20xx)" dos cadernos não entraram (já estão no banco). Texto sem alinhamento definido = justificado.
- 29/11 (tarde): Inéditas — níveis F/M/D por avaliação independente dupla de todas as questões (régua das provas UFU), com terceiro avaliador e maioria nas divergências (concordância 78–84%, nenhuma F×D); resoluções comentadas de História escritas e revisadas por revisor independente; retiradas I-FIL-01-16 (enunciado incompleto) e 23 questões do caderno de História que eram oficiais da UFU sem marcação (texto ≥88% igual ao banco); resoluções I-FIS1-02-13 e I-FIS1-04-01 reescritas; resoluções de oficiais "(UFU)" que vinham coladas à inédita anterior separadas. Total: 2.293 inéditas.
22/11 site no ar (banco + assessoria) · 23/11 Aulas e materiais, Cronograma Semanal · 24/11 Sala de Estudos, mensagens, mentoria individual, assessores · 25/11 Minhas Aulas, Agenda com cronograma, recursos por aluno do Curso, reagendar plano, Estudos Extras, regras do gerador · 26/11 Caderno de Erros, menu híbrido, Banco com resposta direta (conta como estudo), aluno exemplo com dados fictícios, auditoria de permissões, migração de perfis antigos, resolver a Minha lista no Banco · 27/11 resolver de novo no Caderno de Erros (cartões compactos, 3 por linha). · 28/11 Materiais com subpastas (ícone de pasta, sem capa story) e liberação por documento; reagendamento com corte por incidência (Fora do plano); menu Materiais volta à raiz; olhinho/download com marca d'água; PDFs das videoaulas embaixo do fórum. · 29/11 Banco: caneta, marca-texto, post-it (mural), riscar alternativas + Confirmar resposta; questões em texto (auditadas; corrigidos 2023-2_36 e 2019-2D2_23_esp).
- 30/11: Banco recebeu as provas completas 2011-2, 2012-2 e 2013-2 (`antigas.json`, 304 questões, em texto editável); 2014-2 e anos anteriores ficaram de fora por falta de prova completa com gabarito; incidência continua 2015–2026; textos da página de entrada e da mentoria dizem "2011 a 2026".
- 30/11: tablet — caneta/borracha do Banco respondem ao toque do stylus (pointerup) e o traço usa eventos coalescidos, sem rolagem durante o desenho; ferramentas do banco copiadas para `_dev/ferramentas/banco/` e seção 6b (como o Claude trabalha) no manual.
- 30/11: área **Atendimentos** (`/atendimentos/`, só Prof. Jazz e assessoria) para agendar mentorias com aviso ao aluno e entrada na Agenda; unificada com os Encontros da mentoria individual; item "Atendimentos" no menu da Equipe.
- 30/11 (tarde): tablets — Cronograma Semanal em grade (arrastar) a partir de 601 px (antes 761: tablets em pé caíam na lista sem arraste); arraste com `touchstart` bloqueado no bloco (iPad/Android não tomam o toque para rolar) e cancelamento do navegador não move o bloco; Banco: botões de ferramenta acionam no `pointerdown` de caneta/dedo e, se o Chrome cancelar o ponteiro da caneta (S Pen), o traço/borracha continua pelos eventos de toque.
- 30/11 (tarde): Atendimentos aceita horário livre sem aluno (disponibilidade da equipe) e atribuição posterior.
- 30/11: Banco (iPad/Safari): a área de desenho é posicionada por `geoAlvo()` (offsetWidth/offsetHeight × zoom), porque o Safari devolve getBoundingClientRect de elemento com CSS zoom dividido pelo zoom — a tela ficava deslocada por cima dos botões (caneta riscando fora, marca-texto sem desligar). Barra `.ferr` com z-index acima do canvas.
- 30/11: Banco: dois dedos (pinça/zoom) nunca viram traço (traço de toque descartado com 2+ toques ou pointercancel de gesto); depois que a caneta é usada, o dedo não desenha (rejeição da palma, `FER.pen`); borracha mede distância aos segmentos + metade da espessura (marca-texto grosso apaga no primeiro toque).
- 30/11: Atendimentos: filtro "Ver a agenda de" (Todos / Prof. Jazz / cada assessora, `VER`) aplicado ao calendário, dia, próximos e contadores; reserva nova já vem com quem atende = pessoa filtrada. Reserva sem aluno continua sendo o padrão (aluno opcional).
- 30/11: Atendimentos: botão "Mensagem com horários livres" (`msgLivres`/`textoLivres`): texto padrão para WhatsApp com os horários livres sem aluno daqui para frente, agrupados por dia (dia em negrito com asteriscos), respeitando o filtro "Ver a agenda de"; editável, Copiar e Abrir no WhatsApp (wa.me/?text=). Modelo: Olá! / Estou entrando em contato para agendarmos nossa assessoria individual... / Qual se adequa melhor para você? / Att., Assessoria Prepara UFU.
- 30/11: Atendimentos: a mensagem de horários livres recarrega os dados do banco antes de gerar (pega o que a outra pessoa da equipe atribuiu) e exclui horário livre que se sobrepõe a atendimento com aluno da mesma pessoa (`ocupado`); reserva nova com aluno em cima de horário livre da mesma pessoa ocupa esse horário livre (update) e apaga os livres que ficaram totalmente dentro; agenda se atualiza sozinha ao voltar para a aba e a cada 2 min (sem janela aberta).
- 30/11 (noite): Atendimentos — **realizado + registro + fichas**. Colunas `realizado_em`, `realizado_por`, `registro` (o que foi discutido; só equipe — `meus_atendimentos`/`atend_alertas` não devolvem) em `_dev/sql/atendimentos_realizado.sql`; `atend_lista` devolve também `realizado_em` e `registro` (encontro antigo: `combinados`). A página carrega o histórico inteiro. Aluno com atendimento marcado e sem check de realizado (`marcado(e)`) some da lista de quem pode ser agendado (caixa "mostrar também quem já tem atendimento marcado"); volta depois do check. Na janela do atendimento: caixa "Atendimento realizado" + "Registro do atendimento". KPI "já passaram e aguardam o check". Aba **Fichas dos alunos**: KPIs, busca, filtros (Todos / Precisam de atendimento / Com horário marcado), cartões 3 por linha (no mês, no total, último) e ficha com gráfico dos últimos 6 meses, histórico com registro editável, "Marcar como realizado" e "Agendar atendimento" (aluno já escolhido). Encontro antigo da área da mentoria conta como realizado depois que passa.
- 30/11 (noite): **Ranking da turma** para os alunos (`/estudos/#ranking`, aba `tabRank`, menu Progresso > Ranking da turma; também para a equipe e no Ver como aluno). RPC `ranking_turma(p_periodo semana|mes|geral, p_email)` (`_dev/sql/ranking.sql`, security definer, só agregados, nome = primeiro nome + inicial; exclui admin, assessores e o aluno exemplo, que só aparece para quem está vendo como ele). Seis categorias: Maratonistas (horas: sessões da Sala + tempo do Banco fora de sessão, mesma regra do estatisticas.js), Máquinas de questões (Sala + Banco sem duplicar), Sniper (taxa de acerto, mínimo 20/50/100 questões), Ofensiva (dias seguidos até hoje/ontem), Constância (dias com estudo no período), Plano em dia (plano_feito + m_plano_feito). Pódio + 4º a 10º + 'Você: Nº lugar'. Ícones: `/img/rank-<horas|questoes|acerto|ofensiva|dias|plano|trofeu>.png` (feitos pelo Prof. Jazz); sem o arquivo, usa o SVG provisório `RKIC`.
