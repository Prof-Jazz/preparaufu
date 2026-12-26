# Resoluções comentadas das questões oficiais (Banco de Questões)

Primeira leva em 14/12/2026: 499 questões da UFU (sorteio de 500, com preferência para exatas e biológicas: Mat 120, Fís 110, Quí 110, Bio 100, demais 60). A 2022-2_78 (pilha de limão) ficou de fora: o gabarito do banco (C) não fecha com a química (a resposta seria A); aguarda o Prof. Jazz conferir o gabarito oficial.

Onde fica no site:
- a resolução é o campo `r` (WordprocessingML) da questão no pacote `docx/<b>.json`, como nas inéditas;
- `resolvidas.json` (bucket) = lista de ids com resolução; o Banco marca `o.rs=1` e mostra o botão "Ver resolução".
- cópia dos pacotes anteriores: `_backup/20261214-resolucoes/docx/`.

Regras (Prof. Jazz): texto corrido, sem "Passo 1/2", sem comentar alternativas erradas uma a uma, sem "distrator", termina com "Resposta: alternativa X."; gabarito oficial sempre mantido; quando o gabarito ou o enunciado é discutível, a resolução termina com "**Observação da plataforma:** ..." (campo `nota`).

Fluxo:
1. No navegador (aba do Banco, admin), baixar as questões: `{meta, pk}` com os pacotes das provas (ver conversa de 14/12: `ufu_banco_resol.json` em Downloads, staged para o contêiner).
2. Sortear e gerar `work/sel.json` + `work/qx.json`; `render_q.py` faz `rv/q/<id>.jpg`.
3. Escritores (`rev/promptW.txt`, 10 questões por agente) gravam `rev/res/res_NN.json`; `valida_r.py` monta e renderiza `rv/r/<id>.jpg`.
4. Observações da plataforma (`promptN.txt`) para as de conf média/baixa ou com obs → campo `nota`.
5. Auditoria independente (`promptV.txt`, 20 por agente); correções (`promptF.txt`) e reconferência das corrigidas.
6. `gera_r.py` (lê `aprovadas.json`; também corrige enunciados apontados) → `out/docx/*.json` + `out/resolvidas.json`; `cifra.py`; envio pelo navegador (manual 6b). Próximas levas: passar a lista anterior em `work/resolvidas_prev.json` para o `resolvidas.json` acumular.
Formato dos blocos: string com $LaTeX$ inline, ["eq", latex], ["ctr", texto centralizado — equação química], ["tbl", linhas]. Dinheiro: R\$. Cloro: Cl.

## Segunda leva: toda a UFU (26/12/2026)
1.086 questões (todas as oficiais da UFU que faltavam; as 87 da cancelada 2022.2 já tinham). Workspace /home/claude/re2; material em `ufu_2026-12-26/`: `resolucoes.json` (texto-fonte de cada resolução + nota + obs interna), prompts W (escrita detalhada, 150–300 palavras) e V (auditoria com correção pronta em `troca`), `aplica_aud.py`, `fixx.py` (formatação de 12 enunciados).
Envio: um único arquivo cifrado {id: r} no ramo tmp-envio; a página do Banco (admin) baixa cada pacote ATUAL, acrescenta só o campo `r` e regrava (não sobrescreve mudanças feitas por outras conversas). Cópias anteriores em `_backup/20261226-resolucoes/`.

**Regra das observações (Prof. Jazz, 26/12/2026):** gabarito oficial em tudo; "Observação da plataforma" SÓ quando houver segurança: erro verificável de dado, data, conta, unidade ou conceito, ou afirmativa confirmada literalmente pelo texto. Divergência de interpretação ("a alternativa C também é defensável") não vira observação. Por essa regra saíram 85 (77 da segunda leva, 8 da primeira; ids em `ufu_2026-12-26/notas_retiradas.json`, cópia em `_backup/20261226-observacoes/`); ficaram 72 na UFU inteira.
