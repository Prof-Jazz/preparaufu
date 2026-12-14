"""Monta o PATCH da atualização do banco de inéditas (Química 2, dez./2026), aplicado na própria aba do banco.
Entradas: q.json (extrai.py do caderno novo) e /home/claude/q2r/novas_v3.json (substitutas: numero, nivel, substitui, gab).
Saída: out/patch_QUI2.json = {"troca": {id_antigo: entrada_nova_sem_q}, "frag": {pacote: {id: fragmento}}}.
Na aba: cada id_antigo do ineditas.json é trocado pela entrada nova (mesma posição e mesmo q); o fragmento antigo continua no
pacote (respostas antigas dos alunos no Caderno de Erros continuam abrindo); os fragmentos das mantidas são atualizados."""
import json, re, os, unicodedata
os.makedirs('out', exist_ok=True)
Q = {(x['cap'], x['n']): x for x in json.load(open('q.json'))}
NOV = json.load(open('/home/claude/q2r/novas_v3.json'))
TS = {1: ('Química geral', 'Modelos atômicos'), 2: ('Química geral', 'Radioatividade'),
      3: ('Soluções e propriedades coligativas', 'Propriedades coligativas'), 4: ('Termoquímica', 'Entalpia e diagramas de energia'),
      5: ('Cinética e equilíbrio', 'Cinética química'), 6: ('Eletroquímica', 'Pilhas e potenciais de redução'),
      7: ('Química geral', 'Misturas e separação'), 8: ('Soluções e propriedades coligativas', 'Concentração e diluição')}
def norm(s):
    s = unicodedata.normalize('NFD', s); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', s.lower())
def topico(cap, txt):
    t, s = TS[cap]; n = norm(txt)
    if cap == 6 and re.search(r'numero de oxidacao|\bnox\b|agente (oxidante|redutor)', n) and not re.search(r'pilha|eletrolis|anodo|catodo|bateria', n):
        s = 'Oxirredução'
    if cap == 8 and re.search(r'\bph\b|\bpoh\b', n): s = 'pH e pOH'
    return t, s
troca = {}; frag = {}
subs = {q['substitui']: q for q in NOV}
for (cap, n), x in Q.items():
    old = 'I-QUI2-%02d-%02d' % (cap, n); b = 'ined_QUI2_%02d' % cap
    f = {'x': x['x'], 'img': x['img'], 'm': False, 'manual': True, 'r': x['r']}
    if old in subs:
        sq = subs[old]; assert x['g'] == sq['gab'], (old, x['g'], sq['gab'])
        nid = old + 'R'; t, s = topico(cap, x['txt'] + ' ' + x['rtxt'])
        troca[old] = {'i': nid, 'a': 0, 'p': 'Inéditas', 'c': '', 'd': 'Química', 't': t, 's': s, 'n': sq['nivel'], 'g': x['g'],
                      'k': 0, 'kt': '', 'x': re.sub(r'[ \t]+', ' ', x['txt']).strip(), 'b': b, 'bc': 'I'}
        frag.setdefault(b, {})[nid] = f
    else:
        frag.setdefault(b, {})[old] = f   # mantida: atualiza o fragmento (mesmo conteúdo; Q103 teve o comando corrigido)
assert len(troca) == len(NOV) == 81, len(troca)
json.dump({'troca': troca, 'frag': frag}, open('out/patch_QUI2.json', 'w'), ensure_ascii=False, separators=(',', ':'))
import collections
print('trocas', len(troca), '| fragmentos', sum(len(v) for v in frag.values()), '| %.1f MB' % (os.path.getsize('out/patch_QUI2.json') / 1e6))
print(collections.Counter((v['t'], v['s']) for v in troca.values()))
