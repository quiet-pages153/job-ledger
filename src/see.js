/* 사업내역·개인내역·카드내역(33판): 거래내역에서 나눈 결과를 보기만 하는 화면. 나누는 곳은 거래내역 하나뿐이다. 금액은 month()와 첫 화면의 셈과 늘 같아야 한다 */
const SEE={biz:'사업내역',prv:'개인내역',crd:'카드내역'},isSee=()=>!!SEE[tab];
let vk={biz:'o',prv:'o',crd:''},va='',vy='m';
/* 화면마다: 큰 칸(값, 이름, 색, 어떤 거래). 카드의 입금은 환불이라 쓴 돈에서 빼고, 통장의 개인 입금은 개인 수입으로 따로 둔다 */
const seeM=()=>{const ty=new Map(S.accs.map(a=>[a.id,a.type])),cd=t=>ty.get(t.acc)==='card',o=t=>t.out-t.in,i=t=>t.in-t.out;return{
  biz:[['o','사업 지출','c1',t=>isCo(t.cat),o],['i','사업 수입','sl',t=>t.cat==='sale',i]],
  prv:[['o','개인 지출','c3',t=>t.cat==='priv'&&(cd(t)||!(t.in>0)),o],['i','개인 수입','c2',t=>t.cat==='priv'&&!cd(t)&&t.in>0,i]],
  crd:[['','전체','',cd,o],['co','사업 지출','c1',t=>cd(t)&&isCo(t.cat),o],['pr','개인 지출','c3',t=>cd(t)&&t.cat==='priv',o]]}[tab]};
const seeAll=()=>{const X=S.txs.map(t=>({t,acc:t.acc,date:t.date,time:t.time,desc:t.desc,cat:t.cat,in:t.in,out:t.out}));
  /* 업무일지에 직접 적은 입금도 사업 수입이다(month와 같게) */
  if(tab==='biz')for(const j of S.jobs)for(const p of j.pays)if(!p.tx)X.push({t:null,acc:'',date:p.date,time:'',desc:j.client,cat:'sale',in:p.amt,out:0});return X};
const seeRows=(X=seeAll())=>{const q=seeM().find(q=>q[0]===vk[tab]);return X.filter(x=>x.date.startsWith(mon)&&q[3](x)&&(!va||x.acc===va)).map(x=>({...x,v:q[4](x)})).sort((a,b)=>byNew(a,b))};
/* 달마다의 합. has는 그 달 자료가 하나라도 있는지(없는 달은 0이 아니라 빈칸) */
function seeMon(X){const K=seeM(),cd=tab==='crd',ty=new Map(S.accs.map(a=>[a.id,a.type])),G=new Map;for(const x of X){const k=x.date.slice(0,7);if(cd&&ty.get(x.acc)!=='card')continue;let g=G.get(k);if(!g)G.set(k,g={k});for(const[n,,,f,v]of K)if(f(x)){const w=n||'all';g[w]=(g[w]||0)+v(x)}}return G}
/* 만원으로 줄일 때 만원 미만 적자가 '-0'이 되지 않게 */
const man=v=>{const n=Math.round(Math.abs(v)/1e4);return(n&&v<0?-n:n).toLocaleString('ko-KR')},mSpan=L=>L.length>1&&L.every((m,i)=>!i||m===L[i-1]+1)?`${L[0]}~${L.at(-1)}월`:L.join(', ')+'월';
function seeSide(X){const y=+mon.slice(0,4),G=seeMon(X),K=seeM(),biz=tab==='biz',cd=tab==='crd',
    /* 도표와 표의 줄: 수입이 먼저, 지출이 다음, 끝은 순수익이나 전체 */
    B=(biz||tab==='prv'?[K[1],K[0]]:[K[1],K[2]]).map(([k,n,c])=>({k,n,c,f:g=>g[k]||0})),Z=biz?{n:'순수익',f:g=>(g.i||0)-(g.o||0)}:cd?{n:'전체',f:g=>g.all||0}:null,
    at=(y,m)=>G.get(y+'-'+pad(m)),MS=Array.from({length:12},(_,i)=>i+1),cm=+mon.slice(5),
    seg=`<span class="seg" role="group" aria-label="비교">${[['m','월별'],['y','연도별']].map(([k,n])=>`<button data-a="vy" data-v="${k}" aria-pressed="${vy===k}">${n}</button>`).join('')}</span>`,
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
function vSee(){const n=SEE[tab],top=`<div class="t">${monNav(`<span>${n}</span> `)}<details class="mo"><summary>더 보기</summary><div><button data-a="print">인쇄</button><button data-a="xview">엑셀로 저장</button></div></details><button class="p" data-a="imp">${ic('up',17)}엑셀 불러오기</button></div>`;
  if(!S.txs.length)return`<div class="t"><h2>${n}</h2></div><div class="drop"><b>아직 보여 드릴 내역이 없습니다</b><p>은행·카드 엑셀을 넣고 [거래내역]에서 나누면 여기에 모아 보여 드립니다.</p><button class="p" data-a="imp">엑셀 불러오기</button></div>`;
  const X=seeAll(),K=seeM(),MX=X.filter(x=>x.date.startsWith(mon)),st=K.map(q=>{const L=MX.filter(q[3]);return{q,n:L.length,v:sum(L,q[4])}}),v=k=>st.find(s=>s.q[0]===k),mn=+mon.slice(5),cd=tab==='crd',q=K.find(k=>k[0]===vk[tab]);
  /* 고른 통장이 이 칸에 없으면 푼다 */
  const AI=new Set(MX.filter(q[3]).map(x=>x.acc)),AC=S.accs.filter(a=>AI.has(a.id));if(va&&!AI.has(va))va='';
  const U=MX.filter(x=>!x.cat&&(!cd||S.accs.find(a=>a.id===x.acc)?.type==='card')),ti=sum(MX.filter(x=>x.cat==='tithe'),x=>x.out-x.in),R=seeRows(X),V=R.slice(0,limit),
    nt=tab==='biz'?v('i').v-v('o').v:0,
    /* 순수익은 붉은색. 적자는 색으로만 알리지 않고 [적자]라고 적는다 */
    guide=tab==='biz'?`<div class="sn9${nt<0?' neg':''}"><span>${mn}월 순수익</span><div><b data-m="net">${won(nt)}</b>${nt<0?'<em>적자</em>':v('i').v>0&&nt>0?`<em>수입의 ${Math.round(nt/v('i').v*100)}%</em>`:''}</div></div>`:cd?'순수익 계산에는 사업 지출만 들어갑니다':`순수익 계산에는 들어가지 않는 돈입니다${ti?`. 십일조 ${won(ti)}은 따로 셉니다`:''}`;
  /* 한 가지만 모인 목록에는 줄마다 같은 구분을 적지 않는다 */
  const mix=cd&&!vk[tab];let last='';return top+`<div class="q6"><div class="q6l">${tab==='biz'?guide:`<p class="guide">${guide}</p>`}${U.length?`<div class="nt"><span>안 나눈 거래 <b>${U.length}건</b>은 ${cd?'[전체]에만 들어 있습니다':'빠진 금액입니다'}</span><button data-a="todo">나누기</button></div>`:''}<div class="vk" role="group" aria-label="보는 돈">${(cd?st:[...st].reverse()).map(s=>`<button data-a="vk" data-v="${s.q[0]}" aria-pressed="${s.q[0]===vk[tab]}"><small>${s.n}건</small>${s.q[1]}<b data-m="${s.q[0]||'all'}">${n0(s.v)}</b></button>`).join('')}</div>
<section class="q8"><div class="q8h"><h3>${q[0]?q[1]:'카드'} ${R.length}건${va?`<small>${won(sum(R,x=>x.v))}</small>`:''}</h3>${AC.length>1?`<select data-s="va" aria-label="통장·카드 고르기">${[['',cd?'모든 카드':'모든 통장·카드'],...AC.map(a=>[a.id,h(a.name)])].map(([k,w])=>`<option value="${h(k)}" ${va===k?'selected':''}>${w}</option>`).join('')}</select>`:''}</div><div class="scr rs">${V.map(x=>{const d=x.date===last?'':+x.date.slice(8)+'일';last=x.date;const sm=x.t?[memoB(x.t),mvN(x.t),!mix&&isRef(x.cat,x.t)?'환불':''].filter(Boolean).join(' '):'업무일지에 적은 입금',c=x.cat?CC[x.cat]:'c0';return`<button class="rr${mix?'':' r4'}${d?'':' sd'}" ${x.t?`data-a="goTx" data-v="${x.t.id}" title="거래내역에서 보기"`:'disabled'}><span>${d}</span><b title="${h([x.desc,x.t?.memo].filter(Boolean).join(', '))}">${h(x.desc)||'(내용 없음)'}${sm?`<small>${sm}</small>`:''}</b><span class="ac">${h(acn(x.acc))}</span>${mix?`<span class="ca"><b class="${c}">${x.cat?catG(x.cat,x.t||x):'안 나눔'}</b></span>`:''}<b class="${x.v<0?'l':''}">${n0(x.v)}</b></button>`}).join('')||'<p class="em">내역이 없습니다.</p>'}${R.length>limit?'<button data-a="more">더 보기</button>':''}</div></section></div><div class="q6r" role="region" aria-label="비교와 순위">${seeSide(X)}</div></div>`}
/* 줄을 누르면 거래내역의 그 거래로 간다. 고치는 곳은 거기뿐이다 */
function goTx(id){const t=txo(id);if(!t)return;tab='tx';tf='all';sk='';ta='';q='';wk='';mon=t.date.slice(0,7);TS=sideOf(t);so={k:'date',d:-1};td0=false;PVk='';limit=Math.max(200,txRows().findIndex(u=>u.id===id)+50);render();const e=$(`#main .rows tbody tr[data-v="${CSS.escape(id)}"]`);if(!e)return;e.scrollIntoView({block:'center'});e.classList.add('hit');$('.who',e)?.focus({preventScroll:true})}
