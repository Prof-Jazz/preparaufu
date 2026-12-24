# ENEM 2018–2022 (24/12/2026)

Workspace original: /home/claude/en2. Provas em `Documents/ENEM/Provas ENEM` e microdados em `Documents/ENEM/Microdados ENEM` (Mac do Prof. Jazz); os CSV `ITENS_PROVA` e os cadernos que só existem dentro dos microdados foram extraídos para `Microdados ENEM/itens_extraidos`.
Fluxo igual ao de 2023–2026 (LEIA-ME da pasta acima). O que muda:

- P = E2018…E2022 (regular), X2018…X2022 (reaplicação/PPL), D2020 (digital). `CO_ITEM` provou que o digital 2021 e 2022 têm os mesmos itens do impresso: NÃO entram de novo. "ENEM digital" = só questões exclusivas (hoje, 2020).
- Espanhol do digital 2020: caderno PDF que vem em `microdados_enem_2020.zip`.
- X2019_144 = X2018_150 (mesmo item): só a de 2018 ficou. Anuladas em `fora.json`.
- Antes de extrair: `conserta_fontes.py` (2021: glifos `/gNN` com ToUnicode incompleto) e `conserta_cid.py` (2018 dia 2: Type0 Identity-H sem ToUnicode).
- `extrai_enem.py` com `DIG=1` para o digital. `mescla.json` = células unidas; `apaga.json` = sobras de tinta; `patch.json` = recortes refeitos.
- `nivel.py`: b do INEP → 500 + 100·b → cortes Raio XTRI. 18 itens sem b (`sem_nivel.json`) nivelados por avaliadores.
- `gera_saida.py` junta com o `enem.json` anterior (1.289) → 3.315.
