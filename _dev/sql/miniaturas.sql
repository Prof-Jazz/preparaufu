-- Miniaturas dos documentos em Materiais (06/12/2026): caminho da imagem da 1ª página no bucket público "capas" (thumbs/<path>.webp)
alter table public.arquivos   add column if not exists capa text;
alter table public.m_arquivos add column if not exists capa text;
