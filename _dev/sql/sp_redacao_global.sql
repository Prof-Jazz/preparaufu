-- 30/12/2026 — Redação e NOTA GLOBAL (regra da UFU) nos Simulados PREPARA UFU.
-- Regra oficial (edital do Vestibular UFU: itens 9.8 e 9.9 em 2026-2; 10.8 e 10.9 em 2027-2):
--   Escore padronizado por disciplina: EP = 500 + 100 x (nota - média) / desvio-padrão   (11 matérias + redação)
--   Escore final: EFT = soma(peso x EP) / soma(peso)      pesos = Quadro de Pesos por curso, Vestibular 2027-2
--   Desempate: maior EP na redação, depois em Português, depois em Matemática.
-- Quem enviou as objetivas e NÃO fez a redação fica com 0 nela (Jazz, 30/12), mas esse 0 não entra na média nem no desvio da turma
-- (a UFU calcula os dois só com os não eliminados), para não distorcer a nota dos outros.
-- Adaptação: média e desvio são os da NOSSA turma (quem enviou no prazo E tem redação), não os do curso na UFU.
-- Pesos: os de MEDICINA para TODOS (decisão do Jazz, 30/12/2026), para os alunos poderem ser comparados. ufu_pesos(curso) guarda os dos outros cursos.
-- As notas vêm da Redigir (0 a 80) e ficam em sp_redacoes. NUNCA gravar notas ou nomes de alunos neste repositório (é público).

create table if not exists public.sp_redacoes (
  sim bigint not null references public.sp_simulados(id) on delete cascade,
  email text not null,
  nota numeric(5,2) not null check (nota >= 0 and nota <= 80),
  genero text,
  redigir_id bigint,
  atualizado timestamptz not null default now(),
  primary key (sim, email)
);
alter table public.sp_redacoes enable row level security;   -- sem policy: só se lê pelas funções abaixo
revoke all on public.sp_redacoes from anon, authenticated;

-- pesos: l = Português, Literatura e Língua estrangeira; m = Matemática; n = Física, Química e Biologia; h = Humanas; r = Redação (3 em todos)
create or replace function public.ufu_pesos(p_curso text) returns jsonb language sql immutable set search_path to 'public' as $f$
  with c as (select translate(lower(trim(coalesce(p_curso,''))),'áàâãéêíóôõúüç','aaaaeeiooouuc') t)
  select case
    when t ~ '^eng.*aliment' then '{"l":1,"m":2,"n":3,"h":1,"r":3,"ok":true}'
    when t ~ '^eng.*controle' or t ~ 'dados|estatist' then '{"l":2,"m":3,"n":1,"h":1,"r":3,"ok":true}'
    when t ~ '^eng|computa|ciberseg|^matemat|^quimica|inteligencia|^sistemas' then '{"l":1,"m":3,"n":2,"h":1,"r":3,"ok":true}'
    when t ~ '^gestao da info' then '{"l":1,"m":3,"n":1,"h":2,"r":3,"ok":true}'
    when t ~ '^musica' then '{"l":3,"m":1,"n":1,"h":2,"r":3,"ok":true}'
    when t ~ '^educacao fisica' then '{"l":1,"m":1,"n":3,"h":2,"r":3,"ok":true}'
    when t ~ '^psico|^direito|^admin|contab|econom|^relacoes' then '{"l":2,"m":1,"n":1,"h":3,"r":3,"ok":true}'
    when t ~ '^med|^odonto|^fisio|^enferm|^nutri|^biomed|^biotec|biolog|^agron|^zootec|veterin' then '{"l":1,"m":2,"n":3,"h":1,"r":3,"ok":true}'
    else '{"l":1,"m":2,"n":3,"h":1,"r":3,"ok":false}' end::jsonb from c $f$;

-- uso interno (sp_painel): eft/pos só para quem enviou a objetiva no prazo; fez=false = redação 0 por não ter feito
drop function if exists public.sp_global(bigint);
create function public.sp_global(p_sim bigint)
returns table(gemail text, red numeric, genero text, curso text, curso_ok boolean, ep_red numeric, eft numeric, posg bigint, fez boolean)
language sql stable security definer set search_path to 'public' as $f$
  with x as (select r.email, r.nota, r.genero, true fez from sp_redacoes r where r.sim=p_sim
        union all select v.email, 0, null, false from sp_envios v where v.sim=p_sim and v.no_prazo
          and exists(select 1 from sp_redacoes z where z.sim=p_sim) and not exists(select 1 from sp_redacoes z where z.sim=p_sim and z.email=v.email)),
  r as (select x.*, (select nullif(trim(c.respostas->>'curso'),'') from checkup c where lower(c.email)=x.email limit 1) cur from x),
  b as (select r.email, r.nota, r.cur, r.fez, v.disc from r join sp_envios v on v.sim=p_sim and v.email=r.email and v.no_prazo),
  d as (select email, cur, fez, case when k in ('Inglês','Espanhol','Francês') then 'Língua estrangeira' else k end k, sum((j->>'a')::numeric) x
          from b, jsonb_each(b.disc) e(k,j) group by 1,2,3,4
        union all select email, cur, fez, 'Redação', nota from b),
  st as (select k, avg(x) m, stddev_pop(x) s from d where fez group by k),
  ep as (select d.email, d.k, 500+coalesce(100*(d.x-st.m)/nullif(st.s,0),0) e,
           (public.ufu_pesos('Medicina')->>case when d.k in ('Português','Literatura','Língua estrangeira') then 'l' when d.k='Matemática' then 'm'
              when d.k in ('Física','Química','Biologia') then 'n' when d.k='Redação' then 'r' else 'h' end)::numeric p
         from d join st using (k)),
  t as (select email, round(sum(p*e)/sum(p),2) eft, max(e) filter (where k='Redação') er, max(e) filter (where k='Português') el, max(e) filter (where k='Matemática') em from ep group by email),
  o as (select *, dense_rank() over (order by eft desc, er desc, el desc, em desc) pos from t)
  select r.email, r.nota, r.genero, r.cur, (public.ufu_pesos(r.cur)->>'ok')::boolean, round(o.er,1), o.eft, o.pos, r.fez from r left join o on o.email=r.email $f$;
revoke all on function public.sp_global(bigint) from public, anon, authenticated;

-- só o professor (admin) lança, corrige ou apaga (nota nula) a nota da redação
create or replace function public.sp_red_salvar(p_sim bigint, p_email text, p_nota numeric) returns void
language plpgsql security definer set search_path to 'public' as $f$
begin
  if not public.is_admin() then raise exception 'Sem permissão.'; end if;
  if p_nota is null then delete from sp_redacoes where sim=p_sim and email=lower(p_email); return; end if;
  if p_nota<0 or p_nota>80 then raise exception 'A nota da redação vai de 0 a 80.'; end if;
  insert into sp_redacoes(sim,email,nota) values (p_sim,lower(p_email),p_nota)
  on conflict (sim,email) do update set nota=excluded.nota, atualizado=now();
end $f$;
revoke all on function public.sp_red_salvar(bigint,text,numeric) from public, anon;
grant execute on function public.sp_red_salvar(bigint,text,numeric) to authenticated;

-- sp_painel: ranking ganha red/eft/posg/curso e entra a chave 'redacao' (turma + aluno). O aluno continua recebendo só a própria linha.
do $$
declare d text := pg_get_functiondef('public.sp_painel(bigint,text)'::regprocedure); n text;
begin
  if position('sp_global' in d)>0 then return; end if;
  n := replace(d, E'end pos from env v)\n', E'end pos from env v),\n  gl as materialized (select * from public.sp_global(p_sim))\n');
  n := replace(n, '''disc'', case when vst or email=ve then disc end) x', '''disc'', case when vst or email=ve then disc end, ''red'',red,''fez'',fez,''eft'',eft,''posg'',posg,''curso'',curso,''curso_ok'',curso_ok) x');
  n := replace(n, 'from rk where vst or email=ve) z)', 'from rk left join gl on gemail=email where vst or email=ve) z)');
  n := replace(n, E'  ) into vout;', E'    , ''redacao'', (select jsonb_build_object(''n'',count(*) filter (where fez),''media'',round(avg(red) filter (where fez),1),''max'',max(red) filter (where fez),''min'',min(red) filter (where fez),''ng'',count(eft),''gmax'',max(eft),''gmin'',min(eft),\n'
    || E'        ''aluno'',(select jsonb_build_object(''red'',a.red,''fez'',a.fez,''genero'',a.genero,''curso'',a.curso,''curso_ok'',a.curso_ok,''eft'',a.eft,''posg'',a.posg) from gl a where a.gemail=ve),\n'
    || E'        ''so_red'', case when vst then (select jsonb_agg(jsonb_build_object(''nome'',coalesce((select nullif(al.nome,'''') from allowed_emails al where al.email=s.gemail),s.gemail),''red'',s.red)) from gl s where not exists(select 1 from env e where e.email=s.gemail)) end) from gl)\n'
    || E'  ) into vout;');
  if position('gl as materialized' in n)=0 or position('left join gl' in n)=0 or position('''posg'',posg' in n)=0 or position('''redacao''' in n)=0 then raise exception 'sp_painel mudou: revisar'; end if;
  execute n;
end $$;
