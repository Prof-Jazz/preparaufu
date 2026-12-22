-- 22/12/2026 — Posição no ranking dos Simulados PREPARA UFU passa a ser DENSA:
-- empate divide a posição e a seguinte não é pulada (1º, 2º, 2º, 2º, 3º...).
-- Antes: 1 + count(*) de notas maiores (1º, 2º, 2º, 4º). Agora: 1 + count(distinct acertos) maiores.
-- Aplicado com replace() sobre pg_get_functiondef nas três funções:
--   sp_lista(text):        'pos', (select 1+count(distinct o.acertos) from sp_envios o where o.sim=s.id and o.no_prazo and o.acertos > v.acertos)
--   sp_painel(bigint,text): rk as (... 1+(select count(distinct o.acertos) from env o where o.no_prazo and o.acertos>v.acertos) end pos ...)
--   sp_resultados(bigint): 'pos', ... (select 1+count(distinct o.acertos) from sp_envios o where o.sim=v.sim and o.no_prazo and o.acertos>v.acertos)
do $$
declare d text;
begin
  d := replace(pg_get_functiondef('public.sp_lista(text)'::regprocedure),
       'select 1+count(*) from sp_envios o where o.sim=s.id and o.no_prazo and o.acertos > v.acertos',
       'select 1+count(distinct o.acertos) from sp_envios o where o.sim=s.id and o.no_prazo and o.acertos > v.acertos');
  execute d;
  d := replace(pg_get_functiondef('public.sp_painel(bigint,text)'::regprocedure),
       '1+(select count(*) from env o where o.no_prazo and o.acertos>v.acertos)',
       '1+(select count(distinct o.acertos) from env o where o.no_prazo and o.acertos>v.acertos)');
  execute d;
  d := replace(pg_get_functiondef('public.sp_resultados(bigint)'::regprocedure),
       'select 1+count(*) from sp_envios o where o.sim=v.sim and o.no_prazo and o.acertos>v.acertos',
       'select 1+count(distinct o.acertos) from sp_envios o where o.sim=v.sim and o.no_prazo and o.acertos>v.acertos');
  execute d;
end $$;
