-- 28/12/2026: ranking_turma levava 4 a 4,7 s por período (cada resposta do banco era comparada com as sessões de TODOS os alunos).
-- Agora cruza só com as sessões do próprio aluno. Mesmas regras e mesmos números de antes.
create or replace function public.ranking_turma(p_periodo text default 'semana'::text, p_email text default null::text)
 returns table(pos_nome text, eu boolean, seg integer, questoes integer, acertos integer, dias integer, ofensiva integer, plano integer)
 language sql stable security definer set search_path to 'public'
as $function$
with par as materialized (
  select case when p_email is not null and is_staff() then lower(p_email) else lower(eu_email()) end as quem,
         case p_periodo when 'mes' then (date_trunc('month', now() at time zone 'America/Sao_Paulo') at time zone 'America/Sao_Paulo')
                        when 'geral' then timestamptz '2000-01-01'
                        else (date_trunc('week', now() at time zone 'America/Sao_Paulo') at time zone 'America/Sao_Paulo') end as de
), pode as materialized (select (is_allowed() or is_staff()) ok),
alunos as materialized (
  select e, max(n) n from (
    select lower(email) e, nullif(nome,'') n from allowed_emails
    union all select lower(email), nullif(nome,'') from mentorados where desativado_em is null) x
  where e <> 'jesrrael.santos@gmail.com' and e not in (select lower(email) from assessores)
    and (e <> 'exemplo@preparaufu.com.br' or e = (select quem from par))
    and (select ok from pode)
  group by e
),
ses as materialized (select lower(s.email) e, s.inicio, coalesce(s.fim, s.inicio + make_interval(secs => coalesce(s.segundos,0))) fim, s.segundos, s.materia, coalesce(s.questoes,0) q, coalesce(s.acertos,0) a
        from sessoes s where lower(s.email) in (select e from alunos)
          and not exists(select 1 from sp_envios v where v.sessao_id = s.id and not v.no_prazo)),
resp as materialized (select r.id, lower(r.email) e, r.criado, r.materia, r.correta from banco_resp r where lower(r.email) in (select e from alunos)),
-- cada resposta do período é cruzada só com as sessões do próprio aluno (hash por e-mail), não com as da turma toda
cruz as materialized (select r.id, bool_or(coalesce(s.materia = r.materia and s.q > 0, false)) dup
        from resp r join ses s on s.e = r.e and r.criado between s.inicio and s.fim
        where r.criado >= (select de from par) group by r.id),
br as materialized (select r.e, r.criado, coalesce(r.materia,'Outras') materia, r.correta, c.id is not null dentro, coalesce(c.dup,false) dup
       from resp r left join cruz c on c.id = r.id where r.criado >= (select de from par)),
bt as (select e, criado, materia, case when lag(criado) over w is null or lag(materia) over w <> materia or criado - lag(criado) over w > interval '15 minutes' then 1 else 0 end novo
       from br where not dentro window w as (partition by e order by criado)),
bg as (select e, criado, sum(novo) over (partition by e order by criado) g from bt),
btempo as (select e, sum(extract(epoch from max_c - min_c) + 180)::int s from (select e, g, min(criado) min_c, max(criado) max_c from bg group by e, g) z group by e),
sper as (select e, sum(coalesce(segundos,0))::int s, sum(q)::int q, sum(a)::int a from ses where inicio >= (select de from par) group by e),
bper as (select e, count(*) filter (where not dup)::int q, count(*) filter (where not dup and correta)::int a from br group by e),
dset as materialized (select e, (inicio at time zone 'America/Sao_Paulo')::date d from ses where coalesce(segundos,0) > 0 or q > 0
         union select e, (criado at time zone 'America/Sao_Paulo')::date from resp),
dper as (select e, count(*)::int n from dset where d >= ((select de from par) at time zone 'America/Sao_Paulo')::date group by e),
ilha as (select e, d, d - (row_number() over (partition by e order by d))::int k from dset),
ofen as (select distinct on (e) e, n from (select e, k, count(*)::int n, max(d) ult from ilha group by e, k) z
         where ult >= (now() at time zone 'America/Sao_Paulo')::date - 1 order by e, ult desc),
pl as (select e, count(*)::int n from (
         select lower(email) e, feito_em t from plano_feito union all select lower(email), criado from m_plano_feito) p
       where t >= (select de from par) group by e)
select case when position(' ' in trim(a.n)) > 0 then split_part(trim(a.n),' ',1)||' '||left(split_part(trim(a.n),' ',array_length(string_to_array(trim(a.n),' '),1)),1)||'.'
            else coalesce(split_part(trim(a.n),' ',1),'Aluno') end,
       a.e = (select quem from par),
       coalesce(sp.s,0) + coalesce(bt2.s,0), coalesce(sp.q,0) + coalesce(bp.q,0), coalesce(sp.a,0) + coalesce(bp.a,0),
       coalesce(dp.n,0), coalesce(o.n,0), coalesce(pl.n,0)
  from alunos a
  left join sper sp on sp.e=a.e left join btempo bt2 on bt2.e=a.e left join bper bp on bp.e=a.e
  left join dper dp on dp.e=a.e left join ofen o on o.e=a.e left join pl on pl.e=a.e
 where (select ok from pode)
$function$;
