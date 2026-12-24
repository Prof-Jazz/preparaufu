/* Converte a versão editável das questões (WordprocessingML + OMML, em docx/<prova>_<disc>.json) em HTML + MathML.
   qtextoHTML(frag) -> string HTML para uma "folha" de largura fixa (642px de texto, como a página do Word), que a página amplia ou reduz com CSS zoom.
   Figuras: {{IMG:k:cx:cy}} -> <img> do próprio pacote (cx, cy em EMU). */
(function(){
  var W='http://schemas.openxmlformats.org/wordprocessingml/2006/main',M='http://schemas.openxmlformats.org/officeDocument/2006/math';
  function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
  function kids(n,ln){var o=[];for(var c=n.firstChild;c;c=c.nextSibling)if(c.nodeType===1&&(!ln||c.localName===ln))o.push(c);return o;}
  function kid(n,ln){for(var c=n&&n.firstChild;c;c=c.nextSibling)if(c.nodeType===1&&c.localName===ln)return c;return null;}
  function val(n){return n?(n.getAttributeNS(W,'val')||n.getAttributeNS(M,'val')||n.getAttribute('w:val')||n.getAttribute('m:val')):null;}
  function attr(n,a){return n?(n.getAttributeNS(W,a)||n.getAttribute('w:'+a)):null;}
  var tw=function(t){return Math.round(+t/15*100)/100;}; /* twips -> px (96 dpi) */
  /* ---------- texto ---------- */
  function estiloRun(rPr){var s='',cls=[];if(!rPr)return {s:s,tag:null};
    var b=kid(rPr,'b'),i=kid(rPr,'i'),u=kid(rPr,'u'),va=kid(rPr,'vertAlign'),sz=kid(rPr,'sz'),sh=kid(rPr,'shd'),cor=kid(rPr,'color'),st=kid(rPr,'strike'),caps=kid(rPr,'caps');
    var on=function(n){return n&&val(n)!=='0'&&val(n)!=='false';};
    if(on(b))s+='font-weight:700;';if(on(i))s+='font-style:italic;';if(u&&val(u)!=='none')s+='text-decoration:underline;';if(on(st))s+='text-decoration:line-through;';if(on(caps))s+='text-transform:uppercase;';
    if(sz&&+val(sz)&&+val(sz)!==21)s+='font-size:'+(Math.round(+val(sz)/2*4/3*100)/100)+'px;';
    if(sh){var f=sh.getAttributeNS(W,'fill')||sh.getAttribute('w:fill');if(f&&f!=='auto')s+='background:#'+f+';';}
    if(cor){var c=val(cor);if(c&&c!=='auto'&&c!=='000000')s+='color:#'+c+';';}
    var v=va&&val(va);return {s:s,tag:v==='subscript'?'sub':v==='superscript'?'sup':null};}
  /* em linha numerada (ctx.lnSkip = 2): tudo até a 2ª tabulação é o número da linha, guardado em ctx.lnNum */
  function texto(tx,ctx){if(!(ctx.lnSkip>0))return esc(tx);var o='';
    for(var k=0;k<tx.length;k++){var ch=tx[k];if(ctx.lnSkip>0){if(ch==='\t')ctx.lnSkip--;else if(ctx.lnSkip===1)ctx.lnNum+=ch;}else o+=esc(ch);}return o;}
  function run(r,ctx){var rPr=kid(r,'rPr'),e=estiloRun(rPr),h='';
    kids(r).forEach(function(c){var ln=c.localName;
      if(ln==='t')h+=texto(c.textContent,ctx);else if(ln==='tab'){if(ctx.lnSkip>0)ctx.lnSkip--;else h+='\t';}else if(ln==='br')h+='<br>';else if(ln==='img')h+=imagem(c,ctx);});
    if(!h)return '';if(e.tag)h='<'+e.tag+'>'+h+'</'+e.tag+'>';return e.s?'<span style="'+e.s+'">'+h+'</span>':h;}
  function imagem(c,ctx){var k=c.getAttribute('k'),cx=+c.getAttribute('cx'),cy=+c.getAttribute('cy'),src=ctx.img[k];if(!src){ctx.faltou++;return '';}ctx.nimg++;
    var w=Math.round(cx/9525),h=Math.round(cy/9525);return '<img class="qfig" src="'+src+'" width="'+w+'" height="'+h+'" style="width:'+w+'px;max-width:100%;height:auto" alt="Figura da questão">';}
  function inline(n,ctx){var h='';kids(n).forEach(function(c){var ln=c.localName,ns=c.namespaceURI;
      if(ns===M&&(ln==='oMath'||ln==='oMathPara'))h+=mathml(c,ctx);
      else if(ln==='r')h+=run(c,ctx);else if(ln==='img')h+=imagem(c,ctx);
      else if(ln==='hyperlink'||ln==='smartTag'||ln==='ins'||ln==='fldSimple')h+=inline(c,ctx);
      else if(ln!=='pPr'&&ln!=='proofErr'&&ln!=='bookmarkStart'&&ln!=='bookmarkEnd'&&ln!=='del')ctx.desc[ln]=1;});return h;}
  function paragrafo(p,ctx){var pPr=kid(p,'pPr'),s='',jc=kid(pPr,'jc'),ind=kid(pPr,'ind'),sp=kid(pPr,'spacing'),tabs=kid(pPr,'tabs');
    var j=jc&&val(jc);if(j==='both'||j==='distribute')s+='text-align:justify;';else if(j==='center')s+='text-align:center;';else if(j==='right'||j==='end')s+='text-align:right;';else if(j!=='left'&&j!=='start')s+='text-align:justify;';
    var hang=0;if(ind){var l=attr(ind,'left')||attr(ind,'start'),r=attr(ind,'right')||attr(ind,'end'),fl=attr(ind,'firstLine'),hg=attr(ind,'hanging');
      if(l&&+l)s+='padding-left:'+tw(l)+'px;';if(r&&+r)s+='padding-right:'+tw(r)+'px;';if(fl&&+fl)s+='text-indent:'+tw(fl)+'px;';if(hg&&+hg){hang=+hg;s+='text-indent:-'+tw(hg)+'px;';}}
    var tpos=null,lnR=0,lnL=0;if(tabs){var tl=kids(tabs,'tab');var t0=tl[0];if(t0)tpos=+attr(t0,'pos');
      var tr=tl.filter(function(x){return val(x)==='right';})[0],tlf=tl.filter(function(x){return val(x)==='left';})[0];
      if(tr&&tlf&&hang&&+attr(tlf,'pos')===hang){lnR=+attr(tr,'pos');lnL=hang;}}
    var ts=hang||tpos;if(ts)s+='tab-size:'+tw(ts)+'px;';
    if(sp){var b=attr(sp,'before'),a=attr(sp,'after'),li=attr(sp,'line'),lr=attr(sp,'lineRule');
      s+='margin:'+(b?tw(b):0)+'px 0 '+(a!=null?tw(a):tw(100))+'px;';if(li&&(!lr||lr==='auto'))s+='line-height:'+Math.round(+li/240*1.15*100)/100+';';}
    if(lnL){if(!sp)s+='margin:0;';ctx.lnSkip=2;ctx.lnNum='';var hl=inline(p,ctx);ctx.lnSkip=0;var num=ctx.lnNum.trim();
      var st=s.replace(/text-indent:[^;]*;/,'').replace(/padding-left:[^;]*;/,'');
      return '<p class="ln" style="'+st+'padding-left:'+tw(lnL)+'px"><span class="lnum" style="width:'+tw(lnR)+'px">'+esc(num)+'</span>'+(hl||'&#8203;')+'</p>';}
    var h=inline(p,ctx);var vazio=!h.replace(/<[^>]+>/g,'').replace(/\s/g,'')&&!/<(img|math)/.test(h);
    return '<p'+(s?' style="'+s+'"':'')+(vazio?' class="qv"':'')+'>'+(h||'&#8203;')+'</p>';}
  function tabela(t,ctx){var tblPr=kid(t,'tblPr'),bd=kid(tblPr,'tblBorders'),borda=false;
    if(bd)kids(bd).forEach(function(b){var v=val(b);if(v&&v!=='nil'&&v!=='none')borda=true;});
    var mar=kid(tblPr,'tblCellMar'),ml=mar&&kid(mar,'left'),mr=mar&&kid(mar,'right');var pad='padding:2px '+(mr?tw(attr(mr,'w')):6)+'px 2px '+(ml?tw(attr(ml,'w')):6)+'px;';
    var tot=0;var gr=kid(t,'tblGrid');if(gr)kids(gr,'gridCol').forEach(function(g){tot+=+attr(g,'w')||0;});var tbw=kid(tblPr,'tblW');if(!tot&&tbw)tot=+attr(tbw,'w')||0;
    var h='<table class="qtab'+(borda?' bd':'')+'"><tbody>';
    /* vMerge (célula mesclada na vertical): a que começa ganha rowspan, as continuações não são desenhadas */
    var trs=kids(t,'tr'),grade=trs.map(function(tr){var c=0;return kids(tr,'tc').map(function(tc){var pr=kid(tc,'tcPr'),g=kid(pr,'gridSpan'),vm=kid(pr,'vMerge'),o={c:c,vm:vm?(val(vm)==='restart'?1:2):0};c+=g?+val(g)||1:1;return o;});});
    trs.forEach(function(tr,ri){h+='<tr>';kids(tr,'tc').forEach(function(tc,ci){var cel=grade[ri][ci],rs=1;if(cel.vm===2)return;
        if(cel.vm===1)for(var r2=ri+1;r2<grade.length&&grade[r2].some(function(x){return x.c===cel.c&&x.vm===2;});r2++)rs++;
        var tcPr=kid(tc,'tcPr'),wd=kid(tcPr,'tcW'),gs=kid(tcPr,'gridSpan'),va=kid(tcPr,'vAlign'),sh=kid(tcPr,'shd');
        var st=pad;if(wd&&attr(wd,'type')==='dxa'&&tot)st+='width:'+Math.round(+attr(wd,'w')/tot*1000)/10+'%;';if(va)st+='vertical-align:'+(val(va)==='center'?'middle':val(va)==='bottom'?'bottom':'top')+';';else st+='vertical-align:top;';
        if(sh){var f=sh.getAttributeNS(W,'fill')||sh.getAttribute('w:fill');if(f&&f!=='auto')st+='background:#'+f+';';}
        h+='<td'+(gs?' colspan="'+val(gs)+'"':'')+(rs>1?' rowspan="'+rs+'"':'')+' style="'+st+'">'+bloco(tc,ctx)+'</td>';});h+='</tr>';});
    return h+'</tbody></table>';}
  function bloco(n,ctx){var h='';kids(n).forEach(function(c){var ln=c.localName,ns=c.namespaceURI;
      if(ln==='p'&&ns===W)h+=paragrafo(c,ctx);else if(ln==='tbl')h+=tabela(c,ctx);else if(ns===M&&ln==='oMathPara')h+='<p style="text-align:center;margin:4px 0 8px">'+mathml(c,ctx)+'</p>';
      else if(ln==='sdt'){var sc=kid(c,'sdtContent');if(sc)h+=bloco(sc,ctx);}
      else if(ln!=='tcPr'&&ln!=='sectPr')ctx.desc[ln]=1;});return h;}
  /* ---------- equações: OMML -> MathML ---------- */
  var OPS='+-−–=<>≤≥≠≈±∓×·÷/∶:,;()[]{}|∣∥→←↔⇒⇔∈∉⊂⊃⊆⊇∪∩∅∞∑∏∫√%°′″!∠⊥∥∆∇∂…⋯…≡∼≅';
  function tokens(t,normal){var o='',re=/(\d+(?:[.,]\d+)*)|([A-Za-zÀ-ÿΑ-Ωα-ωϕϑϵ]+)|(\s+)|(.)/g,m;
    while((m=re.exec(t))){if(m[1])o+='<mn>'+esc(m[1])+'</mn>';
      else if(m[2]){if(normal||m[2].length>1&&/^(sen|cos|tg|tan|cotg|cot|sec|cossec|csc|log|ln|lim|mod|máx|mín|max|min|arc\w*)$/i.test(m[2]))o+='<mi mathvariant="normal">'+esc(m[2])+'</mi>';
        else if(m[2].length>1)o+=m[2].split('').map(function(ch){return '<mi>'+esc(ch)+'</mi>';}).join('');else o+='<mi>'+esc(m[2])+'</mi>';}
      else if(m[3])o+='<mspace width="0.25em"/>';else if(OPS.indexOf(m[4])>=0)o+='<mo'+('()[]{}|∣‖'.indexOf(m[4])>=0?' stretchy="false"':'')+'>'+esc(m[4])+'</mo>';else o+='<mi>'+esc(m[4])+'</mi>';}
    return o;}
  function mrow(n,ctx){var h='';kids(n).forEach(function(c){h+=mnode(c,ctx);});return '<mrow>'+h+'</mrow>';}
  function arg(n,ln,ctx){var k=kid(n,ln);return k?mrow(k,ctx):'<mrow></mrow>';}
  function prop(n,pr,ln){var p=kid(n,pr);var k=p&&kid(p,ln);return k?val(k):null;}
  function mnode(c,ctx){var ln=c.localName;if(c.namespaceURI!==M){if(ln==='r')return '<mtext>'+esc(c.textContent)+'</mtext>';return '';}
    switch(ln){
      case 'r':{var rp=kid(c,'rPr'),sty=rp&&kid(rp,'sty'),nor=rp&&kid(rp,'nor');var t='';kids(c,'t').forEach(function(x){t+=x.textContent;});
        var wr=kid(c,'rPr'),wrs=[];for(var z=c.firstChild;z;z=z.nextSibling)if(z.nodeType===1&&z.localName==='rPr'&&z.namespaceURI===W)wrs.push(z);var cor=null,neg=sty&&val(sty)==='b';wrs.forEach(function(w){var cc=kid(w,'color');if(cc&&val(cc)&&val(cc)!=='auto'&&val(cc)!=='000000')cor=val(cc);if(kid(w,'b'))neg=true;});
        var o=nor?'<mtext>'+esc(t)+'</mtext>':tokens(t,sty&&(val(sty)==='p'||val(sty)==='b'));if(neg)o='<mstyle mathvariant="bold">'+o.replace(/<mi>/g,'<mi mathvariant="bold">')+'</mstyle>';if(cor&&/^[0-9A-Fa-f]{6}$/.test(cor))o='<mstyle mathcolor="#'+cor+'">'+o+'</mstyle>';return o;}
      case 'e':case 'num':case 'den':case 'sub':case 'sup':case 'deg':case 'lim':case 'fName':return mrow(c,ctx);
      case 'f':{var ty=prop(c,'fPr','type');if(ty==='lin')return '<mrow>'+arg(c,'num',ctx)+'<mo>/</mo>'+arg(c,'den',ctx)+'</mrow>';
        return '<mfrac displaystyle="true"'+(ty==='noBar'?' linethickness="0"':'')+'>'+arg(c,'num',ctx)+arg(c,'den',ctx)+'</mfrac>';}
      case 'sSub':return '<msub>'+arg(c,'e',ctx)+arg(c,'sub',ctx)+'</msub>';
      case 'sSup':return '<msup>'+arg(c,'e',ctx)+arg(c,'sup',ctx)+'</msup>';
      case 'sSubSup':return '<msubsup>'+arg(c,'e',ctx)+arg(c,'sub',ctx)+arg(c,'sup',ctx)+'</msubsup>';
      case 'sPre':return '<mmultiscripts>'+arg(c,'e',ctx)+'<mprescripts/>'+arg(c,'sub',ctx)+arg(c,'sup',ctx)+'</mmultiscripts>';
      case 'rad':{var dh=prop(c,'radPr','degHide');var deg=kid(c,'deg');var vazio=!deg||!deg.textContent.trim();
        return (dh==='1'||dh==='on'||dh==='true'||vazio)?'<msqrt>'+arg(c,'e',ctx)+'</msqrt>':'<mroot>'+arg(c,'e',ctx)+arg(c,'deg',ctx)+'</mroot>';}
      case 'd':{var bc=prop(c,'dPr','begChr'),ec=prop(c,'dPr','endChr'),sc=prop(c,'dPr','sepChr');bc=bc==null?'(':bc;ec=ec==null?')':ec;sc=sc==null?'|':sc;
        var es=kids(c,'e').map(function(e){return mrow(e,ctx);});var alto=es.some(function(h){return /<(mfrac|msqrt|mroot|mtable|munderover)/.test(h);});var st=alto?'':' stretchy="false"';
        return '<mrow>'+(bc?'<mo fence="true"'+st+'>'+esc(bc)+'</mo>':'')+es.join('<mo separator="true"'+st+'>'+esc(sc)+'</mo>')+(ec?'<mo fence="true"'+st+'>'+esc(ec)+'</mo>':'')+'</mrow>';}
      case 'acc':{var ch=prop(c,'accPr','chr');ch=ch==null?'̂':ch;var map={'̂':'^','̃':'~','̇':'˙','̈':'¨','⃗':'→','̄':'¯','̅':'¯'};
        var mc=map[ch]||ch;if(mc==='¯')return '<mrow style="border-top:0.06em solid currentColor;padding-top:0.06em">'+arg(c,'e',ctx)+'</mrow>';return '<mover accent="true">'+arg(c,'e',ctx)+'<mo>'+esc(mc)+'</mo></mover>';}
      case 'bar':{var ps=prop(c,'barPr','pos');return ps==='top'?'<mrow style="border-top:0.06em solid currentColor;padding-top:0.06em">'+arg(c,'e',ctx)+'</mrow>':'<munder>'+arg(c,'e',ctx)+'<mo>_</mo></munder>';}
      case 'groupChr':{var gc=prop(c,'groupChrPr','chr')||'⏟',gp=prop(c,'groupChrPr','pos');return gp==='top'?'<mover>'+arg(c,'e',ctx)+'<mo>'+esc(gc)+'</mo></mover>':'<munder>'+arg(c,'e',ctx)+'<mo>'+esc(gc)+'</mo></munder>';}
      case 'limLow':return '<munder>'+arg(c,'e',ctx)+arg(c,'lim',ctx)+'</munder>';
      case 'limUpp':return '<mover>'+arg(c,'e',ctx)+arg(c,'lim',ctx)+'</mover>';
      case 'func':return '<mrow>'+arg(c,'fName',ctx)+'<mo>&#x2061;</mo>'+arg(c,'e',ctx)+'</mrow>';
      case 'nary':{var nc=prop(c,'naryPr','chr')||'∫';return '<mrow><munderover><mo>'+esc(nc)+'</mo>'+arg(c,'sub',ctx)+arg(c,'sup',ctx)+'</munderover>'+arg(c,'e',ctx)+'</mrow>';}
      case 'm':{return '<mtable>'+kids(c,'mr').map(function(r){return '<mtr>'+kids(r,'e').map(function(e){return '<mtd>'+mrow(e,ctx)+'</mtd>';}).join('')+'</mtr>';}).join('')+'</mtable>';}
      case 'eqArr':return '<mtable columnalign="left">'+kids(c,'e').map(function(e){return '<mtr><mtd>'+mrow(e,ctx)+'</mtd></mtr>';}).join('')+'</mtable>';
      case 'box':case 'borderBox':case 'phant':return arg(c,'e',ctx);
      case 'oMath':return mrow(c,ctx);
      default:if(!/Pr$/.test(ln))ctx.desc['m:'+ln]=1;return '';}}
  function mathml(n,ctx){ctx.nmath++;var bl=n.localName==='oMathPara';var h='';
    (bl?kids(n,'oMath'):[n]).forEach(function(o){h+='<math'+(bl?' display="block"':'')+'>'+mrow(o,ctx)+'</math>';});
    /* vírgula decimal partida em dois runs ("22" "," "5°"): sem o espaço de separador entre os algarismos */
    h=h.replace(/(<\/mn>(?:<\/mrow>)*)<mo>,<\/mo>((?:<m(?:sup|sub|subsup|row)>)*<mn>)/g,'$1<mo lspace="0" rspace="0">,</mo>$2');return h;}
  window.qtextoHTML=function(frag){var ctx={img:frag.img||{},desc:{},nimg:0,faltou:0,nmath:0};
    var x=String(frag.x||'').replace(/\{\{IMG:([^:}]+):(\d+):(\d+)\}\}/g,function(_,k,cx,cy){return '<w:r><w:img k="'+k+'" cx="'+cx+'" cy="'+cy+'"/></w:r>';});
    var doc=new DOMParser().parseFromString('<root xmlns:w="'+W+'" xmlns:m="'+M+'" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'+x+'</root>','application/xml');
    if(doc.getElementsByTagName('parsererror').length)return {html:null,erro:'XML inválido',ctx:ctx};
    var h=bloco(doc.documentElement,ctx);return {html:h,ctx:ctx};};
})();
