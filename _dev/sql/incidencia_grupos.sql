-- Incidência por UNIDADE DE ESTUDO (aplicado em 07/12/2026).
-- Critério do Jazz: o aluno estuda o tema inteiro (ex.: Análise combinatória); se o tema cai muito na UFU,
-- todos os subtópicos dele ficam com a etiqueta do tema, mesmo que um subtópico isolado tenha caído pouco.
-- Áreas muito amplas (Química orgânica, Mecânica, Geometria plana, Fisiologia, Ecologia) ficam FRAGMENTADAS:
-- cada subtópico (ou unidade pequena, ex.: Isomeria) vale por si.
alter table public.incidencia add column if not exists grupo text;  -- unidade de estudo (null = o assunto vale sozinho)
alter table public.incidencia add column if not exists nivel text;  -- 'alta' | 'media' | null (etiqueta final mostrada no Plano)
alter table public.incidencia add column if not exists gtxt  text;  -- texto do tooltip sobre a unidade
-- Os valores de grupo/nivel/gtxt são gerados por _dev/ferramentas/incidencia_grupos.js (rodar na aba do Supabase
-- com o helper q2 do manual). Regra:
--   nível do assunto  = faixa da disciplina (Alta: ~30% mais cobrados, mín. 2; Média: ~65%, até 3)
--   nível da unidade  = soma das questões da unidade; Alta se estiver entre os ~20% de unidades mais cobradas da
--                       disciplina OU tiver 8+ questões (uma por prova em média); Média ~65% (até 3);
--                       também sobe pela presença nas 8 provas (5+ provas = Alta, 3–4 = Média) quando o tema existe no Banco
--   nivel final       = maior dos dois. Valor 'p' nunca recebe etiqueta; 'n' sem nível vira "Novo no edital" no site.
