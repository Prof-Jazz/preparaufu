# Seriado UFMG (bc 'G', 4 alternativas) — carga de 14/12/2026

Provas objetivas do Seriado UFMG 2026:
- 1ª etapa (Ciclo 2026-2028, Caderno 1): ids `G2026A_<nº>`.
- 2ª etapa (Ciclo 2025-2027, Caderno 2): ids `G2026B_<nº>`.
- Espanhol entra com o número +50 no id interno (62–64); Inglês fica com 12–14.
- 48 questões por etapa, 96 no total, em `ufmgseriado.json`, com pacotes `smg2026<A|B>_<SIG>`.
- Rótulo no site: "UFMG Seriado 2026 · 1ª etapa" / "· 2ª etapa" (o `p` termina em A ou B).
- Gabarito em `gab.json`: na carga de 14/12/2026 era o **preliminar**. Quando sair o definitivo, atualizar `gab.json`, rodar `gera_saida.py --sem-prints`, `cifra.py` e reenviar só `ufmgseriado.json`.

Pipeline (o mesmo das outras bancas):
1. `extrai_simples.py ufmg <pdf> <saida.json> 3`: modo `ufmg` (faixa do corpo y0≥28 e y1≤H−36; pula tabela periódica, RASCUNHO e EM BRANCO; para em "QUESTÃO DISCURSIVA"; "►" marca seção; Espanhol +50).
2. `sbs.py`; revisores com `rev/promptT.txt` gravam `rev/res` e `rev/cls` (respostas em `rev/res/`).
   Defeito típico desta prova: a última linha da alternativa D cai no começo da questão seguinte; os revisores completam pelo PDF.
   `recortes_pag` (recorte direto da página, em pontos do PDF) é lido por `aplica_lib.monta()`.
3. `aplica.py` gera `final.json`; depois `fin_sbs.py`.
4. Auditoria cega (`rev/promptB_*`) e desempate (`rev/promptCniv_*`) chegam a `cls_final.json`.
5. `gera_saida.py`, depois `cifra.py`, depois o envio pelo navegador (manual, seção 6b).
