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

**Regra das observações (Prof. Jazz, 26/12/2026, versão final):** gabarito oficial em tudo. Divergência defensável a partir do enunciado, dos dados ou de conceito conhecido ENTRA como "Observação da plataforma" (os alunos também abrem divergência; é bom verem que ela existe e que a UFU manteve o gabarito). NÃO entra observação que dependa de algo que não foi possível conferir (ex.: enredo de obra literária sem o livro): nesse caso, só o gabarito oficial. Por isso saiu só a da 2025-2_60; são 156 na UFU inteira.

## ITA, Matemática (26/12/2026)
103 questões (1ª fase 2020–2027), workspace /home/claude/ita; material em `ita_mat_2026-12-26/`: `a1.txt`/`a2.txt` (texto-fonte: `## id`, linha = parágrafo, `= latex` = equação, `@ ` = nota), `figr.py` (36 figuras próprias em matplotlib), `onde.py` (onde cada figura entra), `monta.py` → R.json, `valida_r.py`.
Figura em resolução: bloco `["img", id]` → `{{IMG:res1:cx:cy}}` no `r` e a imagem em `img.res1` do pacote da questão (o site já desenha).
Conferência: resolução própria, do zero, comparada questão a questão com o FB Comenta (Farias Brito) só como consulta. Nada de lá é copiado (texto, imagem ou desenho): é material de terceiros, todos os direitos reservados.
Cópias anteriores em `_backup/20261226-ita-mat/`.

## ITA, demais disciplinas (26/12/2026)
355 questões da 1ª fase: Física 102, Química 98, Inglês 88, Literatura 63, Língua Portuguesa 4. Com a Matemática, o ITA está completo (458). Material em `ita_demais_2026-12-26/`: textos-fonte `f1/f2` (FIS), `q1/q2` (QUI), `e1` (ING), `l_LIT`, `l_LP`; figuras próprias em `figf.py` (32, Física) e `figq.py` (17, Química; estruturas geradas com RDKit a partir de SMILES, com NH sempre na horizontal); `onde.py` diz onde cada figura entra.
Uso: `python3 work/monta2.py FIS work/f1.txt work/f2.txt` → `work/R_FIS.json`; `valida_r.py work/R_FIS.json`; `folhas.py FIS` (folhas de conferência); `envia.py FIS` (cifra e sobe no ramo tmp-envio). No navegador, enviar no máximo cerca de 8 pacotes por script (limite de 45 s).
Itálico no texto-fonte: `\it{...}`. Fórmulas químicas: índices Unicode (H₂O).
Conferência: gabaritos comparados com o PDF oficial do ITA e com o FB Comenta (só consulta). Divergências: 2022_11 (oficial E; FB C), 2025_29 (oficial B; FB A), 2027_19, 2027_34 e 2027_47 (FB pede anulação): todas com Observação da plataforma. Literatura: enredos não conferidos nos livros; nenhuma observação depende deles.
Cópias anteriores em `_backup/20261226-ita-{fis,qui,linguas}/`.

## Desenhos nas resoluções da UFU: Matemática, Física e Química (26/12/2026)
Pedido do Jazz: rever as resoluções da UFU que exigem desenho para entender (só essas três disciplinas). Lidas as candidatas das 401 questões; 137 ganharam figura própria: Matemática 49, Física 50, Química 38. Ficaram sem figura as que já têm o desenho completo no enunciado ou são só de conta/conceito.
Material em `ufu_desenhos_2026-12-26/`: `base.py` (usa `figr.py`/`figf.py` do ITA), `mat.py`, `fis.py`, `qui.py` (um `@fig('id')` por questão; `python3 fis.py 2024-2_17` redesenha só uma), `monta.py` (escolhe onde a figura entra), `envia.py` (cifra) e `inserir.js` (insere na resolução que está no ar, sem mexer no texto). Moléculas por SMILES (RDKit), fórmulas moleculares conferidas.
Conferência no ar: 48 pacotes comparados com o backup; só mudaram as 137 resoluções, e nelas só entrou a figura. Cópias anteriores em `_backup/20261226-ufu-desenhos/`.
