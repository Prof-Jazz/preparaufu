import sys, json
sys.path.insert(0, '/home/claude/ufu')
from mathx import build
from band import band, alt_bands, imgblock

Q = {}
Q['2026-2_21'] = ([
  ('p', 'Na figura I, a região hachurada de extremidades $A$ e $E$ corresponde a um semicírculo de raio $r$ cm, enquanto o setor circular $ABD$ possui o mesmo raio $r$ desse semicírculo hachurado.'),
  ('fig', ('F', 330)),
  ('cap', 'Figuras ilustrativas e sem escala'),
  ('p', 'Sabendo-se que a altura $h$ do triângulo $ABC$ é igual a $3\\sqrt{3}$ cm, então a área do setor circular $BAC$ destacada em cor cinza na figura II é, em cm^{2}, igual a'),
  ('alt', 'A $12\\pi$'), ('alt', 'B $6\\pi$'), ('alt', 'C $9\\pi$'), ('alt', 'D $3\\pi$')],
  ('semicírculo hachurado.', 'Figuras ilustrativas'))
Q['2026-2_22'] = ([
  ('p', 'No semicírculo de diâmetro $AB=3$ cm, ilustrado na figura, os pontos $C$ e $D$ estão dispostos de tal modo que os ângulos $B\\hat{A}C$ e $C\\hat{A}D$ possuem a mesma medida $x$.'),
  ('fig', ('F', 260)),
  ('cap', 'Figura ilustrativa e sem escala'),
  ('p', 'Sabendo-se que $\\cos(x)=\\frac{2\\sqrt{2}}{3}$, então a medida do segmento $BD$, em cm, é igual a'),
  ('alt', 'A $\\frac{4\\sqrt{2}}{3}$'), ('alt', 'B $\\frac{\\sqrt{17}}{3}$'), ('alt', 'C $\\frac{8\\sqrt{2}}{3}$'), ('alt', 'D $\\frac{8\\sqrt{5}}{3}$')],
  ('mesma medida', 'Figura ilustrativa'))
Q['2026-2_24'] = ([
  ('p', 'Um \\it{Pyraminx} é um tipo de cubo mágico (ou Cubo de Rubik) com formato de um tetraedro regular em que cada face é formada por 9 pequenos triângulos equiláteros congruentes, como ilustra a figura.'),
  ('fig', ('F', 190)),
  ('cap', 'Figura ilustrativa e sem escala'),
  ('p', 'Nessas condições, se um \\it{Pyraminx} possui 6 cm de altura, então a área de cada pequeno triângulo em suas faces é, em cm^{2}, igual a'),
  ('alt', 'A $\\frac{2\\sqrt{7}}{7}$'), ('alt', 'B $\\frac{\\sqrt{2}}{2}$'), ('alt', 'C $\\frac{4\\sqrt{3}}{27}$'), ('alt', 'D $\\frac{3\\sqrt{3}}{2}$')],
  ('como ilustra a figura.', 'Figura ilustrativa'))
Q['2026-2_25'] = ([
  ('p', 'Sejam $m$ e $n$ números inteiros positivos e $A$ uma matriz quadrada de ordem 2 cujos elementos estão dispostos na forma'),
  ('eq', 'A=\\begin{bmatrix} m & n \\\\ n & 4m \\end{bmatrix}'),
  ('p', 'Sabendo-se que o determinante da matriz $A$ é 7, então $m+n$ é um número'),
  ('alt', 'A primo.'), ('alt', 'B quadrado perfeito.'), ('alt', 'C divisor de 7.'), ('alt', 'D múltiplo de 3.')], None)
Q['2026-2_26'] = ([
  ('p', 'Considere 4 semicírculos, todos de mesmo raio $r$, conforme representados na figura I. Esses semicírculos são justapostos pelas respectivas extremidades, dando origem ao gráfico de uma função real de variável real $y=f(x)$ definida no domínio $[1,\\,11]$, conforme indicado na figura II.'),
  ('fig', ('F', 420)),
  ('p', 'Nas condições apresentadas, o comprimento da curva, em unidade de comprimento, correspondente ao gráfico de $f$ é igual a'),
  ('alt', 'A $10\\pi$'), ('alt', 'B $5\\pi$'), ('alt', 'C $\\frac{11\\pi}{4}$'), ('alt', 'D $\\frac{11\\pi}{2}$')],
  ('definida no domínio', 'Nas condições apresentadas'))
Q['2026-2_27'] = ([
  ('p', 'Os números complexos $z_1=(m+3)+(m^2-9)\\cdot i$ e $z_2=(m-3)+(11-m)\\cdot i$, se representados geometricamente no plano de Argand-Gauss (correspondente ao sistema cartesiano $xOy$), dão origem a dois pontos que, juntamente com a origem $O(0,0)$ do sistema, são vértices de um triângulo $T$, sendo $m$ uma constante real e $i$ a unidade imaginária.'),
  ('p', 'Se $m$ é tal que $z_1$ é um número real não nulo, então o perímetro de $T$, em unidade de comprimento, é igual a'),
  ('alt', 'A 24'), ('alt', 'B $11+\\sqrt{73}$'), ('alt', 'C $14+\\sqrt{14}$'), ('alt', 'D 12')], None)
Q['2026-2_28'] = ([
  ('p', 'Em uma visita guiada às instalações do Teatro Municipal do Rio de Janeiro, de um grupo formado por 6 turistas brasileiros e $k$ turistas estrangeiros, sendo $k$ um número inteiro positivo, foram sorteados aleatoriamente dois participantes para ganhar brindes promocionais.'),
  ('p', 'Sabendo-se que a probabilidade de que os dois sorteados sejam brasileiros é igual a $\\frac{1}{3}$, então o valor de $k$ é igual a'),
  ('alt', 'A 5'), ('alt', 'B 9'), ('alt', 'C 4'), ('alt', 'D 2')], None)
Q['2026-2_29'] = ([
  ('p', 'Considere a função de variável real $y=f(x)$ definida para $x\\ge 0$ e graficamente representada no sistema cartesiano.'),
  ('fig', ('F', 270)),
  ('cap', 'Figura ilustrativa e sem escala'),
  ('p', 'Se $A(3,0)$ e $f(8)=6$, então a área do triângulo $OAB$, em unidade de área, é igual a'),
  ('alt', 'A $\\frac{27}{2}$'), ('alt', 'B $\\frac{27}{4}$'), ('alt', 'C $\\frac{9}{2}$'), ('alt', 'D $\\frac{9}{4}$')],
  ('sistema cartesiano.', 'Figura ilustrativa'))
Q['2025-2_65'] = ([
  ('pi', 'O presente ano de 2025 é um número com destacadas propriedades matemáticas; por exemplo, é um quadrado perfeito, isto é, $2025=45^2$. Além disso, o número 2025 pode ser escrito como a soma dos termos de uma Progressão Aritmética de dez termos, com termo inicial igual a zero e razão $r$.'),
  ('pi', 'Segundo as informações apresentadas, a razão $r$ é igual a'),
  ('alt', 'A 45'), ('alt', 'B 81'), ('alt', 'C $403/9$'), ('alt', 'D $405/11$')], None)
Q['2025-2_66'] = ([
  ('pi', 'Uma função polinomial de segundo grau possui duas raízes complexas $z_1$ e $z_2$ cuja diferença entre elas é igual a $4i$ e cujo produto é igual a 13. Nessas condições, o módulo da soma dessas duas raízes $\\abs{z_1+z_2}$ é igual a'),
  ('alt', 'A 10'), ('alt', 'B 6'), ('alt', 'C 2'), ('alt', 'D 3')], None)
Q['2025-2_67'] = ([
  ('pi', 'Um relógio analógico marca precisamente 2 horas e 30 minutos. A figura a seguir ilustra esse relógio no plano cartesiano, com formato de um círculo de raio 1 cm e centro na origem, de modo que o ponteiro das horas aponta para o ponto $\\text{P}$ de coordenadas cartesianas $(a,b)$.'),
  ('fig', ('F', 220)),
  ('pi', 'O produto $a\\cdot b$ das coordenadas cartesianas do ponto $\\text{P}$, em cm, é igual a'),
  ('alt', 'A $1/4$'), ('alt', 'B $1/2$'), ('alt', 'C $\\sqrt{2}/4$'), ('alt', 'D $\\sqrt{2}/2$')],
  ('coordenadas cartesianas', 'O produto'))
Q['2025-2_69'] = ([
  ('pi', 'Em uma atividade educacional, integrada à análise gramatical de palavras, foi proposto aos estudantes que fossem sorteadas, ao acaso, uma das letras da palavra IMPERATRIZ e, posteriormente, uma das letras da palavra UMUARAMA.'),
  ('pi', 'Nessas condições, a probabilidade de que as letras sorteadas sejam ambas vogais é igual a'),
  ('alt', 'A $1/2$'), ('alt', 'B $5/18$'), ('alt', 'C $1/4$'), ('alt', 'D $5/12$')], None)

def run(Q):
    import glob
    B = {o['i']: o for o in json.load(open('/home/claude/banco/pub/banco.json'))}
    done = []
    for k, (blocks, anchors) in Q.items():
        figs = {}
        if isinstance(anchors, dict):
            for kk, a in anchors.items():
                if isinstance(a, tuple) and a and a[0] == '_img': figs[kk] = imgblock(k, *a[1:]); continue
                if kk == '_alts': figs.update({'ALT' + L: v for L, v in alt_bands(k, *a).items()})
                else: figs[kk] = band(k, *a)
        elif anchors:
            figs['F'] = band(k, *anchors)
        x = build(blocks, figs)
        fn = f"/home/claude/docxq/{B[k]['b']}.json"; d = json.load(open(fn))
        d[k] = {'x': x, 'img': {kk: v[0] for kk, v in figs.items()}, 'm': False, 'manual': True}
        json.dump(d, open(fn, 'w'), separators=(',', ':')); done.append(k)
    return done

if __name__ == '__main__':
    print(run(Q))
