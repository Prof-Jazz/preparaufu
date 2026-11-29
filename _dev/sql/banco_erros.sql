-- 29/11/2026: aluno avisa o Prof. Jazz de erro numa questão do Banco
create table if not exists public.banco_erros(
  id bigint generated always as identity primary key,
  email text not null default lower(eu_email()), nome text default public.meu_nome(),
  questao text not null, tipo text not null, texto text,
  criado timestamptz not null default now(),
  status text not null default 'aberto' check (status in ('aberto','corrigido','nao_erro')),
  resposta text, resolvido timestamptz, visto boolean not null default false);
alter table public.banco_erros enable row level security;
drop policy if exists be_ins on public.banco_erros; create policy be_ins on public.banco_erros for insert with check (email = lower(eu_email()) and status='aberto');
drop policy if exists be_sel on public.banco_erros; create policy be_sel on public.banco_erros for select using (email = lower(eu_email()) or public.is_admin());
drop policy if exists be_adm on public.banco_erros; create policy be_adm on public.banco_erros for update using (public.is_admin()) with check (public.is_admin());
drop policy if exists be_del on public.banco_erros; create policy be_del on public.banco_erros for delete using (public.is_admin() or (email = lower(eu_email()) and status='aberto'));
-- alerta: admin = avisos em aberto; aluno = respostas ainda não vistas
create or replace function public.banco_erros_alertas() returns json language sql stable security definer set search_path to 'public' as $$
  select case when public.is_admin() then
    json_build_object('papel','prof','n',(select count(*) from banco_erros where status='aberto'),
      'ultima',(select json_build_object('nome',nome,'questao',questao,'tipo',tipo) from banco_erros where status='aberto' order by criado desc limit 1))
  else json_build_object('papel','aluno','n',(select count(*) from banco_erros where email=lower(eu_email()) and status<>'aberto' and not visto),
      'ultima',(select json_build_object('questao',questao,'status',status) from banco_erros where email=lower(eu_email()) and status<>'aberto' and not visto order by resolvido desc limit 1)) end $$;
create or replace function public.banco_erros_vi() returns void language sql security definer set search_path to 'public' as $$
  update banco_erros set visto=true where email=lower(eu_email()) and status<>'aberto' and not visto $$;
grant execute on function public.banco_erros_alertas(), public.banco_erros_vi() to authenticated;
