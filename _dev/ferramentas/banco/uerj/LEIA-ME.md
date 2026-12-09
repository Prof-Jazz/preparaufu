# UERJ (bc 'J', 4 alternativas) — carga de 08/12/2026

Provas objetivas: 2020 (1º EQ = J2020A, 2º EQ = J2020B), 2021–2023 (Exame Único, J2021–J2023) e 2024 (1º EQ de 04/06/2023, J2024).
- Francês fica fora. Espanhol entra com o número +50 no id interno.
- Anuladas fora: J2023_34 e J2024_29. Resultado: 394 questões em `uerj.json`, com bundles `uerj<ano>_<SIG>`.

Pipeline (o mesmo das outras bancas):
1. `extrai_simples.py uerj <pdf> <saida.json>`: usa a camada de texto, os números de linha da margem e textos compartilhados; versos em duas colunas são tratados por `colunas()`.
2. `sbs.py`: revisores com `promptT.txt` gravam `rev/res` e `rev/cls`.
3. `patch.json` e `aplica.py` geram `final.json`; depois roda `fin_sbs.py`.
4. Auditoria cega (`promptB_*`) e desempate (`promptCniv_*`) chegam a `cls_final.json`.
5. `gera_saida.py`, depois `cifra.py`, depois o envio pelo navegador (manual, seção 6b).

O mesmo extrator tem o modo `ita` (OCR tesseract): veja `_dev/ferramentas/banco/ita/`.
