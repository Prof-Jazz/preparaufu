-- 08/12/2026: "Não foi possível reagendar: canceling statement due to statement timeout".
-- O trigger gam_trofeus (AFTER INSERT/UPDATE FOR EACH ROW em plano_remarcado, plano_feito, sessoes, banco_resp etc.)
-- chamava trofeus_checar(email) uma vez POR LINHA. Reagendar o plano grava centenas de linhas num só upsert e passava
-- dos 8 s de statement_timeout do papel authenticated. Agora roda uma vez por aluno por transação (marca em gam.feito).
-- Triggers AFTER ROW disparam no fim do comando, com todas as linhas já gravadas, então a checagem única vê tudo.
-- Medido: upsert de 200 linhas em plano_remarcado = 220 ms (antes: média 1,6 s, picos de 8 s).
create or replace function public.gam_trg() returns trigger language plpgsql security definer set search_path to 'public' as $f$
declare e text; feitos text;
begin
  e := lower(coalesce((case when tg_op = 'DELETE' then to_jsonb(old) else to_jsonb(new) end)->>'email', ''));
  if e <> '' and not exists (select 1 from assessores where lower(email) = e) and e <> 'jesrrael.santos@gmail.com' then
    feitos := coalesce(current_setting('gam.feito', true), '');
    if position('|'||e||'|' in feitos) > 0 then return null; end if;
    perform set_config('gam.feito', feitos||'|'||e||'|', true);
    begin perform trofeus_checar(e); exception when others then null; end;
  end if;
  return null;
end $f$;
