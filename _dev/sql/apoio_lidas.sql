-- Salinha de Apoio: balãozinho do menu = mensagens NÃO LIDAS por aquela pessoa, como no WhatsApp (pedido do Prof. Jazz, 08/12/2026).
-- Cada pessoa tem um marcador (último id lido); abrir a Salinha marca como lidas. As próprias mensagens não contam.
-- (apoio_espera continua existindo só para manter foto/áudio de mensagem sem resposta.)
create table if not exists public.apoio_lidas(email text primary key, ultimo bigint not null default 0, em timestamptz not null default now());
alter table public.apoio_lidas enable row level security;  -- sem políticas: só pelas funções abaixo

create or replace function public.apoio_nao_lidas() returns int language sql stable security definer set search_path=public as $$
  select case when not public.is_allowed() then 0 else (
    select count(*)::int from apoio_posts p
    where p.id > greatest(public.apoio_corte(), coalesce((select ultimo from apoio_lidas where email=public.eu_email()),0))
      and p.autor <> public.eu_email()) end
$$;
grant execute on function public.apoio_nao_lidas() to authenticated;

create or replace function public.apoio_li(p_ate bigint) returns void language sql security definer set search_path=public as $$
  insert into apoio_lidas(email, ultimo, em)
  select public.eu_email(), least(p_ate, (select coalesce(max(id),0) from apoio_posts)), now()
  where public.is_allowed() and public.eu_email() is not null
  on conflict (email) do update set ultimo = greatest(apoio_lidas.ultimo, excluded.ultimo), em = now()
$$;
grant execute on function public.apoio_li(bigint) to authenticated;
