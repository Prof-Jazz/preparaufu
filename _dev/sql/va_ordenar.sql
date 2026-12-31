-- 31/12/2026 — Minhas Aulas: grava de uma vez a ordem arrastada pelo professor (seções, grupos e aulas).
-- p_cursos: ids das seções na ordem da tela. p_aulas: [{"id":uuid,"modulo":texto|null}] na ordem da tela (uma seção por vez).
create or replace function public.va_ordenar(p_cursos uuid[] default null, p_aulas jsonb default null)
returns void language plpgsql security invoker set search_path=public as $$
begin
  if not public.is_admin() then raise exception 'Só o professor pode mudar a ordem.'; end if;
  if p_cursos is not null then
    update va_cursos c set ordem=x.n from unnest(p_cursos) with ordinality x(id,n) where c.id=x.id and c.ordem is distinct from x.n;
  end if;
  if p_aulas is not null then
    update va_aulas a set ordem=x.n, modulo=nullif(trim(x.j->>'modulo'),'')
      from jsonb_array_elements(p_aulas) with ordinality x(j,n) where a.id=(x.j->>'id')::uuid;
  end if;
end $$;
revoke execute on function public.va_ordenar(uuid[],jsonb) from public, anon;
grant execute on function public.va_ordenar(uuid[],jsonb) to authenticated;
