#!/usr/bin/env python3
"""Gera _dev/MAPA-CODIGO.md: o que cada página usa (módulos, tabelas, funções do banco, buckets, telas), lido do próprio código.
Uso: python3 _dev/ferramentas/mapa.py .   (rodar depois de mudança estrutural)"""
import re,sys,os,glob,collections
R=sys.argv[1] if len(sys.argv)>1 else '.'
PG=['index.html']+sorted(p for p in glob.glob('*/index.html',root_dir=R) if not p.startswith('_'))
JS=sorted(glob.glob('js/*.js',root_dir=R))
le=lambda p:open(os.path.join(R,p),encoding='utf-8').read()
u=lambda L:sorted(set(L))
def info(s):
    st=u(re.findall(r"storage\.from\(\s*['\"`]([\w-]+)",s)); sem=re.sub(r"storage\.from\(\s*['\"`][\w-]+['\"`]","",s)
    fr=u(re.findall(r"\.from\(\s*['\"`]([a-z_][\w]*)['\"`]",sem))
    amb=u(x for a in re.findall(r"\.from\(([^()'\"`]*\?[^()]*)\)",s) for x in re.findall(r"['\"]([a-z_]\w+)['\"]",a))
    return dict(tab=u(fr+amb),rpc=u(re.findall(r"\.rpc\(\s*['\"`](\w+)",s)),st=st,
        js=u(re.findall(r'<script src="[^"]*?js/([\w./-]+?\.js)',s)),hash=u(re.findall(r"['\"`=](?:/\w+/)?#([a-z][a-z-]{2,})\b",s)),
        tela=u(re.findall(r"(?:async )?function ((?:tela|desenha|abre|render)[A-Z]\w*|gerar0?|imprimir|renderI|analysis\w*|make\w+)\s*\(",s)),
        ls=u(re.findall(r"(?:local|session)Storage\.\w+Item\(\s*['\"`]([\w-]+)",s)))
D={p:info(le(p)) for p in PG+JS}
o=['# Mapa do código (gerado)','','Não editar à mão: `python3 _dev/ferramentas/mapa.py .`. A explicação das peças está em `ARQUITETURA.md`.','','## Páginas']
def bl(p):
    d=D[p];o.append(f"\n### `/{p.replace('index.html','')}` · {os.path.getsize(os.path.join(R,p))//1024} KB" if p in PG else f"\n### `{p}` · {os.path.getsize(os.path.join(R,p))//1024} KB")
    for k,t in (('js','Módulos'),('tab','Tabelas'),('rpc','Funções do banco (RPC)'),('st','Buckets'),('tela','Telas e geradores (funções)'),('ls','Guardado no navegador')):
        if d[k]:o.append(f"- **{t}:** "+', '.join(f'`{x}`' for x in d[k]))
for p in PG:bl(p)
o+=['','## Módulos `/js/`']
for p in JS:bl(p)
for k,t in (('tab','Tabela → quem usa'),('rpc','Função do banco → quem chama')):
    m=collections.defaultdict(list)
    for p in PG+JS:
        for x in D[p][k]:m[x].append('/'+p.replace('index.html','') if p in PG else p)
    o+=['',f'## {t}','',f"| {t.split(' →')[0]} | Onde |",'|---|---|']+[f"| `{x}` | {', '.join(m[x])} |" for x in sorted(m)]
open(os.path.join(R,'_dev/MAPA-CODIGO.md'),'w',encoding='utf-8').write('\n'.join(o)+'\n');print(len(o),'linhas')
