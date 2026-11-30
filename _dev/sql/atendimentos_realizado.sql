-- 30/11/2026 (noite): atendimento realizado + registro do que foi discutido (só a equipe vê) + ficha do aluno
alter table public.atendimentos add column if not exists realizado_em timestamptz;
alter table public.atendimentos add column if not exists realizado_por text;
alter table public.atendimentos add column if not exists registro text;   -- o que foi discutido (nunca vai para o aluno nem para m_encontros)

drop function if exists public.atend_lista(date,date);
create function public.atend_lista(p_de date, p_ate date) returns table(
  id uuid, email text, nome text, inicio timestamptz, fim timestamptz, link text, responsavel text, resp_nome text, obs text,
  cancelado boolean, visto_em timestamptz, origem text, enc_id bigint, realizado_em timestamptz, registro text)
language sql stable security definer set search_path=public as $$
  select a.id,a.email,case when a.email is null then null else coalesce((select nome from atend_alunos() z where z.email=a.email),a.email) end,a.inicio,a.fim,a.link,a.responsavel,atend_nome_resp(a.responsavel),a.obs,
         a.cancelado,a.visto_em,'atend',null::bigint,a.realizado_em,a.registro
    from atendimentos a
   where is_staff() and a.inicio >= (p_de::timestamp at time zone 'America/Sao_Paulo') and a.inicio < ((p_ate+1)::timestamp at time zone 'America/Sao_Paulo')
  union all
  select null,e.email,coalesce((select nome from mentorados m where m.email=e.email),e.email),
         ((e.data+coalesce(e.ini,'09:00'::time))::timestamp at time zone 'America/Sao_Paulo'),
         ((e.data+coalesce(e.fim,coalesce(e.ini,'09:00'::time)+interval '1 hour'))::timestamp at time zone 'America/Sao_Paulo'),
         e.link,'jesrrael.santos@gmail.com','Prof. Jazz',e.titulo,false,null,'encontro',e.id,null::timestamptz,e.combinados
    from m_encontros e
   where is_staff() and e.atend is null and e.data between p_de and p_ate
$$;
grant execute on function public.atend_lista(date,date) to authenticated;
-- meus_atendimentos / atend_alertas não devolvem registro nem realizado: o aluno não vê o registro.
