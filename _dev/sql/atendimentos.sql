-- Atendimentos (agenda da equipe: Prof. Jazz e assessora). 30/11/2026
create table if not exists public.atendimentos(
  id uuid primary key default gen_random_uuid(),
  email text not null,                 -- aluno
  inicio timestamptz not null,
  fim timestamptz not null,
  link text,
  responsavel text not null,           -- e-mail de quem atende (admin ou assessor)
  obs text,                            -- observação interna (o aluno não vê)
  cancelado boolean not null default false,
  visto_em timestamptz,                -- quando o aluno viu o aviso
  criado_por text default lower(coalesce(auth.jwt()->>'email','')),
  criado timestamptz not null default now(),
  atualizado timestamptz not null default now(),
  check (fim > inicio)
);
create index if not exists atend_email_idx on public.atendimentos(email, inicio);
create index if not exists atend_inicio_idx on public.atendimentos(inicio);
alter table public.atendimentos enable row level security;
drop policy if exists atend_staff on public.atendimentos;
create policy atend_staff on public.atendimentos for all using (is_staff()) with check (is_staff());

-- encontros da mentoria individual ligados ao atendimento (unificação)
alter table public.m_encontros add column if not exists atend uuid unique;

-- mantém atualizado_em; nova alteração volta a avisar o aluno
create or replace function public.atend_touch() returns trigger language plpgsql as $$
begin
  new.atualizado := now();
  if tg_op='UPDATE' and (new.inicio is distinct from old.inicio or new.fim is distinct from old.fim or new.link is distinct from old.link or new.cancelado is distinct from old.cancelado or new.responsavel is distinct from old.responsavel) then
    new.visto_em := null;
  end if;
  return new;
end $$;
drop trigger if exists atend_touch on public.atendimentos;
create trigger atend_touch before insert or update on public.atendimentos for each row execute function public.atend_touch();

create or replace function public.atend_nome_resp(p text) returns text language sql stable security definer set search_path=public as $$
  select case when p='jesrrael.santos@gmail.com' then 'Prof. Jazz'
              else coalesce((select split_part(nome,' ',1) from assessores where email=p),'Equipe PREPARA UFU') end
$$;

-- sincroniza com m_encontros quando o aluno é mentorado
create or replace function public.atend_sync() returns trigger language plpgsql security definer set search_path=public as $$
declare r record;
begin
  if tg_op='DELETE' then delete from m_encontros where atend=old.id; return old; end if;
  r := new;
  if r.cancelado or not exists(select 1 from mentorados where email=r.email) then
    delete from m_encontros where atend=r.id; return new;
  end if;
  if tg_op='UPDATE' and old.email is distinct from new.email then delete from m_encontros where atend=r.id; end if;
  insert into m_encontros(email,data,ini,fim,titulo,link,combinados,atend)
  values (r.email,(r.inicio at time zone 'America/Sao_Paulo')::date,(r.inicio at time zone 'America/Sao_Paulo')::time,(r.fim at time zone 'America/Sao_Paulo')::time,
          'Mentoria com '||atend_nome_resp(r.responsavel),r.link,null,r.id)
  on conflict (atend) do update set email=excluded.email,data=excluded.data,ini=excluded.ini,fim=excluded.fim,titulo=excluded.titulo,link=excluded.link;
  return new;
end $$;
drop trigger if exists atend_sync on public.atendimentos;
create trigger atend_sync after insert or update or delete on public.atendimentos for each row execute function public.atend_sync();

-- equipe: alunos que podem ser agendados (Assessoria + mentoria individual)
create or replace function public.atend_alunos() returns table(email text, nome text, tipo text)
language sql stable security definer set search_path=public as $$
  select e, max(n), string_agg(t, ' + ' order by t) from (
    select a.email e, coalesce(nullif(a.nome,''),a.email) n, 'Assessoria' t from allowed_emails a where a.assessoria
    union all
    select m.email, coalesce(nullif(m.nome,''),m.email), 'Mentoria individual' from mentorados m
  ) x where is_staff() group by e order by 2
$$;

-- equipe: atendimentos do período (+ encontros da mentoria cadastrados direto na área da mentoria)
create or replace function public.atend_lista(p_de date, p_ate date) returns table(
  id uuid, email text, nome text, inicio timestamptz, fim timestamptz, link text, responsavel text, resp_nome text, obs text,
  cancelado boolean, visto_em timestamptz, origem text, enc_id bigint)
language sql stable security definer set search_path=public as $$
  select a.id,a.email,coalesce((select nome from atend_alunos() z where z.email=a.email),a.email),a.inicio,a.fim,a.link,a.responsavel,atend_nome_resp(a.responsavel),a.obs,
         a.cancelado,a.visto_em,'atend',null::bigint
    from atendimentos a
   where is_staff() and a.inicio >= (p_de::timestamp at time zone 'America/Sao_Paulo') and a.inicio < ((p_ate+1)::timestamp at time zone 'America/Sao_Paulo')
  union all
  select null,e.email,coalesce((select nome from mentorados m where m.email=e.email),e.email),
         ((e.data+coalesce(e.ini,'09:00'::time))::timestamp at time zone 'America/Sao_Paulo'),
         ((e.data+coalesce(e.fim,coalesce(e.ini,'09:00'::time)+interval '1 hour'))::timestamp at time zone 'America/Sao_Paulo'),
         e.link,'jesrrael.santos@gmail.com','Prof. Jazz',e.titulo,false,null,'encontro',e.id
    from m_encontros e
   where is_staff() and e.atend is null and e.data between p_de and p_ate
$$;

-- aluno: os seus atendimentos (sem a observação interna). A equipe pode pedir os de um aluno (Ver como aluno).
create or replace function public.meus_atendimentos(p_email text default null) returns table(
  id uuid, inicio timestamptz, fim timestamptz, link text, resp_nome text, cancelado boolean, visto boolean)
language sql stable security definer set search_path=public as $$
  select a.id,a.inicio,a.fim,a.link,atend_nome_resp(a.responsavel),a.cancelado,a.visto_em is not null
    from atendimentos a
   where a.email = case when p_email is not null and is_staff() then lower(p_email) else eu_email() end
     and a.fim > now() - interval '60 days'
   order by a.inicio
$$;

-- aluno: avisos ainda não vistos (novo, remarcado ou cancelado)
create or replace function public.atend_alertas() returns table(id uuid, inicio timestamptz, fim timestamptz, link text, resp_nome text, cancelado boolean)
language sql stable security definer set search_path=public as $$
  select a.id,a.inicio,a.fim,a.link,atend_nome_resp(a.responsavel),a.cancelado
    from atendimentos a
   where a.email=eu_email() and a.visto_em is null and a.fim > now()
   order by a.inicio
$$;

create or replace function public.atend_visto(p_ids uuid[]) returns void language sql security definer set search_path=public as $$
  update atendimentos set visto_em=now() where id = any(p_ids) and email=eu_email();
$$;
-- o update acima passa pelo atend_touch: só zera visto_em quando muda horário/link/cancelamento, então marcar visto não reabre o aviso

grant execute on function public.atend_alunos(), public.atend_lista(date,date), public.meus_atendimentos(text), public.atend_alertas(), public.atend_visto(uuid[]), public.atend_nome_resp(text) to authenticated;

-- 30/11/2026 (tarde): horário livre, sem aluno (email null) para montar a disponibilidade e atribuir depois.
-- Aplicado: alter column email drop not null; atend_touch passa a zerar visto_em também quando muda o aluno;
-- atend_sync ignora horário sem aluno; atend_lista devolve nome null para horário livre (ver versões atuais no banco).
alter table public.atendimentos alter column email drop not null;
