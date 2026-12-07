-- Atendimentos: "Salvar" e "Avisar aluno" separados (pedido do Prof. Jazz, 07/12/2026).
-- Salvar não avisa mais. O aluno só recebe o aviso (atend_alertas, em presenca.js) depois que a equipe clica "Avisar aluno",
-- que grava avisado_em. Mudança em algo que o aluno vê (aluno, dia/horário, link, quem atende, cancelado) zera
-- avisado_em e visto_em: o aviso antigo some e a equipe decide quando avisar de novo.
-- O lembrete do dia do atendimento (lembreteHoje em presenca.js) continua automático, independe disto.
-- Cancelar continua avisando (o site grava avisado_em junto com cancelado=true).
alter table public.atendimentos add column if not exists avisado_em timestamptz;
update public.atendimentos set avisado_em = coalesce(atualizado, criado, now()) where avisado_em is null and email is not null;  -- o que já existia já tinha sido avisado

create or replace function public.atend_touch() returns trigger language plpgsql as $$
begin
  new.atualizado := now();
  if tg_op='UPDATE' and (new.email is distinct from old.email or new.inicio is distinct from old.inicio or new.fim is distinct from old.fim or new.link is distinct from old.link or new.cancelado is distinct from old.cancelado or new.responsavel is distinct from old.responsavel) then
    new.visto_em := null;
    if new.avisado_em is not distinct from old.avisado_em then new.avisado_em := null; end if;  -- só continua avisado se o próprio update avisou
  end if;
  return new;
end $$;

create or replace function public.atend_alertas() returns table(id uuid, inicio timestamptz, fim timestamptz, link text, resp_nome text, cancelado boolean)
language sql stable security definer set search_path=public as $$
  select a.id,a.inicio,a.fim,a.link,atend_nome_resp(a.responsavel),a.cancelado
    from atendimentos a
   where a.email=eu_email() and a.avisado_em is not null and a.visto_em is null and a.fim > now()
   order by a.inicio
$$;

drop function if exists public.atend_lista(date,date);
create function public.atend_lista(p_de date, p_ate date) returns table(
  id uuid, email text, nome text, inicio timestamptz, fim timestamptz, link text, responsavel text, resp_nome text, obs text,
  cancelado boolean, visto_em timestamptz, origem text, enc_id bigint, realizado_em timestamptz, registro text, avisado_em timestamptz)
language sql stable security definer set search_path=public as $$
  select a.id,a.email,case when a.email is null then null else coalesce((select nome from atend_alunos() z where z.email=a.email),a.email) end,a.inicio,a.fim,a.link,a.responsavel,atend_nome_resp(a.responsavel),a.obs,
         a.cancelado,a.visto_em,'atend',null::bigint,a.realizado_em,a.registro,a.avisado_em
    from atendimentos a
   where is_staff() and a.inicio >= (p_de::timestamp at time zone 'America/Sao_Paulo') and a.inicio < ((p_ate+1)::timestamp at time zone 'America/Sao_Paulo')
  union all
  select null,e.email,coalesce((select nome from mentorados m where m.email=e.email),e.email),
         ((e.data+coalesce(e.ini,'09:00'::time))::timestamp at time zone 'America/Sao_Paulo'),
         ((e.data+coalesce(e.fim,coalesce(e.ini,'09:00'::time)+interval '1 hour'))::timestamp at time zone 'America/Sao_Paulo'),
         e.link,'jesrrael.santos@gmail.com','Prof. Jazz',e.titulo,false,null,'encontro',e.id,null::timestamptz,e.combinados,null::timestamptz
    from m_encontros e
   where is_staff() and e.atend is null and e.data between p_de and p_ate
$$;
grant execute on function public.atend_lista(date,date) to authenticated;
