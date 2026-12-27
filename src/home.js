/* 이번 달(31판, 첫 화면): 들어온 돈과 나간 돈만. 위는 사업 순수익(통장+카드로 쓴 회사 돈), 아래는 통장 돈의 흐름(카드로 쓴 돈은 카드값 한 줄로만) */
/* 업무일지·달력보기는 전부터 적어 둔 작업이 있는 사람에게만 보인다(자료를 숨기지 않으려고) */
const first=()=>S.jobs.length?'tab':'home',lastM=()=>S.txs.some(t=>t.date.startsWith(mon))||!S.txs.length?mon:S.txs.map(t=>t.date).sort().pop().slice(0,7);
/* 통장 돈의 흐름. 반드시 들어온 돈 − 줄들 = 통장 입금 − 통장 출금(늘어난 돈)이 된다. 회사 환불은 회사 줄에서 뺀다 */
function flow(m){const ty=new Map(S.accs.map(a=>[a.id,a.type])),I=new Map(S.txs.map(t=>[t.id,t])),f={L:{},delta:0,mv:0},ad=(k,t,v)=>{f[k]=(f[k]||0)+v;(f.L[k]||=[]).push(t)};
  for(const k of['inn','co','card','priv','tithe','debt','un','etc','cco','cpr','cun','cet','hco','hpr'])f[k]=0;
  for(const t of S.txs)if(t.date.startsWith(m)){const v=t.out-t.in,y=ty.get(t.acc);
    if(y==='bank'){f.delta-=v;const u=t.mv&&t.cat==='skip'&&I.get(t.mv);
      /* 두 통장 사이에서 옮긴 돈은 양쪽이 같은 달에 있을 때만 뺀다 */
      if(u&&u.mv===t.id&&u.cat==='skip'&&u.out-u.in===-v&&u.date.startsWith(m)&&ty.get(u.acc)==='bank'){if(v>0)f.mv+=v;continue}
      if(isCo(t.cat))ad('co',t,v);else if(t.in>0)ad('inn',t,-v);else ad(t.cat==='priv'||t.cat==='tithe'||t.cat==='debt'?t.cat:!t.cat?'un':isCb(t)?'card':'etc',t,v)}
    else{const c=y==='card'?'c':'h';if(c==='h'&&t.cat==='priv'&&t.in>0)continue;/* 현금으로 받은 개인 돈은 개인 지출에서 빼지 않는다 */if(isCo(t.cat))ad(c+'co',t,v);else if(t.cat==='priv')ad(c+'pr',t,v);else if(c==='c')ad(t.cat?'cet':'cun',t,v)}}
  return f}
/* 엑셀에 빠진 거래: 은행이 적은 잔액이 앞 거래에서 이어지는지 본다. 거래 순서는 몰라도 된다(거래 전 잔액과 거래 뒤 잔액을 서로 지워 남는 것이 끊긴 곳) */
function gaps(a,m){const R=S.txs.filter(t=>t.acc===a.id&&t.key).map(t=>{const k=t.key.split('|');return{d:k[0],i:+k[2],o:+k[3],b:k[4]}});if(R.length<2||R.some(r=>r.b===''||!Number.isFinite(+r.b)))return[];
  const A={};R.forEach(r=>{(A[+r.b]||=[]).push(r)});const B=R.filter(r=>{const L=A[+r.b-r.i+r.o];if(L?.length){L.pop();return false}return true}).sort((x,y)=>x.d<y.d?-1:1),E=Object.values(A).flat().sort((x,y)=>x.d<y.d?-1:1);
  const has=k=>R.some(r=>r.d.startsWith(k));return B.slice(1).map((r,i)=>({d:r.d,v:(+r.b-r.i+r.o)-(+(E[i]?.b??0))})).filter(g=>g.d.startsWith(m)&&(has(mv(m,-1))||R.some(r=>r.d.startsWith(m)&&r.d<g.d)))}
/* 앞뒤 석 달 안에는 자료가 있는데 이 달만 없는 통장·카드 */
const noData=m=>S.txs.some(t=>t.date.startsWith(m))?S.accs.filter(a=>a.type!=='cash'&&!S.txs.some(t=>t.acc===a.id&&t.date.startsWith(m))&&S.txs.some(t=>{const k=t.date.slice(0,7);return t.acc===a.id&&k>=mv(m,-3)&&k<=mv(m,3)})):[];
/* 카드값은 뺐는데 그 카드사의 카드 엑셀이 하나도 없으면, 카드로 쓴 돈이 어디에도 안 들어간다 */
const lostBill=m=>S.txs.filter(t=>t.date.startsWith(m)&&t.cat==='skip'&&!t.mv&&isBill(t)&&!cardX(t));
const seg=()=>tabs([['home','한 달'],['an','한 해'],...(S.set.tithe||tab==='ti'?[['ti','십일조']]:[])],tab,'tab','기간','fb'),
  /* 탭 줄: 세 화면에서 늘 같은 자리. 방금 한 일을 알리는 글과 되돌리기도 여기 */
  fTabs=(x='')=>`<div class="tl fld">${seg()}<p class="um" role="status">${said()?h(said()):''}</p>${x}${undoBtn()}</div>`;
function vHome(){const top=`<div class="t"><h2>이번 달 ${mm(mon)}</h2>${MON2}<span class="r"></span>${impB()}</div>`;
  if(!S.txs.length)return`<div class="t"><h2>이번 달</h2></div><div class="drop"><b>은행·카드 엑셀 파일을 여기에 끌어다 놓으세요</b><p>한 달 치 통장과 카드 엑셀을 모두 넣으면 순수익과 돈의 흐름이 나옵니다. 여러 개를 한 번에 넣어도 됩니다.</p><button class="p" data-a="imp">파일 고르기</button> <button data-a="pracOn">연습해 보기</button><p>${WEB?'자료는 이 PC의 이 브라우저에만 저장됩니다. 쿠키 및 사이트 데이터를 지우면 모두 사라지니 가끔 백업하세요.':'백업해 둔 자료가 있으면 불러오세요.'}</p><button data-a="restore">백업 불러오기</button></div>`;
  const a=month(mon),f=flow(mon),mn=+mon.slice(5);if(!a.has)return top+fTabs()+`<div class="drop"><b>${mn}월 자료가 없습니다</b><p>은행·카드 엑셀을 넣으면 여기에 나옵니다.</p><button class="p" data-a="imp">엑셀 불러오기</button></div>`;
  const U=S.txs.filter(t=>opn(t)&&t.date.startsWith(mon)),W=[],wn=x=>`<div class="br w"><p>${x}</p></div>`,ln=(k,cls,n,s,v,x='')=>`<button class="fw ${x}" data-a="dtl" data-v="${k}"><span>${n}${s?`<small>${s}</small>`:''}</span><i>${cls}</i><b>${v}</b></button>`;
  W.push(dupBar());const nd=noData(mon);if(nd.length)W.push(wn(`${mn}월 자료가 없는 곳: <b>${nd.map(a=>h(a.name)).join(', ')}</b>`));
  const lb=lostBill(mon);if(lb.length)W.push(wn(`카드값 <b>${won(sum(lb,t=>t.out))}</b>은 뺐는데 그 카드의 엑셀이 없습니다. 카드로 쓴 돈이 빠져 있습니다`));
  for(const q of S.accs)if(q.type==='bank'){const g=gaps(q,mon);if(g.length)W.push(wn(`<b>${h(q.name)}</b> ${md(g[0].d)}${g.length>1?` 등 ${g.length}곳`:''}에서 잔액이 이어지지 않습니다. 빠진 거래가 있는지 봐 주세요`))}
  /* 흐름 막대: 들어온 돈에서 차례로 깎아 내려간다 */
  const bars=[['co','사업 지출','자재, 외주, 경비'],['card','카드값','카드로 쓴 돈을 낸 것'],['priv','개인 지출','집과 가족'],['tithe','십일조',''],['debt','빌리고 갚은 돈','쓴 돈 아님'],['un','모르는 돈','아직 안 정한 출금'],['etc','내 통장으로 옮김','받은 통장의 엑셀이 없음']].filter(q=>f[q[0]]);
  let at=f.inn;const P=bars.map(([k])=>{const p=at;at-=f[k];return[Math.min(p,at),Math.max(p,at)]}),lo=Math.min(0,at,...P.map(p=>p[0])),hi=Math.max(1,f.inn,...P.map(p=>p[1])),X=v=>((v-lo)/(hi-lo)*100).toFixed(2),u=(c,x,y)=>`<u class="${c}" style="left:${X(x)}%;width:${((y-x)/(hi-lo)*100).toFixed(2)}%"></u>`,sg=v=>(v<0?'+ ':'− ')+n0(Math.abs(v));
  const two=(t,s,L)=>{const T=sum(L,q=>Math.max(0,q[2]));return`<div><h3>${t}<small>${s}</small></h3>${T?`<div class="hbar">${L.filter(q=>q[2]>0).map(q=>`<u class="${q[1]}" style="width:${q[2]/T*100}%"></u>`).join('')}</div>`:''}${L.map(([k,c,v,n])=>`<button class="hl" data-a="dtl" data-v="${k}"><i class="${c}"></i>${n}<b>${n0(v)}</b></button>`).join('')||'<p>없습니다</p>'}</div>`};
  const C=[['cco','w-co',f.cco,'사업 지출'],['cpr','w-pv',f.cpr,'개인 지출'],['cun','w-un',f.cun,'모르는 돈'],['cet','w-et',f.cet,'계산에서 뺀 돈']].filter(q=>q[2]),V=[['priv','w-pv',f.priv,'통장에서'],['cpr','w-cd',f.cpr,'카드로'],['hpr','w-et',f.hpr,'현금으로']].filter(q=>q[2]);
  const q=partV(),nt=q.u?`모르는 ${q.u}건은 아직 안 넣음`:`짐작한 ${q.g}건이 맞는지 봐 주세요`;
  if(U.length)W.unshift(`<div class="br qd ${q.u?'q1':''}"><p><b>${nt}</b></p>${q.vi?`<p class="lr">입금<b>${n0(q.vi)}</b></p>`:''}${q.vo?`<p class="lr">출금<b>${n0(q.vo)}</b></p>`:''}<button class="p" data-a="todo">거래 보기</button></div>`);
  const wb=W.filter(Boolean).join('');
  return top+fTabs()+`<div class="hw"><div class="lft"><div class="net bill"><p class="lr"><span>수입</span><b class="m" data-m="inn">${n0(a.inn)}</b></p><p class="lr"><span>− 지출</span><b class="m" data-m="out">${n0(a.out)}</b></p><div class="eqs"><span>${netL()}</span><p>${netB(a.net)}</p>${a.inn>0&&a.net>0?`<span>수입의 ${Math.round(a.net/a.inn*100)}%</span>`:''}${q.g?`<span class="pq">짐작 ${q.g}건 포함</span>`:U.length?'':'<span class="pq">모두 정리했습니다</span>'}</div></div>${wb?`<div class="lf2">${wb}</div>`:''}</div><div class="scr hsc">
<section class="hs"><h3>통장 돈이 어디로 갔나</h3>${ln('inn',u('w-in',0,f.inn),'들어온 돈',f.inn!==a.inn?'사업 수입과 그 밖에 받은 돈':'',n0(f.inn))}${bars.map(([k,n,s],i)=>ln(k,u({co:'w-co',card:'w-cd',priv:'w-pv',tithe:'w-ti'}[k]||'w-et',...P[i]),n,s,sg(f[k]))).join('')}<div class="fw fe"><span>${f.delta<0?'통장에서 줄어든 돈':'통장에 늘어난 돈'}</span><i>${u(f.delta<0?'w-no':'w-lf',Math.min(0,f.delta),Math.max(0,f.delta))}</i><b>${n0(Math.abs(f.delta))}</b></div><p class="hm">${f.delta<0?'줄어든':'늘어난'} 돈은 통장에 남은 돈이 달라진 것이고, 순수익은 사업 수입에서 사업 지출(통장, 카드)을 뺀 것이라 서로 다릅니다</p></section>
<section class="hs h2c">${two('카드로 쓴 돈',won(f.cco+f.cpr+f.cun+f.cet),C)}${two('개인 지출',won(f.priv+f.cpr+f.hpr),V)}</section>${f.mv?`<p class="hm"><span>내 통장끼리 옮긴 돈 <b>${won(f.mv)}</b>은 들어온 돈에도 나간 돈에도 넣지 않았습니다 <button data-a="mvs">보기</button></span></p>`:''}</div></div>`}
const DT={inn:'통장에 들어온 돈',co:'사업 지출, 통장에서',card:'카드값으로 나간 돈',priv:'개인 지출, 통장에서',tithe:'십일조',debt:'빌려주거나 갚은 돈',un:'모르는 돈',etc:'내 통장으로 옮긴 돈',cco:'사업 지출, 카드로',cpr:'개인 지출, 카드로',cun:'카드에서 모르는 돈',cet:'카드에서 계산에서 뺀 돈',hpr:'개인 지출, 현금으로'};
/* 줄을 누르면 어디에 썼는지 이름별로, 큰 금액부터 */
function dtlDlg(k){const f=flow(mon),L=f.L[k]||[],sg=k==='inn'?-1:1,G={};for(const t of L){const g=G[(k==='inn'?t.cat:'')+'|'+norm(t.desc)]||={n:t.desc||'(내용 없음)',v:0,c:0,t};g.v+=sg*(t.out-t.in);g.c++}const R=Object.values(G).sort((a,b)=>b.v-a.v);
  dlg(`<h4>${DT[k]}</h4><p>${mm(mon)}, ${L.length}건 <b>${won(f[k])}</b></p><div class="gl">${R.map(g=>`<div class="gr2"><span class="gn"><b>${h(g.n)}</b><small>${k==='inn'?(g.t.cat?catG(g.t.cat,g.t):'모름')+', ':''}${g.c>1?g.c+'건':md(g.t.date)+(k[0]==='c'&&k!=='co'?'':', '+h(acn(g.t.acc)))}</small></span><span class="gv">${n0(g.v)}</span></div>`).join('')||'<p>없습니다</p>'}</div><div class="ft"><button class="p" data-x>닫기</button></div>`)}

