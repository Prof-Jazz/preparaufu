-- 02/12/2026: cor do post-it do Banco de Questões (amarelo, azul, verde, rosa, lilas, pessego; nulo = amarelo)
alter table public.banco_anot add column if not exists cor text;
