# ENEM no Banco de Questões (19/12/2026)

Workspace original: /home/claude/enem (provas em ~/Downloads/PROVAS ENEM do Mac do Prof. Jazz).

1. `merge.py` junta D1+D2 de cada aplicação em `pdf/<P>.pdf` e `work/q<P>.json` (P = E2023, X2023, …, E2026); `extrai_enem.py` é o extrator (cabeçalho "QUESTÃO NN", letras em BundesbahnPiStd, LEM +200 para Espanhol, testlets, `fix_zw` para glifos de largura zero de 2026).
2. `sbs.py` gera o lado a lado; revisores (promptT) devolvem `rev/res/*.json`; `aplica.py` (+`aplica_lib.py`, `patch.json`) monta `work/final.json`; `valida.py` confere.
3. `fin_sbs.py` + `render.html` geram a prévia final para os auditores (promptB); desempate em promptC.
4. Gabarito: `gab_ids.json` ("N" = anulada). Nível: `nivel_inep.json` (b do INEP → cortes Raio XTRI por área) e `cls_final.json` (disciplina/tópico/subtópico/nível finais).
5. `gera_saida.py` → `out/enem.json`, `out/docx/enm*.json`, `out/q/*.jpg`; `cifra.py` + ramo `tmp-envio` + aba do Banco para enviar ao bucket (manual, seção 6b).

Quando sair o microdado de 2026: trocar o nível das questões E2026 pelo do INEP (mesma regra de cortes) e reenviar `enem.json`.
