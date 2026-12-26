"""Monta a resolução (lista de blocos) em WordprocessingML, no padrão do campo r dos pacotes.
Bloco: "texto com $latex$ inline e **negrito**"  |  ["eq", "latex em destaque"]  |  ["ctr", "texto centralizado, ex. equação química"]  |  ["tbl", [[cab...],[...]]]"""
import sys
sys.path.insert(0,'/home/claude/preparaufu/_dev/ferramentas/banco/oficiais')
import mathx
mathx.SYM.update({r'\eta':'η',r'\epsilon':'ε',r'\varepsilon':'ε',r'\phi':'φ',r'\tau':'τ',r'\kappa':'κ',r'\nu':'ν',r'\xi':'ξ',r'\psi':'ψ',r'\Omega':'Ω',r'\Phi':'Φ',r'\Sigma':'Σ',r'\Theta':'Θ',r'\Lambda':'Λ',r'\leftrightarrow':'↔',r'\rightarrow':'→',r'\longrightarrow':'→',r'\leftarrow':'←',r'\rightleftharpoons':'⇌',r'\neq':'≠',r'\leq':'≤',r'\geq':'≥',r'\partial':'∂',r'\nabla':'∇'})
PP='<w:pPr><w:keepLines/><w:spacing w:after="100"/><w:jc w:val="{jc}"/></w:pPr>'
def build(blocks):
    xs=[]
    for b in blocks:
        if isinstance(b,str):
            xs.append(f'<w:p>{PP.format(jc="both")}{mathx.runs(b)}</w:p>')
        elif b[0]=='eq':
            xs.append(f'<w:p>{PP.format(jc="center")}<m:oMathPara>{mathx.omml(b[1])}</m:oMathPara></w:p>')
        elif b[0]=='ctr':
            xs.append(f'<w:p>{PP.format(jc="center")}{mathx.runs(b[1])}</w:p>')
        elif b[0]=='img':
            from PIL import Image
            w,h=Image.open(f'/home/claude/ita/figr/{b[1]}.png').size
            xs.append(f'<w:p>{PP.format(jc="center")}{{{{IMG:res1:{int(w/200*914400)}:{int(h/200*914400)}}}}}</w:p>')
        elif b[0]=='tbl':
            xs.append(mathx.table(b[1]))
        else: raise ValueError('bloco desconhecido: %r'%(b[0],))
    return ''.join(xs)

def blocos(v):
    """Blocos da resolução + observação da plataforma (campo nota), se houver."""
    b=list(v.get('r') or [])
    if v.get('nota'): b.append('**Observação da plataforma:** '+v['nota'].strip())
    return b

def imagens(v):
    import base64
    return {'res1':'data:image/png;base64,'+base64.b64encode(open(f'/home/claude/ita/figr/{b[1]}.png','rb').read()).decode() for b in v['r'] if b[0]=='img' and not isinstance(b,str)}
