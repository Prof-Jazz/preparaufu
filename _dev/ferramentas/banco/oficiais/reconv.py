import sys, json, os
sys.path.insert(0, '/home/claude/ufu')
from extract import convert, BANK
os.makedirs('/home/claude/docxq_bak', exist_ok=True)
def reconv(ids, band=True):
    docs = {}; res = {}
    for k in ids:
        fn = f"/home/claude/docxq/{BANK[k]['b']}.json"; d = json.load(open(fn))
        if d[k].get('manual'): res[k] = 'manual'; continue
        x, imgs, m = convert(k, docs, bandmode=band)
        if m or x is None: res[k] = 'falhou'; continue
        bk = f"/home/claude/docxq_bak/{k}.json"
        if not os.path.exists(bk): json.dump(d[k], open(bk, 'w'))
        d[k] = {'x': x, 'img': imgs, 'm': False, 'v2': True}
        json.dump(d, open(fn, 'w'), separators=(',', ':')); res[k] = 'ok'
    return res
if __name__ == '__main__': print(reconv(sys.argv[1:]))
