-- 21/12/2026: arquivos da "Redação do simulado" (Plataforma Redigir) no bucket 'simulados', pasta redacao/
-- (acesso-redigir.mp4, enviar-redacao.mp4, folha-de-redacao-ufu.pdf). Qualquer aluno liberado pode ler.
CREATE OR REPLACE FUNCTION public.sp_pode_baixar(p_nome text)
 RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER SET search_path TO 'public'
AS $function$
  select public.is_staff() or (public.is_allowed() and (p_nome like 'redacao/%' or exists(select 1 from sp_simulados s where s.ativo and (
    (s.prova = p_nome and now() >= s.abre) or (s.resolucao = p_nome and now() >= s.fecha)))))
$function$;
