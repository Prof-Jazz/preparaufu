-- 02/01/2027 — Comportamento da turma: todos os dados numa chamada só (antes: 15 leituras em sequência, com a regra de acesso conferida linha a linha).
-- Linhas compactas (e = e-mail): s=[e,inicio_ms,segundos,tipo,materia,questoes,acertos,disc,fim_ms]; a=[e,dia]; b=[e,criado_ms,materia,correta 0/1].
create or replace function public.turma_dados() returns json language plpgsql stable security definer set search_path=public as $$
declare r json;
begin
  if not public.is_staff() then raise exception 'sem permissao'; end if;
  with al as materialized (select lower(email) em, (row_number() over (order by email))::int-1 i from allowed_emails)
  select json_build_object(
    'e',(select json_agg(em order by i) from al),
    's',(select coalesce(json_agg(json_build_array(al.i,(extract(epoch from s.inicio)*1000)::bigint,s.segundos,s.tipo,s.materia,coalesce(s.questoes,0),coalesce(s.acertos,0),s.detalhe->'disc',(extract(epoch from s.fim)*1000)::bigint) order by s.inicio),'[]') from sessoes s join al on al.em=lower(s.email)),
    'a',(select coalesce(json_agg(json_build_array(al.i,c.dia)),'[]') from acessos c join al on al.em=lower(c.email)),
    'b',(select coalesce(json_agg(json_build_array(al.i,(extract(epoch from b.criado)*1000)::bigint,b.materia,case when b.correta then 1 else 0 end) order by b.criado),'[]') from banco_resp b join al on al.em=lower(b.email))
  ) into r;
  return r;
end $$;
revoke execute on function public.turma_dados() from public, anon;
grant execute on function public.turma_dados() to authenticated;
