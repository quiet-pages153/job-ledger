/* 거래내역(36판): 엑셀처럼 통장·카드 하나, 입금이나 출금 하나만 본다. 한 줄은 늘 거래 한 건이고, 구분은 줄의 맨 오른쪽 칸에서 바로 바꾼다.
   앱이 짐작한 줄은 옅은 노랑, 모르는 줄은 진한 노랑. 찾을 때만 모든 통장·카드, 모든 달을 함께 본다 */
/* 구분의 뜻을 모를 때 */
const WHY={o:[['간판 자재를 샀어요','아크릴, 시트지, LED, 철물','buy'],['다른 곳에 일을 맡겼어요','출력, 제작, 시공 외주','buy'],['사무실 때문에 냈어요','월세, 전기, 인터넷, 휴대폰','cost'],['일하러 다니면서 썼어요','주유, 주차, 회사 식대','cost'],['우리 집이나 내가 썼어요','장보기, 병원, 가족 외식','priv'],['건강보험료나 국민연금을 냈어요','사업 지출에 들어가고, 십일조를 계산할 때는 빼지 않습니다','ins'],['십일조를 냈어요','십일조 화면의 낸 금액에 들어갑니다','tithe'],['카드값이 나갔어요','카드 엑셀을 넣었으면 이미 적힌 돈이라 또 세지 않습니다','card'],['내 통장으로 옮겼어요','쓴 돈이 아니라서 세지 않습니다','skip'],['빌린 돈을 갚았거나 남에게 빌려줬어요','쓴 돈이 아니라서 사업 지출에도 개인에도 넣지 않습니다','debt']],
  i:[['손님에게 받은 간판값이에요','계약금, 잔금, 카드 사업 수입','sale'],['자재나 회사 물건값을 돌려받았어요','사업 지출에서 그만큼 뺍니다','ref'],['가족에게 받았거나 회사와 상관없어요','용돈, 생활비','priv'],['빌렸거나, 빌려준 돈을 돌려받았어요','번 돈이 아니라서 사업 수입에 넣지 않습니다','debt'],['내 통장에서 옮겨 왔어요','나간 쪽도 [내 통장으로 옮김]으로 고르세요','skip']]};
function whyDlg(id){const t=txo(id),io=sideOf(t),d=dlg(`<h4>${io==='i'?'어떤 돈을 받았나요?':'무엇에 쓴 돈인가요?'}</h4><p>${h(t.desc)||'(내용 없음)'} ${won(amt(t))}</p><div class="wl">${WHY[io].map(([a,b,c],i)=>`<button type="button" class="wq" data-i="${i}"><span>${a}<small>${b}</small></span><b class="${CC[c]||''}">${optL({...t,cat:''},1).find(q=>q[0]===c)?.[1].replace(/ \(.*/,'')||CAT[c]}</b></button>`).join('')}</div><p>${io==='i'?'잘 모르겠으면 그대로 두세요. 나중에 고를 수 있습니다.':'여기에 없으면, 회사 일로 쓴 돈은 [사업 지출]입니다. 나중에 고칠 수 있습니다.'}</p><div class="ft"><button data-x>취소</button></div>`);$$('[data-i]',d).forEach(b=>b.onclick=()=>{d.close();rowSet(id,WHY[io][b.dataset.i][2])})}

/* 구분 고르기. 화면의 값(v)은 저장하는 구분(cat)과 두 가지만 다르다: ref 환불(회사 쪽에 넣은 입금), card 카드값(계산에서 빼는 출금) */
const CC={sale:'cb',pur:'cb',buy:'cb',cost:'cb',ins:'cb',ref:'cb',priv:'cp'},rowV=t=>!t.cat?'':isRef(t.cat,t)?'ref':t.cat==='skip'&&!t.mv&&t.out>0&&isCb(t)?'card':t.cat;
function setC(t,c){delete t.g;delete t.cb;if(c==='ref')c=isCo(t.cat)?t.cat:refCat(t);if(c==='card'){c='skip';if(!isPayb(t))t.cb=1}else if(c==='skip'&&isBill(t))t.cb=2;t.cat=c}
function optL(t,all){const v=rowV(t),L=t.in>0?[['sale','사업 수입'],['priv',isCard(t)?'개인 환불':'개인 수입'],['skip','내 통장에서 옮김'],['debt','빌린 돈'],['ref','환불받은 돈']]:[['pur','사업 지출'],['priv','개인 지출'],['skip','내 통장으로 옮김'],['debt','빚 갚은 돈'],['card','카드값'],...(S.set.tithe||v==='tithe'?[['tithe','십일조']]:[]),...Object.entries(SUB).filter(([k])=>all||k===v).map(([k,n])=>[k,`사업 지출 (${n})`])];
  return[...L.map(([k,n])=>k===v&&!SUB[k]&&k!=='ref'?[k,catG(t.cat,t)]:[k,n]),['','모름']]}

/* 거르기: 통장, 찾기, 요일. 요일은 '' 모두, 'we' 토·일, 0~6 그 요일 */
let wk='';const WD='일월화수목금토',wdOf=t=>new Date(t.date+'T12:00').getDay(),isWe=t=>{const d=wdOf(t);return!d||d===6},wkOk=t=>!wk||(wk==='we'?isWe(t):wdOf(t)===+wk),wkN=()=>wk==='we'?'토·일':WD[wk]+'요일',
  wkSel=()=>`<select data-s="wk" aria-label="요일 고르기">${[['','모든 요일'],['we','토·일'],...[1,2,3,4,5,6,0].map(i=>[String(i),WD[i]+'요일'])].map(([v,n])=>`<option value="${v}" ${v===wk?'selected':''}>${n}</option>`).join('')}</select>`,
  dayC=(x,yr)=>{const w=wdOf(x);return`${yr?x.date.slice(2,4)+'.':''}${dot(x.date)} <button class="wd2 ${w%6?'':'we'}" data-a="wd" data-v="${w}" title="${WD[w]}요일만 보기">${WD[w]}</button>`};
const accO=i=>S.accs.find(a=>a.id===i),
  /* 통장이 지워지거나 없는 거래가 있으면 '직접 추가'로 묶어 보인다(숨기지 않는다) */
  ACL=()=>S.txs.some(t=>!accO(t.acc))?[...S.accs,{id:'_',name:'직접 추가',type:'cash'}]:S.accs,inA=(t,a)=>a==='_'?!accO(t.acc):t.acc===a,
  isAll=()=>ta==='*'||!!q.trim(),amt=t=>t.in||t.out,sideOf=t=>t.in>0?'i':'o',val=t=>accO(ta)?.type==='card'?t.out-t.in:TS==='i'?t.in:t.out;
function txFix(){if(ta!=='*'){const A=ACL(),L=S.txs.filter(t=>t.date.startsWith(mon));if(!A.some(a=>a.id===ta))ta=(A.find(a=>L.some(t=>opn(t)&&inA(t,a.id)))||A.find(a=>L.some(t=>inA(t,a.id)))||A[0])?.id||'';if(accO(ta)?.type==='card')TS='o';else TS||='i'}}
const txHit=()=>{const k=q.trim().toLowerCase(),kn=k.replace(/[,\s원]/g,'');return t=>!k||(t.desc+' '+t.memo).toLowerCase().includes(k)||/^\d{3,}$/.test(kn)&&String(amt(t)).includes(kn)};
/* 정렬: 칸 이름을 누를 때만 새로 세운다. 값이 같으면 빠른 날짜부터 */
let so={k:'date',d:1};const byNew=(a,b)=>a.date+a.time<b.date+b.time?1:a.date+a.time>b.date+b.time?-1:0,CO=['sale','pur','buy','cost','ins','tithe','priv','skip','debt'],ckR=t=>!t.cat?0:t.g?1:2+CO.indexOf(t.cat),
  txSort=(a,b)=>{const{k,d}=so,o=-byNew(a,b);return k==='date'?d*o:d*(k==='desc'?a.desc.localeCompare(b.desc,'ko'):k==='amt'?amt(a)-amt(b):ckR(a)-ckR(b))||o},
  soH=(k,n)=>`<button class="so ${so.k===k?'on':''}" data-a="so" data-v="${k}" title="${n} 순서로 보기" aria-label="${n} ${so.k===k?(so.d>0?'오름차순':'내림차순'):'정렬'}">${n}<i>${so.k===k?(so.d>0?'▲':'▼'):'↕'}</i></button>`,
  txRows=()=>{const hit=txHit(),all=isAll(),cd=accO(ta)?.type==='card';return S.txs.filter(t=>(q.trim()||t.date.startsWith(mon))&&(all||inA(t,ta)&&(cd||sideOf(t)===TS))&&(ta!=='*'||q.trim()||!TS||sideOf(t)===TS)&&wkOk(t)&&hit(t)).sort(txSort)};
/* 구분을 바꾼 줄이 자리를 옮기지 않게, 같은 화면에 있는 동안은 보이던 순서를 지킨다. 새로 생긴 줄(쪼갠 것)은 원래 줄 바로 아래에 둔다 */
let PV=[],PVk='';const held=()=>{const k=[TS,mon,ta,q,wk,so.k,so.d].join('|'),R=txRows();let L=R;if(k===PVk&&PV.length){const s=new Map(R.map(t=>[t.id,t]));L=PV.map(i=>s.get(i)).filter(Boolean);const had=new Set(L);for(const t of R)if(!had.has(t)){const i=L.findLastIndex(u=>u.date===t.date&&u.desc===t.desc&&u.acc===t.acc);i<0?L.push(t):L.splice(i+1,0,t);had.add(t)}}PV=L.map(t=>t.id);PVk=k;return L};
/* 다시 그릴 때 보던 줄을 같은 높이에 둔다 */
const rowKey=e=>e.dataset.v||'',marks=()=>tab!=='tx'?[]:$$('#main .tf tbody tr').map(e=>[rowKey(e),e.getBoundingClientRect().top]).filter(a=>a[0]&&a[1]>=0&&a[1]<innerHeight);
function settle(M){if(!M.length)return;const E=new Map($$('#main .tf tbody tr').map(e=>[rowKey(e),e])),a=M.find(a=>E.has(a[0]));if(!a)return;const d=E.get(a[0]).getBoundingClientRect().top-a[1],p=$('.scr');if(Math.abs(d)<1)return;if(p&&p.scrollHeight>p.clientHeight+1&&getComputedStyle(p).overflowY!=='visible')p.scrollTop+=d;else scrollBy(0,d)}

/* 한 줄 바꾸기. 바꾸고 나면 같은 표에 보이는, 이름이 같고 아직 정하지 않은 거래도 함께 바꿀지 묻는 단추(SM)를 띠에 낸다 */
let SM=null;
async function rowSet(id,c){const t=txo(id);if(!t)return;SM=null;const b0=M.rev;if(!await putCat([t],c)||M.rev===b0)return render();const u=txo(id),L=c&&tab==='tx'?PV.map(txo).filter(x=>x&&x.id!==id&&x.acc===u.acc&&norm(x.desc)&&rk(x)===rk(u)&&opn(x)):[];if(L.length){SM={ids:L.map(x=>x.id),c,n:u.desc};render()}}
function sameGo(){if(!SM)return;const{ids,c}=SM,L=ids.map(txo).filter(Boolean);SM=null;putCat(L,c)}
/* 짐작이 맞다고 하기: 이름도 기억해서 다음 달부터는 묻지 않는다 */
function okG(I){const L=I.map(txo).filter(t=>t?.g);if(L.length)commit(()=>{SM=null;L.forEach(t=>delete t.g);for(const c of new Set(L.map(t=>t.cat)))learnCat(L.filter(t=>t.cat===c),c)},L.length===1?`${L[0].desc||'거래'} ${won(amt(L[0]))}: ${catG(L[0].cat,L[0])}`:()=>{const n=txRows().filter(t=>!t.cat).length;return`짐작 ${L.length}건을 맞는 것으로 했습니다${n?`. 이 표에 모름 ${n}건이 남았습니다. 그냥 두셔도 됩니다`:''}`})}
function fillGo(){const L=txRows().filter(t=>!t.cat);let n=0;if(L.length)commit(()=>{n=fillG(L)},()=>`${n}건을 짐작해서 채웠습니다. 옅은 노란 줄에서 틀린 것만 고치세요`)}

/* 옮겨 다니기 */
const hasM=(a,m=mon)=>S.txs.some(t=>inA(t,a)&&t.date.startsWith(m));
function goAcc(i){tab='tx';ta=i;q='';pm=false;so={k:'date',d:1};limit=300;const L=S.txs.filter(t=>inA(t,ta)&&t.date.startsWith(mon));if(accO(ta)?.type==='card')TS='o';else if(L.length&&!L.some(t=>sideOf(t)===TS))TS=TS==='i'?'o':'i';render();scrollTo(0,0)}
/* 볼 것이 있는 쪽으로. 볼 것을 맨 위에 세운다 */
function openSide(){const L=S.txs.filter(t=>opn(t)&&inA(t,ta)&&t.date.startsWith(mon));if(L.length&&(accO(ta)?.type==='card'||!L.some(t=>sideOf(t)===TS)))TS=sideOf(L[0]);if(accO(ta)?.type==='card')TS='o';so={k:L.length?'cat':'date',d:1}}
function goOpen(){tab='tx';q='';wk='';pm=false;limit=300;const U=S.txs.filter(opn);if(!U.length)return;if(!U.some(t=>t.date.startsWith(mon)))mon=U.map(t=>t.date).sort().pop().slice(0,7);const L=U.filter(t=>t.date.startsWith(mon));if(!L.some(t=>inA(t,ta)))ta=ACO().find(a=>L.some(t=>inA(t,a.id))).id;openSide()}
/* 통장·카드 목록: 왼쪽 메뉴와 좁은 창의 고르는 칸이 같은 순서 */
const AG=()=>[['통장',ACL().filter(a=>a.type==='bank')],['카드',ACL().filter(a=>a.type==='card')],['현금',ACL().filter(a=>a.type==='cash')]].filter(g=>g[1].length),ACO=()=>AG().flatMap(g=>g[1]),
  accOp=(v,f=()=>1)=>AG().map(([n,L])=>[n,L.filter(f)]).filter(g=>g[1].length).map(([n,L])=>`<optgroup label="${n}">${L.map(a=>`<option value="${a.id}" ${a.id===v?'selected':''}>${h(a.name)}</option>`).join('')}</optgroup>`).join('');
const ogS=new Set;function sideAcc(){const C={},H={};for(const t of S.txs)if(t.date.startsWith(mon)){const k=accO(t.acc)?t.acc:'_';H[k]=1;if(opn(t))C[k]=(C[k]||0)+1}
  /* 평소에는 접어 두고 [통장]·[카드]를 누르면 펼친다. 접혀 있을 때는 묶음에 볼 것의 합을 보인다 */
  return AG().map(([n,L])=>{const o=ogS.has(n),c=sum(L,a=>C[a.id]||0);return`<button class="og" data-a="og" data-v="${n}" aria-expanded="${o}"><u>${o?'▾':'▸'}</u>${n} ${L.length}개${!o&&c?`<i title="${+mon.slice(5)}월에 볼 것 ${c}건">볼 것 ${c}</i>`:''}</button>${o?L.map(a=>`<button data-a="acc" data-v="${a.id}" class="${tab==='tx'&&!isAll()&&ta===a.id?'now':''}" title="${h([a.name,a.bank,a.last4].filter(Boolean).join(' '))}${C[a.id]?`, ${+mon.slice(5)}월에 볼 것 ${C[a.id]}건`:H[a.id]?`, ${+mon.slice(5)}월 정리 끝`:`, ${+mon.slice(5)}월 거래 없음`}"><b>${h(a.name)}</b>${C[a.id]?`<i>${C[a.id]}</i>`:H[a.id]?'<em>✓</em>':''}</button>`).join(''):''}`}).join('')||'<span>엑셀을 넣으면 통장과 카드가 여기에 나옵니다</span>'}

/* 여러 건 고르기: 고른 것은 화면(달·통장·거르기)이 바뀌면 비워, 안 보이는 거래가 같이 바뀌지 않게 한다 */
const pk=new Set();let pkL='',pkV=[];const pkT=()=>S.txs.filter(t=>pk.has(t.id)),ckb=(I,n,c,half)=>`<label class="pk"><input type="checkbox" data-a="pk" data-v="${I.join(' ')}" ${c?'checked':''} ${half?'data-half':''} aria-label="${h(n)} 선택"></label>`;
const sameV=L=>{const K=new Set(L.map(rk));return pkV.map(txo).filter(t=>t&&!pk.has(t.id)&&norm(t.desc)&&K.has(rk(t)))};
function pkBar(){const L=pkT(),n=L.length,io=n&&L.every(t=>sideOf(t)===sideOf(L[0]))?sideOf(L[0]):'',ty=new Set(L.map(t=>accO(t.acc)?.type)),from=new Set(L.map(t=>t.acc)),to=S.accs.filter(a=>ty.size===1&&ty.has(a.type)&&!(from.size===1&&from.has(a.id))),sm=n&&n<=300?sameV(L).length:0,i=sum(L,t=>t.in),o=sum(L,t=>t.out);
  return`<div class="br pkb ${n?'on':''}" role="group" aria-label="고른 거래"><p class="pkn" role="status">${n?`<b>${n}건 고름</b> ${[i?(io?'':'입금 ')+won(i):'',o?(io?'':'출금 ')+won(o):''].filter(Boolean).join(', ')}`:said()?h(said()):'바꿀 거래의 줄을 누르세요. Shift를 누른 채 누르면 사이의 줄도 골라집니다'}</p>${n?`${io?`<select data-s="pkC" aria-label="고른 것의 구분"><option value="">구분 고르기</option>${optL({...L[0],cat:''}).filter(q=>q[0]).map(([k,w],i)=>`<option value="${k}">${i<5?i+1+' ':''}${w}</option>`).join('')}</select>`:'<span>입금과 출금이 섞여 있어 구분은 못 바꿉니다</span>'}${sm?`<button data-a="pkN"title="고른 거래와 이름이 같은 것을 이 표에서 더 고릅니다">${new Set(L.map(rk)).size>1?'고른 이름들과':'이름이'} 같은 ${sm}건 더</button>`:''}${to.length?`<select data-s="pkM" aria-label="통장 옮기기"><option value="">${ty.has('card')?'카드':'통장'} 옮기기</option>${to.map(a=>`<option value="${a.id}">${h(a.name)}</option>`).join('')}</select>`:''}<button class="tx red" data-a="pkDel">삭제</button>`:''}<span class="r"></span><button data-a="pm">그만 고르기</button>${undoBtn()}</div>`}
async function pkDel(){const L=pkT(),P=L.filter(t=>t.job);if(!L.length||!await ask(`거래 ${L.length}건을 삭제할까요?`,`입금 ${won(sum(L,t=>t.in))}, 출금 ${won(sum(L,t=>t.out))}\n${P.length?`작업에 연결된 입금 ${P.length}건도 빠져서 미수금이 ${won(sum(P,t=>t.in))} 늘어납니다.\n`:''}잘못 지우면 [되돌리기]로 살릴 수 있습니다.`,'삭제'))return;const K=new Set(L.map(t=>t.id));commit(()=>{L.forEach(unlink);S.txs=S.txs.filter(t=>!K.has(t.id));K.forEach(i=>pk.delete(i))},`거래 ${L.length}건을 삭제했습니다`)}
/* 나간 돈은 거래처를 기억한다. 이미 다른 구분으로 기억하는 곳은 새 구분이 더 많아졌을 때만 바꾼다(주말 한 건 때문에 평일 거래처가 바뀌지 않게) */
function learnCat(L,c){if(!c||isNo(c)||c==='card'||c==='ref')return;const G={};for(const t of L)if(t.out>0&&norm(t.desc)&&!isBill(t)&&!(c==='priv'&&useOf(t)==='biz'&&isWe(t))){const k=rkM(t);if(k)G[k]=1}
  for(const k in G){const o=S.rules[k];if(o&&!isNo(o)&&o!==c){const A=S.txs.filter(t=>!t.g&&rkM(t)===k);if(A.filter(t=>t.cat===c).length<=A.filter(t=>t.cat===o).length)continue}S.rules[k]=c}}
/* 구분 정하기. 바꿨으면 true, 그만두었거나 다른 창으로 넘어갔으면 false */
async function putCat(L,c){const P=c==='sale'?[]:L.filter(t=>t.job);L=[...L];if(!L.length)return false;
  if(c==='sale'&&L.length===1){const t=L[0],r=await askPay(t);if(r===null)return false;if(r==='pick'){pickDlg(t.id);return false}if(r)return linkMsg(t.id,r)}
  /* 여러 건을 한꺼번에 매출로 넣을 때, 업무일지에 이미 적어 둔 입금과 같은 것은 빼고 하나씩 묻게 둔다(두 번 더해지지 않게) */
  if(c==='sale'&&L.length>1){const D=L.filter(t=>!t.job&&S.jobs.some(j=>sameP(j,t,31)));if(D.length){const K=new Set(D);L=L.filter(t=>!K.has(t));if(!await ask(`${D.length}건은 이미 적어 둔 입금과 같습니다`,`${D.slice(0,3).map(t=>t.desc).join(', ')}${D.length>3?' 외':''}: 업무일지에 적힌 입금과 금액이 같아 두 번 더해질 수 있습니다. 이것은 남겨 둘 테니 하나씩 [사업 수입]으로 바꿔 주세요.`,L.length?`나머지 ${L.length}건만 사업 수입으로`:'확인')||!L.length)return false}}
  if(P.length&&!await ask('작업에서 받은 돈이 들어 있습니다',`${P.length}건은 작업에 연결된 입금입니다. 바꾸면 연결이 풀려 미수금이 ${won(sum(P,t=>t.in))} 늘어납니다.`,'바꾸기'))return false;
  const one=L.length===1&&L[0],nm=!c?'모름':(optL({...L[0],cat:''},1).find(q=>q[0]===c)||[0,CAT[c]])[1];const pr=c==='skip'?[]:L.map(t=>t.mv&&t.cat==='skip'&&txo(t.mv)).filter(u=>u&&!L.includes(u));return commit(()=>{L.forEach(t=>{if(c!=='sale')unlink(t);setC(t,c)});learnCat(L,c);pk.clear()},`${one?`${one.desc||'거래'} ${won(amt(one))}`:new Set(L.map(t=>t.desc)).size===1?`${L[0].desc||'거래'} ${L.length}건`:L.length+'건'}: ${nm}${c==='sale'&&L.some(t=>!t.job)&&S.jobs.some(j=>owe(j)>0)?'. 업무일지의 미수금은 그대로입니다':''}${pr.length?`. 짝이던 ${h(acn(pr[0].acc))}의 ${won(amt(pr[0]))}${pr.length>1?` 등 ${pr.length}건`:''}도 다시 봐 주세요`:''}`)}
const pkCat=c=>putCat(pkT(),c);
function pkMove(v){const L=pkT(),a=S.accs.find(x=>x.id===v);if(L.length&&a)commit(()=>{L.forEach(t=>{t.acc=v;pk.delete(t.id)})},`${L.length}건을 ${js(a.name,'으로','로')} 옮겼습니다`)}
function pkTap(v,sh){const G=v.split(' '),on=!G.every(i=>pk.has(i));let I=G;if(sh&&G.length===1&&pkV.includes(v)&&pkV.includes(pkL)){const a=pkV.indexOf(v),b=pkV.indexOf(pkL);I=pkV.slice(Math.min(a,b),Math.max(a,b)+1)}I.forEach(i=>on?pk.add(i):pk.delete(i));if(G.length===1)pkL=v;render()}

/* 두 번 더해졌을 수 있는 돈: 카드 엑셀을 넣은 카드의 카드값, 내 통장끼리 옮긴 돈, 카드사에서 돌아온 돈. 저절로 바꾸지 않고 묻는다. 아니라고 한 것(nox)은 다시 묻지 않는다 */
/* 같은 카드사의 카드가 여럿이면 하나만 엑셀을 넣었을 수 있다. 어느 카드 것인지는 알 수 없어 넣은 카드 이름을 보여 주고 묻는다 */
const ISS=[/신한/,/삼성/,/현대/,/국민|kb/i,/롯데/,/하나/,/우리/,/비씨|bc/i,/농협|nh|엔에이치/i],cardsX=t=>{const s=t.desc+' '+t.memo,w=CARDCO.exec(s)?.[0];if(!w)return[];const r=ISS.find(r=>r.test(w));return r?S.accs.filter(a=>a.type==='card'&&r.test(a.bank+a.name)&&S.txs.some(u=>u.acc===a.id&&u.out>0&&(u.date.slice(0,7)===t.date.slice(0,7)||u.date.slice(0,7)===mv(t.date.slice(0,7),-1)))):[]},cardX=t=>cardsX(t)[0]||null;
/* 내 통장끼리 옮긴 돈의 짝: 다른 통장에 같은 날 같은 금액. 여럿이면 시각이 가장 가까운 것.
   sure는 저절로 빼도 되는 것: 두 줄 모두 시각이 있고 분까지 같으며 다른 후보가 없고, 이름이 같거나 둘 다 이미 개인·계산 안 함이거나 전에 확인한 이름 짝이다. 자정을 넘긴 것(5분 안)은 묻는다. 00:00은 시각이 없는 은행일 수 있어 믿지 않는다 */
const mvNm=(t,i)=>cn(t.desc)+'|'+cn(i.desc),mvSame=(t,i)=>{const a=cn(t.desc),b=cn(i.desc),ok=s=>s.length>1&&!GEN.test(s)&&!NOTNAME.test(s);return ok(a)&&ok(b)&&(a.includes(b)||b.includes(a))},nextD=d=>{const x=new Date(d+'T12:00');x.setDate(x.getDate()+1);return ymd(x)};
const bankTx=()=>{const B=new Set(S.accs.filter(a=>a.type==='bank').map(a=>a.id)),I=new Set(S.txs.map(t=>t.id));return S.txs.filter(t=>B.has(t.acc)&&!t.nox&&!t.job&&!(t.mv&&I.has(t.mv)))};
function mvPairs(X0){const soft=t=>!t.cat||t.cat==='priv'||t.cat==='skip',X=X0.filter(soft),tm=t=>/^\d\d:\d\d/.test(t.time)&&t.time.slice(0,5)!=='00:00',mn=t=>tm(t)?+t.time.slice(0,2)*60+ +t.time.slice(3,5):0,I={},us=new Set,O=[],C={},cl=t=>/^\d\d:\d\d/.test(t.time)?+t.time.slice(0,2)*60+ +t.time.slice(3,5):-1,ix=new Map(S.txs.map(t=>[t.id,t])),seen=new Set;
  for(const t of S.txs)if(t.out>0&&t.mv&&t.cat==='skip'){const i=ix.get(t.mv);if(i&&i.mv===t.id&&cn(t.desc)&&cn(i.desc)){seen.add(mvNm(t,i));seen.add(mvNm(i,t))}}const own=(t,i)=>mvSame(t,i)||seen.has(mvNm(t,i))||[t,i].every(u=>!u.g&&(u.cat==='priv'||u.cat==='skip'));
  for(const t of X)if(t.in>0&&soft(t))(I[t.date+'|'+t.in]||=[]).push(t);
  const Z=X.filter(t=>t.out>0&&soft(t)).flatMap(t=>(I[t.date+'|'+t.out]||[]).filter(i=>i.acc!==t.acc).map(i=>({t,i,g:Math.abs(mn(t)-mn(i)),e:tm(t)&&tm(i)&&mn(t)===mn(i)})));
  for(const t of X)if(t.out>0&&soft(t)&&t.time)for(const[a,b,k]of[[t,0,1],[0,t,-1]]){const d=k>0?nextD(t.date):ymd(new Date(Date.parse(t.date+'T12:00')-864e5));for(const i of I[d+'|'+t.out]||[]){const p=a||i,q=b||i,g=1440-cl(p)+cl(q);if(i.acc!==t.acc&&cl(p)>=1435&&cl(q)>=0&&g<=5)Z.push({t,i,g:g+.5,e:false})}}
  Z.forEach(z=>{if(z.e){C[z.t.id]=(C[z.t.id]||0)+1;C[z.i.id]=(C[z.i.id]||0)+1}});
  Z.sort((a,b)=>b.e-a.e||a.g-b.g).forEach(({t,i,e})=>{if(us.has(t.id)||us.has(i.id))return;us.add(t.id);us.add(i.id);O.push({L:[t,i],sure:e&&C[t.id]===1&&C[i.id]===1&&own(t,i)})});
  /* 한쪽만 매출이나 매입으로 넣은 짝. 양쪽 다 회사 일로 나눈 것은 사람이 정한 대로 둔다 */
  const H=X0.filter(t=>!us.has(t.id)&&t.cat!=='debt'&&t.cat!=='tithe'),J={};for(const t of H)if(t.in>0)(J[t.date+'|'+t.in]||=[]).push(t);
  for(const t of H)if(t.out>0){const i=(J[t.date+'|'+t.out]||[]).filter(i=>i.acc!==t.acc&&!us.has(i.id)&&soft(t)!==soft(i)&&(mvSame(t,i)||tm(t)&&tm(i)&&Math.abs(mn(t)-mn(i))<=10)).sort((a,b)=>Math.abs(mn(t)-mn(a))-Math.abs(mn(t)-mn(b)))[0];if(i){us.add(t.id);us.add(i.id);O.push({L:[t,i],sure:false})}}
  return O}
/* 짝을 서로 적어 두고(mv) 전 구분(mc)을 남겨 [보기]에서 되돌릴 수 있게 한다 */
const mvLink=([t,i])=>[[t,i],[i,t]].forEach(([a,b])=>{a.mc=a.cat==='skip'||a.g?'':a.cat;a.mv=b.id;a.cat='skip';delete a.g;delete a.cb});
/* ids를 주면 그 거래가 든 짝만(엑셀을 넣을 때). commit 안에서 부른다. 새로 뺀 건수를 돌려준다 */
function autoMv(ids){let n=0;for(const p of mvPairs(bankTx()))if(p.sure&&(!ids||p.L.some(t=>ids.has(t.id)))){if(p.L.some(t=>t.cat!=='skip'))n++;mvLink(p.L)}return n}
/* 전부터 있던 자료는 한 번만 살핀다. 되돌리기를 누르면 다시 빼지 않고 노란 줄에서 묻는다 */
function mvStart(){if(prac||broken||M.mvd||!S.txs.length)return;M.mvd=1;saveMeta();if(!mvPairs(bankTx()).some(p=>p.sure))return;let n=0;const q=mvPairs(bankTx()).filter(p=>p.sure&&p.L.some(t=>t.cat!=='skip')).length;commit(()=>{n=autoMv()},q?`내 통장끼리 옮긴 돈 ${q}건을 계산에서 뺐습니다`:'',q)}
const mvL=m=>{const I=new Map(S.txs.map(t=>[t.id,t]));return S.txs.filter(t=>t.out>0&&t.mv&&t.cat==='skip'&&t.date.startsWith(m)).map(t=>[t,I.get(t.mv)]).filter(([t,i])=>i&&i.mv===t.id&&i.cat==='skip')};
function mvDlg(){const L=mvL(mon).sort((a,b)=>byNew(a[0],b[0]));if(!L.length)return;const d=dlg(`<h4>내 통장끼리 옮긴 돈</h4><p>쓴 돈도 번 돈도 아니라서 입금과 출금 합계에서 뺐습니다. 아닌 것이 있으면 체크를 빼세요.</p><div class="gl">${L.map(([t,i],k)=>`<label><input type="checkbox" data-n="${k}" checked><span class="gn"><b>${h(acn(t.acc))} → ${h(acn(i.acc))}</b><small>${md(t.date)} ${t.time.slice(0,5)}${t.desc?', '+h(t.desc):''}</small></span><span class="gv">${n0(t.out)}</span></label>`).join('')}</div><p class="dps" role="status"></p><div class="ft"><button data-x>취소</button><button class="p" data-y></button></div>`),X=()=>L.filter((_,k)=>!$(`[data-n="${k}"]`,d).checked),f=()=>{const n=X().length;$('.dps',d).textContent=`${L.length-n}건 ${won(sum(L,p=>p[0].out)-sum(X(),p=>p[0].out))}`;$('[data-y]',d).textContent=n?`${n}건 다시 계산에 넣기`:'확인'};f();d.addEventListener('change',f);
  $('[data-y]',d).onclick=()=>{const Z=X();d.close();if(Z.length)commit(()=>Z.flat().forEach(q=>{const t=txo(q.id);if(!t)return;setC(t,t.mc||'');t.nox=1;delete t.mv;delete t.mc}),`옮긴 돈 ${Z.length}건을 다시 계산에 넣었습니다`)}}
function dups(){const X=bankTx(),O=[],us=new Set;
  /* 짝이 있는 것부터: 카드값을 내려고 내 통장끼리 옮기며 적요에 카드 이름을 적기도 한다 */
  mvPairs(X).forEach(({L})=>{L.forEach(t=>us.add(t.id));if(L.some(t=>t.cat!=='skip'))O.push({k:'mv',L})});
  for(const t of X)if(!us.has(t.id)&&!isNo(t.cat)&&t.out>0&&t.cat!=='tithe'){const a=cardX(t);if(a)O.push({k:'bill',L:[t],a})}
  /* 낸 카드값과 똑같은 금액이 며칠 안에 돌아왔으면 미리 체크해 둔다 */
  for(const t of X)if(!us.has(t.id)&&!isNo(t.cat)&&t.in>0&&t.cat!=='sale'){const a=cardX(t);if(a){const o=X.find(u=>u.out===t.in&&u.date<=t.date&&days(u.date,t.date)<=14&&cardX(u)===a);O.push({k:'back',L:[t],a,o})}}
  /* 체크카드: 산 돈이 통장에도, 카드 엑셀에도 한 번씩 적힌다 */
  const K={},ck=new Set;for(const u of S.txs)if(u.out>0&&isCard(u)&&!isNo(u.cat))(K[u.date+'|'+u.out]||=[]).push(u);
  if(Object.keys(K).length)for(const t of X)if(!us.has(t.id)&&t.out>0&&!isNo(t.cat)&&!O.some(g=>g.L[0]===t)){const u=(K[t.date+'|'+t.out]||[]).find(u=>!ck.has(u.id)&&(mvSame(t,u)||S.accs.find(a=>a.id===u.acc)?.pay?.chk));if(u){ck.add(u.id);O.push({k:'chk',L:[t],u})}}
  return O.sort((a,b)=>a.L[0].date<b.L[0].date?1:-1)}
/* 카드값만 물을 때는 '두 번'이라는 말 없이 카드값이 맞는지만 묻는다 */
const allBill=D=>D.every(g=>g.k==='bill');
const dupN=()=>prac?0:dups().length,dupBar=()=>{const D=prac?[]:dups();return D.length?`<div class="br w"><p>${allBill(D)?`통장에서 나간 카드값이 맞는지 볼 것이 <b>${D.length}건</b> 있습니다`:`두 번 더해졌을 수 있는 돈이 <b>${D.length}건</b> 있습니다`}</p><span class="r"></span><button data-a="dup">확인하기</button></div>`:''};
const DK={bill:['카드값','통장에서 카드사로 낸 돈입니다. 무엇을 샀는지는 카드내역에서 이미 세고 있어서, 카드값은 사업 지출이나 개인 지출로 또 세지 않습니다. 카드값이 아닌 것만 체크를 빼세요'],mv:['내 통장끼리 옮긴 돈','같은 금액이 나가고 들어왔는데 확실하지 않아 여쭤봅니다'],chk:['체크카드로 쓴 돈','같은 날 같은 금액이 통장과 카드 엑셀에 둘 다 있습니다. 체크카드로 산 것이면 체크하세요. 통장 쪽을 빼고 카드 쪽만 셉니다'],back:['카드사에서 들어온 돈','더 낸 카드값이 돌아온 것이면 체크하세요. 손님이 카드로 낸 간판값이면 체크하지 말고 [사업 수입]으로 나누세요']};
function dupDlg(){const D=dups();if(!D.length)return;const wt=t=>t.cat?catG(t.cat,t):'모름',ab=allBill(D),d=dlg(`${ab?'<h4>카드값이 맞나요?</h4><p>맞으면 그대로 두고 아래 노란 단추를 누르세요.</p>':'<h4>두 번 더해진 돈인가요?</h4><p>체크한 것은 쓴 돈과 번 돈에서 뺍니다. 아닌 것은 체크를 빼세요. 그대로 두고 다시 묻지 않습니다.</p>'}<div class="gl">${Object.keys(DK).map(k=>{const L=D.map((g,i)=>[g,i]).filter(q=>q[0].k===k);return L.length?`<h5>${DK[k][0]} ${L.length}건 <b>${won(sum(L,q=>amt(q[0].L[0])))}</b><small>${DK[k][1]}</small></h5>${L.map(([g,i])=>{const t=g.L[0];return`<label><input type="checkbox" data-n="${i}" ${k==='back'&&!g.o?'':'checked'}><span class="gn"><b>${md(t.date)} ${h(t.desc)||'(내용 없음)'}</b><small>${k==='mv'?`${h(acn(t.acc))}에서 ${h(js(acn(g.L[1].acc),'으로','로'))}`:h(acn(t.acc))+(k==='bill'?`, 넣은 엑셀: ${h(cardsX(t).map(a=>a.name+(a.last4&&!a.name.includes(a.last4)?' '+a.last4:'')).join(', '))}`:'')+(g.o?`, ${md(g.o.date)}에 낸 것과 같은 금액`:'')+(g.u?`, ${h(acn(g.u.acc))}에도 있음`:'')}, 지금 ${[...new Set(g.L.map(wt))].join('·')}</small></span><span class="gv">${n0(amt(t))}</span></label>`}).join('')}`:''}).join('')}</div><p class="dps" role="status"></p><div class="ft"><button data-x>취소</button><button class="p" data-y></button></div>`),
    X=()=>D.filter((_,i)=>$(`[data-n="${i}"]`,d).checked),f=()=>{const L=X(),v=sum(L.flatMap(g=>g.L).filter(t=>t.cat==='priv'),t=>t.out),c=sum(L.flatMap(g=>g.L).filter(t=>isCo(t.cat)),t=>t.out-t.in);$('.dps',d).textContent=[v?`개인 지출이 ${won(v)} 줄어듭니다`:'',c?`사업 지출이 ${won(Math.abs(c))} ${c>0?'줄어듭니다':'늘어납니다'}`:''].filter(Boolean).join('. ');$('[data-y]',d).textContent=L.length?ab?`네, ${L.length}건은 카드값입니다`:`${L.length}건 빼기`:'모두 아닙니다'};f();d.addEventListener('change',f);
  $('[data-y]',d).onclick=()=>{const L=X(),n=L.length;d.close();commit(()=>D.forEach(g=>{if(g.k==='mv'&&L.includes(g)){const q=g.L.map(t=>txo(t.id));if(q.every(Boolean))mvLink(q);return}g.L.forEach(t=>{const u=txo(t.id);if(!u)return;if(L.includes(g)){setC(u,g.k==='bill'?'card':'skip');if(g.k==='chk')u.ck=1}else{u.nox=1;if(u.g&&u.cat==='skip')setC(u,'')}})}),n?ab?`카드값 ${n}건을 따로 넣었습니다`:`두 번 더해진 돈 ${n}건을 계산에서 뺐습니다`:ab?'카드값이 아닌 것으로 정했습니다':'두 번 더해진 돈이 아닌 것으로 정했습니다')}}

/* 화면 */
const mvN=t=>{const u=t.mv&&t.cat==='skip'&&txo(t.mv);return u&&u.cat==='skip'?h(t.out>0?js(acn(u.acc),'으로','로')+' 옮김':acn(u.acc)+'에서 옮겨 옴'):''};
/* 메모 칸: 은행 메모가 먼저, 앱이 아는 것은 그 뒤에 */
const memoT=t=>[h(t.memo),mvN(t),t.job?h(job(t.job)?.client)+' 작업에서 받은 돈':'',t.sp?'쪼갠 거래':'',t.mo>1?t.mo+'개월 할부':''].filter(Boolean).join(', ');
/* 순수익 옆 괄호: 짐작한 것과 뺀 것을 늘 함께 말한다 */
/* 짐작이나 모르는 거래가 남아 있으면 아직 확정이 아니다 */
const netL=(k=mon)=>S.txs.some(t=>opn(t)&&t.date.startsWith(k))?'예상 순수익':'순수익';
function partV(f=()=>1,k=mon){let g=0,u=0,vi=0,vo=0;for(const t of S.txs)if(t.date.startsWith(k)&&f(t)){if(!t.cat){u++;const x=t.in-t.out;x>0?vi+=x:vo-=x}else if(t.g)g++}return{g,u,vi,vo}}
function part(f=()=>1,k=mon,x=''){const{g,u,vi,vo}=partV(f,k),L=[x,g?`짐작 ${g}건 포함`:'',u?`모르는 ${u}건은 아직 안 넣음: ${[vi?`입금 ${won(vi)}`:'',vo?`출금 ${won(vo)}`:''].filter(Boolean).join(', ')}`:''].filter(Boolean);return`<span class="pq${u?' q1':''}">${u?'':'('}${L.join(', ')||'모두 정리했습니다'}${u?'':')'}</span>`}
const MON2='<button data-a="mon" data-v="-1">이전</button><button data-a="mon" data-v="1">다음</button>',impB=()=>`<button data-a="imp">${ic('up',17)}엑셀 불러오기</button>`,
  tabs=(L,on,a,l='',c='')=>`<div class="tbs ${c}" role="group" aria-label="${l}">${L.map(([v,n])=>`<button data-a="${a}" data-v="${v}" aria-pressed="${v===on}">${n}</button>`).join('')}</div>`,
  netB=v=>`<b data-m="net" class="${v<0?'cr':''}">${won(v)}</b>${v<0?'<span class="cr">적자</span>':''}`;
function vTx(){const a0=month(mon),mn=+mon.slice(5),k=q.trim(),all=isAll(),X=ACL().find(a=>a.id===ta),cd=X?.type==='card',
    more=`<details class="mo"><summary>더 보기</summary><div><button data-a="addtx">직접 추가</button><button data-a="paste">표 붙여넣기</button>${S.txs.length?`${mvL(mon).length?`<button data-a="mvs">옮긴 돈 ${mvL(mon).length}건 보기</button>`:''}${accO(ta)&&X.type!=='cash'?`<button data-a="accE" data-v="${ta}">이 ${cd?'카드':'통장'} 고치기</button>`:''}<button data-a="print">인쇄</button><button data-a="xview">엑셀로 저장</button><button class="red" data-a="wipe">통장·기간으로 지우기</button>`:''}</div></details>`;
  if(!S.txs.length)return`<div class="t"><h2>거래내역</h2><span class="r"></span>${more}</div><div class="drop"><b>은행·카드 엑셀 파일을 여기에 끌어다 놓으세요</b><p>여러 개를 한 번에 넣어도 됩니다. 이미 넣은 거래는 자동으로 빠집니다.</p><button class="p" data-a="imp">파일 고르기</button> <button data-a="pracOn">연습해 보기</button></div>`;
  const V=held(),W=V.slice(0,limit);pkV=V.map(t=>t.id);{const v=new Set(pkV);pk.forEach(i=>v.has(i)||pk.delete(i))}
  const MA=S.txs.filter(t=>t.date.startsWith(mon)&&inA(t,ta)),cn=s=>MA.filter(t=>sideOf(t)===s).length,g=V.filter(t=>t.g).length,nk=V.filter(t=>!t.cat),fl=nk.length?(gst(),nk.filter(guessCat).length):0,U=S.txs.filter(opn),UM=U.filter(t=>t.date.startsWith(mon)),
    find=`<input id="q" type="search" placeholder="모든 달에서 이름·금액 찾기" title="모든 통장·카드와 모든 달에서 찾습니다" aria-label="찾기" value="${h(q)}">`,
    head=`<div class="t"><h2>${k?'찾기':h(ta==='*'?'모든 통장·카드':X?.name||'거래내역')+' '+mm(mon)}</h2>${k?'':MON2}<select class="as" data-s="acc" aria-label="통장과 카드 고르기">${accOp(ta)}</select><span class="r"></span>${more}${impB()}</div>`,
    net=k?`<div class="net"><span>찾은 ${V.length}건</span><span>입금</span><b class="m">${n0(sum(V,t=>t.in))}</b><span>출금</span><b class="m">${n0(sum(V,t=>t.out))}</b><span class="pq">(모든 통장·카드, 모든 달)</span></div>`:`<div class="net"><span>${mn}월 ${netL()}</span>${netB(a0.net)}${part()}</div>`,
    left=ta==='*'?tabs([['i','입금'],['o','출금'],['','전체']],TS,'ts'):k?`<b class="fnd">모든 통장·카드, 모든 달에서 찾았습니다</b>`:cd?tabs([['o',`쓴 돈 ${MA.length}`]],'o','ts'):tabs([['i',`입금 ${cn('i')}`],['o',`출금 ${cn('o')}`]],TS,'ts','입금과 출금');
  /* 띠: 지금 할 일 하나만 노란 단추 */
  let gd,bt='';const nx=!g&&!nk.length;
  if(SM)bt+=`<button data-a="same">이름 같은 ${SM.ids.length}건${(L=>L.length===1&&L[0]?`(${dot(L[0].date)}, ${won(amt(L[0]))})`:'')(SM.ids.map(txo))}도 바꾸기</button>`;if(fl)bt+=`<button data-a="fill">${fl<nk.length?`모르는 ${nk.length}건 중 ${fl}`:`모르는 ${fl}`}건 짐작해서 채우기</button>`;if(g)bt+=`<button class="p" data-a="gall" title="이 표에 보이는 짐작을 모두 맞는 것으로 합니다. 되돌릴 수 있습니다">이 표의 짐작 ${g}건 다 맞아요</button>`;
  if(k)gd=wk?`${wkN()} 거래만 찾았습니다`:'찾은 거래도 구분을 바로 바꿀 수 있습니다';else{gd=wk?`${wkN()} 거래만 보는 중입니다${nx?'':'. 틀린 구분만 고치세요'}`:!nx?`틀린 구분만 눌러서 고치세요. 모르는 것은 그냥 두셔도 됩니다`:V.length?`이 ${cd?'카드':'통장의 '+(TS==='i'?'입금':'출금')}는 모두 정리했습니다`.replace('금는','금은'):'';
    if(nx&&!SM&&!wk){const O=MA.filter(opn).length;if(O&&!cd&&ta!=='*')bt+=`<button class="p" data-a="ts" data-v="${TS==='i'?'o':'i'}">${TS==='i'?'출금':'입금'}에 볼 것 ${O}건 보기</button>`;else if(UM.length)bt+=`<button class="p" data-a="todo">다른 곳에 남은 ${UM.length}건 보기</button>`;else if(U.length){const m=U.map(t=>t.date).sort().pop().slice(0,7);gd=`${mn}월은 모두 정리했습니다. 다른 달에 볼 것이 ${U.length}건 있습니다`;bt+=`<button data-a="todo">${+m.slice(5)}월 보기</button>`}else if(V.length)gd=`${mn}월은 모두 정리했습니다`}}
  if(k)bt+='<button data-a="qx">찾기 끝내기</button>';
  const lst=S.txs.filter(t=>inA(t,ta)).map(t=>t.date).sort().pop()?.slice(0,7),em=k?'찾은 거래가 없습니다':wk?`${cd?'':TS==='i'?'입금에는 ':'출금에는 '}${wkN()} 거래가 없습니다`:MA.length?`${mn}월에 ${TS==='i'?'들어온':'나간'} 돈이 없습니다`:`${mn}월에 넣은 거래가 없습니다${lst?`<br><br><button data-a="monS" data-v="${lst}">${mm(lst)} 보기</button>`:''}`;
  const cat=t=>`<td class="ca"><div><select data-s="rc" data-v="${t.id}" class="${CC[rowV(t)]||''}" aria-label="${h(t.desc)} 구분">${optL(t).map(([v,n])=>`<option value="${v}" ${v===rowV(t)?'selected':''}>${n}</option>`).join('')}</select>${t.g?`<button class="gk" data-a="gok" data-v="${t.id}" title="맞으면 누르세요">짐작</button>`:''}</div>`,
    row=t=>{const m=memoT(t);return`<tr data-v="${t.id}" ${pm?'data-a="pkR"':''} class="${pk.has(t.id)?'on':t.g?'g0':t.cat?'':'u0'}">${pm?`<td>${ckb([t.id],t.desc,pk.has(t.id))}`:''}<td title="${md(t.date)}${t.time?' '+t.time.slice(0,5):''}">${dayC(t,k)}${all?`<td title="${h(acn(t.acc))}">${h(acn(t.acc))}`:''}<td class="n"><button class="who" data-a="tx" data-v="${t.id}" title="${h(t.desc)}">${h(t.desc)||'(내용 없음)'}</button><td title="${m}">${m}${all?`<td class="r">${t.in?n0(t.in):''}<td class="r">${t.out?n0(t.out):''}`:`<td class="r">${n0(val(t))}`}${cat(t)}</tr>`},
    H=`${pm?`<th>${pkV.length?ckb(pkV,'보이는 거래 모두',pk.size===pkV.length,pk.size&&pk.size<pkV.length):''}`:''}<th>${soH('date','날짜')}${all?'<th>통장·카드':''}<th>${soH('desc',h(!all&&X?.hd||(cd&&!all?'가맹점명':'내용')))}<th>메모${all?'<th class="r">입금<th class="r">출금':`<th class="r">${soH('amt','금액')}`}<th>${soH('cat','구분')}`,
    C=`${pm?'<col class="w0">':''}<col class="${k?'w1y':'w1'}">${all?'<col class="wa">':''}<col><col class="w3">${all?'<col class="w4"><col class="w4">':'<col class="w4">'}<col class="w5">`,
    F=`<tr class="sum"><td colspan="${3+(pm?1:0)+(all?1:0)}">${wk?wkN()+' ':''}${V.length}건 합계${all?`<td class="r">${n0(sum(V,t=>t.in))}<td class="r">${n0(sum(V,t=>t.out))}`:`<td class="r">${n0(sum(V,val))}`}<td></tr>`;
  if(!k&&!g&&!wk&&nk.length)gd=`모르는 거래 ${nk.length}건이 남았습니다. 아는 것만 고치고, 모르는 것은 그냥 두셔도 됩니다`;
  return head+net+`<div class="tl">${left}<span class="r"></span>${find}${wkSel()}${V.length&&!pm?'<button data-a="pm">여러 건 고르기</button>':''}</div>${dupBar()}${pm?pkBar():brBar(gd,bt)}<div class="scr rows">${V.length?`<table class="tf ct"><colgroup>${C}</colgroup><thead><tr>${H}</tr></thead><tbody>${W.map(row).join('')}</tbody><tfoot>${F}</tfoot></table>${V.length>limit?`<button data-a="more">${V.length-limit}건 더 보기</button>`:''}`:`<p class="none">${em}</p>`}</div>`}
