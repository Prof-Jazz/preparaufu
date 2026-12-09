# ITA (bc 'T', 5 alternativas): carga de 08/12/2026

1ª fase de 2020 a 2027, com ids `T<ano>_<nº>`. As anuladas ficam de fora (gabarito "N" em `gab.json`). Resultado: 458 questões em `ita.json`, pacotes `docx/ita<ano>_<DISC>.json`, prints `q/<id>.jpg`.

Os PDFs do ITA quase não têm camada de texto. Por isso `extrai_simples.py ita <pdf> <saida.json>` usa OCR com tesseract (por, psm 4, 300 dpi). Toda a matemática e os quadros de constantes/notações de cada seção foram reescritos pelos revisores (`promptT.txt`) em blocos com LaTeX (`mathx`). O quadro da seção é repetido no início de cada questão daquela seção.

O fluxo é o mesmo da UERJ:
1. Revisão lado a lado (`rev/res`).
2. `aplica.py` gera `final.json`. Ele também põe o recuo de 1ª linha nos textos-base de 2025–2027, porque até 2024 os textos do ITA não têm recuo.
3. `fin_sbs.py`.
4. Auditoria cega (`promptB_*`), comparada com o gabarito oficial. As 11 divergências foram conferidas no PDF e nenhuma era defeito de conversão.
5. Desempate de nível e classificação (`promptCniv_*`), que gera `cls_final.json`.
6. `gera_saida.py`, depois `cifra.py`, depois o envio pelo navegador (manual, seção 6b).

Atenção: os recortes da prova usados na comparação (`orig/`) estão montados errados em várias questões, com texto de outra questão ou alternativas B/D cortadas. Por isso a conferência foi feita no PDF.
