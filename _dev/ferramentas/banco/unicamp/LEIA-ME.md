# UNICAMP no Banco de Questões (594 questões, 1ª fase 2020–2027)

Fluxo (mesmo da UNESP, adaptado para 4 alternativas):
1. `extrai_unicamp.py <ano>`: PDF → WordprocessingML por questão (`work/q<ano>.json`, com `reg` = regiões no PDF). Texto comum ("O texto a seguir será usado nas questões 3 e 4") é repetido em cada questão, sem a frase que cita os números.
2. `sbs.py <ano> <pdf>`: imagens lado a lado (versão em texto × prova) para a revisão.
3. Revisão por agentes (`promptT.txt`, 30 lotes): `rev/res/res_K.json` (ok | blocos/trocas/estilos/quebras/recortes) e classificação A `rev/cls/A_K.json`; conferir com `valida.py`.
4. Ajustes do coordenador em `patch.json` (também: `autoext` = trecho automático de outra questão, `vazio_apos`, `paralin` ref/ctr, `junta`, `centraliza_tabela`, `cores_tabela`; bloco `quadro` no mathx = quadro de texto sem cabeçalho). `mescla_patch.py` junta tudo para o valida.
5. `aplica.py` → `work/final.json` (ligaduras, URLs sem espaço, instrução da parte de Física por intervalo, texto comum copiado quando a extração não repetiu — `PREFIXO`).
6. `fin_sbs.py` → auditoria cega (`promptB.txt`: fidelidade + classificação B) e desempate de nível/disciplina (`promptCniv.txt`) → `cls_final.json`.
7. `gera_saida.py` → `out/unicamp.json`, `out/docx/uni<ano>_<DISC>.json`, `out/q/<id>.jpg`; envio cifrado pelo ramo `tmp-envio` (ver manual, seção 6b).

Gabaritos (`gab.json`): oficiais da Comvest; 2022 e 2023 conferidos com resolução comentada (não citar a fonte). Anuladas: 2022 Q42, 2023 Q23, 2025 Q53 (`N`). Regra do Prof. Jazz: banca externa não tem gabarito desempatado nem texto alterado.
Pendências anotadas durante o trabalho: `PENDENCIAS.md`.
