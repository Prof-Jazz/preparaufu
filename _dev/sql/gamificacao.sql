-- 02/12/2026 — GAMIFICAÇÃO (troféus de conquista) + SIMULADOS + cadastro de VESTIBULARES
-- Tudo é calculado no Supabase (trofeus_calc), gravado em trofeus_aluno por trofeus_checar() e disparado por gatilhos
-- nas tabelas que mudam o progresso. O aluno só lê os seus; equipe lê de todos (staff_ve). Ninguém grava troféu direto.

-- ============ CONFIG ============
create table if not exists public.gam_config(chave text primary key, valor text);
alter table public.gam_config enable row level security;
drop policy if exists gam_config_le on public.gam_config; create policy gam_config_le on public.gam_config for select to authenticated using (true);
-- va_feito anterior a este instante conta como aula assistida (histórico); depois só vale o registro de 80% do player
insert into public.gam_config values ('corte_va_feito', now()::text) on conflict (chave) do nothing;

-- ============ VESTIBULARES (editável pela equipe) ============
create table if not exists public.vestibulares(
  id serial primary key, nome text not null, questoes int not null default 65, duracao_min int not null default 330,
  dia_semana int not null default 0 check (dia_semana between 0 and 6),   -- 0 = domingo … 6 = sábado
  hora time not null default '10:00', ativo boolean not null default true, ordem int not null default 0, criado timestamptz default now());
alter table public.vestibulares enable row level security;
drop policy if exists vest_le on public.vestibulares; create policy vest_le on public.vestibulares for select to authenticated using (true);
drop policy if exists vest_eq on public.vestibulares; create policy vest_eq on public.vestibulares for all to authenticated using (is_staff()) with check (is_staff());
-- UFU 2027-2: domingo 04/04/2027, 10h, 65 objetivas, 5h30 (Edital DIRPS 52/2026)
insert into public.vestibulares(nome,questoes,duracao_min,dia_semana,hora,ordem)
  select 'UFU',65,330,0,'10:00',0 where not exists (select 1 from public.vestibulares where nome='UFU');

-- ============ SIMULADOS (aba Simulados da Sala de Estudos + modo simulado do Banco) ============
create table if not exists public.simulados(
  id bigserial primary key,
  email text not null default lower(coalesce(auth.jwt()->>'email','')),
  tipo text not null check (tipo in ('completo','micro')),
  origem text not null default 'sala' check (origem in ('sala','manual','banco')),   -- sala = cronometrado na plataforma; manual = feito fora; banco = modo simulado do Banco
  vestibular int references public.vestibulares(id) on delete set null,
  titulo text,
  inicio timestamptz not null, fim timestamptz, segundos int not null default 0 check (segundos >= 0),
  pausas int not null default 0, pausa_seg int not null default 0,
  disc jsonb not null default '{}'::jsonb,            -- {"Matemática":{"q":10,"a":7}, ...}
  questoes int not null default 0 check (questoes between 0 and 400), acertos int not null default 0,
  prova_inteira boolean not null default false,
  criado timestamptz not null default now(),
  check (acertos <= questoes));
create index if not exists simulados_email on public.simulados(email, inicio);
alter table public.simulados enable row level security;
drop policy if exists sim_le on public.simulados; create policy sim_le on public.simulados for select using (email = eu_email() or staff_ve(email));
drop policy if exists sim_ins on public.simulados; create policy sim_ins on public.simulados for insert with check (is_admin() or (is_allowed() and email = eu_email()));
drop policy if exists sim_upd on public.simulados; create policy sim_upd on public.simulados for update using (is_admin() or email = eu_email()) with check (is_admin() or email = eu_email());
drop policy if exists sim_del on public.simulados; create policy sim_del on public.simulados for delete using (is_admin() or email = eu_email());

-- ============ EVENTOS (aula assistida 80%, aula ao vivo) ============
create table if not exists public.gam_eventos(
  email text not null default lower(coalesce(auth.jwt()->>'email','')), tipo text not null check (tipo in ('aula80','ao_vivo')),
  ref text not null default '', em timestamptz not null default now(), primary key (email, tipo, ref));
alter table public.gam_eventos enable row level security;
drop policy if exists gev_le on public.gam_eventos; create policy gev_le on public.gam_eventos for select using (email = eu_email() or staff_ve(email));
drop policy if exists gev_ins on public.gam_eventos; create policy gev_ins on public.gam_eventos for insert with check (is_admin() or (is_allowed() and email = eu_email()));

-- tempo (s) que o aluno ficou na questão antes de responder no Banco (anti-"farmar": < 20 s não conta)
alter table public.banco_resp add column if not exists tempo int;

-- ============ CATÁLOGO ============
create table if not exists public.trofeus(
  id text primary key, cat text not null, ordem int not null, nome text not null, meta text not null,
  alvo numeric, nivel int not null default 1, secreto boolean not null default false, por_disc boolean not null default false);
alter table public.trofeus enable row level security;
drop policy if exists trof_le on public.trofeus; create policy trof_le on public.trofeus for select to authenticated using (true);

create table if not exists public.trofeus_aluno(
  email text not null, trofeu text not null references public.trofeus(id) on delete cascade, disc text not null default '',
  em timestamptz not null, criado timestamptz not null default now(), visto boolean not null default false, retro boolean not null default false,
  primary key (email, trofeu, disc));
alter table public.trofeus_aluno enable row level security;
drop policy if exists ta_le on public.trofeus_aluno; create policy ta_le on public.trofeus_aluno for select using (email = eu_email() or staff_ve(email));
-- sem insert/update/delete pelo cliente: só pelas funções abaixo (security definer)

insert into public.trofeus(id,cat,ordem,nome,meta,alvo,nivel,secreto,por_disc) values
 ('chama-1-faisca','chama',1,'Faísca','3 dias seguidos estudando na Sala de Estudos',3,1,false,false),
 ('chama-2-fogueira','chama',2,'Fogueira','7 dias seguidos estudando',7,2,false,false),
 ('chama-3-labareda','chama',3,'Labareda','15 dias seguidos estudando',15,3,false,false),
 ('chama-4-tocha','chama',4,'Tocha Olímpica','30 dias seguidos estudando',30,4,false,false),
 ('chama-5-eterna','chama',5,'Chama Eterna','60 dias seguidos estudando',60,5,false,false),
 ('chama-escudo','chama',6,'Escudo da Chama','Primeira vez que o dia de folga protege a sua sequência',1,3,false,false),
 ('chama-semana-brilhante','chama',7,'Semana Brilhante','Estudar em 5 dias ou mais da mesma semana (seg. a dom.)',5,2,false,false),
 ('ampulheta-1-grao','ampulheta',1,'Grão de Areia','10 horas cronometradas na Sala de Estudos',10,1,false,false),
 ('ampulheta-2-relogio','ampulheta',2,'Relógio de Bolso','50 horas cronometradas',50,2,false,false),
 ('ampulheta-3-ponteiro','ampulheta',3,'Ponteiro Incansável','150 horas cronometradas',150,3,false,false),
 ('ampulheta-4-senhor','ampulheta',4,'Senhor do Tempo','300 horas cronometradas',300,4,false,false),
 ('ampulheta-5-guardiao','ampulheta',5,'Guardião das Horas','500 horas cronometradas',500,5,false,false),
 ('ampulheta-palavra','ampulheta',6,'Palavra Cumprida','Bater numa semana as horas declaradas no Perfil de estudos (sem Perfil: 10 h)',null,3,false,false),
 ('escalada-1-trilha','escalada',1,'Pé na Trilha','100 questões resolvidas',100,1,false,false),
 ('escalada-2-acampamento','escalada',2,'Acampamento Base','500 questões resolvidas',500,2,false,false),
 ('escalada-3-meio','escalada',3,'Meio da Montanha','1.000 questões resolvidas',1000,3,false,false),
 ('escalada-4-ar','escalada',4,'Ar Rarefeito','2.500 questões resolvidas',2500,4,false,false),
 ('escalada-5-cume','escalada',5,'Cume','5.000 questões resolvidas',5000,5,false,false),
 ('brasao-1-aprendiz','brasoes',1,'Aprendiz','60% de acerto em 20 questões ou mais',20,1,false,true),
 ('brasao-2-escudeiro','brasoes',2,'Escudeiro','65% de acerto em 40 questões ou mais',40,2,false,true),
 ('brasao-3-cavaleiro','brasoes',3,'Cavaleiro','70% de acerto em 60 questões ou mais',60,3,false,true),
 ('brasao-4-mestre','brasoes',4,'Mestre','75% de acerto em 100 questões ou mais',100,4,false,true),
 ('brasao-5-lenda','brasoes',5,'Lenda','80% de acerto em 150 questões ou mais',150,5,false,true),
 ('mira-certeira','brasoes',6,'Mira Certeira','5 acertos seguidos no Banco de Questões',5,2,false,false),
 ('olho-de-aguia','brasoes',7,'Olho de Águia','10 acertos seguidos no Banco de Questões',10,3,false,false),
 ('imparavel','brasoes',8,'Imparável','20 acertos seguidos no Banco de Questões',20,5,false,false),
 ('fenix-1-brasa','fenix',1,'Brasa','10 viradas no Caderno de Erros (errou e depois acertou na revisão)',10,1,false,false),
 ('fenix-2-asa','fenix',2,'Asa Nova','25 viradas no Caderno de Erros',25,2,false,false),
 ('fenix-3-voo','fenix',3,'Voo da Fênix','50 viradas no Caderno de Erros',50,3,false,false),
 ('fenix-4-dourada','fenix',4,'Fênix Dourada','100 viradas no Caderno de Erros',100,4,false,false),
 ('fenix-5-imortal','fenix',5,'Fênix Imortal','200 viradas no Caderno de Erros',200,5,false,false),
 ('campus-1-mala','campus',1,'Mala Pronta','1 semana do Plano de Estudos concluída',1,1,false,false),
 ('campus-2-estrada','campus',2,'Pé na Estrada','5 semanas do plano concluídas',5,2,false,false),
 ('campus-3-metade','campus',3,'Metade do Caminho','10 semanas do plano concluídas',10,3,false,false),
 ('campus-4-avistando','campus',4,'Avistando o Campus','15 semanas do plano concluídas',15,4,false,false),
 ('campus-5-portao','campus',5,'Portão da Universidade','19 semanas do plano concluídas',19,5,false,false),
 ('campus-mapa','campus',6,'Mapa','Plano da disciplina 100% marcado',null,3,false,true),
 ('campus-edital-zerado','campus',7,'Edital Zerado','Plano de Estudos inteiro concluído',null,5,false,false),
 ('diad-1-batismo','diad',1,'Batismo de Fogo','3 pontos em simulados (1 completo ou 3 micros)',3,1,false,false),
 ('diad-2-gladiador','diad',2,'Gladiador','9 pontos em simulados',9,2,false,false),
 ('diad-3-veterano','diad',3,'Veterano','18 pontos em simulados',18,3,false,false),
 ('diad-4-mestre','diad',4,'Mestre da Prova','30 pontos em simulados',30,4,false,false),
 ('diad-5-lenda','diad',5,'Lenda do Vestibular','60 pontos em simulados',60,5,false,false),
 ('diad-ensaio','diad',6,'Ensaio Geral','Simulado completo sem pausa, iniciado no dia e no horário oficiais da prova do seu vestibular',1,4,false,false),
 ('diad-raiox','diad',7,'Raio-X','Primeira sessão de Correção de simulado encerrada',1,2,false,false),
 ('aulas-1-fila','aulas',1,'Primeira Fila','1 videoaula assistida (80% ou mais do vídeo)',1,1,false,false),
 ('aulas-2-ouvido','aulas',2,'Ouvido Atento','10 videoaulas assistidas',10,2,false,false),
 ('aulas-3-caderno','aulas',3,'Caderno em Dia','30 videoaulas assistidas',30,3,false,false),
 ('aulas-4-exemplar','aulas',4,'Aluno Exemplar','60 videoaulas assistidas',60,4,false,false),
 ('aulas-5-diploma','aulas',5,'Diploma de Honra','100 videoaulas assistidas',100,5,false,false),
 ('aulas-ao-vivo','aulas',6,'Ao Vivo e em Cores','Entrar numa aula ao vivo pelo botão da Agenda',1,2,false,false),
 ('aulas-mao','aulas',7,'Mão Levantada','Primeira dúvida postada no fórum de uma aula',1,1,false,false),
 ('evolucao-subindo','evolucao',1,'Subindo de Nível','Taxa de acerto da semana numa disciplina maior que a da semana anterior (10 questões ou mais em cada)',null,2,false,false),
 ('evolucao-dragao','evolucao',2,'Domando o Dragão','Subir 10 pontos percentuais de acerto numa disciplina difícil ou muito difícil do seu Perfil',null,4,false,false),
 ('boasvindas-pedra','boasvindas',1,'Primeira Pedra','Perfil de estudos preenchido',1,1,false,false),
 ('boasvindas-cronometro','boasvindas',2,'Cronômetro Ligado','Primeira sessão válida na Sala de Estudos',1,1,false,false),
 ('boasvindas-erro','boasvindas',3,'Erro que Ensina','Primeiro erro registrado no Caderno de Erros',1,1,false,false),
 ('boasvindas-estreia','boasvindas',4,'Estreia','Primeira questão respondida',1,1,false,false),
 ('secreto-sabado','secreto',1,'Sábado de Ouro','Sessão de 30 minutos ou mais iniciada no sábado entre 6h e 12h',1,3,true,false),
 ('secreto-virada','secreto',2,'Virada de Mês','Estudar no último dia de um mês e no primeiro do seguinte',1,3,true,false)
on conflict (id) do update set cat=excluded.cat, ordem=excluded.ordem, nome=excluded.nome, meta=excluded.meta, alvo=excluded.alvo, nivel=excluded.nivel, secreto=excluded.secreto, por_disc=excluded.por_disc;

-- ============ BASES DO CÁLCULO ============
-- dia local
create or replace function public.gam_dia(t timestamptz) returns date language sql immutable as $$ select (t at time zone 'America/Sao_Paulo')::date $$;

-- sessões válidas da Sala: 10 min ou mais, cronometradas (Estudos Extras não contam)
create or replace function public.gam_sess(e text) returns table(id bigint, inicio timestamptz, fim timestamptz, dia date, seg int, tipo text, materia text, q int, a int, pausa int)
language sql stable security definer set search_path=public as $$
  select s.id, s.inicio, coalesce(s.fim, s.inicio + make_interval(secs => s.segundos)), gam_dia(s.inicio), least(s.segundos, 36000),
         coalesce(s.tipo,''), s.materia, coalesce(s.questoes,0), least(coalesce(s.acertos,0), coalesce(s.questoes,0)),
         greatest(0, extract(epoch from (coalesce(s.fim, s.inicio + make_interval(secs => s.segundos)) - s.inicio))::int - s.segundos)
    from sessoes s
   where lower(s.email) = lower(e) and coalesce(s.segundos,0) >= 600 and not coalesce((s.detalhe->>'extra')::boolean, false)
$$;

-- respostas válidas do Banco: só a 1ª resposta de cada questão, e não respondida em menos de 20 s
-- (antes da coluna tempo existir, o tempo é o intervalo desde a resposta anterior; a 1ª de uma série vale)
create or replace function public.gam_resp(e text) returns table(criado timestamptz, questao text, materia text, correta boolean)
language sql stable security definer set search_path=public as $$
  with r as (select criado, questao, materia, correta, tempo,
               lag(criado) over (order by criado) ant,
               row_number() over (partition by questao order by criado) k
             from banco_resp where lower(email) = lower(e))
  select criado, questao, materia, coalesce(correta,false) from r
   where k = 1 and (case when tempo is not null then tempo >= 20 else (ant is null or criado - ant >= interval '20 seconds') end)
$$;

-- todas as questões resolvidas (Banco + sessões da Sala + simulados registrados), sem contar duas vezes
create or replace function public.gam_questoes(e text) returns table(t timestamptz, materia text, q int, a int)
language sql stable security definer set search_path=public as $$
  with s as (select * from gam_sess(e))
  select r.criado, r.materia, 1, case when r.correta then 1 else 0 end from gam_resp(e) r
   where not exists (select 1 from s where r.criado between s.inicio and s.fim and s.materia = r.materia and s.q > 0)
     and not exists (select 1 from simulados m where lower(m.email)=lower(e) and m.origem='banco' and r.criado between m.inicio and coalesce(m.fim, m.inicio + make_interval(secs=>m.segundos)))
  union all
  select s.fim, s.materia, s.q, s.a from s where s.q > 0 and coalesce(s.materia,'') <> 'Simulado'   -- sessão do simulado: as questões vêm da tabela simulados
  union all
  select coalesce(m.fim, m.inicio + make_interval(secs=>m.segundos)), d.key, coalesce((d.value->>'q')::int,0), least(coalesce((d.value->>'a')::int,0), coalesce((d.value->>'q')::int,0))
    from simulados m, jsonb_each(m.disc) d
   where lower(m.email)=lower(e) and m.origem <> 'banco' and coalesce((d.value->>'q')::int,0) > 0
$$;

-- simulados que valem pontos (15+ questões e ao menos 1,5 min por questão)
create or replace function public.gam_sim(e text) returns table(t timestamptz, inicio timestamptz, pts int, completo boolean, origem text, pausas int, n int)
language sql stable security definer set search_path=public as $$
  select coalesce(m.fim, m.inicio + make_interval(secs=>m.segundos)), m.inicio,
         case when m.questoes >= 45 or m.prova_inteira then 3 else 1 end,
         (m.questoes >= 45 or m.prova_inteira), m.origem, m.pausas, m.questoes
    from simulados m
   where lower(m.email)=lower(e) and m.questoes >= 15 and m.segundos >= m.questoes * 90
     and (m.origem <> 'manual' or m.questoes >= 45 or m.prova_inteira)   -- microsimulado só vale cronometrado na plataforma
$$;

-- horas semanais declaradas no Perfil (soma Seg..Dom de horas_dia); sem Perfil: 10 h
create or replace function public.gam_meta_semana(e text) returns numeric language sql stable security definer set search_path=public as $$
  with v as (select value v from checkup c, jsonb_each_text(coalesce(c.respostas->'horas_dia','{}'::jsonb)) where lower(c.email)=lower(e)),
       h as (select case when v ilike 'menos de 1%' then 0.5
                         when v ~ '\d' then coalesce((substring(v from '(\d+)\s*h'))::numeric,0) + coalesce((substring(v from 'h\s*(\d+)'))::numeric,0)/60
                         else 0 end x from v)
  select case when coalesce(sum(x),0) > 0 then sum(x) else 10 end from h
$$;

-- ============ CÁLCULO DOS TROFÉUS ============
-- devolve, para cada troféu (e disciplina), quando foi conquistado (em) e o progresso atual (valor/alvo)
create or replace function public.trofeus_calc(p_email text)
returns table(trofeu text, disc text, em timestamptz, valor numeric, alvo numeric)
language plpgsql stable security definer set search_path=public as $$
#variable_conflict use_column
declare
  e text := lower(p_email);
  d record; prev date; streak int := 0; best int := 0; folga_sem date; escudo timestamptz;
  marcos int[] := array[3,7,15,30,60]; ids text[] := array['chama-1-faisca','chama-2-fogueira','chama-3-labareda','chama-4-tocha','chama-5-eterna'];
  quando timestamptz[] := array[null,null,null,null,null]::timestamptz[]; i int; hoje date := gam_dia(now()); atual int := 0;
  meta numeric; mentor boolean; tem_plano boolean; outra text;
begin
  -- ---------- CHAMA ACESA (1 dia de folga por semana não quebra) ----------
  for d in select s.dia, min(s.fim) t from gam_sess(e) s group by s.dia order by s.dia loop
    if prev is null then streak := 1;
    elsif d.dia = prev + 1 then streak := streak + 1;
    elsif d.dia = prev + 2 and folga_sem is distinct from date_trunc('week', prev + 1)::date then
      streak := streak + 1; folga_sem := date_trunc('week', prev + 1)::date; if escudo is null then escudo := d.t; end if;
    else streak := 1; folga_sem := null;
    end if;
    for i in 1..5 loop if streak >= marcos[i] and quando[i] is null then quando[i] := d.t; end if; end loop;
    prev := d.dia; best := greatest(best, streak);
  end loop;
  if prev is not null and (prev >= hoje - 1 or (prev = hoje - 2 and folga_sem is distinct from date_trunc('week', hoje - 1)::date)) then atual := streak; end if;
  for i in 1..5 loop return query select ids[i], ''::text, quando[i], atual::numeric, marcos[i]::numeric; end loop;
  return query select 'chama-escudo'::text, ''::text, escudo, (escudo is not null)::int::numeric, 1::numeric;
  return query
    with w as (select date_trunc('week', s.dia)::date sem, s.dia, min(s.fim) t from gam_sess(e) s group by 1,2),
         k as (select sem, t, row_number() over (partition by sem order by dia) n from w)
    select 'chama-semana-brilhante'::text, ''::text, (select min(t) from k where n = 5),
           coalesce((select count(*) from w where sem = date_trunc('week', hoje)::date),0)::numeric, 5::numeric;

  -- ---------- AMPULHETA (teto de 10 h por dia) ----------
  return query
    with dd as (select s.dia, least(sum(s.seg), 36000) seg, max(s.fim) t from gam_sess(e) s group by s.dia),
         c as (select t, sum(seg) over (order by dia) / 3600.0 h from dd),
         m(id, alvo) as (values ('ampulheta-1-grao',10),('ampulheta-2-relogio',50),('ampulheta-3-ponteiro',150),('ampulheta-4-senhor',300),('ampulheta-5-guardiao',500))
    select m.id::text, ''::text, (select min(c.t) from c where c.h >= m.alvo), round(coalesce((select max(h) from c),0),1), m.alvo::numeric from m;
  meta := gam_meta_semana(e);
  return query
    with dd as (select date_trunc('week', s.dia)::date sem, s.dia, least(sum(s.seg), 36000) seg, max(s.fim) t from gam_sess(e) s group by 1,2),
         c as (select sem, t, sum(seg) over (partition by sem order by dia) / 3600.0 h from dd)
    select 'ampulheta-palavra'::text, ''::text, (select min(c.t) from c where c.h >= meta),
           round(coalesce((select max(h) from c where sem = date_trunc('week', hoje)::date),0),1), round(meta,1);

  -- ---------- ESCALADA ----------
  return query
    with c as (select t, sum(q) over (order by t, materia) n from gam_questoes(e)),
         m(id, alvo) as (values ('escalada-1-trilha',100),('escalada-2-acampamento',500),('escalada-3-meio',1000),('escalada-4-ar',2500),('escalada-5-cume',5000))
    select m.id::text, ''::text, (select min(c.t) from c where c.n >= m.alvo), coalesce((select max(n) from c),0)::numeric, m.alvo::numeric from m;

  -- ---------- BRASÕES por disciplina ----------
  return query
    with c as (select materia, t, sum(q) over (partition by materia order by t) n, sum(a) over (partition by materia order by t) ac
                 from gam_questoes(e) where materia is not null and materia not in ('Revisão geral','Simulado','Redação','Outras')),
         m(id, mn, p) as (values ('brasao-1-aprendiz',20,0.60),('brasao-2-escudeiro',40,0.65),('brasao-3-cavaleiro',60,0.70),('brasao-4-mestre',100,0.75),('brasao-5-lenda',150,0.80)),
         ds as (select distinct materia from c),
         fim as (select distinct on (materia) materia, n, ac from c order by materia, t desc, n desc)
    select m.id::text, ds.materia, (select min(c.t) from c where c.materia = ds.materia and c.n >= m.mn and c.ac >= m.p * c.n),
           (select f.n from fim f where f.materia = ds.materia)::numeric, m.mn::numeric
      from m cross join ds;
  -- acertos seguidos no Banco
  return query
    with r as (select criado, correta, sum(case when correta then 0 else 1 end) over (order by criado) g from gam_resp(e)),
         s2 as (select criado, case when correta then count(*) filter (where correta) over (partition by g order by criado) else 0 end k from r),
         m(id, alvo) as (values ('mira-certeira',5),('olho-de-aguia',10),('imparavel',20))
    select m.id::text, ''::text, (select min(criado) from s2 where k >= m.alvo), coalesce((select max(k) from s2),0)::numeric, m.alvo::numeric from m;

  -- ---------- FÊNIX ----------
  return query
    with v as (select coalesce(c.questao, c.id::text) qid, min((t->>'em')::timestamptz) t
                 from caderno_erros c, jsonb_array_elements(coalesce(c.tentativas,'[]'::jsonb)) t
                where lower(c.email) = e and (t->>'ok')::boolean is true group by 1),
         c as (select t, row_number() over (order by t) n from v),
         m(id, alvo) as (values ('fenix-1-brasa',10),('fenix-2-asa',25),('fenix-3-voo',50),('fenix-4-dourada',100),('fenix-5-imortal',200))
    select m.id::text, ''::text, (select min(c.t) from c where c.n >= m.alvo), (select count(*) from v)::numeric, m.alvo::numeric from m;

  -- ---------- RUMO AO CAMPUS (só com Plano de Estudos) ----------
  mentor := exists (select 1 from mentorados where lower(email) = e);
  tem_plano := mentor or e = 'exemplo@preparaufu.com.br' or exists (select 1 from allowed_emails where lower(email) = e and (assessoria or 'plano' = any(coalesce(recursos,'{}'))));
  -- só a língua estrangeira escolhida no Perfil (sem Perfil: Inglês)
  outra := case (select c.respostas->>'lingua' from checkup c where lower(c.email) = e limit 1) when 'Espanhol' then 'Inglês' else 'Espanhol' end;
  if tem_plano then
    return query
      with it as (
        select i.id::bigint id, coalesce(r.semana, i.semana) sem, i.materia,
               (select f.feito_em from plano_feito f where lower(f.email) = e and f.item = i.id limit 1) t
          from plano_itens i left join plano_remarcado r on lower(r.email) = e and r.item = i.id
         where not mentor and not (r.item is not null and r.semana is null) and i.materia is distinct from outra
        union all
        select i.id, coalesce(r.semana, i.semana), i.materia,
               (select f.criado from m_plano_feito f where lower(f.email) = e and f.item = i.id limit 1)
          from m_plano i left join m_plano_remarcado r on lower(r.email) = e and r.item = i.id
         where mentor and lower(i.email) = e and not (r.item is not null and r.semana is null)),
      sem as (select sem, max(t) t, bool_and(t is not null) ok from it group by sem),
      c as (select t, row_number() over (order by t) n from sem where ok),
      m(id, alvo) as (values ('campus-1-mala',1),('campus-2-estrada',5),('campus-3-metade',10),('campus-4-avistando',15),('campus-5-portao',19))
      select m.id::text, ''::text, (select min(c.t) from c where c.n >= m.alvo), (select count(*) from c)::numeric, m.alvo::numeric from m
      union all
      select 'campus-mapa'::text, x.materia, case when x.ok then x.t end, x.feitos::numeric, x.total::numeric
        from (select materia, max(t) t, bool_and(t is not null) ok, count(t) feitos, count(*) total from it where materia is not null group by materia) x
      union all
      select 'campus-edital-zerado'::text, ''::text, case when bool_and(t is not null) and count(*) > 0 then max(t) end, count(t)::numeric, count(*)::numeric from it;
  end if;

  -- ---------- DIA D ----------
  return query
    with c as (select t, sum(pts) over (order by t) p from gam_sim(e)),
         m(id, alvo) as (values ('diad-1-batismo',3),('diad-2-gladiador',9),('diad-3-veterano',18),('diad-4-mestre',30),('diad-5-lenda',60))
    select m.id::text, ''::text, (select min(c.t) from c where c.p >= m.alvo), coalesce((select max(p) from c),0)::numeric, m.alvo::numeric from m;
  return query
    with v as (select nullif(trim(c.respostas->>'vestibular'),'') vv from checkup c where lower(c.email) = e limit 1),
         alvo as (select x.dia_semana, x.hora from vestibulares x where x.id::text = (select vv from v) or lower(x.nome) = lower((select vv from v)) limit 1),
         s as (select g.t, g.inicio at time zone 'America/Sao_Paulo' li from gam_sim(e) g where g.completo and g.origem in ('sala','banco') and g.pausas = 0)
    select 'diad-ensaio'::text, ''::text,
      (select min(s.t) from s where
         case when exists (select 1 from alvo)
              then extract(dow from s.li) = (select dia_semana from alvo)
                   and s.li::time between (select hora from alvo) - interval '30 minutes' and (select hora from alvo) + interval '30 minutes'
              else extract(dow from s.li) = 0 and s.li::time between time '07:00' and time '09:00' end),
      0::numeric, 1::numeric;
  return query select 'diad-raiox'::text, ''::text, (select min(s.fim) from gam_sess(e) s where s.tipo like '%correcao%'),
                      (select count(*) from gam_sess(e) s where s.tipo like '%correcao%')::numeric, 1::numeric;

  -- ---------- PRIMEIRA FILA ----------
  return query
    with a as (select ref aula, em t from gam_eventos where lower(email) = e and tipo = 'aula80'
               union all
               select f.aula::text, f.em from va_feito f where lower(f.email) = e and f.em < (select valor::timestamptz from gam_config where chave = 'corte_va_feito')),
         u as (select aula, min(t) t from a group by aula),
         c as (select t, row_number() over (order by t) n from u),
         m(id, alvo) as (values ('aulas-1-fila',1),('aulas-2-ouvido',10),('aulas-3-caderno',30),('aulas-4-exemplar',60),('aulas-5-diploma',100))
    select m.id::text, ''::text, (select min(c.t) from c where c.n >= m.alvo), (select count(*) from u)::numeric, m.alvo::numeric from m;
  return query select 'aulas-ao-vivo'::text, ''::text, (select min(g.em) from gam_eventos g where lower(g.email) = e and g.tipo = 'ao_vivo'), 0::numeric, 1::numeric;
  return query select 'aulas-mao'::text, ''::text, (select min(v.criada) from va_duvidas v where lower(v.email) = e), 0::numeric, 1::numeric;

  -- ---------- MELHOR QUE ONTEM ----------
  return query
    with w as (select materia, date_trunc('week', gam_dia(t))::date sem, sum(q) n, sum(a) ac, max(t) t
                 from gam_questoes(e) where materia is not null and materia not in ('Revisão geral','Simulado','Redação','Outras') group by 1,2),
         p as (select a.t from w a join w b on b.materia = a.materia and b.sem = a.sem - 7
                where a.n >= 10 and b.n >= 10 and a.ac::numeric / a.n > b.ac::numeric / b.n)
    select 'evolucao-subindo'::text, ''::text, (select min(t) from p), 0::numeric, 1::numeric;
  return query
    with nv as (select key area, value::int n from checkup c, jsonb_each_text(coalesce(c.respostas->'nivel','{}'::jsonb)) where lower(c.email) = e and value ~ '^\d+$'),
         dif as (select area from nv where n >= 3),
         r as (select criado, correta::int ok,
                 case materia when 'Português' then 'Língua Portuguesa' when 'Inglês' then 'Língua estrangeira' when 'Espanhol' then 'Língua estrangeira' else materia end area
                 from gam_resp(e)),
         k as (select area, criado, row_number() over (partition by area order by criado) n,
                      sum(ok) over (partition by area order by criado rows between 19 preceding and current row) ult20
                 from r where area in (select area from dif)),
         pri as (select area, sum(ok) p20 from (select area, ok, row_number() over (partition by area order by criado) n from r) z where n <= 20 group by area)
    select 'evolucao-dragao'::text, ''::text,
           (select min(k.criado) from k join pri using (area) where k.n >= 40 and (k.ult20 - pri.p20) >= 2),   -- 2 de 20 = 10 pontos percentuais
           0::numeric, 1::numeric;

  -- ---------- BOAS-VINDAS ----------
  return query select 'boasvindas-pedra'::text, ''::text, (select coalesce(c.enviado_em, c.atualizado_em) from checkup c where lower(c.email) = e limit 1), 0::numeric, 1::numeric;
  return query select 'boasvindas-cronometro'::text, ''::text, (select min(s.fim) from gam_sess(e) s), 0::numeric, 1::numeric;
  return query select 'boasvindas-erro'::text, ''::text, (select min(c.criado) from caderno_erros c where lower(c.email) = e), 0::numeric, 1::numeric;
  return query select 'boasvindas-estreia'::text, ''::text, (select min(t) from gam_questoes(e)), 0::numeric, 1::numeric;

  -- ---------- BAÚ SECRETO ----------
  return query select 'secreto-sabado'::text, ''::text,
    (select min(s.fim) from gam_sess(e) s where s.seg >= 1800 and extract(dow from s.inicio at time zone 'America/Sao_Paulo') = 6
        and (s.inicio at time zone 'America/Sao_Paulo')::time >= time '06:00' and (s.inicio at time zone 'America/Sao_Paulo')::time < time '12:00'), 0::numeric, 1::numeric;
  return query
    with dd as (select s.dia, min(s.fim) t from gam_sess(e) s group by s.dia)
    select 'secreto-virada'::text, ''::text,
      (select min(b.t) from dd a join dd b on b.dia = a.dia + 1 where extract(day from b.dia) = 1), 0::numeric, 1::numeric;
end $$;

-- grava os troféus novos (nunca apaga). Devolve quantos entraram.
create or replace function public.trofeus_checar(p_email text, p_retro boolean default false) returns int
language plpgsql security definer set search_path=public as $$
declare n int;
begin
  if p_email is null or p_email = '' then return 0; end if;
  insert into trofeus_aluno(email, trofeu, disc, em, retro, visto)
    select lower(p_email), c.trofeu, coalesce(c.disc,''), c.em, p_retro, false from trofeus_calc(p_email) c
     where c.em is not null
  on conflict (email, trofeu, disc) do nothing;
  get diagnostics n = row_count; return n;
end $$;
revoke all on function public.trofeus_checar(text, boolean) from public, anon, authenticated;
revoke all on function public.trofeus_calc(text) from public, anon, authenticated;

-- gatilho: qualquer coisa relevante salva → confere os troféus daquele aluno (nunca impede a gravação)
create or replace function public.gam_trg() returns trigger language plpgsql security definer set search_path=public as $$
declare e text;
begin
  e := lower(coalesce((case when tg_op = 'DELETE' then to_jsonb(old) else to_jsonb(new) end)->>'email', ''));
  if e <> '' and not exists (select 1 from assessores where lower(email) = e) and e <> 'jesrrael.santos@gmail.com' then
    begin perform trofeus_checar(e); exception when others then null; end;
  end if;
  return null;
end $$;
do $$ declare t text; begin
  foreach t in array array['sessoes','banco_resp','caderno_erros','plano_feito','m_plano_feito','checkup','simulados','gam_eventos','va_duvidas','va_feito','plano_remarcado','m_plano_remarcado'] loop
    execute format('drop trigger if exists gam_trofeus on public.%I', t);
    execute format('create trigger gam_trofeus after insert or update on public.%I for each row execute function public.gam_trg()', t);
  end loop;
end $$;

-- ============ LEITURA PARA AS TELAS ============
-- todos os troféus do aluno (catálogo + conquista + progresso). p_email: equipe pode ver qualquer aluno.
create or replace function public.meus_trofeus(p_email text default null)
returns table(id text, cat text, ordem int, nome text, meta text, nivel int, secreto boolean, por_disc boolean, disc text,
              conquistado timestamptz, visto boolean, valor numeric, alvo numeric, tem_plano boolean)
language plpgsql stable security definer set search_path=public as $$
#variable_conflict use_column
declare e text := lower(coalesce(case when p_email is not null and (staff_ve(p_email) or is_admin()) then p_email end, eu_email()));
        tp boolean;
begin
  if not (is_allowed() or is_staff()) then return; end if;
  tp := e = 'exemplo@preparaufu.com.br' or exists (select 1 from mentorados where lower(email) = e) or exists (select 1 from allowed_emails where lower(email) = e and (assessoria or 'plano' = any(coalesce(recursos,'{}'))));
  return query
    with c as (select * from trofeus_calc(e)),
         lin as (select t.*, coalesce(c.disc,'') d, c.valor v, c.alvo a from trofeus t left join c on c.trofeu = t.id
                  where not t.por_disc or c.disc is not null)
    select l.id, l.cat, l.ordem,
           case when l.secreto and ta.em is null then null else l.nome end,
           case when l.secreto and ta.em is null then null else l.meta end,
           l.nivel, l.secreto, l.por_disc, l.d, ta.em, coalesce(ta.visto, true), l.v, coalesce(l.a, l.alvo), tp
      from lin l left join trofeus_aluno ta on lower(ta.email) = e and ta.trofeu = l.id and ta.disc = l.d
     order by l.cat, l.ordem, l.d;
end $$;
grant execute on function public.meus_trofeus(text) to authenticated;

-- só os conquistados (cabeçalho e avisos): rápido, sem recalcular
create or replace function public.trofeus_conquistados(p_email text default null)
returns table(id text, cat text, nome text, nivel int, disc text, em timestamptz, visto boolean, retro boolean)
language sql stable security definer set search_path=public as $$
  select t.id, t.cat, t.nome, t.nivel, ta.disc, ta.em, ta.visto, ta.retro
    from trofeus_aluno ta join trofeus t on t.id = ta.trofeu
   where lower(ta.email) = lower(coalesce(case when p_email is not null and (staff_ve(p_email) or is_admin()) then p_email end, eu_email()))
   order by ta.em desc
$$;
grant execute on function public.trofeus_conquistados(text) to authenticated;

-- o aluno marca os seus avisos como vistos
create or replace function public.trofeus_vistos() returns void language sql security definer set search_path=public as $$
  update trofeus_aluno set visto = true where lower(email) = eu_email() and not visto
$$;
grant execute on function public.trofeus_vistos() to authenticated;

-- o aluno pede uma conferência (ex.: depois de salvar algo que não tem gatilho); só dele mesmo
create or replace function public.trofeus_conferir() returns int language plpgsql security definer set search_path=public as $$
begin if not is_allowed() then return 0; end if; return trofeus_checar(eu_email()); end $$;
grant execute on function public.trofeus_conferir() to authenticated;

-- equipe: troféus de todos os alunos (Comportamento da turma)
create or replace function public.trofeus_turma()
returns table(email text, nome text, total int, ids text[], ultimo timestamptz)
language sql stable security definer set search_path=public as $$
  select lower(ta.email), coalesce(max(a.nome), max(m.nome), lower(ta.email)), count(*)::int,
         array_agg(ta.trofeu order by t.nivel desc, ta.em desc), max(ta.em)
    from trofeus_aluno ta join trofeus t on t.id = ta.trofeu
    left join allowed_emails a on lower(a.email) = lower(ta.email)
    left join mentorados m on lower(m.email) = lower(ta.email)
   where is_staff() and lower(ta.email) <> 'exemplo@preparaufu.com.br' and staff_ve(ta.email)
   group by lower(ta.email)
$$;
grant execute on function public.trofeus_turma() to authenticated;

-- ============ ALUNO EXEMPLO (Ver como aluno): simulados fictícios ============
insert into public.simulados(email,tipo,origem,vestibular,titulo,inicio,fim,segundos,pausas,disc,questoes,acertos)
select 'exemplo@preparaufu.com.br', x.tipo, x.origem, (select id from vestibulares where nome='UFU'), x.titulo, x.ini::timestamptz, x.ini::timestamptz + make_interval(secs=>x.seg), x.seg, x.pausas, x.disc::jsonb,
       (select sum((v->>'q')::int) from jsonb_each(x.disc::jsonb) j(k,v)), (select sum((v->>'a')::int) from jsonb_each(x.disc::jsonb) j(k,v))
from (values
 ('micro','sala','Microsimulado de exatas','2026-11-01 09:00-03',2700,0,'{"Matemática":{"q":10,"a":5},"Física":{"q":10,"a":4}}'),
 ('completo','manual','Simulado UFU 2024','2026-11-08 10:00-03',17000,1,'{"Português":{"q":10,"a":6},"Literatura":{"q":5,"a":3},"Inglês":{"q":5,"a":4},"Matemática":{"q":10,"a":5},"Biologia":{"q":5,"a":3},"Física":{"q":5,"a":2},"Química":{"q":5,"a":3},"Geografia":{"q":5,"a":3},"História":{"q":5,"a":3},"Filosofia":{"q":5,"a":2},"Sociologia":{"q":5,"a":3}}'),
 ('micro','sala','Microsimulado de humanas','2026-11-14 15:00-03',2400,0,'{"Geografia":{"q":5,"a":4},"História":{"q":5,"a":3},"Filosofia":{"q":5,"a":3},"Sociologia":{"q":5,"a":4}}'),
 ('completo','sala','Simulado UFU 2025','2026-11-22 10:05-03',17500,0,'{"Português":{"q":10,"a":7},"Literatura":{"q":5,"a":3},"Inglês":{"q":5,"a":4},"Matemática":{"q":10,"a":6},"Biologia":{"q":5,"a":4},"Física":{"q":5,"a":3},"Química":{"q":5,"a":3},"Geografia":{"q":5,"a":4},"História":{"q":5,"a":3},"Filosofia":{"q":5,"a":3},"Sociologia":{"q":5,"a":4}}'),
 ('completo','manual','Simulado UFU 2026','2026-11-29 10:00-03',18000,2,'{"Português":{"q":10,"a":8},"Literatura":{"q":5,"a":4},"Inglês":{"q":5,"a":4},"Matemática":{"q":10,"a":7},"Biologia":{"q":5,"a":4},"Física":{"q":5,"a":3},"Química":{"q":5,"a":4},"Geografia":{"q":5,"a":4},"História":{"q":5,"a":4},"Filosofia":{"q":5,"a":3},"Sociologia":{"q":5,"a":4}}')
) x(tipo,origem,titulo,ini,seg,pausas,disc)
where not exists (select 1 from simulados where email='exemplo@preparaufu.com.br');
select trofeus_checar('exemplo@preparaufu.com.br', true);
