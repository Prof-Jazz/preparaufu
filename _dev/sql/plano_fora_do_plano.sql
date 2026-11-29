-- 28/11/2026: reagendamento por incidência. Assunto cortado do plano = linha em plano_remarcado / m_plano_remarcado com semana NULL
-- (entra no histórico de reagendamentos, então "Desfazer" e "Voltar ao plano original" devolvem o assunto).
alter table public.plano_remarcado alter column semana drop not null;
alter table public.m_plano_remarcado alter column semana drop not null;
