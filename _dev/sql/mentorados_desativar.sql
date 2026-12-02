-- 02/12/2026: Mentoria individual — desativar / reativar o acesso do aluno (ex.: mensalidade não paga).
-- Desativado: não entra mais na plataforma (is_mentorado e email_permitido ficam falsos), mas o histórico inteiro fica guardado
-- (plano, sessões, Banco, Caderno, encontros, pagamentos, troféus). O professor continua vendo tudo e reativa quando quiser.
alter table public.mentorados add column if not exists desativado_em timestamptz;

create or replace function public.is_mentorado() returns boolean
language sql stable security definer set search_path=public as $$
  select exists(select 1 from public.mentorados where email = lower(coalesce(auth.jwt()->>'email','')) and desativado_em is null)
$$;

create or replace function public.email_permitido(e text) returns boolean
language sql stable security definer set search_path=public as $$
  select lower(trim(e)) = 'jesrrael.santos@gmail.com'
      or exists (select 1 from public.allowed_emails where email = lower(trim(e)))
      or exists (select 1 from public.assessores where email = lower(trim(e)))
      or exists (select 1 from public.mentorados where email = lower(trim(e)) and desativado_em is null)
$$;

-- o próprio aluno descobre se o acesso dele está desativado (para a mensagem do login)
create or replace function public.acesso_desativado() returns boolean
language sql stable security definer set search_path=public as $$
  select exists(select 1 from public.mentorados where email = public.eu_email() and desativado_em is not null)
     and not public.is_allowed()
$$;
grant execute on function public.acesso_desativado() to authenticated;

drop function if exists public.m_lista();
create function public.m_lista()
returns table(email text, nome text, criado timestamptz, cadastrado boolean, ultimo_acesso timestamptz, checkup_em timestamptz, itens bigint, feitos bigint, proximo date, valor numeric, vencimento date, whatsapp text, desativado_em timestamptz)
language plpgsql stable security definer set search_path=public as $$
begin
  if not public.is_admin() then raise exception 'sem permissao'; end if;
  return query select m.email, m.nome, m.criado, (u.id is not null), u.last_sign_in_at, c.atualizado_em,
    (select count(*) from m_plano p where p.email=m.email), (select count(*) from m_plano_feito f where f.email=m.email),
    (select min(e.data) from m_encontros e where e.email=m.email and e.data>=current_date),
    m.valor, m.vencimento, coalesce(nullif(m.whatsapp,''), c.respostas->>'whats'), m.desativado_em
    from mentorados m left join auth.users u on lower(u.email)=m.email left join checkup c on c.email=m.email order by m.nome;
end $$;
grant execute on function public.m_lista() to authenticated;

-- quem está desativado sai da lista de quem pode ser agendado e do Ranking da turma
create or replace function public.atend_alunos() returns table(email text, nome text, tipo text)
language sql stable security definer set search_path=public as $$
  select e, max(n), string_agg(t, ' + ' order by t) from (
    select a.email e, coalesce(nullif(a.nome,''),a.email) n, 'Assessoria' t from allowed_emails a where a.assessoria
    union all
    select m.email, coalesce(nullif(m.nome,''),m.email), 'Mentoria individual' from mentorados m where m.desativado_em is null
  ) x where is_staff() group by e order by 2
$$;

do $$ declare d text;
begin
  d := pg_get_functiondef('public.ranking_turma(text,text)'::regprocedure);
  if position('desativado_em' in d) = 0 then
    d := replace(d, 'from mentorados) x', 'from mentorados where desativado_em is null) x');
    execute d;
  end if;
end $$;
