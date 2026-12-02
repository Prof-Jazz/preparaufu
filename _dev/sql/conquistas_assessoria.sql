-- 02/12/2026: Conquistas (troféus) só para quem tem Assessoria completa ou mentoria individual (e o aluno exemplo).
-- O avatar continua para todos. Aluno só do Curso de Matemática não vê troféus (cabeçalho, avisos, Minhas Conquistas, Dashboard).
create or replace function public.tem_conquistas(e text) returns boolean
language sql stable security definer set search_path=public as $$
  select lower(e) = 'exemplo@preparaufu.com.br'
      or exists (select 1 from public.mentorados where lower(email) = lower(e))
      or exists (select 1 from public.allowed_emails where lower(email) = lower(e) and assessoria)
$$;

-- p_email: a equipe no "Ver como aluno" informa o aluno visto
create or replace function public.conquistas_liberadas(p_email text default null) returns boolean
language sql stable security definer set search_path=public as $$
  select public.tem_conquistas(case when p_email is not null and public.is_staff() then p_email else public.eu_email() end)
$$;
grant execute on function public.conquistas_liberadas(text) to authenticated;

-- Comportamento da turma > Conquistas da turma: só quem tem Conquistas
do $$ declare d text;
begin
  d := pg_get_functiondef('public.trofeus_turma()'::regprocedure);
  if position('tem_conquistas' in d) = 0 then
    d := replace(d, 'and staff_ve(ta.email)', 'and staff_ve(ta.email) and tem_conquistas(ta.email)');
    execute d;
  end if;
end $$;
