-- 24/12/2026: temas das aulas de Matemática (seg/qua/qui) de 04/01 a 25/03/2027, um capítulo da apostila por aula,
-- e 29/03 como revisão (semana da prova inteira de revisão). Atualiza as aulas sem tema e cria as quartas.
with t(d,tit) as (values
('2027-01-04'::date,'Função Exponencial'),
('2027-01-06','Logaritmos e Funções Logarítmicas'),
('2027-01-07','Módulo e Função Modular'),
('2027-01-11','Função Composta e Função Inversa'),
('2027-01-13','Progressão Aritmética e Progressão Geométrica'),
('2027-01-14','Porcentagem e Matemática Financeira'),
('2027-01-18','Divisibilidade'),
('2027-01-20','Estatística'),
('2027-01-21','Triângulos'),
('2027-01-25','Semelhança de Triângulos'),
('2027-01-27','Polígonos e Quadriláteros Notáveis'),
('2027-01-28','Circunferência'),
('2027-02-01','Área de Figuras Planas'),
('2027-02-04','Poliedros e Prismas'),
('2027-02-11','Cilindros'),
('2027-02-15','Pirâmide'),
('2027-02-17','Cone'),
('2027-02-18','Esfera'),
('2027-02-22','Geometria Analítica: Estudo do Ponto'),
('2027-02-24','Geometria Analítica: Estudo da Reta'),
('2027-02-25','Geometria Analítica: Estudo da Circunferência'),
('2027-03-01','Trigonometria no Triângulo Retângulo'),
('2027-03-03','Trigonometria no Ciclo Trigonométrico'),
('2027-03-04','Transformações Trigonométricas'),
('2027-03-08','Funções Trigonométricas'),
('2027-03-10','Análise Combinatória'),
('2027-03-11','Probabilidade'),
('2027-03-15','Matrizes e Determinantes'),
('2027-03-17','Sistemas Lineares'),
('2027-03-18','Números Complexos: Forma Algébrica'),
('2027-03-22','Números Complexos: Forma Trigonométrica'),
('2027-03-24','Polinômios'),
('2027-03-25','Equações Algébricas')
), u as (
 update aulas a set titulo=t.tit, professor='Prof. Jazz', atualizado_em=now()
 from t where a.data=t.d and a.tipo='aula' and a.titulo is null returning a.data
), i as (
 insert into aulas(data,ini,fim,tipo,titulo,professor,turmas)
 select d,'19:00','20:30','aula',tit,'Prof. Jazz','{assessoria,matematica}' from t
 where not exists(select 1 from aulas a where a.data=t.d and a.tipo='aula') returning data
), r as (
 update aulas set tipo='revisao', titulo='Revisão final', atualizado_em=now()
 where data='2027-03-29' and tipo='aula' and titulo is null returning data
) select (select count(*) from u) atualizadas,(select count(*) from i) criadas,(select count(*) from r) revisao;
