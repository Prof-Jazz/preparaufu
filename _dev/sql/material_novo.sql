-- Aviso "material novo no ar" (05/12/2026)
-- arquivos.liberado_em: quando o arquivo passou a ficar visível para alguma turma (envio já liberado ou liberação depois).
alter table public.arquivos add column if not exists liberado_em timestamptz;
update public.arquivos set liberado_em = criado_em where liberado_em is null and coalesce(array_length(turmas,1),0) > 0;

create or replace function public.arquivos_liberado() returns trigger language plpgsql as $$
begin
  if tg_op = 'INSERT' then
    if coalesce(array_length(new.turmas,1),0) > 0 then new.liberado_em := now(); end if;
  elsif exists (select 1 from unnest(coalesce(new.turmas,'{}')) t where not (t = any(coalesce(old.turmas,'{}')))) then
    new.liberado_em := now();   -- ganhou uma turma nova: conta como material novo para ela
  end if;
  return new;
end $$;
drop trigger if exists arquivos_liberado on public.arquivos;
create trigger arquivos_liberado before insert or update of turmas on public.arquivos
  for each row execute function public.arquivos_liberado();
-- m_arquivos (mentoria) usa a própria coluna "criado": a linha é criada quando o material entra na pasta do mentorado.
