-- Limite de atendimentos COM ALUNO por mês, por pessoa da equipe (pedido do Prof. Jazz, 11/12/2026: Manu = 10/mês).
-- Horários livres não contam. Só o admin altera a tabela.
create table if not exists public.atend_limites(responsavel text primary key, max_mes int not null);
alter table public.atend_limites enable row level security;
drop policy if exists atend_limites_le on public.atend_limites;
create policy atend_limites_le on public.atend_limites for select to authenticated using (public.is_staff());
drop policy if exists atend_limites_admin on public.atend_limites;
create policy atend_limites_admin on public.atend_limites for all to authenticated using (public.is_admin()) with check (public.is_admin());
grant select, insert, update, delete on public.atend_limites to authenticated;
insert into public.atend_limites values ('manu.rmoura@icloud.com',10) on conflict (responsavel) do update set max_mes=excluded.max_mes;

create or replace function public.atend_limite_chk() returns trigger language plpgsql security definer set search_path=public as $$
declare lim int; n int; m0 timestamptz; m1 timestamptz;
begin
  if new.email is null or coalesce(new.cancelado,false) then return new; end if;
  -- 15/12/2026: o Prof. Jazz (admin) pode marcar alunos para a assessora mesmo com o limite atingido
  if public.is_admin() then return new; end if;
  if tg_op='UPDATE' and old.email is not null and not coalesce(old.cancelado,false) and old.responsavel=new.responsavel
     and date_trunc('month',old.inicio at time zone 'America/Sao_Paulo')=date_trunc('month',new.inicio at time zone 'America/Sao_Paulo') then return new; end if;
  select max_mes into lim from atend_limites where responsavel=new.responsavel;
  if lim is null then return new; end if;
  m0 := date_trunc('month',new.inicio at time zone 'America/Sao_Paulo') at time zone 'America/Sao_Paulo';
  m1 := (date_trunc('month',new.inicio at time zone 'America/Sao_Paulo') + interval '1 month') at time zone 'America/Sao_Paulo';
  select count(*) into n from atendimentos where responsavel=new.responsavel and email is not null and not coalesce(cancelado,false)
    and inicio>=m0 and inicio<m1 and id<>new.id;
  if n>=lim then raise exception 'Você atingiu o seu limite de atendimentos no mês (% de %).', n, lim using errcode='P0001'; end if;
  return new;
end $$;
drop trigger if exists atend_limite on public.atendimentos;
create trigger atend_limite before insert or update on public.atendimentos for each row execute function public.atend_limite_chk();
