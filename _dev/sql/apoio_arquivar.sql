-- Salinha de Apoio: arquivamento MANUAL (pedido do Prof. Jazz, 08/12/2026). Substitui o recomeço automático às 6h.
-- A conversa atual = mensagens depois do último arquivamento. Só o Prof. Jazz (apoio_papel = 'prof') vê o botão
-- "Arquivar esta conversa" e pode chamar apoio_arquivar(). O que foi arquivado fica em "Arquivo" (só leitura, por dia)
-- e é apagado 7 dias depois de enviado (como antes). Mensagem "esperando resposta" (apoio_espera) só conta na conversa atual.
create table if not exists public.apoio_arquivos(id bigserial primary key, ate_id bigint not null, em timestamptz not null default now(), por text);
alter table public.apoio_arquivos enable row level security;  -- sem políticas: só pelas funções abaixo
insert into public.apoio_arquivos(ate_id, por)
  select coalesce((select max(id) from public.apoio_posts where criado < public.apoio_dia_ini(public.apoio_hoje())),0), 'inicial'
  where not exists (select 1 from public.apoio_arquivos);

create or replace function public.apoio_corte() returns bigint language sql stable security definer set search_path=public as $$
  select coalesce(max(ate_id),0) from apoio_arquivos $$;

create or replace function public.apoio_arquivar() returns int language plpgsql security definer set search_path=public as $$
declare m bigint; c bigint; n int;
begin
  if public.apoio_papel(public.eu_email()) <> 'prof' then raise exception 'Só o Prof. Jazz arquiva a conversa.'; end if;
  c := public.apoio_corte(); select max(id) into m from apoio_posts;
  if m is null or m <= c then return 0; end if;
  select count(*) into n from apoio_posts where id > c and id <= m;
  insert into apoio_arquivos(ate_id, por) values (m, public.eu_email());
  return n;
end $$;
grant execute on function public.apoio_arquivar() to authenticated;

create or replace function public.apoio_espera() returns table(desde bigint, n int, autor_eu boolean, nome text)
language sql stable security definer set search_path=public as $$
  with c as (select public.apoio_corte() c),
       u as (select p.autor, p.id from apoio_posts p, c where p.id > c.c order by p.id desc limit 1),
       o as (select max(p.id) m from apoio_posts p, u where p.autor<>u.autor),
       t as (select min(p.id) desde, count(*)::int n from apoio_posts p, o, c where p.id>greatest(coalesce(o.m,0),c.c))
  select t.desde, t.n, u.autor=public.eu_email(), public.nome_curto(u.autor)
  from u, t where public.is_allowed() and public.apoio_papel(u.autor)='aluno'
$$;

create or replace function public.apoio_chat(p_antes bigint default null, p_lim integer default 60, p_dia date default null)
returns jsonb language sql stable security definer set search_path to 'public' as $function$
  with c as (select public.apoio_corte() c),
  e as (select coalesce((select desde from public.apoio_espera()), 9223372036854775807) desde),
  m as (
    select p.* from apoio_posts p, c
    where public.is_allowed()
      and (case when p_dia is null then p.id > c.c
                else p.id <= c.c and (p.criado at time zone 'America/Sao_Paulo')::date = p_dia end)
      and (p_antes is null or p.id < p_antes)
    order by p.id desc limit least(coalesce(p_lim,60),200))
  select coalesce(jsonb_agg(jsonb_build_object(
      'id',m.id,'texto',m.texto,'img',case when m.img_ate>now() or m.id>=e.desde then m.img end,'img_foi',m.img is null and m.img_ate is not null,
      'audio',case when m.audio_ate>now() or m.id>=e.desde then m.audio end,'audio_foi',m.audio_ate is not null and m.id<e.desde and (m.audio is null or m.audio_ate<=now()),'audio_seg',m.audio_seg,
      'criado',m.criado,'editado',m.editado,'nome',public.nome_curto(m.autor),'av',(select avatar from avatares a where a.email=m.autor),
      'papel',public.apoio_papel(m.autor),'eu',m.autor=public.eu_email(),'espera',m.id>=e.desde) order by m.id),'[]'::jsonb)
  from m, e
$function$;

create or replace function public.apoio_dias() returns table(dia date, mensagens bigint)
language sql stable security definer set search_path to 'public' as $$
  select (p.criado at time zone 'America/Sao_Paulo')::date d, count(*)
  from apoio_posts p
  where public.is_allowed() and p.id <= public.apoio_corte() and p.criado >= now() - interval '7 days'
  group by 1 order by 1 desc
$$;

create or replace function public.apoio_expiradas() returns text[] language plpgsql security definer set search_path to 'public' as $function$
declare v text[]; a text[]; w text[]; es bigint; c bigint;
begin
  if not public.is_allowed() then return '{}'; end if;
  es := coalesce((select desde from public.apoio_espera()), 9223372036854775807); c := public.apoio_corte();
  select coalesce(array_agg(img),'{}') into v from apoio_posts where img is not null and img_ate <= now() and id < es;
  update apoio_posts set img=null where img = any(v);
  select coalesce(array_agg(audio),'{}') into a from apoio_posts where audio is not null and audio_ate <= now() and id < es;
  update apoio_posts set audio=null where audio = any(a);
  with y as (delete from apoio_posts where id <= c and criado < now() - interval '7 days' returning img, audio)
  select coalesce(array_agg(img) filter (where img is not null),'{}') || coalesce(array_agg(audio) filter (where audio is not null),'{}') into w from y;
  return v || a || w;
end $function$;
