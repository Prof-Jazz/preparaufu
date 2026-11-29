-- 29/11/2026: anotações do aluno nas questões do Banco (caneta, marca-texto, post-it, alternativas riscadas)
create table if not exists public.banco_anot(
  email text not null default lower(eu_email()), questao text not null,
  tracos jsonb not null default '[]', nota text, riscadas text[] not null default '{}',
  atualizado timestamptz not null default now(), primary key(email,questao));
alter table public.banco_anot enable row level security;
drop policy if exists banco_anot_dono on public.banco_anot;
create policy banco_anot_dono on public.banco_anot for all using (email = lower(eu_email())) with check (email = lower(eu_email()));

-- 29/11/2026: o administrador pode gravar no bucket banco (corrigir a versão editável docx/*.json pelo navegador)
create policy banco_admin_ins on storage.objects for insert to authenticated with check (bucket_id='banco' and public.is_admin());
create policy banco_admin_upd on storage.objects for update to authenticated using (bucket_id='banco' and public.is_admin()) with check (bucket_id='banco' and public.is_admin());
