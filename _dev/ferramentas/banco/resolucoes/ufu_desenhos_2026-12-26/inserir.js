// Rodar na página do Banco (admin). N = {pacote:{id:{pos:'top'|'resp'|'anc',a,png,cx,cy}}} (vem do envia.py). Insere a figura na resolução que está NO AR, sem trocar o texto.
const pars=r=>{const re=/<w:tbl>[\s\S]*?<\/w:tbl>|<w:p[ >][\s\S]*?<\/w:p>/g;const L=[];let m;while(m=re.exec(r))L.push({i:m.index,t:m[0].startsWith('<w:tbl')?'':m[0].replace(/<[^>]+>/g,'').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&').trim()});return L;};
function insere(q,x){ // devolve '' se deu certo ou o problema
 if((q.img&&q.img.res1)||q.r.includes('{{IMG:res'))return 'já tem figura';
 const L=pars(q.r);let k=L[0].i;
 if(x.pos!=='top'){const c=L.filter(p=>p.t.startsWith(x.pos==='resp'?'Resposta':x.a));if(c.length!==1)return 'âncora '+c.length;k=c[0].i;}
 q.r=q.r.slice(0,k)+`<w:p><w:pPr><w:keepLines/><w:spacing w:after="100"/><w:jc w:val="center"/></w:pPr>{{IMG:res1:${x.cx}:${x.cy}}}</w:p>`+q.r.slice(k);
 q.img=Object.assign({},q.img||{},{res1:x.png});return '';}
// Antes de gravar docx/<pacote>.json, gravar a versão lida em _backup/20261226-ufu-desenhos/docx/. No máximo ~16 pacotes por script (45 s).
