# PREPARA UFU — Mapa da arquitetura

Retrato da plataforma em 17/12/2026, para planejar **mudanças estruturais** com segurança.
O detalhe de cada tela e de cada regra está no `_dev/MANUAL-TECNICO.md`. Aqui ficam as peças, como elas se ligam e o que quebra se uma delas mudar.

---

## 1. Visão geral em camadas

```
 Navegador do aluno / equipe
 ├─ Páginas estáticas (GitHub Pages, domínio preparaufu.com.br via CNAME)
 │    index · estudos · bancodequestoes · assessoria · mentoria · aulas
 │    minhasaulas · atendimentos · apoio
 ├─ Módulos compartilhados /js/*.js  (menu, presença, envio, estatísticas…)
 └─ Bibliotecas em /js/vendor/ (supabase-js, xlsx, jsPDF, JSZip, pdf.js, pdf-lib); só as fontes vêm do Google
          │  HTTPS (chave pública; quem protege é o RLS)
          ▼
 Supabase — projeto "banco-questoes-ufu" (ygdlbhoqyqjsqoyyfizk, us-east-2, Postgres 17)
 ├─ Auth (e-mail + senha; liberação por allowed_emails / mentorados / assessores)
 ├─ Postgres: 56 tabelas, ~113 funções (RPC), triggers, RLS em todas as tabelas
 ├─ Storage: buckets banco · materiais · caderno · capas · simulados · mentoria · apoio
 └─ Sem Edge Functions (tudo roda no navegador ou em funções SQL)
          │
 Serviços externos: YouTube (vídeos das aulas, player próprio) · Gmail SMTP (e-mails do Auth)
                    · REDIGIR (redação, fora da plataforma) · GitHub (código e publicação)
```

**Não existe servidor próprio nem etapa de build.** Cada página é um `index.html` único com HTML, CSS e JS. Publicar é fazer `git push`, e o GitHub Pages atualiza em cerca de 1 minuto. `versao.txt` + `var V` avisa e recarrega quem está com a versão velha.

---

## 2. Páginas e o que cada uma "possui"

| Página | Tamanho | Responsabilidade | Tabelas/RPC principais |
|---|---|---|---|
| `/` | 35 KB | Login, escolha de área | Auth, `email_permitido`, `acesso_desativado`, `minhas_areas` |
| `/estudos/` | 251 KB | Sala de Estudos, Meu Dashboard, Caderno de Erros, Simulados (incl. PREPARA UFU), Ranking/Troféus, mensagens, Ver como aluno, Dashboard dos alunos | `sessoes`, `caderno_erros`, `banco_resp`, `simulados`, `sp_*`, `trofeus*`, `mensagens`, `ranking_turma` |
| `/bancodequestoes/` | 180 KB | Banco de Questões (todas as bancas), listas, PDF/Word, anotações, Análise de Incidência, erros reportados | bucket `banco` (JSONs + imagens), `banco_resp`, `banco_anot`, `banco_erros` |
| `/assessoria/` | 216 KB | Turmas: Perfil, Cronograma (gerador), Plano de Estudos, Comportamento da turma, Cadastro | `checkup`, `cronograma`, `plano_*`, `incidencia`, `allowed_emails`, `assessores` |
| `/mentoria/` | 289 KB | Mentoria individual (plano, cronograma, encontros, materiais, cobranças) | `mentorados`, `m_*`, `checkup`, `cronograma` |
| `/aulas/` | 85 KB | Agenda e Materiais | `aulas`, `agenda_estudos`, `pastas`, `arquivos`, bucket `materiais`/`capas` |
| `/minhasaulas/` | 87 KB | Videoaulas (YouTube), dúvidas/fórum | `va_*` |
| `/atendimentos/` | 88 KB | Agenda de mentorias da equipe | `atendimentos`, `atend_limites`, `livres_envios` |
| `/apoio/` | 43 KB | Salinha de Apoio (chat de dúvidas) | `apoio_*` |

**Atenção:** a lógica do gerador de Cronograma e do reagendamento existe **duplicada** em `assessoria` e `mentoria` (regra: manter iguais). Qualquer mudança estrutural nela tem de ser feita nas duas.

### Módulos compartilhados (`/js/`)
| Arquivo | Papel | Quem depende |
|---|---|---|
| `menu.js` | Menu híbrido, itens por papel | todas as páginas |
| `presenca.js` | online/estudando, avisos (mensagens, dúvidas, atendimentos, erros do banco) | todas as páginas logadas |
| `envio.js` | Barra de progresso de upload (XHR) e `msgCor` | todas as páginas com supabase |
| `estatisticas.js` | converte `banco_resp` em "sessões" para dashboards | estudos, assessoria, mentoria |
| `gamificacao.js`, `barras.js` | troféus/conquistas, gráficos | estudos, assessoria, mentoria |
| `incidencia.js` | corte por incidência no Plano | assessoria, mentoria |
| `qtexto.js`, `taxonomia.js`, `miniaturas.js` | questão em texto (OMML→HTML), árvore de assuntos, capas | banco, estudos, aulas |
| `visor.js` + `vendor/` (pdf.js, pdf-lib) | visualizar/baixar PDF com marca d'água | aulas, mentoria |

**Bibliotecas dentro do site (desde 17/12/2026):** `js/vendor/supabase-2.45.4.min.js`, `xlsx-0.18.5.full.min.js`, `jspdf-2.5.1.umd.min.js`, `jszip-3.10.1.min.js` (copiadas dos pacotes npm oficiais, mesmos arquivos que a CDN servia), além de pdf.js e pdf-lib. A plataforma não depende mais de CDN externa; só as fontes (Google Fonts) vêm de fora, e se falharem o texto aparece na fonte do sistema. Para atualizar uma biblioteca: baixar a nova versão do npm, salvar com a versão no nome e trocar o caminho nas páginas (testar `envio.js` se for o supabase-js).

---

## 3. Banco de dados por domínio

| Domínio | Tabelas | Observações |
|---|---|---|
| Identidade e papéis | `allowed_emails`, `assessores`, `mentorados`, `avatares`, `aluno_contato` | Papéis definidos só por funções: `is_admin`, `is_assessor`, `is_staff`, `is_assessoria`, `is_mentorado`, `is_allowed`, `eu_email`, `staff_ve`, `tem_recurso` |
| Estudo (núcleo das estatísticas) | `sessoes`, `banco_resp`, `simulados`, `sp_envios`, `caderno_erros`, `banco_anot` | **Tudo que vira número nos dashboards sai daqui.** `banco_anot` é a maior tabela (18 MB: traços de caneta) |
| Planejamento | `checkup`, `cronograma`, `plano_itens`, `plano_feito`, `plano_remarcado`, `plano_reag_hist`, `incidencia`, `agenda_estudos`, `m_plano*` | |
| Gamificação | `trofeus`, `trofeus_aluno`, `gam_eventos`, `gam_config` | Triggers `gam_trg` em várias tabelas de estudo |
| Simulados PREPARA UFU | `sp_simulados`, `sp_gabaritos`, `sp_envios` + bucket `simulados` | Correção no banco (`sp_enviar`); aluno nunca grava direto |
| Conteúdo | `aulas`, `pastas`, `arquivos`, `va_*`, `m_pastas`, `m_arquivos`, `vestibulares` | Questões do Banco **não estão em tabela**: são JSONs no bucket `banco` |
| Atendimentos | `atendimentos`, `atend_limites`, `livres_envios`, `m_encontros` | Triggers `atend_touch`, `atend_sync`, `atend_limite_chk` |
| Comunicação | `mensagens`, `bloqueios`, `denuncias`, `apoio_*`, `banco_erros`, `va_duvidas`, `envios` | |
| Telemetria | `presenca`, `acessos` | |
| Financeiro | `m_pagamentos` | |

### Fluxo de dados que alimenta os painéis
```
Sala de Estudos ─┐
Simulados ───────┼─► sessoes ───────────────┐
Simulados PREPARA ┘   (sp_enviar grava aqui) │
Banco de Questões ──► banco_resp ─► estatisticas.js (bancoSessoes)
                                             ▼
             Meu Dashboard · Dashboard dos alunos · Comportamento da turma
             ranking_turma · troféus (gam_trg → gam_eventos → trofeus_aluno)
Banco (erro) ──► caderno_erros ──► Caderno de Erros (resolver de novo → banco_resp)
```
Mudar a estrutura de `sessoes` ou `banco_resp` afeta **todos** os painéis, o ranking, os troféus e o Comportamento da turma ao mesmo tempo. É a mudança mais arriscada da plataforma.

### Storage
| Bucket | Arquivos | Tamanho | Conteúdo |
|---|---|---|---|
| `banco` | 9 192 | 1,65 GB | JSONs das bancas, pacotes `docx/*.json`, imagens `q/*.jpg` |
| `materiais` | 34 | 605 MB | PDFs e documentos das turmas |
| `caderno` | 431 | 54 MB | Fotos do Caderno de Erros (apagadas após 2 meses) |
| `capas` | 36 | 3,7 MB | Capas de pastas/seções |
| `simulados` | 2 | 3,8 MB | Prova e resolução dos Simulados PREPARA UFU |
| `mentoria`, `apoio` | 0 | — | |

---

## 4. Plano contratado × uso (17/12/2026)

Organização **Prof-Jazz's Org**, plano **Pro** (US$ 25/mês, inclui crédito de computação de uma instância Micro).

| Recurso | Incluído no Pro | Uso atual | Folga |
|---|---|---|---|
| Banco de dados (disco) | 8 GB por projeto | 56 MB | ~0,7% |
| Arquivos (Storage) | 100 GB | ~2,3 GB | ~2,3% |
| Usuários ativos/mês | 100 000 | 76 contas | sobra muito |
| Egress (tráfego de saída) | 250 GB/mês (+250 GB em cache) | ver painel Usage | é o item a vigiar |
| Edge Functions | 2 milhões de chamadas | não usa | — |

O limite de gasto (*spend cap*) do Pro vem ligado por padrão: passar do egress não gera cobrança extra, mas o serviço pode ficar limitado. O cartão "Uso do Supabase" (Comportamento da turma, só admin, `admin_uso()`) avisa a partir de 70% do banco e do storage.

**O que pode pesar no futuro:**
1. **Egress.** Cada aluno que abre o Banco baixa JSONs e imagens do bucket `banco`. PDFs grandes em `materiais` baixados por turma inteira também contam. Os vídeos não pesam porque ficam no YouTube. Se a turma crescer muito, a saída é servir os JSONs estáticos do Banco pelo próprio GitHub Pages ou por CDN.
2. **Computação Micro (1 GB de RAM).** Com picos de muitos alunos ao mesmo tempo (dia de simulado), funções pesadas como `ranking_turma` e `sp_painel` são as primeiras a sentir. Se ficar lento, sobe-se a instância para Small no painel, com custo extra.
3. `banco_anot` cresce com os traços de caneta; está pequeno, mas é a tabela que mais cresce.

---

## 5. Pontos de atenção para mudanças estruturais

1. **RLS é a única proteção.** A chave no HTML é pública. Toda tabela nova precisa de RLS e de teste "aluno consegue salvar o que é dele / não vê o dos outros".
2. **Funções de papel são o contrato.** Trocar como se define "aluno da Assessoria", "mentorado" etc. exige revisar `is_*`, `email_permitido`, `minhas_areas`, `meus_recursos` e as políticas que as usam.
3. **Duplicação assessoria × mentoria.** Gerador, reagendamento e dashboards existem nas duas páginas.
4. **Páginas muito grandes** (mentoria 289 KB, estudos 251 KB): funcionam, mas uma separação em módulos `/js/` seria o primeiro passo de qualquer refatoração.
5. **E-mail como chave.** Muitas tabelas ligam o aluno pelo e-mail, não pelo id do Auth. Trocar o e-mail de um aluno exige atualizar todas essas tabelas.
6. **Questões fora do banco relacional.** O Banco de Questões vive em JSONs no Storage. É barato e rápido, mas não dá para consultar por SQL; estatísticas por questão usam `banco_resp` + o JSON.
7. **Sem backup do código fora do GitHub** e backups diários do banco com 7 dias de retenção (Pro). Para mudança grande, exportar o banco antes (`pg_dump` pelo painel ou SQL).
8. **Supabase-js fixado em 2.45.4** (arquivo em `js/vendor/`). Trocar de versão exige testar `envio.js`, que mexe no protótipo do StorageClient.

### Roteiro para uma mudança estrutural
1. Ler este mapa e o manual; levantar o estado real com as consultas da seção 3 do manual.
2. Listar as páginas e funções afetadas usando as tabelas acima.
3. Escrever o SQL em `_dev/sql/`, testar com `set_config('request.jwt.claims', …)` dentro de transação desfeita.
4. Testar as telas com o mock (`_dev/ferramentas/mock_supabase.js`) nos perfis: Assessoria, Curso de Matemática, mentorado, assessora, admin e Ver como aluno.
5. Publicar e conferir ao vivo; atualizar o manual e este mapa.
