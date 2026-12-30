# PREPARA UFU — Mapa da arquitetura

Retrato da plataforma em **24/12/2026** (o anterior era de 17/12). Serve para entender o site inteiro em uma leitura e planejar mudanças com segurança.

| Documento | Para quê |
|---|---|
| `ARQUITETURA.md` (este) | as peças, como se ligam e o que quebra se uma mudar |
| `MAPA-CODIGO.md` | gerado do código: o que cada página usa (tabelas, funções do banco, buckets, telas) e o índice inverso. Atualizar: `python3 _dev/ferramentas/mapa.py .` |
| `MANUAL-TECNICO.md` | detalhe de cada tela e regra, como publicar e testar, histórico |
| `sql/` | cada mudança já aplicada no banco |

---

## 1. Visão geral

```
 Navegador do aluno / equipe
 ├─ 9 páginas estáticas (GitHub Pages, domínio preparaufu.com.br via CNAME)
 │    /  estudos  bancodequestoes  assessoria  mentoria  aulas  minhasaulas  atendimentos  apoio
 ├─ 12 módulos compartilhados em /js/
 └─ Bibliotecas em /js/vendor/ (supabase-js, xlsx, jsPDF, JSZip, pdf.js, pdf-lib); só as fontes vêm do Google
          │  HTTPS com a chave pública (quem protege é o RLS)
          ▼
 Supabase — projeto "banco-questoes-ufu" (ygdlbhoqyqjsqoyyfizk, us-east-2, Postgres 17)
 ├─ Auth: e-mail + senha; só cria conta quem está liberado (gatilho bloqueia_cadastro)
 ├─ Postgres: 56 tabelas, 115 funções, 134 regras de acesso, 17 gatilhos; RLS em TODAS as tabelas
 ├─ Storage: banco · materiais · caderno · capas · simulados · mentoria · apoio (só `capas` é público)
 └─ Sem Edge Functions, sem Realtime e sem cron: "ao vivo" é consulta periódica do navegador
          │
 Fora da plataforma: YouTube (videoaulas) · Google Meet (aulas ao vivo; só o link, em aulas.link)
                     · Gmail SMTP (e-mails do Auth) · REDIGIR (redação) · GitHub (código e publicação)
```

**Não há servidor próprio nem build.** Cada página é um `index.html` único (HTML + CSS + JS). Publicar é `git push` na `main`; o GitHub Pages atualiza em ~1 minuto. `versao.txt` + `var V` avisa quem está com a versão velha.

---

## 2. Quem é quem (papéis)

| Papel | Como o banco sabe | O que tem |
|---|---|---|
| Professor (admin) | `is_admin()` | tudo |
| Assessora | tabela `assessores` · `is_assessor()` / `is_staff()` | acompanha alunos, mexe no cronograma, Atendimentos; não cadastra nem vê mensagens, denúncias ou a mentoria |
| Aluno da Assessoria | `allowed_emails.assessoria = true` | todas as ferramentas das turmas |
| Aluno do Curso de Matemática | `allowed_emails.assessoria = false` | Sala, Salinha, Banco, Minhas Aulas, Materiais, Agenda, Caderno, Simulados PREPARA UFU; Plano, Cronograma e Dashboard só se liberados (`recursos`: `plano`, `crono`, `dash`) |
| Assessoria individual (mentorado) | tabela `mentorados` · `is_mentorado()`; `desativado_em` tira o acesso e guarda o histórico | todas as ferramentas + área própria em `/mentoria/` |
| Aluno exemplo | conta fictícia | usado no "Ver como aluno"; fora das estatísticas |

### Menu (`js/menu.js`)
- **Estudar:** Sala de Estudos · Salinha de Apoio · Caderno de Erros · Simulados · Banco de Questões · Minhas Aulas · Materiais
- **Organizar:** Cronograma Semanal · Plano de Estudos · Agenda · Perfil de estudos · Dúvidas (na individual, também Início e Encontros)
- **Progresso:** Meu Dashboard · Caderno de Erros · Minhas Conquistas · Ranking da turma
- **Equipe:** Comportamento da turma · Alunos · Dashboard dos alunos · Simulados PREPARA UFU · Plano da turma · Cadastro* · Atendimentos · Ver como aluno · Denúncias* · Assessoria individual* (*só o professor)
- No Banco de Questões o menu fica no cabeçalho; nas outras páginas, na lateral.

---

## 3. Páginas

| Página | KB | Responsabilidade | Dados principais |
|---|---|---|---|
| `/` | 34 | Login, primeiro acesso, escolha de área e avatar | Auth, `email_permitido`, `minhas_areas` |
| `/estudos/` | 271 | Sala de Estudos, Dashboard, Caderno de Erros, Simulados (os do aluno e os PREPARA UFU), Ranking, Conquistas, mensagens, Ver como aluno | `sessoes`, `caderno_erros`, `simulados`, `sp_*`, `ranking_turma` |
| `/bancodequestoes/` | 198 | Banco (10 bancas + inéditas), responder, anotar, listas em PDF/Word, **raio-x (Análise de Incidência)**, erros reportados | bucket `banco`, `banco_resp`, `banco_anot`, `banco_erros` |
| `/assessoria/` | 210 | Turmas: Perfil, Cronograma (gerador), Plano, Comportamento da turma, Alunos, Cadastro | `checkup`, `cronograma`, `plano_*`, `incidencia`, `allowed_emails` |
| `/mentoria/` | 281 | Assessoria individual: as mesmas ferramentas + encontros, materiais, cobranças, raio-x do aluno | `mentorados`, `m_*`, `checkup`, `cronograma` |
| `/aulas/` | 82 | Agenda (aulas ao vivo + planejamento do aluno) e Materiais | `aulas_lista()`, `aulas`, `agenda_estudos`, `pastas`, `arquivos` |
| `/minhasaulas/` | 85 | Videoaulas do YouTube, material da aula, avaliação e dúvidas | `va_*` |
| `/atendimentos/` | 86 | Agenda de atendimentos da equipe | `atendimentos`, `atend_limites`, `livres_envios` |
| `/apoio/` | 42 | Salinha de Apoio (chat de dúvidas, com foto e áudio) | `apoio_*` |

### Módulos (`/js/`)
| Arquivo | Papel |
|---|---|
| `menu.js` | menu por papel, em todas as páginas menos `/` |
| `presenca.js` | online/estudando e avisos (mensagens, dúvidas, atendimentos, erros, material novo) |
| `gamificacao.js` | avatar, troféus e avisos de conquista |
| `envio.js` | barra de progresso de envio e cor das mensagens |
| `estatisticas.js` | transforma `banco_resp` em "sessões" para os painéis |
| `barras.js` | rótulo das barras dos gráficos (sai para fora quando a barra é curta) |
| `incidencia.js` | etiquetas e cortes por incidência no Plano (tabela `incidencia`, UFU 2020–2026; **não** é o raio-x do Banco) |
| `qtexto.js` · `taxonomia.js` | questão em texto editável · árvore disciplina > tópico > subtópico |
| `miniaturas.js` · `visor.js` | capa de documento · ver e baixar com marca d'água |
| `impressao.js` | impressão em modo claro, sem menu e sem cabeçalho/rodapé do navegador |

---

## 4. Banco de dados por domínio

| Domínio | Tabelas | Observação |
|---|---|---|
| Identidade | `allowed_emails`, `assessores`, `mentorados`, `avatares`, `aluno_contato` | papéis só por função: `is_*`, `staff_ve`, `tem_recurso`, `eu_email` |
| Estudo (núcleo dos números) | `sessoes`, `banco_resp`, `simulados`, `sp_envios`, `caderno_erros`, `banco_anot` | `banco_anot` (traços de caneta) é a maior: 21 MB |
| Planejamento | `checkup`, `cronograma`, `plano_itens`, `plano_feito`, `plano_remarcado`, `plano_reag_hist`, `incidencia`, `agenda_estudos`, `m_plano`, `m_plano_feito`, `m_plano_remarcado` | `semana` nula em `*_remarcado` = assunto retirado do plano |
| Gamificação | `trofeus`, `trofeus_aluno`, `gam_eventos`, `gam_config` | calculada no banco (`trofeus_calc`) por gatilhos `gam_trg` em 12 tabelas |
| Simulados PREPARA UFU | `sp_simulados`, `sp_gabaritos`, `sp_envios`, `sp_redacoes` (nota da redação; nota global em `sp_global`) | o gabarito nunca vai ao navegador do aluno; correção em `sp_enviar` |
| Conteúdo | `aulas`, `pastas`, `arquivos`, `m_pastas`, `m_arquivos`, `va_cursos`, `va_aulas`, `va_links`, `va_pdfs`, `va_feito`, `va_aval`, `vestibulares` | as questões do Banco **não** ficam em tabela |
| Atendimentos | `atendimentos`, `atend_limites`, `livres_envios`, `m_encontros` | gatilho `atend_sync` mantém atendimentos e encontros iguais |
| Comunicação | `mensagens`, `bloqueios`, `denuncias`, `apoio_posts`, `apoio_lidas`, `apoio_arquivos`, `banco_erros`, `va_duvidas` | mensagem entre alunos é privada; só denúncia chega ao professor |
| Uso e financeiro | `presenca`, `acessos`, `m_pagamentos` | |
| De fora do site | `envios` | página independente de envio de material (outro repositório) |

### Como os números chegam aos painéis
```
Sala de Estudos ───► sessoes ─────────────────────┐
Simulados ─────────► simulados (+ sessoes)        │
Simulados PREPARA ─► sp_enviar → sp_envios + simulados + sessoes
Banco de Questões ─► banco_resp ─► estatisticas.js│
                                                  ▼
   Meu Dashboard · Dashboard dos alunos · Comportamento da turma · Ranking · Troféus
Erro no Banco ─────► caderno_erros ─► Caderno de Erros
```
Mudar `sessoes` ou `banco_resp` mexe em todos os painéis, no ranking e nos troféus ao mesmo tempo: é a mudança mais arriscada.

### Regras de acesso (padrão)
- **Do aluno:** lê e grava só onde `email = eu_email()`; a equipe lê por `staff_ve(email)`.
- **Conteúdo:** lê se liberado para a turma (`ve_turmas`, `ve_pasta`, `ve_arquivo`, `m_ve_pasta`, `va_ve`); só o professor grava.
- **Aulas ao vivo:** o aluno não lê a tabela `aulas`; só `aulas_lista()` (link do Meet travado até 1 h antes).
- **Sem escrita direta:** `trofeus_aluno`, `sp_envios`, `mensagens`, `presenca`, `apoio_posts` passam por função `security definer`.
- Tabela nova: criar RLS e testar "o aluno salva o que é dele" e "não vê o dos outros".

### Arquivos (Storage)
| Bucket | Arquivos | Tamanho | Conteúdo |
|---|---|---|---|
| `banco` | 12 772 | 2,2 GB | JSONs das bancas, `modelo.json` (Word), `docx/` (questões em texto), `q/` (imagens) |
| `materiais` | 50 | 646 MB | documentos das turmas e das videoaulas (`videoaula/<aula>/`) |
| `caderno` | 481 | 59 MB | fotos do Caderno de Erros (apagadas após 2 meses) |
| `capas` | 53 | 7 MB | capas (público) |
| `simulados` | 2 | 4 MB | prova e resolução; liberadas pela data (`sp_pode_baixar`) |
| `mentoria`, `apoio` | 0 | — | |

---

## 5. Banco de Questões

JSONs no bucket `banco`, carregados juntos ao abrir a página (`iniciar()`); cada questão: `i` id, `d` disciplina, `t` tópico, `s` subtópico, `a` ano, `p` prova, `n` nível (F/M/D), `g` gabarito, `bc` banca, `b` pacote de texto, `na` nº de alternativas.

| Arquivo | `bc` | Banca | Questões | Anos |
|---|---|---|---|---|
| `enem.json` | E · X · D | ENEM regular · reaplicação · digital | 1 654 · 1 477 · 184 | 2018–2026 · 2018–2025 · 2020 |
| `banco.json` + `antigas.json` + `canceladas.json` | U | UFU | 1 697 | 2011–2013 e 2015–2026 (falta 2014) |
| `unesp.json` | P | UNESP | 990 | 2020–2027 |
| `famerp.json` · `famema.json` | R · M | FAMERP · FAMEMA | 640 · 320 | 2020–2027 |
| `fuvest.json` | F | FUVEST | 613 | 2021–2027 |
| `unicamp.json` | C | UNICAMP | 594 | 2020–2027 |
| `ita.json` | T | ITA | 458 | 2020–2027 |
| `uerj.json` | J | UERJ | 394 | 2020–2024 |
| `ufmgseriado.json` | G | UFMG Seriado | 96 | 2026 |
| `ineditas.json` | I | Inéditas modelo UFU (fora do raio-x) | 2 999 | — |

**Raio-x (Análise de Incidência)** — `analysis()` monta os dados; `renderI()` (tela) e `analysisPdf()` (PDF) leem os mesmos.
- Sem banca marcada: só os quatro indicadores com "—". Com banca: todas as questões e todos os anos dela.
- Banca inteira: indicadores · nível de dificuldade (rosca, ano a ano, mais difícil e mais fácil) · um cartão por disciplina com os tópicos.
- Uma disciplina: tópicos · nível · um cartão por tópico com os subtópicos. Ícones em `ICOD`, cores em `CORD`.

**Banca nova:** JSON no bucket, `iniciar()`, `BANCAS`, `INCB_NOME`, taxonomia, e a letra no Caderno de Erros.

---

## 6. O que sai da plataforma: baixar × imprimir

| O quê | Como sai |
|---|---|
| Materiais, PDFs das videoaulas, prova e resolução | download com marca d'água (`visor.js`; o professor baixa sem) |
| Raio-x em PDF | logo no cabeçalho + marca d'água |
| Lista de exercícios em PDF ou Word | **só a logo no cabeçalho, sem marca d'água** (decisão do Jazz, 24/12) |
| Imprimir raio-x, resultado de simulado, correção, plano da semana, cronograma | modo claro (`impressao.js`), sem menu nem cabeçalho/rodapé |

---

## 7. Calendário das aulas (tabela `aulas`)

- Jan–mar/2027: Matemática às **segundas, quartas e quintas**, 19h–20h30, um capítulo da apostila por aula (caps. 5 a 37, 04/01 a 25/03), um link de Meet por aula. Sem aula em 03/02 e no Carnaval (08 a 10/02). 29/03 a 01/04: só revisão. Prova: 04/04. SQL em `sql/agenda_matematica_2027.sql`.
- **Link do Meet:** o aluno só recebe de **1 hora antes** do início até 1 hora depois do fim. A trava é no banco: a tabela `aulas` só é lida pela equipe; o aluno recebe tudo por `aulas_lista()` (página `/aulas/`), que devolve `link` nulo e `tem_link` fora do horário (`aula_link_aberto`). A página aberta busca de novo sozinha quando chega a hora. Tela nova que mostre aula: usar `aulas_lista()`, nunca devolver o link direto. SQL em `sql/aulas_link_1h.sql`.
- **Dias da aula no Cronograma Semanal** (`assessoria`): constante `DAULA` (`Seg`, `Qua`, `Qui`), 19h–20h30, lida por `aulaNoDia(p,d)`. **Quarta é exceção:** aluno com compromisso fixo ou bloco de estudo já salvo nesse horário fica como está, sem a aula na grade e sem aviso (decisão do Jazz, 24/12). Segunda e quinta reorganizam sozinhas o que bater com a aula (`DAULA_REORG`). Na assessoria individual não há aula ao vivo (`TURMA_AULAS=false`) e a quarta fica livre.

---

## 8. Plano contratado × uso

Supabase **Pro**. Banco 65 MB de 8 GB; arquivos ~2,9 GB de 100 GB; 79 contas de 100 mil. O item a vigiar é o **tráfego de saída** (250 GB/mês, no painel Usage): cada abertura do Banco baixa ~16 MB de JSON (menos com cache e compressão), além de imagens e PDFs. O cartão "Uso do Supabase" (Comportamento da turma, só o professor) avisa a partir de 70% de banco e arquivos. Vídeo não pesa: fica no YouTube.

---

## 9. Pontos de atenção

1. **RLS é a única proteção.** A chave no HTML é pública.
2. **O repositório é público:** nunca pôr senha, dado de aluno ou gabarito de simulado aberto aqui.
3. **Duplicação assessoria × mentoria:** gerador, reagendamento e plano existem nas duas páginas; mudar sempre as duas.
4. **E-mail é a chave** de quase tudo: trocar o e-mail de um aluno exige atualizar todas as tabelas dele.
5. **Funções de papel são o contrato:** mudar `is_*`, `email_permitido`, `minhas_areas` ou `meus_recursos` mexe em todas as regras.
6. **Páginas grandes** (`mentoria`, `estudos`): numa refatoração, começar separando em módulos.
7. **Backup:** código no GitHub; banco com cópia diária do Supabase (7 dias). Exportar antes de mudança grande.
8. **supabase-js fixo em 2.45.4:** trocar exige testar `envio.js`.
9. **Mais de uma conversa do Claude mexe no repositório:** sempre `git fetch` e conferir antes do `push`.

### Roteiro para mudança estrutural
1. Ler este mapa, o `MAPA-CODIGO.md` (quem usa a tabela/função) e a seção do manual.
2. Conferir o estado real no banco (consultas na seção 3 do manual).
3. SQL em `_dev/sql/`, testado com o e-mail de um aluno simulado e desfeito.
4. Testar as telas com o simulador nos perfis: Assessoria, Curso de Matemática, individual, assessora, professor e Ver como aluno.
5. Publicar, conferir ao vivo, atualizar o manual, este mapa e rodar `mapa.py`.
