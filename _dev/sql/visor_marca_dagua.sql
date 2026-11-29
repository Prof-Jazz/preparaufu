-- 28/11/2026: nome de quem está logado (marca d'água nos materiais) e PDFs das videoaulas (Minhas Aulas, embaixo do fórum)
create or replace function public.meu_nome() returns text language sql stable security definer set search_path to 'public' as $$
  select coalesce(
    (select nullif(trim(nome),'') from public.mentorados where lower(email)=lower(eu_email()) limit 1),
    (select nullif(trim(nome),'') from public.allowed_emails where lower(email)=lower(eu_email()) limit 1),
    (select nullif(trim(nome),'') from public.assessores where lower(email)=lower(eu_email()) limit 1),
    (select nullif(trim(respostas->>'nome'),'') from public.checkup where lower(email)=lower(eu_email()) limit 1),
    '') $$;
grant execute on function public.meu_nome() to authenticated;

create table if not exists public.va_pdfs(id uuid primary key default gen_random_uuid(), aula uuid not null references public.va_aulas(id) on delete cascade,
  nome text not null, path text not null, tamanho bigint, ordem int default 0, criado timestamptz default now());
alter table public.va_pdfs enable row level security;
drop policy if exists va_pdfs_ler on public.va_pdfs;
create policy va_pdfs_ler on public.va_pdfs for select using (public.is_staff() or exists(select 1 from public.va_aulas a where a.id=aula and public.va_ve(a.curso)));
drop policy if exists va_pdfs_admin on public.va_pdfs;
create policy va_pdfs_admin on public.va_pdfs for all using (public.is_admin()) with check (public.is_admin());

-- arquivo do bucket materiais: também os PDFs das videoaulas que o aluno pode ver
create or replace function public.ve_arquivo(p text) returns boolean language sql stable security definer set search_path to 'public' as $function$
 select public.is_staff()
  or exists(select 1 from public.arquivos f left join public.aulas au on au.id = f.aula where f.path = p and public.minha_turma() = any(coalesce(f.turmas, au.turmas, '{}')))
  or exists(select 1 from public.m_arquivos ma where ma.path = p and ma.origem = 'materiais' and public.m_ve_pasta(ma.pasta))
  or exists(select 1 from public.va_pdfs vp join public.va_aulas a on a.id = vp.aula where vp.path = p and public.va_ve(a.curso)) $function$;
