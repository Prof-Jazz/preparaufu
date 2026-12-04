-- Salinha de Apoio (03/12/2026): comunidade de dúvidas entre alunos, com grupos por matéria.
-- Mensagens visíveis para todos os alunos liberados (is_allowed: turmas, mentoria individual e equipe).
-- Foto opcional em cada mensagem: bucket privado 'apoio', some depois de 24 h (o site apaga o arquivo e a referência).
-- Ninguém lê a tabela direto (o e-mail do autor não sai do banco): tudo passa pelas funções abaixo.

create table if not exists public.apoio_posts(
  id bigserial primary key,
  sala text not null default 'geral'
    check (sala in ('geral','mat','fis','qui','bio','his','geo','fil','soc','lp','lit','red','le')),
  pai bigint references public.apoio_posts(id) on delete cascade,
  autor text not null,
  texto text not null default '' check (char_length(texto) <= 2000),
  img text,
  img_ate timestamptz,
  criado timestamptz not null default now(),
  resolvido boolean not null default false,
  check (char_length(trim(texto)) > 0 or img is not null)
);
create index if not exists apoio_posts_sala on public.apoio_posts(sala, criado desc) where pai is null;
create index if not exists apoio_posts_pai on public.apoio_posts(pai);
create index if not exists apoio_posts_img on public.apoio_posts(img_ate) where img is not null;
alter table public.apoio_posts enable row level security;
-- sem políticas: acesso só pelas funções (security definer)

create or replace function public.apoio_papel(e text) returns text language sql stable security definer set search_path=public as $$
  select case when e='jesrrael.santos@gmail.com' then 'prof'
              when exists(select 1 from assessores where email=e) then 'equipe' else 'aluno' end
$$;

-- publicar tópico (p_pai null) ou resposta
create or replace function public.apoio_postar(p_sala text, p_pai bigint, p_texto text, p_img text)
returns bigint language plpgsql security definer set search_path=public as $$
declare v_id bigint; v_sala text := coalesce(p_sala,'geral'); v_pai bigint;
begin
  if not public.is_allowed() then raise exception 'sem acesso'; end if;
  if public.eu_email() = 'exemplo@preparaufu.com.br' then raise exception 'aluno exemplo não publica'; end if;
  if p_img is not null and split_part(p_img,'/',1) <> auth.uid()::text then raise exception 'imagem inválida'; end if;
  if p_pai is not null then
    select coalesce(pai,id), sala into v_pai, v_sala from apoio_posts where id = p_pai;
    if v_pai is null then raise exception 'conversa não encontrada'; end if;
  end if;
  insert into apoio_posts(sala,pai,autor,texto,img,img_ate)
  values (v_sala, v_pai, public.eu_email(), left(coalesce(trim(p_texto),''),2000), p_img,
          case when p_img is null then null else now() + interval '24 hours' end)
  returning id into v_id;
  return v_id;
end $$;

-- conversas de um grupo (ou de todos, p_sala null), mais recentes primeiro, com as respostas
create or replace function public.apoio_feed(p_sala text default null, p_limite int default 40)
returns jsonb language sql stable security definer set search_path=public as $$
  with t as (
    select p.*, greatest(p.criado, coalesce((select max(r.criado) from apoio_posts r where r.pai=p.id), p.criado)) ult,
           (select count(*) from apoio_posts r where r.pai=p.id) nresp
    from apoio_posts p
    where public.is_allowed() and p.pai is null and (p_sala is null or p.sala = p_sala)
    order by ult desc limit least(coalesce(p_limite,40),100)
  ), j as (
    select t.ult, jsonb_build_object(
      'id',t.id,'sala',t.sala,'texto',t.texto,'img',case when t.img_ate>now() then t.img end,'img_foi',t.img is null and t.img_ate is not null,
      'criado',t.criado,'ult',t.ult,'resolvido',t.resolvido,'nresp',t.nresp,
      'nome',public.nome_curto(t.autor),'av',(select avatar from avatares a where a.email=t.autor),
      'papel',public.apoio_papel(t.autor),'eu',t.autor=public.eu_email(),
      'resp',coalesce((select jsonb_agg(jsonb_build_object(
          'id',r.id,'texto',r.texto,'img',case when r.img_ate>now() then r.img end,'img_foi',r.img is null and r.img_ate is not null,
          'criado',r.criado,'nome',public.nome_curto(r.autor),'av',(select avatar from avatares a where a.email=r.autor),
          'papel',public.apoio_papel(r.autor),'eu',r.autor=public.eu_email()) order by r.criado)
        from apoio_posts r where r.pai=t.id),'[]'::jsonb)) o
    from t)
  select coalesce(jsonb_agg(o order by ult desc),'[]'::jsonb) from j
$$;

-- quantas conversas por grupo (para os cartões dos grupos)
create or replace function public.apoio_grupos()
returns table(sala text, conversas bigint, ultima timestamptz) language sql stable security definer set search_path=public as $$
  select p.sala, count(*) filter (where p.pai is null), max(p.criado)
  from apoio_posts p where public.is_allowed() group by p.sala
$$;

-- quem está online agora (presença dos últimos 3 min), com avatar
create or replace function public.apoio_online()
returns table(nome text, av text, papel text, estudando boolean, eu boolean) language sql stable security definer set search_path=public as $$
  select public.nome_curto(p.email), a.avatar, public.apoio_papel(p.email), p.estudando, p.email=public.eu_email()
  from presenca p left join avatares a on a.email=p.email
  where public.is_allowed() and p.visto > now() - interval '3 minutes'
    and (not p.oculto or p.email=public.eu_email())
    and p.email <> 'exemplo@preparaufu.com.br'
  order by (p.email=public.eu_email()) desc, public.apoio_papel(p.email) desc, 1
$$;

-- apagar: o autor apaga o que é dele; o Prof. Jazz e as assessoras apagam qualquer mensagem.
-- Devolve os arquivos de foto para o site tirar do armazenamento.
create or replace function public.apoio_apagar(p_id bigint)
returns text[] language plpgsql security definer set search_path=public as $$
declare v_aut text; v_imgs text[];
begin
  select autor into v_aut from apoio_posts where id=p_id;
  if v_aut is null then return '{}'; end if;
  if not (v_aut = public.eu_email() or public.is_staff()) then raise exception 'sem permissão'; end if;
  select coalesce(array_agg(img) filter (where img is not null),'{}') into v_imgs from apoio_posts where id=p_id or pai=p_id;
  delete from apoio_posts where id=p_id;
  return v_imgs;
end $$;

-- marcar dúvida como resolvida (autor da conversa ou equipe)
create or replace function public.apoio_resolver(p_id bigint, p_v boolean)
returns void language sql security definer set search_path=public as $$
  update apoio_posts set resolvido=p_v
  where id=p_id and pai is null and (autor=public.eu_email() or public.is_staff())
$$;

-- fotos vencidas (24 h): devolve os arquivos e tira a referência; o site apaga os arquivos do armazenamento
create or replace function public.apoio_expiradas()
returns text[] language plpgsql security definer set search_path=public as $$
declare v text[];
begin
  if not public.is_allowed() then return '{}'; end if;
  with x as (update apoio_posts set img=null where img is not null and img_ate <= now() returning img)
  select coalesce(array_agg(img),'{}') into v from x;
  return v;
end $$;

revoke execute on function public.apoio_papel(text), public.apoio_postar(text,bigint,text,text), public.apoio_feed(text,int),
  public.apoio_grupos(), public.apoio_online(), public.apoio_apagar(bigint), public.apoio_resolver(bigint,boolean), public.apoio_expiradas() from anon, public;
grant execute on function public.apoio_postar(text,bigint,text,text), public.apoio_feed(text,int),
  public.apoio_grupos(), public.apoio_online(), public.apoio_apagar(bigint), public.apoio_resolver(bigint,boolean), public.apoio_expiradas() to authenticated;

-- foto que nenhuma mensagem usa mais (apagada ou vencida): qualquer aluno logado pode tirar do armazenamento
create or replace function public.apoio_img_livre(p_name text) returns boolean language sql stable security definer set search_path=public as $$
  select public.is_allowed() and not exists(select 1 from apoio_posts where img=p_name)
$$;
grant execute on function public.apoio_img_livre(text) to authenticated;

-- Armazenamento das fotos: bucket privado 'apoio', até 3 MB, só imagem. Pasta = id do usuário (auth.uid()).
insert into storage.buckets(id,name,public,file_size_limit,allowed_mime_types)
values ('apoio','apoio',false,3145728,array['image/jpeg','image/png','image/webp'])
on conflict (id) do update set public=false,file_size_limit=3145728,allowed_mime_types=array['image/jpeg','image/png','image/webp'];

drop policy if exists apoio_obj_ins on storage.objects;
create policy apoio_obj_ins on storage.objects for insert to authenticated
  with check (bucket_id='apoio' and public.is_allowed() and (storage.foldername(name))[1]=auth.uid()::text
              and public.eu_email()<>'exemplo@preparaufu.com.br');
drop policy if exists apoio_obj_sel on storage.objects;
create policy apoio_obj_sel on storage.objects for select to authenticated
  using (bucket_id='apoio' and public.is_allowed());
drop policy if exists apoio_obj_del on storage.objects;
create policy apoio_obj_del on storage.objects for delete to authenticated
  using (bucket_id='apoio' and (owner_id=auth.uid()::text or public.is_staff() or public.apoio_img_livre(name)));

select 'ok' as status;

-- (03/12, mesmo dia) O Prof. Jazz preferiu um chat único, sem grupos: mensagens em ordem, a resposta vem logo embaixo.
-- O site usa apoio_chat; apoio_feed, apoio_grupos e apoio_resolver ficaram sem uso (a coluna sala fica sempre 'geral').
create or replace function public.apoio_chat(p_antes bigint default null, p_lim int default 60)
returns jsonb language sql stable security definer set search_path=public as $$
  with m as (
    select * from apoio_posts
    where public.is_allowed() and (p_antes is null or id < p_antes)
    order by id desc limit least(coalesce(p_lim,60),200))
  select coalesce(jsonb_agg(jsonb_build_object(
      'id',m.id,'texto',m.texto,'img',case when m.img_ate>now() then m.img end,'img_foi',m.img is null and m.img_ate is not null,
      'criado',m.criado,'nome',public.nome_curto(m.autor),'av',(select avatar from avatares a where a.email=m.autor),
      'papel',public.apoio_papel(m.autor),'eu',m.autor=public.eu_email()) order by m.id),'[]'::jsonb)
  from m
$$;
revoke execute on function public.apoio_chat(bigint,int) from anon, public;
grant execute on function public.apoio_chat(bigint,int) to authenticated;

-- (03/12) Editar a própria mensagem: só quem enviou; marca "editada".
alter table public.apoio_posts add column if not exists editado timestamptz;
create or replace function public.apoio_editar(p_id bigint, p_texto text)
returns void language plpgsql security definer set search_path=public as $$
declare n int;
begin
  update apoio_posts set texto=left(coalesce(trim(p_texto),''),2000), editado=now()
  where id=p_id and autor=public.eu_email() and (char_length(trim(coalesce(p_texto,'')))>0 or img is not null);
  get diagnostics n = row_count;
  if n=0 then raise exception 'Só quem enviou pode editar a mensagem (e ela não pode ficar vazia).'; end if;
end $$;
revoke execute on function public.apoio_editar(bigint,text) from anon, public;
grant execute on function public.apoio_editar(bigint,text) to authenticated;
-- apoio_chat passou a devolver também 'editado' (mesma definição acima, com 'editado',m.editado no objeto).
-- (03/12) Dia de estudo: a Salinha "zera" todo dia às 6h (horário de Brasília). Os dias anteriores ficam num arquivo
-- só de leitura, escolhido pela data, por 7 dias; depois disso as mensagens são apagadas de vez.
create or replace function public.apoio_dia_ini(p_dia date) returns timestamptz language sql immutable as $$
  select (p_dia::timestamp + interval '6 hours') at time zone 'America/Sao_Paulo'
$$;
create or replace function public.apoio_hoje() returns date language sql stable as $$
  select ((now() at time zone 'America/Sao_Paulo') - interval '6 hours')::date
$$;

drop function if exists public.apoio_chat(bigint,int);
create or replace function public.apoio_chat(p_antes bigint default null, p_lim int default 60, p_dia date default null)
returns jsonb language sql stable security definer set search_path=public as $$
  with d as (select coalesce(p_dia, public.apoio_hoje()) dia),
  m as (
    select p.* from apoio_posts p, d
    where public.is_allowed()
      and p.criado >= public.apoio_dia_ini(d.dia) and p.criado < public.apoio_dia_ini(d.dia + 1)
      and (p_antes is null or p.id < p_antes)
    order by p.id desc limit least(coalesce(p_lim,60),200))
  select coalesce(jsonb_agg(jsonb_build_object(
      'id',m.id,'texto',m.texto,'img',case when m.img_ate>now() then m.img end,'img_foi',m.img is null and m.img_ate is not null,
      'criado',m.criado,'editado',m.editado,'nome',public.nome_curto(m.autor),'av',(select avatar from avatares a where a.email=m.autor),
      'papel',public.apoio_papel(m.autor),'eu',m.autor=public.eu_email()) order by m.id),'[]'::jsonb)
  from m
$$;
revoke execute on function public.apoio_chat(bigint,int,date) from anon, public;
grant execute on function public.apoio_chat(bigint,int,date) to authenticated;

-- dias anteriores (até 7) que tiveram conversa, para o arquivo
create or replace function public.apoio_dias()
returns table(dia date, mensagens bigint) language sql stable security definer set search_path=public as $$
  select ((p.criado at time zone 'America/Sao_Paulo') - interval '6 hours')::date d, count(*)
  from apoio_posts p
  where public.is_allowed() and p.criado < public.apoio_dia_ini(public.apoio_hoje())
    and p.criado >= public.apoio_dia_ini(public.apoio_hoje() - 7)
  group by 1 order by 1 desc
$$;
revoke execute on function public.apoio_dias() from anon, public;
grant execute on function public.apoio_dias() to authenticated;

-- editar só vale para mensagens do dia de hoje (o arquivo é só leitura)
create or replace function public.apoio_editar(p_id bigint, p_texto text)
returns void language plpgsql security definer set search_path=public as $$
declare n int;
begin
  update apoio_posts set texto=left(coalesce(trim(p_texto),''),2000), editado=now()
  where id=p_id and autor=public.eu_email() and criado >= public.apoio_dia_ini(public.apoio_hoje())
    and (char_length(trim(coalesce(p_texto,'')))>0 or img is not null);
  get diagnostics n = row_count;
  if n=0 then raise exception 'Só quem enviou pode editar a mensagem, e só no mesmo dia (ela também não pode ficar vazia).'; end if;
end $$;

-- limpeza (roda quando alguém abre a Salinha): fotos com mais de 24 h e mensagens com mais de 7 dias de arquivo.
-- Devolve os arquivos de foto para o site apagar do armazenamento.
create or replace function public.apoio_expiradas()
returns text[] language plpgsql security definer set search_path=public as $$
declare v text[]; w text[];
begin
  if not public.is_allowed() then return '{}'; end if;
  with x as (update apoio_posts set img=null where img is not null and img_ate <= now() returning img)
  select coalesce(array_agg(img),'{}') into v from x;
  with y as (delete from apoio_posts where criado < public.apoio_dia_ini(public.apoio_hoje() - 7) returning img)
  select coalesce(array_agg(img) filter (where img is not null),'{}') into w from y;
  return v || w;
end $$;
-- (04/12) Áudio na Salinha de Apoio: gravar pelo microfone (até 3 min). O áudio vale só até 23h59 do dia em que foi enviado
-- (horário de Brasília); depois disso some da conversa e o arquivo é apagado do armazenamento na limpeza.
alter table public.apoio_posts add column if not exists audio text;
alter table public.apoio_posts add column if not exists audio_ate timestamptz;
alter table public.apoio_posts add column if not exists audio_seg int;
alter table public.apoio_posts drop constraint if exists apoio_posts_check;
alter table public.apoio_posts add constraint apoio_posts_check check (char_length(trim(texto)) > 0 or img is not null or audio is not null or audio_ate is not null or img_ate is not null);
create index if not exists apoio_posts_audio on public.apoio_posts(audio_ate) where audio is not null;

-- fim do dia (23h59min59s em Brasília) de um instante
create or replace function public.apoio_fim_dia(p timestamptz) returns timestamptz language sql immutable as $$
  select (((p at time zone 'America/Sao_Paulo')::date + 1)::timestamp - interval '1 second') at time zone 'America/Sao_Paulo'
$$;

create or replace function public.apoio_postar(p_sala text, p_pai bigint, p_texto text, p_img text, p_audio text default null, p_audio_seg int default null)
returns bigint language plpgsql security definer set search_path=public as $$
declare v_id bigint;
begin
  if not public.is_allowed() then raise exception 'sem acesso'; end if;
  if public.eu_email() = 'exemplo@preparaufu.com.br' then raise exception 'aluno exemplo não publica'; end if;
  if p_img is not null and split_part(p_img,'/',1) <> auth.uid()::text then raise exception 'imagem inválida'; end if;
  if p_audio is not null and split_part(p_audio,'/',1) <> auth.uid()::text then raise exception 'áudio inválido'; end if;
  if char_length(trim(coalesce(p_texto,'')))=0 and p_img is null and p_audio is null then raise exception 'mensagem vazia'; end if;
  insert into apoio_posts(sala,pai,autor,texto,img,img_ate,audio,audio_ate,audio_seg)
  values ('geral', null, public.eu_email(), left(coalesce(trim(p_texto),''),2000),
          p_img, case when p_img is null then null else now() + interval '24 hours' end,
          p_audio, case when p_audio is null then null else public.apoio_fim_dia(now()) end, least(greatest(coalesce(p_audio_seg,0),0),600))
  returning id into v_id;
  return v_id;
end $$;
drop function if exists public.apoio_postar(text,bigint,text,text);
revoke execute on function public.apoio_postar(text,bigint,text,text,text,int) from anon, public;
grant execute on function public.apoio_postar(text,bigint,text,text,text,int) to authenticated;

create or replace function public.apoio_chat(p_antes bigint default null, p_lim int default 60, p_dia date default null)
returns jsonb language sql stable security definer set search_path=public as $$
  with d as (select coalesce(p_dia, public.apoio_hoje()) dia),
  m as (
    select p.* from apoio_posts p, d
    where public.is_allowed()
      and p.criado >= public.apoio_dia_ini(d.dia) and p.criado < public.apoio_dia_ini(d.dia + 1)
      and (p_antes is null or p.id < p_antes)
    order by p.id desc limit least(coalesce(p_lim,60),200))
  select coalesce(jsonb_agg(jsonb_build_object(
      'id',m.id,'texto',m.texto,'img',case when m.img_ate>now() then m.img end,'img_foi',m.img is null and m.img_ate is not null,
      'audio',case when m.audio_ate>now() then m.audio end,'audio_foi',m.audio_ate is not null and (m.audio is null or m.audio_ate<=now()),'audio_seg',m.audio_seg,
      'criado',m.criado,'editado',m.editado,'nome',public.nome_curto(m.autor),'av',(select avatar from avatares a where a.email=m.autor),
      'papel',public.apoio_papel(m.autor),'eu',m.autor=public.eu_email()) order by m.id),'[]'::jsonb)
  from m
$$;

create or replace function public.apoio_editar(p_id bigint, p_texto text)
returns void language plpgsql security definer set search_path=public as $$
declare n int;
begin
  update apoio_posts set texto=left(coalesce(trim(p_texto),''),2000), editado=now()
  where id=p_id and autor=public.eu_email() and criado >= public.apoio_dia_ini(public.apoio_hoje())
    and (char_length(trim(coalesce(p_texto,'')))>0 or img is not null or audio is not null);
  get diagnostics n = row_count;
  if n=0 then raise exception 'Só quem enviou pode editar a mensagem, e só no mesmo dia (ela também não pode ficar vazia).'; end if;
end $$;

create or replace function public.apoio_apagar(p_id bigint)
returns text[] language plpgsql security definer set search_path=public as $$
declare v_aut text; v text[];
begin
  select autor into v_aut from apoio_posts where id=p_id;
  if v_aut is null then return '{}'; end if;
  if not (v_aut = public.eu_email() or public.is_staff()) then raise exception 'sem permissão'; end if;
  select array_remove(array[img,audio],null) into v from apoio_posts where id=p_id;
  delete from apoio_posts where id=p_id;
  return coalesce(v,'{}');
end $$;

create or replace function public.apoio_expiradas()
returns text[] language plpgsql security definer set search_path=public as $$
declare v text[]; a text[]; w text[];
begin
  if not public.is_allowed() then return '{}'; end if;
  with x as (update apoio_posts set img=null where img is not null and img_ate <= now() returning img)
  select coalesce(array_agg(img),'{}') into v from x;
  with x as (update apoio_posts set audio=null where audio is not null and audio_ate <= now() returning audio)
  select coalesce(array_agg(audio),'{}') into a from x;
  with y as (delete from apoio_posts where criado < public.apoio_dia_ini(public.apoio_hoje() - 7) returning img, audio)
  select coalesce(array_agg(img) filter (where img is not null),'{}') || coalesce(array_agg(audio) filter (where audio is not null),'{}') into w from y;
  return v || a || w;
end $$;

create or replace function public.apoio_img_livre(p_name text) returns boolean language sql stable security definer set search_path=public as $$
  select public.is_allowed() and not exists(select 1 from apoio_posts where img=p_name or audio=p_name)
$$;

update storage.buckets set file_size_limit=5242880,
  allowed_mime_types=array['image/jpeg','image/png','image/webp','audio/webm','audio/ogg','audio/mp4','audio/mpeg','audio/aac','audio/x-m4a']
where id='apoio';

-- (04/12) Correção: o "update ... returning img" devolvia o valor NOVO (nulo), então as fotos/áudios vencidos sumiam da
-- conversa mas o arquivo não era apagado do armazenamento. Agora pega os nomes antes de limpar.
create or replace function public.apoio_expiradas()
returns text[] language plpgsql security definer set search_path=public as $f$
declare v text[]; a text[]; w text[];
begin
  if not public.is_allowed() then return '{}'; end if;
  select coalesce(array_agg(img),'{}') into v from apoio_posts where img is not null and img_ate <= now();
  update apoio_posts set img=null where img = any(v);
  select coalesce(array_agg(audio),'{}') into a from apoio_posts where audio is not null and audio_ate <= now();
  update apoio_posts set audio=null where audio = any(a);
  with y as (delete from apoio_posts where criado < public.apoio_dia_ini(public.apoio_hoje() - 7) returning img, audio)
  select coalesce(array_agg(img) filter (where img is not null),'{}') || coalesce(array_agg(audio) filter (where audio is not null),'{}') into w from y;
  return v || a || w;
end $f$;
