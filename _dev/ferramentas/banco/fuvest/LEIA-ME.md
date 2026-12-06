# FUVEST no Banco de Questões (06/12/2026)

Fluxo usado para lançar as provas da 1ª fase FUVEST 2021–2026 (`fuvest.json`, banca `bc:"F"`, 5 alternativas `na:5`). Os caminhos nos scripts são os do contêiner da época (`/home/claude/fuv/...`); ajuste antes de rodar.

1. `gab.py` lê o gabarito da versão do caderno (2021 V, 2022 V, 2023 K, 2024 K, 2025 V1, 2026 V1) → `gab_final.json` (retificações aplicadas à mão: 2022 Q54 e 2026 Q3 anuladas; 2024 K Q9 = E).
2. `extrai_fuvest.py <ano> <pdf> <saida>`: PDF → WordprocessingML por questão (duas colunas, cabeçalho "NN"/"{NN}", texto compartilhado "Texto para as questões...", tabelas em w:tbl, caixas "Note e adote" em quadro, figuras recortadas, parágrafo com fórmula vira imagem; guarda `reg` = regiões da questão no PDF). 2021: a fonte do PDF é Type3 embaralhada; o texto vem do OCR por coluna (tesseract por, psm 6) — `decifra2021c.py` é a tentativa de decifrar a fonte (não usada no final).
3. `sbs.py` gera imagens lado a lado (texto × original) e recortes; revisores (prompt `promptT.txt`) devolvem "ok" ou blocos (mini-LaTeX do `lib/mathx.py`, com `["auto",[i,j]]` para reaproveitar trechos — poemas e letras nunca são redigitados), `trocas`, `estilos`, `quebras`, `recortes`. `valida.py` monta e mostra o resultado. `patch.json` = correções do coordenador.
4. `aplica.py` monta tudo (`final.json`); `fin_sbs.py` renderiza para a auditoria às cegas (`promptB.txt`: resolver sem gabarito + fidelidade + classificação B) e desempates (`promptCgab.txt`, `promptCniv.txt`).
5. Saída: `fuvest.json` + `docx/fuv<ano>_<DISC>.json` + `q/<id>.jpg` (print gerado com o qtexto), enviados cifrados pelo ramo `tmp-envio`.
