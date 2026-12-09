-- Salinha de Apoio: mensagem "esperando resposta" (pedido do Prof. Jazz, 08/12/2026).
-- Critério (sem classificar o que é dúvida, porque a Salinha é espaço livre de troca): estão esperando as últimas mensagens
-- de um ALUNO depois das quais ninguém mais escreveu (a "cauda" da conversa). Basta qualquer outra pessoa escrever para sair
-- da espera. Mensagens em espera: (1) continuam aparecendo em "Hoje" mesmo depois das 6h (não vão só para o arquivo);
-- (2) mantêm foto e áudio enquanto esperam; (3) não são apagadas pela limpeza de 7 dias; (4) contam no balãozinho do menu.
create or replace function public.apoio_espera() returns table(desde bigint, n int, autor_eu boolean, nome text)
language sql stable security definer set search_path=public as $$
  with u as (select autor, id from apoio_posts order by id desc limit 1),
       o as (select max(p.id) m from apoio_posts p, u where p.autor<>u.autor),
       t as (select min(p.id) desde, count(*)::int n from apoio_posts p, o where p.id>coalesce(o.m,0))
  select t.desde, t.n, u.autor=public.eu_email(), public.nome_curto(u.autor)
  from u, t where public.is_allowed() and public.apoio_papel(u.autor)='aluno'
$$;
grant execute on function public.apoio_espera() to authenticated;

create or replace function public.apoio_chat(p_antes bigint default null, p_lim integer default 60, p_dia date default null)
returns jsonb language sql stable security definer set search_path to 'public' as $function$
  with d as (select coalesce(p_dia, public.apoio_hoje()) dia),
  e as (select coalesce((select desde from public.apoio_espera()), 9223372036854775807) desde),
  m as (
    select p.* from apoio_posts p, d, e
    where public.is_allowed()
      and ((p.criado >= public.apoio_dia_ini(d.dia) and p.criado < public.apoio_dia_ini(d.dia + 1))
           or (p_dia is null and p.id >= e.desde))            -- em espera: continua em "Hoje"
      and (p_antes is null or p.id < p_antes)
    order by p.id desc limit least(coalesce(p_lim,60),200))
  select coalesce(jsonb_agg(jsonb_build_object(
      'id',m.id,'texto',m.texto,'img',case when m.img_ate>now() or m.id>=e.desde then m.img end,'img_foi',m.img is null and m.img_ate is not null,
      'audio',case when m.audio_ate>now() or m.id>=e.desde then m.audio end,'audio_foi',m.audio_ate is not null and m.id<e.desde and (m.audio is null or m.audio_ate<=now()),'audio_seg',m.audio_seg,
      'criado',m.criado,'editado',m.editado,'nome',public.nome_curto(m.autor),'av',(select avatar from avatares a where a.email=m.autor),
      'papel',public.apoio_papel(m.autor),'eu',m.autor=public.eu_email(),'espera',m.id>=e.desde) order by m.id),'[]'::jsonb)
  from m, e
$function$;

create or replace function public.apoio_expiradas() returns text[] language plpgsql security definer set search_path to 'public' as $function$
declare v text[]; a text[]; w text[]; es bigint;
begin
  if not public.is_allowed() then return '{}'; end if;
  es := coalesce((select desde from public.apoio_espera()), 9223372036854775807);
  select coalesce(array_agg(img),'{}') into v from apoio_posts where img is not null and img_ate <= now() and id < es;
  update apoio_posts set img=null where img = any(v);
  select coalesce(array_agg(audio),'{}') into a from apoio_posts where audio is not null and audio_ate <= now() and id < es;
  update apoio_posts set audio=null where audio = any(a);
  with y as (delete from apoio_posts where criado < public.apoio_dia_ini(public.apoio_hoje() - 7) and id < es returning img, audio)
  select coalesce(array_agg(img) filter (where img is not null),'{}') || coalesce(array_agg(audio) filter (where audio is not null),'{}') into w from y;
  return v || a || w;
end $function$;
