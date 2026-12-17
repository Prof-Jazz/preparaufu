-- Simulados PREPARA UFU (pedido do Prof. Jazz, 17/12/2026)
-- O professor cria o simulado (janela abre/fecha, PDF da prova, gabarito colado, matérias por faixa de questões, PDF da resolução).
-- O aluno baixa a prova só a partir da abertura, controla o tempo pelo cronômetro da aba Simulados e envia a folha de respostas.
-- A correção é feita aqui no banco (o gabarito nunca vai para o navegador do aluno antes do encerramento).
-- O envio grava em `simulados` (gráfico de evolução, Dia D) e em `sessoes` (Dashboard, desempenho por matéria).
-- Enviado depois do encerramento: conta nas estatísticas, mas não entra na classificação do simulado (no_prazo = false).
-- Nota na hora; questão a questão e resolução só depois do encerramento.

create table if not exists public.sp_simulados(
  id bigserial primary key,
  titulo text not null,
  abre timestamptz not null,
  fecha timestamptz not null,
  duracao_min int not null default 330,
  nq int not null default 0,
  materias jsonb not null default '[]',      -- [{"de":1,"ate":10,"m":"Português"}, ...]; m = 'Língua estrangeira' usa o gabarito de inglês/espanhol
  prova text,                                -- caminho no bucket simulados
  resolucao text,
  alts int not null default 4 check (alts in (4,5)),  -- alternativas por questão (UFU: 4)
  ativo boolean not null default true,
  criado timestamptz not null default now(),
  check (fecha > abre)
);
create table if not exists public.sp_gabaritos(
  sim bigint primary key references public.sp_simulados(id) on delete cascade,
  letras text not null default '',           -- uma letra por questão; '*' = anulada (vale para todos)
  letras_esp text                            -- opcional: gabarito das questões de língua estrangeira para quem fez Espanhol
);
create table if not exists public.sp_envios(
  id bigserial primary key,
  sim bigint not null references public.sp_simulados(id) on delete cascade,
  email text not null,
  lingua text,
  respostas text not null,
  questoes int not null,
  acertos int not null,
  disc jsonb not null default '{}',
  no_prazo boolean not null,
  cronometrado boolean not null default false,
  segundos int not null default 0,
  enviado timestamptz not null default now(),
  simulado_id bigint,
  sessao_id bigint,
  unique(sim,email)
);
alter table public.sp_simulados enable row level security;
alter table public.sp_gabaritos enable row level security;
alter table public.sp_envios enable row level security;
drop policy if exists sp_sim_le on public.sp_simulados;
create policy sp_sim_le on public.sp_simulados for select to authenticated using (public.is_staff() or (ativo and public.is_allowed()));
drop policy if exists sp_sim_adm on public.sp_simulados;
create policy sp_sim_adm on public.sp_simulados for all to authenticated using (public.is_admin()) with check (public.is_admin());
drop policy if exists sp_gab_adm on public.sp_gabaritos;
create policy sp_gab_adm on public.sp_gabaritos for all to authenticated using (public.is_admin()) with check (public.is_admin());
drop policy if exists sp_env_le on public.sp_envios;
create policy sp_env_le on public.sp_envios for select to authenticated using (email = public.eu_email() or public.staff_ve(email));
drop policy if exists sp_env_del on public.sp_envios;
create policy sp_env_del on public.sp_envios for delete to authenticated using (public.is_admin());
grant select, insert, update, delete on public.sp_simulados, public.sp_gabaritos to authenticated;
grant select, delete on public.sp_envios to authenticated;
grant usage, select on sequence public.sp_simulados_id_seq to authenticated;

-- Arquivos: bucket privado; a prova só pode ser baixada a partir da abertura, a resolução só depois do encerramento.
insert into storage.buckets(id,name,public) values ('simulados','simulados',false) on conflict (id) do nothing;
create or replace function public.sp_pode_baixar(p_nome text) returns boolean language sql stable security definer set search_path=public as $$
  select public.is_staff() or (public.is_allowed() and exists(select 1 from sp_simulados s where s.ativo and (
    (s.prova = p_nome and now() >= s.abre) or (s.resolucao = p_nome and now() >= s.fecha))))
$$;
drop policy if exists sp_arq_le on storage.objects;
create policy sp_arq_le on storage.objects for select to authenticated using (bucket_id='simulados' and public.sp_pode_baixar(name));
drop policy if exists sp_arq_adm on storage.objects;
create policy sp_arq_adm on storage.objects for all to authenticated using (bucket_id='simulados' and public.is_admin()) with check (bucket_id='simulados' and public.is_admin());

-- e-mail de quem está agindo: o próprio aluno, ou o admin agindo por um aluno (Ver como aluno)
create or replace function public.sp_quem(p_email text) returns text language sql stable security definer set search_path=public as $$
  select case when p_email is not null and p_email <> '' and public.is_admin() then lower(p_email) else public.eu_email() end
$$;

-- 17/12: gabarito lançado em tabela pelo professor; '?' = questão ainda sem letra. Só aparece para o aluno com o gabarito completo.
create or replace function public.sp_gab_ok(p_sim bigint) returns boolean language sql stable security definer set search_path=public as $$
  select exists(select 1 from sp_simulados s join sp_gabaritos g on g.sim=s.id where s.id=p_sim and s.nq>0 and length(g.letras)>=s.nq
    and position('?' in left(g.letras,s.nq))=0 and (g.letras_esp is null or position('?' in left(g.letras_esp,s.nq))=0))
$$;
grant execute on function public.sp_gab_ok(bigint) to authenticated;

-- Lista para o aluno: simulados ativos, situação, arquivos liberados e o meu resultado (classificação só depois do encerramento)
create or replace function public.sp_lista(p_email text default null) returns jsonb language plpgsql stable security definer set search_path=public as $$
declare e text := case when coalesce(p_email,'')<>'' and (lower(p_email)=public.eu_email() or public.staff_ve(p_email)) then lower(p_email) else public.eu_email() end; r jsonb;
begin
  if not (public.is_allowed() or public.is_staff()) then return '[]'::jsonb; end if;
  select coalesce(jsonb_agg(x order by x->>'abre' desc),'[]'::jsonb) into r from (
    select jsonb_build_object('id',s.id,'titulo',s.titulo,'abre',s.abre,'fecha',s.fecha,'duracao_min',s.duracao_min,'nq',s.nq,'alts',s.alts,'materias',s.materias,
      'aberto', now()>=s.abre, 'encerrado', now()>=s.fecha,
      'prova', case when now()>=s.abre then s.prova end,
      'resolucao', case when now()>=s.fecha then s.resolucao end,
      'envio', (select jsonb_build_object('questoes',v.questoes,'acertos',v.acertos,'disc',v.disc,'no_prazo',v.no_prazo,'enviado',v.enviado,'segundos',v.segundos,'lingua',v.lingua) from sp_envios v where v.sim=s.id and v.email=e),
      'classif', case when now()>=s.fecha then (
         select jsonb_build_object('pos', (select 1+count(*) from sp_envios o where o.sim=s.id and o.no_prazo and o.acertos > v.acertos),
                                   'total', (select count(*) from sp_envios o where o.sim=s.id and o.no_prazo),
                                   'media', (select round(avg(o.acertos)::numeric,1) from sp_envios o where o.sim=s.id and o.no_prazo),
                                   'no_prazo', v.no_prazo)
         from sp_envios v where v.sim=s.id and v.email=e) end) x
    from sp_simulados s where s.ativo and public.sp_gab_ok(s.id)) t;
  return r;
end $$;

-- Envio da folha de respostas: corrige, grava em simulados + sessoes + sp_envios. Devolve só a nota.
create or replace function public.sp_enviar(p_sim bigint, p_resp text, p_lingua text, p_seg int, p_inicio timestamptz, p_fim timestamptz,
  p_pausas int default 0, p_pausa_seg int default 0, p_cron boolean default false, p_email text default null) returns jsonb
language plpgsql security definer set search_path=public as $$
declare e text := public.sp_quem(p_email); s sp_simulados; g sp_gabaritos; i int; gl text; rl text; m text; ok boolean; esp boolean;
  d jsonb := '{}'::jsonb; q int := 0; a int := 0; f jsonb; vest int; sid bigint; ses bigint; resp text; seg int; ini timestamptz; fim timestamptz;
begin
  if e = '' or not (public.is_admin() or (public.is_allowed() and e = public.eu_email())) then raise exception 'Sem permissão para enviar.'; end if;
  select * into s from sp_simulados where id=p_sim and ativo;
  if not found then raise exception 'Simulado não encontrado.'; end if;
  if now() < s.abre then raise exception 'Este simulado ainda não abriu.'; end if;
  if exists(select 1 from sp_envios where sim=p_sim and email=e) then raise exception 'Você já enviou as respostas deste simulado.'; end if;
  select * into g from sp_gabaritos where sim=p_sim;
  if not found or not public.sp_gab_ok(p_sim) then raise exception 'O gabarito deste simulado ainda não foi lançado. Avise o Prof. Jazz.'; end if;
  resp := upper(rpad(coalesce(p_resp,''), s.nq, '-'));
  esp := lower(coalesce(p_lingua,'')) like 'esp%';
  for i in 1..s.nq loop
    m := null;
    for f in select * from jsonb_array_elements(s.materias) loop
      if i between (f->>'de')::int and (f->>'ate')::int then m := f->>'m'; end if;
    end loop;
    m := coalesce(m,'Outras');
    gl := upper(substr(g.letras,i,1));
    if m = 'Língua estrangeira' then
      if esp and coalesce(g.letras_esp,'') <> '' then gl := upper(substr(g.letras_esp,i,1)); end if;
      m := case when esp then 'Espanhol' else 'Inglês' end;
    end if;
    rl := substr(resp,i,1);
    ok := gl = '*' or (rl = gl and rl ~ '[A-E]');
    q := q + 1; if ok then a := a + 1; end if;
    d := jsonb_set(d, array[m], jsonb_build_object('q', coalesce((d->m->>'q')::int,0)+1, 'a', coalesce((d->m->>'a')::int,0)+(case when ok then 1 else 0 end),
                                                 'e', coalesce((d->m->>'e')::int,0)+(case when ok then 0 else 1 end)));
  end loop;
  seg := greatest(0, least(coalesce(p_seg,0), 43200));
  fim := least(coalesce(p_fim, now()), now());
  ini := coalesce(p_inicio, fim - make_interval(secs => seg));
  if ini > fim then ini := fim - make_interval(secs => seg); end if;
  select id into vest from vestibulares where nome ilike 'UFU%' order by ordem limit 1;
  insert into simulados(email,tipo,origem,vestibular,titulo,inicio,fim,segundos,pausas,pausa_seg,disc,questoes,acertos)
    values (e, case when q>=45 then 'completo' else 'micro' end, case when p_cron then 'sala' else 'manual' end, vest,
            left('Simulado PREPARA UFU · '||s.titulo,120), ini, fim, seg, coalesce(p_pausas,0), coalesce(p_pausa_seg,0),
            (select coalesce(jsonb_object_agg(k, jsonb_build_object('q',(v->>'q')::int,'a',(v->>'a')::int)),'{}'::jsonb) from jsonb_each(d) x(k,v)), q, a)
    returning id into sid;
  -- Dashboard: questões por matéria; sem cronômetro conta como estudo extra (não soma nas horas cronometradas dos troféus)
  insert into sessoes(email,inicio,fim,segundos,tipo,materia,assunto,questoes,acertos,erros,detalhe)
    values (e, ini, fim, seg, 'questoes', 'Simulado', left('Simulado PREPARA UFU · '||s.titulo,200), q, a, q-a,
            jsonb_build_object('simulado',true,'prepara',p_sim,'disc',d,'extra', not coalesce(p_cron,false)))
    returning id into ses;
  insert into sp_envios(sim,email,lingua,respostas,questoes,acertos,disc,no_prazo,cronometrado,segundos,simulado_id,sessao_id)
    values (p_sim, e, case when exists(select 1 from jsonb_array_elements(s.materias) z where z->>'m'='Língua estrangeira') then case when esp then 'Espanhol' else 'Inglês' end end,
            resp, q, a, d, now() <= s.fecha, coalesce(p_cron,false), seg, sid, ses);
  return jsonb_build_object('questoes',q,'acertos',a,'no_prazo',now()<=s.fecha,'fecha',s.fecha);
end $$;

-- Correção questão a questão: só depois do encerramento (a equipe vê sempre)
create or replace function public.sp_correcao(p_sim bigint, p_email text default null) returns jsonb language plpgsql stable security definer set search_path=public as $$
declare e text := lower(coalesce(nullif(p_email,''), public.eu_email())); s sp_simulados; g sp_gabaritos; v sp_envios; i int; m text; gl text; f jsonb; out jsonb := '[]'::jsonb; esp boolean;
begin
  if e <> public.eu_email() and not public.staff_ve(e) then raise exception 'Sem permissão.'; end if;
  select * into s from sp_simulados where id=p_sim;
  if not found then return null; end if;
  if now() < s.fecha and not public.is_staff() then raise exception 'A correção questão a questão aparece depois do encerramento.'; end if;
  select * into v from sp_envios where sim=p_sim and email=e;
  if not found then return null; end if;
  select * into g from sp_gabaritos where sim=p_sim;
  esp := coalesce(v.lingua,'') = 'Espanhol';
  for i in 1..s.nq loop
    m := null;
    for f in select * from jsonb_array_elements(s.materias) loop
      if i between (f->>'de')::int and (f->>'ate')::int then m := f->>'m'; end if;
    end loop;
    m := coalesce(m,'Outras');
    gl := upper(substr(g.letras,i,1));
    if m = 'Língua estrangeira' then
      if esp and coalesce(g.letras_esp,'') <> '' then gl := upper(substr(g.letras_esp,i,1)); end if;
      m := case when esp then 'Espanhol' else 'Inglês' end;
    end if;
    out := out || jsonb_build_object('n',i,'m',m,'g',gl,'r',substr(v.respostas,i,1),'ok', gl='*' or substr(v.respostas,i,1)=gl);
  end loop;
  return out;
end $$;

-- Resultados para a equipe: todos os envios com nome e classificação (só no prazo entra na classificação)
create or replace function public.sp_resultados(p_sim bigint) returns jsonb language plpgsql stable security definer set search_path=public as $$
begin
  if not public.is_staff() then raise exception 'Sem permissão.'; end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('email',v.email,
      'nome', coalesce((select nullif(a.nome,'') from allowed_emails a where a.email=v.email),(select nullif(m.nome,'') from mentorados m where lower(m.email)=v.email),v.email),
      'acertos',v.acertos,'questoes',v.questoes,'disc',v.disc,'no_prazo',v.no_prazo,'enviado',v.enviado,'segundos',v.segundos,'cronometrado',v.cronometrado,
      'pos', case when v.no_prazo then (select 1+count(*) from sp_envios o where o.sim=v.sim and o.no_prazo and o.acertos>v.acertos) end)
    order by v.no_prazo desc, v.acertos desc, v.enviado),'[]'::jsonb) from sp_envios v where v.sim=p_sim and public.staff_ve(v.email));
end $$;

-- Excluir um envio (só o admin): apaga também o registro em simulados e a sessão gerada
create or replace function public.sp_apagar_envio(p_sim bigint, p_email text) returns void language plpgsql security definer set search_path=public as $$
declare v sp_envios;
begin
  if not public.is_admin() then raise exception 'Sem permissão.'; end if;
  select * into v from sp_envios where sim=p_sim and email=lower(p_email);
  if not found then return; end if;
  delete from simulados where id=v.simulado_id;
  delete from sessoes where id=v.sessao_id;
  delete from sp_envios where id=v.id;
end $$;

revoke all on function public.sp_enviar(bigint,text,text,int,timestamptz,timestamptz,int,int,boolean,text) from public, anon;
grant execute on function public.sp_lista(text), public.sp_enviar(bigint,text,text,int,timestamptz,timestamptz,int,int,boolean,text),
  public.sp_correcao(bigint,text), public.sp_resultados(bigint), public.sp_apagar_envio(bigint,text), public.sp_pode_baixar(text), public.sp_quem(text) to authenticated;

-- 17/12/2026: simulado enviado depois do encerramento também não conta no Ranking da turma (só no desempenho do aluno).
-- Aplicado em ranking_turma: no CTE "ses" foi acrescentado
--   and not exists(select 1 from sp_envios v where v.sessao_id = s.id and not v.no_prazo)
-- Painel de resultados (17/12/2026): equipe vê sempre (turma + aluno escolhido); aluno só depois do encerramento (ele + turma; classificação top 10 com nome abreviado).
create or replace function public.sp_painel(p_sim bigint, p_email text default null) returns jsonb
language plpgsql stable security definer set search_path=public as $$
declare vs sp_simulados; vg sp_gabaritos; vst boolean := public.is_staff(); ve text; vout jsonb;
begin
  select * into vs from sp_simulados where id=p_sim;
  if not found then return null; end if;
  if vst then ve := lower(nullif(p_email,''));
    if ve is not null and not public.staff_ve(ve) then ve := null; end if;
  else
    if not public.is_allowed() then raise exception 'Sem permissão.'; end if;
    if now() < vs.fecha then raise exception 'A análise completa aparece depois do encerramento do simulado.'; end if;
    ve := public.eu_email();
  end if;
  select * into vg from sp_gabaritos where sim=p_sim;
  with qm as (
    select i, coalesce((select f->>'m' from jsonb_array_elements(vs.materias) f where i between (f->>'de')::int and (f->>'ate')::int limit 1),'Outras') m
    from generate_series(1,vs.nq) i),
  env as (select v.*, coalesce((select nullif(a.nome,'') from allowed_emails a where a.email=v.email),(select nullif(mm.nome,'') from mentorados mm where lower(mm.email)=v.email),v.email) nome
          from sp_envios v where v.sim=p_sim),
  qa as (select v.email, v.no_prazo, qm.i, qm.m, substr(v.respostas,qm.i,1) r,
           case when qm.m='Língua estrangeira' and v.lingua='Espanhol' and coalesce(vg.letras_esp,'')<>'' then substr(vg.letras_esp,qm.i,1) else substr(vg.letras,qm.i,1) end gl
         from env v cross join qm),
  qok as (select *, (gl='*' or r=gl) ok from qa),
  turma_m as (select m, min(i) i0, count(distinct i) nq, round(100.0*avg(ok::int),1) pct from qok where no_prazo group by m),
  aluno_m as (select m, count(*) q, sum(ok::int) a, round(100.0*avg(ok::int),1) pct from qok where email=ve group by m),
  quest as (select qm.i, qm.m, substr(vg.letras,qm.i,1) g, case when qm.m='Língua estrangeira' then substr(coalesce(vg.letras_esp,''),qm.i,1) end ge,
             (select round(100.0*avg(ok::int),1) from qok o where o.i=qm.i and o.no_prazo) pct,
             (select jsonb_object_agg(r,n) from (select r, count(*) n from qok o where o.i=qm.i and o.no_prazo group by r) z) dist,
             (select jsonb_build_object('r',o.r,'ok',o.ok) from qok o where o.i=qm.i and o.email=ve) eu
           from qm),
  rk as (select v.*, case when v.no_prazo then 1+(select count(*) from env o where o.no_prazo and o.acertos>v.acertos) end pos from env v)
  select jsonb_build_object(
    'sim', jsonb_build_object('id',vs.id,'titulo',vs.titulo,'nq',vs.nq,'abre',vs.abre,'fecha',vs.fecha,'encerrado',now()>=vs.fecha,'materias',vs.materias),
    'turma', (select jsonb_build_object('n',count(*),'tarde',(select count(*) from env where not no_prazo),'media',round(avg(acertos)::numeric,1),
               'mediana',percentile_cont(0.5) within group (order by acertos),'max',max(acertos),'min',min(acertos),
               'pct',round(100.0*avg(acertos::numeric/nullif(questoes,0)),1),'tempo',round(avg(nullif(segundos,0))),
               'f70',count(*) filter (where acertos>=0.7*questoes),'f50',count(*) filter (where acertos>=0.5*questoes and acertos<0.7*questoes),'f0',count(*) filter (where acertos<0.5*questoes))
              from env where no_prazo),
    'hist', (select jsonb_agg(coalesce(n,0) order by b) from generate_series(0,9) b left join (select least(9,floor(10.0*acertos/nullif(questoes,0))::int) bb, count(*) n from env where no_prazo group by 1) h on h.bb=b),
    'materias', (select jsonb_agg(jsonb_build_object('m',t.m,'nq',t.nq,'turma',t.pct,'eu',a.pct,'eu_a',a.a,'eu_q',a.q) order by t.i0) from turma_m t left join aluno_m a on a.m=t.m),
    'materias_eu', (select jsonb_agg(jsonb_build_object('m',a.m,'q',a.q,'a',a.a,'pct',a.pct)) from aluno_m a),
    'questoes', (select jsonb_agg(jsonb_build_object('n',i,'m',m,'g',g,'ge',nullif(ge,''),'pct',pct,'dist',dist,'eu',eu) order by i) from quest),
    'ranking', (select jsonb_agg(x order by (x->>'pos')::int nulls last, (x->>'acertos')::int desc) from (
        select jsonb_build_object('pos',pos,'eu',email=ve,'acertos',acertos,'questoes',questoes,'no_prazo',no_prazo,'segundos',segundos,'enviado',enviado,
          'nome', case when vst then nome else (case when position(' ' in trim(nome))>0 then split_part(trim(nome),' ',1)||' '||left(split_part(trim(nome),' ',array_length(string_to_array(trim(nome),' '),1)),1)||'.' else split_part(trim(nome),' ',1) end) end,
          'email', case when vst then email end, 'disc', case when vst or email=ve then disc end) x
        from rk where vst or email=ve or (no_prazo and pos<=10)) z),
    'aluno', (select jsonb_build_object('email',v.email,'nome',v.nome,'acertos',v.acertos,'questoes',v.questoes,'no_prazo',v.no_prazo,'segundos',v.segundos,'enviado',v.enviado,'lingua',v.lingua,'pos',v.pos,
               'total',(select count(*) from env where no_prazo),
               'supera',(select count(*) from env o where o.no_prazo and o.acertos<v.acertos)) from rk v where v.email=ve)
  ) into vout;
  return vout;
end $$;
grant execute on function public.sp_painel(bigint,text) to authenticated;
