# PREPARA UFU (preparaufu.com.br)

Antes de qualquer mudança, leia `_dev/MANUAL-TECNICO.md` (e, para mudança estrutural, o mapa `_dev/ARQUITETURA.md` e o índice do código `_dev/MAPA-CODIGO.md`): arquitetura, papéis de usuário, banco de dados (Supabase), menu, regras do Cronograma Semanal, como publicar e testar.

- SQL já aplicado: `_dev/sql/` · ferramentas (versão e simulador do Supabase): `_dev/ferramentas/`
- Publicar: `python3 _dev/ferramentas/versao.py .` → commit (só `user.name=Prof-Jazz`) → `git push origin HEAD:main`
- Toda melhoria para as turmas vale também para a mentoria individual e precisa funcionar no "Ver como aluno".
