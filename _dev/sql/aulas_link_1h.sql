-- 24/12/2026: o link do Meet só chega ao aluno de 1 hora antes do início até 1 hora depois do fim da aula (pedido do Jazz:
-- ninguém pode guardar todos os links e cancelar o curso). A trava é no banco: o aluno não lê mais a tabela `aulas`
-- (só a equipe) e recebe as aulas por aulas_lista(), que devolve link = null fora do horário.
create or replace function public.aula_link_aberto(d date, i time, f time) returns boolean
language sql stable set search_path to 'public' as $$
  select (now() at time zone 'America/Sao_Paulo') between
         (d + coalesce(i, time '00:00')) - interval '1 hour'
     and (case when f is not null then d + f when i is not null then d + i + interval '2 hours' else d + time '23:59' end) + interval '1 hour'
$$;
create or replace function public.aulas_lista() returns setof jsonb
language sql stable security definer set search_path to 'public' as $$
  select jsonb_build_object('id',a.id,'data',a.data,'ini',a.ini,'fim',a.fim,'tipo',a.tipo,'titulo',a.titulo,'professor',a.professor,
         'descricao',a.descricao,'turmas',a.turmas,'criado_em',a.criado_em,'atualizado_em',a.atualizado_em,
         'tem_link',coalesce(a.link,'')<>'',
         'link',case when public.is_staff() or public.aula_link_aberto(a.data,a.ini,a.fim) then a.link end)
  from public.aulas a where public.is_staff() or public.ve_turmas(a.turmas)
  order by a.data, a.ini nulls first
$$;
revoke all on function public.aulas_lista() from public, anon;
grant execute on function public.aulas_lista() to authenticated;
-- depois de publicar as páginas que usam aulas_lista():
drop policy if exists aulas_ler on public.aulas;
create policy aulas_ler on public.aulas for select using (public.is_staff());
