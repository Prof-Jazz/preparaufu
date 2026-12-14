"""Gera rev/merged.json = revisões (res_*.json) + rev/patch.json, igual ao aplica.py, para conferir com o valida.py."""
import json, glob
R = {}
for fn in sorted(glob.glob('rev/res/res_*.json')):
    for k, v in json.load(open(fn)).items():
        if v != 'ok' or k not in R: R[k] = v
for k, v in json.load(open('rev/patch.json')).items():
    base = R.get(k); base = {} if base in (None, 'ok') else dict(base)
    for kk, vv in v.items():
        if kk in ('quebras', 'estilos', 'trocas'): base[kk] = (base.get(kk) or []) + vv
        elif kk in ('recortes', 'recortes_ext'): base[kk] = {**(base.get(kk) or {}), **vv}
        else: base[kk] = vv
    R[k] = base
json.dump(R, open('rev/merged.json', 'w'), ensure_ascii=False)
