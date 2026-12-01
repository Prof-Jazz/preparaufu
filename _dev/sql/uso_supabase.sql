-- 30/11/2026 — leitura diária do painel Usage do Supabase (egress, usuários ativos etc.)
-- Gravada todo dia pela tarefa agendada do Claude (SQL Editor, como postgres); só o admin lê.
-- admin_uso() passa a devolver também a última leitura em 'painel'.
create table if not exists public.uso_supabase(
  dia date primary key,
  lido_em timestamptz not null default now(),
  ciclo_ini date, ciclo_fim date,
  egress_gb numeric, egress_cache_gb numeric,
  mau int, storage_gb numeric, log_gb numeric);
alter table public.uso_supabase enable row level security;
drop policy if exists uso_supabase_admin on public.uso_supabase;
create policy uso_supabase_admin on public.uso_supabase for select using (public.is_admin());

create or replace function public.admin_uso() returns jsonb language sql stable security definer set search_path=public as $f$
 select case when not public.is_admin() then null else jsonb_build_object(
 'db', pg_database_size(current_database()),
 'arquivos', (select coalesce(sum((metadata->>'size')::bigint),0) from storage.objects),
 'buckets', (select jsonb_object_agg(bucket_id, s) from (select bucket_id, sum((metadata->>'size')::bigint) s from storage.objects group by bucket_id) x),
 'usuarios', (select count(*) from auth.users),
 'fotos_caderno', (select count(*) from storage.objects where bucket_id='caderno'),
 'fotos_vencidas', (select count(*) from public.caderno_erros where img like '%@%' and criado < now()-interval '60 days'),
 'painel', (select to_jsonb(u) from public.uso_supabase u order by dia desc limit 1)) end $f$;
grant execute on function public.admin_uso() to authenticated;

-- gravação diária (exemplo; a tarefa troca os números):
-- insert into public.uso_supabase(dia,ciclo_ini,ciclo_fim,egress_gb,egress_cache_gb,mau,storage_gb,log_gb)
-- values (current_date,'2026-11-24','2026-12-24',3.39,1.28,51,0.26,0.33)
-- on conflict (dia) do update set lido_em=now(),ciclo_ini=excluded.ciclo_ini,ciclo_fim=excluded.ciclo_fim,egress_gb=excluded.egress_gb,
--   egress_cache_gb=excluded.egress_cache_gb,mau=excluded.mau,storage_gb=excluded.storage_gb,log_gb=excluded.log_gb;
