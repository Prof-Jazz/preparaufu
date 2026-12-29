# Listas temáticas (reforço de assuntos com poucas questões)

O Prof. Jazz manda, de vez em quando, um Word com questões de várias bancas sobre um assunto fraco no banco. Elas entram em `tematicas.json` (bucket), que cresce a cada lista: baixar o atual, acrescentar e regravar.

- `bc` = código da banca, por extenso (`UECE`, `UEASIS`...). Nome mostrado: `BANCAX` em `bancodequestoes/index.html`; banca nova = nova chave ali. **Nome da banca sempre em MAIÚSCULAS.** O filtro ordena sozinho.
- id: `L5-<BANCA><ano>-<nn>` (5 alternativas) ou `L4-...` (4). O Caderno de Erros usa o prefixo `L5-` para oferecer A–E. `<nn>` = sequência da banca naquele ano; conferir os ids já usados.
- `p:""` (não são provas completas), `na` = nº de alternativas. Ficam FORA da Análise de Incidência, porque a seleção por assunto distorceria a estatística.
- Pacote: `docx/tem_<DISC>_<assunto>.json` com `x`, `img` e `r`; print `q/<id>.jpg`; ids em `resolvidas.json`.
- Antes de lançar: comparar com o banco e desprezar as repetidas (UFU, FAMERP etc.); discursivas não entram; classificar pelo conteúdo.
- Resoluções: as que vêm no Word do Prof. Jazz são dele (feitas com outra IA) e PODEM ser usadas como base: conferir o conteúdo e o gabarito e ajustar ao padrão da plataforma (texto corrido, sem comentar alternativa por alternativa). Na primeira lista (Origem da vida) o texto publicado foi escrito pelo Claude.
- Banca que já existe no banco (FUVEST, UNESP, ENEM, UERJ, FAMERP...): usar o código já existente em `BANCAS` (F, P, X, J, R...), com `p:""`. O carregador aceita e `analysis()` exclui o que não tem `p`, então não entra na Análise de Incidência.
- Segundo filtro das questões temáticas: `gera_filtros.py` (dicionário `E`).
- 2026-12-28 (Fungos e líquens): 24 novas de 32 enviadas; 8 já estavam no banco.
- 2026-12-28 (Termos da oração): 16 novas de 20 enviadas; as 4 que já estavam no banco ganharam a resolução.
