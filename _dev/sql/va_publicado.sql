-- 31/12/2026 — Aviso "aula nova no ar": va_aulas.publicado_em = quando a aula ganhou vídeo (criada já com vídeo ou vídeo colocado depois).
alter table public.va_aulas add column if not exists publicado_em timestamptz;
update public.va_aulas set publicado_em=criado where publicado_em is null and nullif(trim(video),'') is not null;
create or replace function public.va_publica() returns trigger language plpgsql set search_path=public as $$
begin
  if nullif(trim(new.video),'') is null then new.publicado_em:=null;
  elsif tg_op='INSERT' then new.publicado_em:=now();
  elsif nullif(trim(old.video),'') is null then new.publicado_em:=now();
  else new.publicado_em:=old.publicado_em; end if;
  return new;
end $$;
drop trigger if exists va_aulas_publica on public.va_aulas;
create trigger va_aulas_publica before insert or update on public.va_aulas for each row execute function public.va_publica();
