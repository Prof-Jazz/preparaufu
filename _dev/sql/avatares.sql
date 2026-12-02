-- 02/12/2026 — AVATARES. Imagens em /img/avatares/256 e /96 (avatar-01-coruja … avatar-60-corredor; avatar-professor-jazz só do admin).
create table if not exists public.avatares(
  email text primary key, avatar text not null, atualizado timestamptz not null default now(),
  check (avatar ~ '^avatar-[0-9]{2}-[a-z-]+$' or avatar = 'avatar-professor-jazz'));
alter table public.avatares enable row level security;
-- avatar é público dentro da plataforma (aparece em "Estudando agora", mensagens, fórum)
drop policy if exists av_le on public.avatares; create policy av_le on public.avatares for select to authenticated using (true);
-- cada um grava só o próprio (o do professor é fixo; o admin pode gravar o do aluno exemplo pelo "Ver como aluno")
drop policy if exists av_ins on public.avatares; create policy av_ins on public.avatares for insert to authenticated
  with check ((email = eu_email() and is_allowed() and avatar <> 'avatar-professor-jazz') or is_admin());
drop policy if exists av_upd on public.avatares; create policy av_upd on public.avatares for update to authenticated
  using (email = eu_email() or is_admin()) with check ((email = eu_email() and avatar <> 'avatar-professor-jazz') or is_admin());

insert into public.avatares(email, avatar) values ('jesrrael.santos@gmail.com','avatar-professor-jazz') on conflict (email) do update set avatar = excluded.avatar;
insert into public.avatares(email, avatar) values ('exemplo@preparaufu.com.br','avatar-01-coruja') on conflict (email) do nothing;

-- meu avatar (ou de quem a equipe está vendo)
create or replace function public.meu_avatar(p_email text default null) returns text language sql stable security definer set search_path=public as $$
  select avatar from avatares where email = lower(coalesce(case when p_email is not null and (staff_ve(p_email) or is_admin()) then p_email end, eu_email()))
$$;
grant execute on function public.meu_avatar(text) to authenticated;
-- equipe: avatar de todos (listas, fichas, Comportamento)
create or replace function public.avatares_lista() returns table(email text, avatar text) language sql stable security definer set search_path=public as $$
  select email, avatar from avatares where is_staff()
$$;
grant execute on function public.avatares_lista() to authenticated;
-- alunos: avatar por uid (Estudando agora, mensagens) — sem expor e-mail
create or replace function public.avatares_uid(p_uids uuid[]) returns table(uid uuid, avatar text) language sql stable security definer set search_path=public as $$
  select p.uid, a.avatar from presenca p join avatares a on a.email = p.email where is_allowed() and p.uid = any(p_uids)
$$;
grant execute on function public.avatares_uid(uuid[]) to authenticated;

-- fórum das aulas: devolve também o avatar de quem escreveu (resposta = avatar do professor)
drop function if exists public.va_forum(uuid);
create function public.va_forum(p_aula uuid)
returns table(id uuid, nome text, minha boolean, texto text, criada timestamptz, resposta text, respondida timestamptz, nova_resp boolean, avatar text)
language plpgsql stable security definer set search_path=public as $function$
declare me text := lower(coalesce(auth.jwt()->>'email',''));
begin
  if not exists(select 1 from public.va_aulas a where a.id=p_aula and public.va_ve(a.curso)) then return; end if;
  return query select d.id, coalesce(nullif(public.nome_curto(d.email),''),'Aluno'), d.email=me, d.texto, d.criada, d.resposta, d.respondida,
    (d.email=me and d.resposta is not null and not d.vista_aluno), (select av.avatar from public.avatares av where av.email = lower(d.email))
  from public.va_duvidas d where d.aula=p_aula order by d.criada;
end $function$;
grant execute on function public.va_forum(uuid) to authenticated;
