# Mapa do código (gerado)

Não editar à mão: `python3 _dev/ferramentas/mapa.py .`. A explicação das peças está em `ARQUITETURA.md`.

## Páginas

### `/` · 34 KB
- **Módulos:** `envio.js`, `gamificacao.js`, `presenca.js`, `vendor/supabase-2.45.4.min.js`
- **Funções do banco (RPC):** `acesso_desativado`, `email_permitido`, `email_tem_senha`, `is_allowed`, `minhas_areas`
- **Guardado no navegador:** `bqufu-area`, `bqufu-aviso-fechado-`, `bqufu-mentoria-ver`, `bqufu-sig-v2`, `bqufu-volta`

### `/apoio/` · 42 KB
- **Módulos:** `envio.js`, `gamificacao.js`, `menu.js`, `presenca.js`, `vendor/supabase-2.45.4.min.js`
- **Funções do banco (RPC):** `apoio_apagar`, `apoio_arquivar`, `apoio_chat`, `apoio_dias`, `apoio_editar`, `apoio_expiradas`, `apoio_li`, `apoio_online`, `apoio_postar`, `meu_papel`, `minhas_areas`
- **Buckets:** `apoio`
- **Telas e geradores (funções):** `abreDia`, `desenhaArq`, `desenhaBase`, `desenhaDia`, `desenhaMsgs`
- **Guardado no navegador:** `bqufu-aviso-fechado-`, `bqufu-exemplo`, `bqufu-menu-mini-`, `bqufu-mnpre`, `bqufu-tema-v2`, `bqufu-volta`

### `/assessoria/` · 210 KB
- **Módulos:** `barras.js`, `envio.js`, `estatisticas.js`, `gamificacao.js`, `impressao.js`, `incidencia.js`, `menu.js`, `presenca.js`, `vendor/supabase-2.45.4.min.js`
- **Tabelas:** `acessos`, `agenda_estudos`, `allowed_emails`, `assessores`, `banco_resp`, `checkup`, `cronograma`, `plano_feito`, `plano_itens`, `plano_reag_hist`, `plano_remarcado`, `sessoes`, `trofeus`, `vestibulares`
- **Funções do banco (RPC):** `admin_assessores`, `admin_lista`, `admin_uso`, `admin_zerar_senha`, `conversa`, `email_permitido`, `enviar_msg`, `is_assessoria`, `meu_papel`, `meus_recursos`, `trofeus_turma`, `turma_ao_vivo`, `uid_aluno`
- **Telas e geradores (funções):** `desenhaPlano`, `gerar`, `gerar0`, `imprimir`, `telaCad`, `telaCrono`, `telaFaq`, `telaForm`, `telaGeral`, `telaPlano`, `telaResp`
- **Guardado no navegador:** `bqufu-aviso-fechado-`, `bqufu-exemplo`, `bqufu-foco`, `bqufu-menu-mini-`, `bqufu-mnpre`, `bqufu-sig-v2`, `bqufu-tema-v2`, `bqufu-ver`, `bqufu-volta`

### `/atendimentos/` · 86 KB
- **Módulos:** `envio.js`, `menu.js`, `presenca.js`, `vendor/supabase-2.45.4.min.js`
- **Tabelas:** `aluno_contato`, `assessores`, `atend_limites`, `atendimentos`, `livres_envios`
- **Funções do banco (RPC):** `atend_alunos`, `atend_lista`, `is_staff`
- **Telas e geradores (funções):** `desenhaFichaEnv`
- **Guardado no navegador:** `bqufu-aviso-fechado-`, `bqufu-menu-mini-`, `bqufu-mnpre`, `bqufu-sig-v2`, `bqufu-tema-v2`, `bqufu-volta`

### `/aulas/` · 84 KB
- **Módulos:** `envio.js`, `impressao.js`, `menu.js`, `miniaturas.js`, `presenca.js`, `vendor/supabase-2.45.4.min.js`, `visor.js`
- **Tabelas:** `agenda_estudos`, `arquivos`, `aulas`, `checkup`, `cronograma`, `gam_eventos`, `m_arquivos`, `m_pastas`, `m_plano`, `m_plano_remarcado`, `pastas`, `plano_itens`, `plano_remarcado`
- **Funções do banco (RPC):** `aulas_lista`, `email_permitido`, `is_allowed`, `meus_atendimentos`, `minhas_areas`
- **Buckets:** `capas`, `materiais`
- **Telas e geradores (funções):** `abreDia`, `abrePasta`, `desenhaAgenda`, `desenhaPastas`, `telaAgenda`, `telaMat`
- **Guardado no navegador:** `bqufu-aviso-fechado-`, `bqufu-exemplo`, `bqufu-mentoria-puro`, `bqufu-mentoria-ver`, `bqufu-menu-mini-`, `bqufu-mnpre`, `bqufu-sig-v2`, `bqufu-tema-v2`, `bqufu-ver`, `bqufu-volta`

### `/bancodequestoes/` · 209 KB
- **Módulos:** `barras.js`, `envio.js`, `filtros.js`, `impressao.js`, `menu.js`, `presenca.js`, `qtexto.js`, `vendor/jspdf-2.5.1.umd.min.js`, `vendor/jszip-3.10.1.min.js`, `vendor/supabase-2.45.4.min.js`, `visor.js`
- **Tabelas:** `allowed_emails`, `banco_anot`, `banco_erros`, `banco_resp`, `caderno_erros`, `simulados`, `vestibulares`
- **Funções do banco (RPC):** `admin_lista`, `admin_zerar_senha`, `banco_erros_vi`, `email_permitido`, `is_allowed`, `meu_nome`
- **Buckets:** `banco`
- **Telas e geradores (funções):** `analysis`, `analysisPdf`, `desenhaAnot`, `desenhaResol`, `makeDocx`, `makePdf`, `renderCart`, `renderI`, `renderQ`, `telaDiscs`, `telaErros`, `telaMural`
- **Guardado no navegador:** `bqufu-aviso-fechado-`, `bqufu-exemplo`, `bqufu-menu-mini-`, `bqufu-mnpre`, `bqufu-pcor`, `bqufu-sig-v2`, `bqufu-tema-v2`, `bqufu-volta`

### `/estudos/` · 278 KB
- **Módulos:** `envio.js`, `estatisticas.js`, `gamificacao.js`, `impressao.js`, `menu.js`, `presenca.js`, `vendor/supabase-2.45.4.min.js`, `visor.js`
- **Tabelas:** `agenda_estudos`, `banco_anot`, `banco_resp`, `caderno_erros`, `checkup`, `m_plano`, `m_plano_feito`, `m_plano_remarcado`, `plano_feito`, `plano_itens`, `plano_remarcado`, `sessoes`, `simulados`, `sp_envios`, `sp_gabaritos`, `sp_simulados`, `vestibulares`
- **Funções do banco (RPC):** `admin_denuncias`, `admin_lista`, `admin_resolver`, `bloqueio`, `conversa`, `denunciar`, `enviar_msg`, `is_allowed`, `is_assessoria`, `m_lista`, `meu_estado`, `meu_papel`, `meus_recursos`, `minhas_areas`, `minhas_conversas`, `nao_lidas`, `quem_online`, `ranking_turma`, `set_oculto`, `sp_apagar_envio`, `sp_correcao`, `sp_enviar`, `sp_lista`, `sp_painel`, `sp_red_salvar`, `sp_resultados`
- **Buckets:** `caderno`, `simulados`
- **Telas e geradores (funções):** `abreCaixa`, `abreChat`, `abreDoHash`, `desenhaHoje`, `desenhaRelogio`, `desenhaSala`, `desenhaVivo`, `telaAlunos`, `telaCaderno`, `telaConq`, `telaDen`, `telaMsPainel`, `telaPainel`, `telaRank`, `telaSala`, `telaSim`, `telaSpAdmin`, `telaSpPainel`
- **Guardado no navegador:** `bqufu-aviso-fechado-`, `bqufu-exemplo`, `bqufu-foco`, `bqufu-mentoria-puro`, `bqufu-mentoria-ver`, `bqufu-menu-mini-`, `bqufu-mnpre`, `bqufu-sig-v2`, `bqufu-tema-v2`, `bqufu-ver`, `bqufu-volta`

### `/mentoria/` · 282 KB
- **Módulos:** `barras.js`, `envio.js`, `estatisticas.js`, `gamificacao.js`, `impressao.js`, `incidencia.js`, `menu.js`, `miniaturas.js`, `presenca.js`, `vendor/supabase-2.45.4.min.js`, `visor.js`
- **Tabelas:** `agenda_estudos`, `allowed_emails`, `arquivos`, `assessores`, `banco_resp`, `checkup`, `cronograma`, `m_arquivos`, `m_encontros`, `m_pagamentos`, `m_pastas`, `m_plano`, `m_plano_feito`, `m_plano_remarcado`, `mentorados`, `pastas`, `plano_itens`, `plano_reag_hist`, `sessoes`, `vestibulares`
- **Funções do banco (RPC):** `acesso_desativado`, `admin_assessores`, `admin_lista`, `admin_zerar_senha`, `email_permitido`, `is_assessoria`, `m_copiar_plano`, `m_lista`, `meu_papel`, `minhas_areas`
- **Buckets:** `mentoria`
- **Telas e geradores (funções):** `abrePastaHash`, `abrePastaM`, `desenhaPlano`, `desenhaPlano0`, `gerar`, `gerar0`, `imprimir`, `telaCad`, `telaCrono`, `telaDash`, `telaDashs`, `telaEnc`, `telaFaq`, `telaForm`, `telaGerais`, `telaGeral`, `telaInicio`, `telaMat`, `telaMentorados`, `telaPainel`, `telaPlano`, `telaRaio`, `telaResp`
- **Guardado no navegador:** `bqufu-aviso-fechado-`, `bqufu-exemplo`, `bqufu-foco`, `bqufu-mentoria-puro`, `bqufu-mentoria-ver`, `bqufu-menu-mini-`, `bqufu-mnpre`, `bqufu-sig-v2`, `bqufu-tema-v2`, `bqufu-volta`

### `/minhasaulas/` · 97 KB
- **Módulos:** `envio.js`, `gamificacao.js`, `impressao.js`, `menu.js`, `presenca.js`, `vendor/supabase-2.45.4.min.js`, `visor.js`
- **Tabelas:** `gam_eventos`, `va_aulas`, `va_aval`, `va_cursos`, `va_duvidas`, `va_feito`, `va_links`, `va_pdfs`
- **Funções do banco (RPC):** `minhas_areas`, `va_alertas`, `va_duvidas_prof`, `va_forum`, `va_medias`, `va_ordenar`, `va_vi_respostas`
- **Buckets:** `capas`, `materiais`
- **Telas e geradores (funções):** `telaAula`, `telaCurso`, `telaCursoMantem`, `telaDuvidas`, `telaInicio`
- **Guardado no navegador:** `bqufu-aviso-fechado-`, `bqufu-exemplo`, `bqufu-mentoria-puro`, `bqufu-menu-mini-`, `bqufu-mnpre`, `bqufu-sig-v2`, `bqufu-tema-v2`, `bqufu-va-aluno`, `bqufu-volta`

## Módulos `/js/`

### `js/barras.js` · 2 KB

### `js/envio.js` · 5 KB

### `js/estatisticas.js` · 2 KB

### `js/filtros.js` · 97 KB

### `js/gamificacao.js` · 34 KB
- **Tabelas:** `avatares`, `simulados`
- **Funções do banco (RPC):** `avatares_lista`, `avatares_uid`, `conquistas_liberadas`, `meu_avatar`, `meu_nome`, `meus_trofeus`, `trofeus_conquistados`, `trofeus_vistos`

### `js/impressao.js` · 9 KB

### `js/incidencia.js` · 8 KB
- **Tabelas:** `incidencia`

### `js/menu.js` · 26 KB
- **Funções do banco (RPC):** `apoio_nao_lidas`, `is_assessoria`, `meu_papel`, `meus_recursos`, `minhas_areas`
- **Telas e geradores (funções):** `abreHash`, `desenhaTopo`
- **Guardado no navegador:** `bqufu-menu-mini-`, `bqufu-mnpre`

### `js/miniaturas.js` · 8 KB
- **Buckets:** `capas`

### `js/presenca.js` · 31 KB
- **Tabelas:** `arquivos`, `m_arquivos`, `m_encontros`, `va_aulas`, `va_cursos`, `va_feito`, `va_pdfs`
- **Funções do banco (RPC):** `atend_alertas`, `atend_visto`, `banco_erros_alertas`, `is_staff`, `meus_atendimentos`, `minhas_areas`, `minhas_conversas`, `nao_lidas`, `ping`, `va_alertas`
- **Guardado no navegador:** `bqufu-aula-ult`, `bqufu-be-n`, `bqufu-mat-ult`, `bqufu-mentoria-puro`, `bqufu-mentoria-ver`, `bqufu-nl`, `bqufu-sessao`, `bqufu-va-n`

### `js/qtexto.js` · 14 KB

### `js/taxonomia.js` · 13 KB

### `js/visor.js` · 11 KB
- **Funções do banco (RPC):** `meu_nome`, `meu_papel`

## Tabela → quem usa

| Tabela | Onde |
|---|---|
| `acessos` | /assessoria/ |
| `agenda_estudos` | /assessoria/, /aulas/, /estudos/, /mentoria/ |
| `allowed_emails` | /assessoria/, /bancodequestoes/, /mentoria/ |
| `aluno_contato` | /atendimentos/ |
| `arquivos` | /aulas/, /mentoria/, js/presenca.js |
| `assessores` | /assessoria/, /atendimentos/, /mentoria/ |
| `atend_limites` | /atendimentos/ |
| `atendimentos` | /atendimentos/ |
| `aulas` | /aulas/ |
| `avatares` | js/gamificacao.js |
| `banco_anot` | /bancodequestoes/, /estudos/ |
| `banco_erros` | /bancodequestoes/ |
| `banco_resp` | /assessoria/, /bancodequestoes/, /estudos/, /mentoria/ |
| `caderno_erros` | /bancodequestoes/, /estudos/ |
| `checkup` | /assessoria/, /aulas/, /estudos/, /mentoria/ |
| `cronograma` | /assessoria/, /aulas/, /mentoria/ |
| `gam_eventos` | /aulas/, /minhasaulas/ |
| `incidencia` | js/incidencia.js |
| `livres_envios` | /atendimentos/ |
| `m_arquivos` | /aulas/, /mentoria/, js/presenca.js |
| `m_encontros` | /mentoria/, js/presenca.js |
| `m_pagamentos` | /mentoria/ |
| `m_pastas` | /aulas/, /mentoria/ |
| `m_plano` | /aulas/, /estudos/, /mentoria/ |
| `m_plano_feito` | /estudos/, /mentoria/ |
| `m_plano_remarcado` | /aulas/, /estudos/, /mentoria/ |
| `mentorados` | /mentoria/ |
| `pastas` | /aulas/, /mentoria/ |
| `plano_feito` | /assessoria/, /estudos/ |
| `plano_itens` | /assessoria/, /aulas/, /estudos/, /mentoria/ |
| `plano_reag_hist` | /assessoria/, /mentoria/ |
| `plano_remarcado` | /assessoria/, /aulas/, /estudos/ |
| `sessoes` | /assessoria/, /estudos/, /mentoria/ |
| `simulados` | /bancodequestoes/, /estudos/, js/gamificacao.js |
| `sp_envios` | /estudos/ |
| `sp_gabaritos` | /estudos/ |
| `sp_simulados` | /estudos/ |
| `trofeus` | /assessoria/ |
| `va_aulas` | /minhasaulas/, js/presenca.js |
| `va_aval` | /minhasaulas/ |
| `va_cursos` | /minhasaulas/, js/presenca.js |
| `va_duvidas` | /minhasaulas/ |
| `va_feito` | /minhasaulas/, js/presenca.js |
| `va_links` | /minhasaulas/ |
| `va_pdfs` | /minhasaulas/, js/presenca.js |
| `vestibulares` | /assessoria/, /bancodequestoes/, /estudos/, /mentoria/ |

## Função do banco → quem chama

| Função do banco | Onde |
|---|---|
| `acesso_desativado` | /, /mentoria/ |
| `admin_assessores` | /assessoria/, /mentoria/ |
| `admin_denuncias` | /estudos/ |
| `admin_lista` | /assessoria/, /bancodequestoes/, /estudos/, /mentoria/ |
| `admin_resolver` | /estudos/ |
| `admin_uso` | /assessoria/ |
| `admin_zerar_senha` | /assessoria/, /bancodequestoes/, /mentoria/ |
| `apoio_apagar` | /apoio/ |
| `apoio_arquivar` | /apoio/ |
| `apoio_chat` | /apoio/ |
| `apoio_dias` | /apoio/ |
| `apoio_editar` | /apoio/ |
| `apoio_expiradas` | /apoio/ |
| `apoio_li` | /apoio/ |
| `apoio_nao_lidas` | js/menu.js |
| `apoio_online` | /apoio/ |
| `apoio_postar` | /apoio/ |
| `atend_alertas` | js/presenca.js |
| `atend_alunos` | /atendimentos/ |
| `atend_lista` | /atendimentos/ |
| `atend_visto` | js/presenca.js |
| `aulas_lista` | /aulas/ |
| `avatares_lista` | js/gamificacao.js |
| `avatares_uid` | js/gamificacao.js |
| `banco_erros_alertas` | js/presenca.js |
| `banco_erros_vi` | /bancodequestoes/ |
| `bloqueio` | /estudos/ |
| `conquistas_liberadas` | js/gamificacao.js |
| `conversa` | /assessoria/, /estudos/ |
| `denunciar` | /estudos/ |
| `email_permitido` | /, /assessoria/, /aulas/, /bancodequestoes/, /mentoria/ |
| `email_tem_senha` | / |
| `enviar_msg` | /assessoria/, /estudos/ |
| `is_allowed` | /, /aulas/, /bancodequestoes/, /estudos/ |
| `is_assessoria` | /assessoria/, /estudos/, /mentoria/, js/menu.js |
| `is_staff` | /atendimentos/, js/presenca.js |
| `m_copiar_plano` | /mentoria/ |
| `m_lista` | /estudos/, /mentoria/ |
| `meu_avatar` | js/gamificacao.js |
| `meu_estado` | /estudos/ |
| `meu_nome` | /bancodequestoes/, js/gamificacao.js, js/visor.js |
| `meu_papel` | /apoio/, /assessoria/, /estudos/, /mentoria/, js/menu.js, js/visor.js |
| `meus_atendimentos` | /aulas/, js/presenca.js |
| `meus_recursos` | /assessoria/, /estudos/, js/menu.js |
| `meus_trofeus` | js/gamificacao.js |
| `minhas_areas` | /, /apoio/, /aulas/, /estudos/, /mentoria/, /minhasaulas/, js/menu.js, js/presenca.js |
| `minhas_conversas` | /estudos/, js/presenca.js |
| `nao_lidas` | /estudos/, js/presenca.js |
| `ping` | js/presenca.js |
| `quem_online` | /estudos/ |
| `ranking_turma` | /estudos/ |
| `set_oculto` | /estudos/ |
| `sp_apagar_envio` | /estudos/ |
| `sp_correcao` | /estudos/ |
| `sp_enviar` | /estudos/ |
| `sp_lista` | /estudos/ |
| `sp_painel` | /estudos/ |
| `sp_red_salvar` | /estudos/ |
| `sp_resultados` | /estudos/ |
| `trofeus_conquistados` | js/gamificacao.js |
| `trofeus_turma` | /assessoria/ |
| `trofeus_vistos` | js/gamificacao.js |
| `turma_ao_vivo` | /assessoria/ |
| `uid_aluno` | /assessoria/ |
| `va_alertas` | /minhasaulas/, js/presenca.js |
| `va_duvidas_prof` | /minhasaulas/ |
| `va_forum` | /minhasaulas/ |
| `va_medias` | /minhasaulas/ |
| `va_ordenar` | /minhasaulas/ |
| `va_vi_respostas` | /minhasaulas/ |
