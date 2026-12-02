-- 02/12/2026: "Esqueci minha senha" (link por e-mail). Antes de mandar o link, a página inicial pergunta se o e-mail
-- já criou senha: quem nunca criou é orientado a usar "Primeiro acesso" (o Supabase não manda link para quem não tem conta).
-- Só responde para e-mails liberados na plataforma (email_permitido).
create or replace function public.email_tem_senha(e text) returns boolean
language sql stable security definer set search_path=public as $$
  select public.email_permitido(e) and exists (select 1 from auth.users u where lower(u.email) = lower(trim(e)))
$$;
grant execute on function public.email_tem_senha(text) to anon, authenticated;
