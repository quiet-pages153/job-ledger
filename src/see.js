/* 사업내역·개인내역·카드내역(33판): 거래내역에서 나눈 결과를 보기만 하는 화면. 나누는 곳은 거래내역 하나뿐이다. 금액은 month()와 첫 화면의 셈과 늘 같아야 한다 */
const SEE={biz:'사업내역',prv:'개인내역',crd:'카드내역'},isSee=()=>!!SEE[tab];
let vk={biz:'o',prv:'o',crd:''},va='',vy='m';
/* 화면마다: 큰 칸(값, 이름, 색, 어떤 거래). 카드의 입금은 환불이라 쓴 돈에서 빼고, 통장의 개인 입금은 개인 수입으로 따로 둔다 */
const seeM=()=>{const ty=new Map(S.accs.map(a=>[a.id,a.type])),cd=t=>ty.get(t.acc)==='card',o=t=>t.out-t.in,i=t=>t.in-t.out;return{
  biz:[['o','사업 지출','c1',t=>isCo(t.cat),o],['i','사업 수입','sl',t=>t.cat==='sale',i]],
  prv:[['o','개인 지출','c3',t=>t.cat==='priv'&&(cd(t)||!(t.in>0)),o],['i','개인 수입','c2',t=>t.cat==='priv'&&!cd(t)&&t.in>0,i]],
  crd:[['','전체','',cd,o],['co','사업 지출','c1',t=>cd(t)&&isCo(t.cat),o],['pr','개인 지출','c3',t=>cd(t)&&t.cat==='priv',o],['un','모름','vo',t=>cd(t)&&!t.cat,o]]}[tab]};
const seeAll=()=>{const X=S.txs.map(t=>({t,acc:t.acc,date:t.date,time:t.time,desc:t.desc,cat:t.cat,in:t.in,out:t.out}));
  /* 업무일지에 직접 적은 입금도 사업 수입이다(month와 같게) */
  if(tab==='biz')for(const j of S.jobs)for(const p of j.pays)if(!p.tx)X.push({t:null,acc:'',date:p.date,time:'',desc:j.client,cat:'sale',in:p.amt,out:0});return X};
const seeRows=(X=seeAll())=>{const q=seeM().find(q=>q[0]===vk[tab]);return X.filter(x=>x.date.startsWith(mon)&&q[3](x)&&(!va||x.acc===va)&&wkOk(x)).map(x=>({...x,v:q[4](x)})).sort((a,b)=>-byNew(a,b))};
/* 달마다의 합. has는 그 달 자료가 하나라도 있는지(없는 달은 0이 아니라 빈칸) */
function seeMon(X){const K=seeM(),cd=tab==='crd',ty=new Map(S.accs.map(a=>[a.id,a.type])),G=new Map;for(const x of X){const k=x.date.slice(0,7);if(cd&&ty.get(x.acc)!=='card')continue;let g=G.get(k);if(!g)G.set(k,g={k});for(const[n,,,f,v]of K)if(f(x)){const w=n||'all';g[w]=(g[w]||0)+v(x)}}return G}
/* 만원으로 줄일 때 만원 미만 적자가 '-0'이 되지 않게 */
const man=v=>{const n=Math.round(Math.abs(v)/1e4);return(n&&v<0?-n:n).toLocaleString('ko-KR')},mSpan=L=>L.length>1&&L.every((m,i)=>!i||m===L[i-1]+1)?`${L[0]}~${L.at(-1)}월`:L.join(', ')+'월';
function seeSide(X){const y=+mon.slice(0,4),G=seeMon(X),K=seeM(),biz=tab==='biz',cd=tab==='crd',
    /* 도표와 표의 줄: 수입이 먼저, 지출이 다음, 끝은 순수익이나 전체 */
    B=(biz||tab==='prv'?[K[1],K[0]]:[K[1],K[2]]).map(([k,n,c])=>({k,n,c,f:g=>g[k]||0})),Z=biz?{n:'순수익',f:g=>(g.i||0)-(g.o||0)}:cd?{n:'전체',f:g=>g.all||0}:null,
    at=(y,m)=>G.get(y+'-'+pad(m)),MS=Array.from({length:12},(_,i)=>i+1),cm=+mon.slice(5),
    seg=tabs([['m','월별'],['y','연도별']],vy,'vy','비교','s'),
    dotc=c=>`<i class="vd" style="background:var(--${c})"></i>`,neg=v=>v<=-5e3?' class="l"':'',
    /* L: 달마다 보일 두 값 [색, 값(달)] */
    cols=(P,yy)=>{const mx=Math.max(1,...MS.flatMap(m=>P.map(p=>p[1](m)||0)));return`<div class="vc">${MS.map(m=>{const k=yy+'-'+pad(m),on=m===cm,T=P.map(p=>[p[0],p[1](m),p[2]]),any=T.some(q=>q[1]!==null);return`<button data-a="vm" data-v="${k}" class="${on?'on':''}" aria-pressed="${on}" ${any?'':'disabled'} aria-label="${m}월" title="${any?`${m}월 ${T.filter(q=>q[1]!==null).map(q=>q[2]+' '+won(q[1])).join(', ')}`:`${m}월 자료 없음`}"><span>${T.map(q=>`<u style="height:${q[1]>0?Math.max(1,q[1]/mx*100):0}%;background:var(--${q[0]})"></u>`).join('')}</span>${m}</button>`}).join('')}</div>`};
  let o='';
  if(vy==='m'){const H=MS.filter(m=>at(y,m)),ms=H.filter(m=>noData(y+'-'+pad(m)).some(a=>!cd||a.type==='card')),C=[...B,...(Z?[Z]:[])];
    o=`<div class="vh"><h3>${y}년 월별 비교</h3>${seg}<span>만원</span></div>${cols(B.map(b=>[b.c,m=>at(y,m)?b.f(at(y,m)):null,b.n]),y)}<table class="vt"><tr><th>${C.map(b=>`<th>${b.c?dotc(b.c):''}${b.n}`).join('')}</tr>${H.map(m=>`<tr class="${m===cm?'on':''}"><td>${m}월${C.map(b=>`<td${neg(b.f(at(y,m)))}>${man(b.f(at(y,m)))}`).join('')}</tr>`).join('')}<tr class="vs"><td>합계${C.map(b=>{const v=sum(H,m=>b.f(at(y,m)));return`<td${neg(v)}>${man(v)}`}).join('')}</tr></table>${ms.length?`<p class="vn">${mSpan(ms)}은 엑셀을 안 넣은 ${cd?'카드':'통장·카드'}가 있어 실제와 다를 수 있습니다</p>`:''}`}
  else{const y0=y-1,CM=MS.filter(m=>at(y,m)&&at(y0,m));
    if(!CM.length)o=`<div class="vh"><h3>작년과 올해 비교</h3>${seg}</div><p class="vn">${y0}년과 ${y}년에 같은 달 자료가 없어 비교할 수 없습니다. ${y0}년 엑셀도 넣으면 여기에 나옵니다</p>`;
    else{const R=[...B,...(Z?[Z]:[])],s=(b,q)=>sum(CM,m=>b.f(at(q,m))),mx=Math.max(1,...R.flatMap(b=>[y0,y].map(q=>Math.abs(s(b,q))))),L=Z||B[1];
      o=`<div class="vh"><h3>작년과 올해 비교</h3>${seg}<span>만원, ${mSpan(CM)}만</span></div><div class="vy">${R.map(b=>{const d=s(b,y)-s(b,y0);return`<b>${b.n}<small>${d?man(Math.abs(d))+(d<0?' 줄었음':' 늘었음'):'같음'}</small></b><div>${[y0,y].map(q=>`<span><em>${q}</em><i><u class="${q===y?'n':''}" style="width:${Math.max(0,s(b,q))/mx*100}%"></u></i><strong${neg(s(b,q))}>${man(s(b,q))}</strong></span>`).join('')}</div>`}).join('')}</div>
<div class="vh"><h3>${L.n}, 같은 달끼리</h3></div>${cols([[ 'vo',m=>at(y0,m)?L.f(at(y0,m)):null,y0+'년'],['vw',m=>at(y,m)?L.f(at(y,m)):null,y+'년']],y)}<table class="vt"><tr><th><th>${dotc('vo')}${y0}년<th>${dotc('vw')}${y}년</tr>${MS.filter(m=>at(y,m)||at(y0,m)).map(m=>`<tr class="${m===cm?'on':''}"><td>${m}월${[y0,y].map(q=>at(q,m)?`<td${neg(L.f(at(q,m)))}>${man(L.f(at(q,m)))}`:'<td>').join('')}</tr>`).join('')}</table>`}}
  /* 많이 쓴 곳과 통장·카드별: 고른 큰 칸을 따른다. 월별이면 그 달, 연도별이면 그 해 */
  const q=K.find(k=>k[0]===vk[tab]),inn=q[0]==='i',T=X.filter(x=>x.date.startsWith(vy==='m'?mon:y+'-')&&q[3](x)&&(!va||x.acc===va)),W=vy==='m'?cm+'월':y+'년',
    gb=(kf,nf)=>{const M={};for(const x of T){const g=M[kf(x)]||={n:nf(x),v:0,p:{}},v=q[4](x),c=cd?(isCo(x.cat)?'c1':x.cat==='priv'?'c3':'vo'):q[2];g.v+=v;g.p[c]=(g.p[c]||0)+v}return Object.values(M).filter(g=>g.v>0).sort((a,b)=>b.v-a.v)},
    hb=L=>{const m=Math.max(1,...L.map(g=>g.v));return L.map(g=>`<div class="vb"><span title="${h(g.n)}">${h(g.n)}</span><i>${['c1','c3','vo','sl','c2'].filter(c=>g.p[c]>0).map(c=>`<u style="width:${Math.min(100,g.p[c]/m*100)}%;background:var(--${c})"></u>`).join('')}</i><b>${n0(g.v)}</b></div>`).join('')},
    N=gb(x=>norm(x.desc),x=>x.desc||'(내용 없음)').slice(0,5),A=gb(x=>x.acc,x=>acn(x.acc));
  return o+(N.length?`<h3>${W}에 많이 ${inn?'받은':'쓴'} 곳</h3>${hb(N)}<h3>${W} ${cd?'카드별':'통장·카드별'}</h3>${hb(A)}`:'')}
function vSee(){const n=SEE[tab],cd=tab==='crd',biz=tab==='biz',mn=+mon.slice(5);
  if(!S.txs.length)return`<div class="t"><h2>${n}</h2></div><div class="drop"><b>아직 보여 드릴 내역이 없습니다</b><p>은행·카드 엑셀을 넣고 [거래내역]에서 구분을 정하면 여기에 모아 보여 드립니다.</p><button class="p" data-a="imp">엑셀 불러오기</button></div>`;
  const top=`<div class="t"><h2>${n} ${mm(mon)}</h2>${MON2}<span class="r"></span><details class="mo"><summary>더 보기</summary><div><button data-a="print">인쇄</button><button data-a="xview">엑셀로 저장</button></div></details>${impB()}</div>`;
  const X=seeAll(),K=seeM(),MX=X.filter(x=>x.date.startsWith(mon)),st=K.map(q=>{const L=MX.filter(q[3]);return{q,n:L.length,v:sum(L,q[4])}}),v=k=>st.find(s=>s.q[0]===k).v,q=K.find(k=>k[0]===vk[tab]),isC=x=>accO(x.acc)?.type==='card';
  /* 고른 통장이 이 칸에 없으면 푼다 */
  const AI=new Set(MX.filter(q[3]).map(x=>x.acc));if(va&&!AI.has(va))va='';
  const U=MX.filter(x=>x.t&&opn(x.t)&&(!cd||isC(x))),ti=sum(MX.filter(x=>x.cat==='tithe'),x=>x.out-x.in),R=seeRows(X),V=R.slice(0,limit),nt=biz?v('i')-v('o'):0,un=cd?MX.filter(x=>isC(x)&&!x.cat):[],m=(k,c='m')=>`<b class="${c}" data-m="${k||'all'}">${n0(v(k))}</b>`,
    net=biz?`<span>수입</span>${m('i')}<span>− 지출</span>${m('o')}<span>= ${netL()}</span>${netB(nt)}${v('i')>0&&nt>0?`<span>수입의 ${Math.round(nt/v('i')*100)}%</span>`:''}${part()}`
      :cd?`<span>카드로 쓴 돈</span><b data-m="all">${won(v(''))}</b><span>사업</span>${m('co')}<span>개인</span>${m('pr')}${un.length?`<span class="pq">(모르는 돈 ${un.length}건 ${won(sum(un,x=>x.out-x.in))} 포함)</span>`:''}`
      :`<span>개인 지출</span><b data-m="o">${won(v('o'))}</b>${v('i')?`<span>개인 수입</span>${m('i')}`:''}<span class="pq">(순수익에는 넣지 않습니다${ti?`. 십일조 ${won(ti)}은 따로 셉니다`:''})</span>`,
    /* 카드 전체에만 구분 칸이 있고, 나머지는 메모 칸이 있다 */
    mix=cd&&!vk[tab],gd=wk?`${wkN()} 거래만 보는 중입니다`:U.length?`${mn}월에 짐작했거나 모르는 거래 ${U.length}건을 봐 주세요`:'모두 정리했습니다',ml=x=>x.t?[isRef(x.cat,x.t)?'환불':'',memoT(x.t)].filter(Boolean).join(', '):'업무일지에 적은 입금';
  return top+`<div class="q6"><div class="q6l"><div class="net">${net}</div><div class="tl">${tabs((cd?st:[...st].reverse()).filter(s=>s.q[0]!=='un'||s.n||vk[tab]==='un').map(s=>[s.q[0],`${s.q[0]?s.q[1].slice(cd?0:3).replace(/ 지출$/,cd?'':' 지출').trim():'전체'} ${s.n}`]),vk[tab],'vk','보는 돈')}<span class="r"></span>${wkSel()}<select data-s="va" aria-label="통장·카드 고르기"><option value="">${cd?'모든 카드':'모든 통장·카드'}</option>${accOp(va,a=>AI.has(a.id))}</select></div>${brBar(gd,U.length?'<button class="p" data-a="todo">거래 보기</button>':'')}
<div class="scr rows">${V.length?`<table class="tf ct"><colgroup><col class="w1"><col>${mix?'':'<col class="s3">'}<col class="s4">${mix?'<col class="s5">':''}<col class="w4"></colgroup><thead><tr><th>날짜<th>이름${mix?'':'<th>메모'}<th>${cd?'카드':'통장·카드'}${mix?'<th>구분':''}<th class="r">금액</tr></thead><tbody>${V.map(x=>{const c=x.t?CC[rowV(x.t)]||'':'cb',e=ml(x);return`<tr ${x.t?`data-v="${x.t.id}"`:''} class="${x.t?.g?'g0':x.cat?'':'u0'}"><td>${dayC(x)}<td class="n">${x.t?`<button class="who" data-a="tx" data-v="${x.t.id}" title="${h([x.desc,x.t.memo].filter(Boolean).join(', '))}">${h(x.desc)||'(내용 없음)'}</button>`:h(x.desc)}${mix?'':`<td title="${e}">${e}`}<td title="${h(acn(x.acc))}">${h(acn(x.acc))}${mix?`<td class="${c}"><b>${x.cat?isCo(x.cat)?'사업':x.cat==='priv'?'개인':'뺀 돈':'모름'}</b>`:''}<td class="r ${x.v<0?'cr':''}">${n0(x.v)}</tr>`}).join('')}</tbody><tfoot><tr class="sum"><td colspan="${4}">${wk?wkN()+' ':''}${R.length}건 합계<td class="r">${n0(sum(R,x=>x.v))}</tr></tfoot></table>${R.length>limit?`<button data-a="more">${R.length-limit}건 더 보기</button>`:''}`:`<p class="none">${MX.length?wk||va?'고른 조건에 맞는 거래가 없습니다':'해당하는 거래가 없습니다':`${mn}월에 넣은 거래가 없습니다`}</p>`}</div></div><div class="q6r" role="region" aria-label="비교와 순위">${seeSide(X)}</div></div>`}
