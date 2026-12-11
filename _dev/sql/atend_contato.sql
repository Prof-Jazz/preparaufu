-- Atendimentos > Fichas: enviar ao aluno os horários livres por WhatsApp e e-mail (pedido do Prof. Jazz, 11/12/2026).
-- WhatsApp do aluno: o que a equipe digitou na ficha (aluno_contato) > WhatsApp da mentoria > celular do formulário de envio (envios, o mais recente).
-- aluno_contato.livres_em = última vez que a equipe mandou a mensagem com horários livres (aparece no cartão do aluno).
create table if not exists public.aluno_contato(
  email text primary key,
  whatsapp text,
  livres_em timestamptz,
  livres_por text,
  atualizado timestamptz not null default now());
alter table public.aluno_contato enable row level security;
drop policy if exists aluno_contato_staff on public.aluno_contato;
create policy aluno_contato_staff on public.aluno_contato for all to authenticated using (public.is_staff()) with check (public.is_staff());
grant select, insert, update, delete on public.aluno_contato to authenticated;

drop function if exists public.atend_alunos();
create function public.atend_alunos() returns table(email text, nome text, tipo text, whatsapp text, livres_em timestamptz)
language sql stable security definer set search_path=public as $$
  select x.e, max(x.n), string_agg(x.t, ' + ' order by x.t),
    coalesce(
      (select nullif(c.whatsapp,'') from aluno_contato c where lower(c.email)=lower(x.e)),
      (select nullif(m.whatsapp,'') from mentorados m where lower(m.email)=lower(x.e) and coalesce(m.whatsapp,'')<>'' limit 1),
      (select nullif(v.celular,'') from envios v where lower(v.email)=lower(x.e) and coalesce(v.celular,'')<>'' order by v.criado_em desc limit 1)),
    (select c.livres_em from aluno_contato c where lower(c.email)=lower(x.e))
  from (
    select a.email e, coalesce(nullif(a.nome,''),a.email) n, 'Assessoria' t from allowed_emails a where a.assessoria
    union all
    select m.email, coalesce(nullif(m.nome,''),m.email), 'Mentoria individual' from mentorados m where m.desativado_em is null
  ) x where is_staff() group by x.e order by 2
$$;
grant execute on function public.atend_alunos() to authenticated;

-- 11/12/2026: por qual canal e por quem os horários foram enviados (cartão do aluno e filtro "Sem mensagem")
alter table public.aluno_contato add column if not exists livres_wa_em timestamptz, add column if not exists livres_mail_em timestamptz;

-- 11/12/2026 (noite): registro de TODOS os envios de horários (antes só ficava o último em aluno_contato e um envio apagava o outro).
create table if not exists public.livres_envios(id bigserial primary key, email text not null, canal text not null, por text not null, em timestamptz not null default now());
create index if not exists livres_envios_email on public.livres_envios(lower(email), em desc);
alter table public.livres_envios enable row level security;
drop policy if exists livres_envios_staff on public.livres_envios;
create policy livres_envios_staff on public.livres_envios for all to authenticated using (public.is_staff()) with check (public.is_staff());
grant select, insert on public.livres_envios to authenticated;
grant usage on sequence public.livres_envios_id_seq to authenticated;
-- (carga inicial a partir de aluno_contato feita na hora da criação)

-- 11/12/2026: "mentoria" virou "assessoria" na plataforma (pedido do Prof. Jazz). Textos do banco trocados sem mudar nomes de tabelas/chaves:
--   atend_sync: título do encontro 'Assessoria com <nome>'; atend_alunos: tipo 'Assessoria individual'; nome do aluno exemplo 'Aluno Exemplo da Assessoria'.
--   (feito com replace() em pg_get_functiondef; chaves internas 'mentoria', tabelas mentorados/m_*, URL /mentoria/ continuam iguais)
