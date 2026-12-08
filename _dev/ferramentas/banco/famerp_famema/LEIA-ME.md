# FAMERP e FAMEMA (provas objetivas) no Banco de Questões

Mesmo fluxo da UNICAMP/UNESP (ver `../unicamp/LEIA-ME.md`), com estas diferenças:

- FAMERP 2020–2026 (80 questões por ano, prova do 1º dia, VUNESP): `bc:"R"`, id `R<ano>_<nº>`, rótulo "FAMERP 2025", pacotes `docx/frp<ano>_<DISC>.json`, arquivo `famerp.json`.
- FAMEMA 2020–2027 (40 questões objetivas por ano): `bc:"M"`, id `M<ano>_<nº>`, rótulo "FAMEMA 2025", pacotes `docx/fma<ano>_<DISC>.json`, arquivo `famema.json`.
- 5 alternativas (A–E, `na:5`); no Caderno de Erros, ids `R<dígito>`/`M<dígito>` resolvem de novo com A–E.
- Extrator: `extrai_vunesp.py` (cópia do da UNESP, com cabeçalho "QUESTÃO NN" do layout VUNESP; `FGV=1` para a FAMEMA 2022, prova da FGV).
- FAMEMA 2020 é escaneada: `ocr_famema2020.py` segmenta o OCR (tesseract) em `qM2020.json`; mapa da M2020_25 entra por recorte da página (`recortes_pag` no patch).
- Gabaritos (`gab.json`): oficiais. FAMEMA 2022 = gabarito preliminar da Medicina Tipo 1 (o definitivo não foi encontrado); FAMEMA 2020 = Versão 3.
- Envio: `cifra.py` (mesma chave/ramo `tmp-envio` das outras bancas).
- Pendências de fidelidade aceitas: `PENDENCIAS.md`.
