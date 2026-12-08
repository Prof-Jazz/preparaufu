# FUVEST 2027 (1ª fase, caderno V1) — 08/12/2026

79 questões anexadas ao `fuvest.json` (Q23 anulada, fora). Mesmo formato dos outros anos: `bc:"F"`, `p:"F2027"`, `c:"V1"`, ids `F2027_<nº>`, pacotes `docx/fuv2027_<DISC>.json`, prints `q/F2027_<nº>.jpg`. Cópia do `fuvest.json` anterior em `bak/fuvest_20261208.json` no bucket.

Fluxo: extração com `../extrai_fuvest.py` (sem mudanças); revisão, montagem e saída com as ferramentas da FAMERP/FAMEMA (`../../famerp_famema/`, que têm `quebras`, `vazio_apos`, `paralin`, `junta`, bloco `quadro`), adaptadas aqui (`aplica_lib.py` com `ANOS=['F2027']`, `gera_saida.py` gera `out/fuvest2027.json` para anexar). "Note e adote" em bloco `quadro`. Gabarito oficial V1 conferido com o gabarito de correspondência. Auditor às cegas acertou 79/79.
