/* Respostas do Banco de Questões viram "sessões de estudo" para as estatísticas (dashboard, comportamento da turma, rankings).
   Respostas seguidas da mesma matéria, com até 15 minutos entre uma e outra, formam uma sessão.
   Tempo da sessão = da primeira à última resposta + 3 minutos (a última questão).
   Respostas dadas DURANTE uma sessão aberta da Sala de Estudos (S = sessões reais, entre inicio e fim) não somam tempo (ele já está na sessão);
   se a sessão é da mesma matéria e o aluno informou questões ao encerrar, as respostas até esse número já estão nela e não contam de novo. */
(function(){
  var GAP=15*60000,POR_Q=180;
  window.bancoSessoes=function(R,S){
    var L=(R||[]).slice().sort(function(a,b){return a.email<b.email?-1:a.email>b.email?1:(a.criado<b.criado?-1:a.criado>b.criado?1:0);});
    if(S&&S.length){var por={};
      S.forEach(function(s){if(!s||s.banco||!s.inicio||!s.email)return;var i=new Date(s.inicio).getTime(),f=s.fim?new Date(s.fim).getTime():i+(s.segundos||0)*1000;
        (por[s.email]=por[s.email]||[]).push({i:i,f:Math.max(f,i+(s.segundos||0)*1000),m:s.materia,q:s.questoes||0});});
      L=L.map(function(r){var c={};for(var k in r)c[k]=r[k];delete c._dentro;return c;}).filter(function(r){var t=new Date(r.criado).getTime(),ss=por[r.email]||[],s=null;
        for(var k=0;k<ss.length;k++){if(t>=ss[k].i&&t<=ss[k].f){s=ss[k];if(s.m===(r.materia||'Outras')&&s.q>0)break;}}
        if(!s)return true;if(s.m===(r.materia||'Outras')&&s.q>0){s.q--;return false;}r._dentro=1;return true;});}
    var out=[],cur=null;
    L.forEach(function(r){var t=new Date(r.criado).getTime(),m=r.materia||'Outras',dt=!!r._dentro;
      if(cur&&cur.email===r.email&&cur.materia===m&&cur._dt===dt&&t-cur._fim<=GAP){cur._fim=t;cur.questoes++;if(r.correta)cur.acertos++;else cur.erros++;cur._tops[r.topico||'']=1;}
      else{cur={id:'banco-'+r.email+'-'+t,email:r.email,_ini:t,_fim:t,_dt:dt,materia:m,tipo:'questoes',questoes:1,acertos:r.correta?1:0,erros:r.correta?0:1,plano_item:null,banco:true,detalhe:{banco:true},_tops:{}};cur._tops[r.topico||'']=1;out.push(cur);}});
    out.forEach(function(s){s.segundos=s._dt?0:Math.round((s._fim-s._ini)/1000)+POR_Q;if(s._dt)s.detalhe.dentro=true;s.inicio=new Date(s._ini).toISOString();s.fim=new Date(s._fim+POR_Q*1000).toISOString();
      var tp=Object.keys(s._tops).filter(Boolean);s.assunto='Banco de Questões'+(tp.length?' · '+tp.slice(0,2).join(', ')+(tp.length>2?' e mais '+(tp.length-2):''):'');delete s._ini;delete s._fim;delete s._dt;delete s._tops;});
    return out;};
})();
