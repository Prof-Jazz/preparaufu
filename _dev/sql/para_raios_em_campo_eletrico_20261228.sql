-- APLICADO em 28/12/2026 (pedido do Prof. Jazz): "Descargas atmosféricas e para-raios" saiu do plano; o conteúdo fica em "Campo elétrico".
-- Turmas: plano_itens 78 removido (sessões -> 126). Mentoria: m_plano 496 e 1361 removidos. Cópia em public.bkp_pararaios_20261228 (tab, j).
-- Rodado com session_replication_role=replica, por isso plano_feito/plano_remarcado foram apagados à mão.
delete from plano_feito where item=78;
delete from plano_remarcado where item=78;
delete from plano_itens where id=78;
delete from m_plano where materia='Física' and assunto='Descargas atmosféricas e para-raios';
delete from incidencia where materia='Física' and assunto='Descargas atmosféricas e para-raios';
update incidencia set valor='2' where materia='Física' and assunto='Campo elétrico';
update incidencia set gtxt=replace(gtxt,'5 questões','6 questões') where materia='Física' and grupo='Eletrostática';
update sessoes set assunto='Campo elétrico', plano_item=126 where materia='Física' and assunto='Descargas atmosféricas e para-raios';
update plano_reag_hist h set snapshot=(select coalesce(jsonb_agg(x),'[]') from jsonb_array_elements(h.snapshot) x where x->>'item'<>'78')
 where area='turma' and snapshot @> '[{"item":78}]';
-- Desfazer: reinserir de bkp_pararaios_20261228 com jsonb_populate_record.
