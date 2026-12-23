"""마구 섞어 쓰기: 순서를 정하지 않고 넣고, 나누고, 지우고, 쪼개고, 되돌린다. 맞는 금액은 앱과 따로 여기서 계산한다. 이름과 금액은 모두 지어낸 것
python src/test_mix.py [처음 번호] [끝 번호]"""
import sys,random
from util_test import *
import openpyxl
from playwright.sync_api import sync_playwright
R=[0,0];a0,a1=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,12)
def eq(n,a,b):
    R[a!=b]+=1
    if a!=b: print('실패',n,'| 앱',str(a)[:1500],'| 맞는 값',str(b)[:300])
def save(f,L):
    w=openpyxl.Workbook()
    for r in L: w.active.append(list(r))
    w.save(TMP/f);return str(TMP/f)
OPS='''([seed,n])=>{let s=seed*7919+13;const rnd=k=>{s=(s*1103515245+12345)%2147483648;return Math.floor(s/65536)%k},pickT=()=>S.txs[rnd(S.txs.length)],bad=[],log=[];
 const nz=v=>JSON.stringify(v,(k,o)=>o&&typeof o==='object'&&!Array.isArray(o)?Object.fromEntries(Object.entries(o).sort((a,b)=>a[0]<b[0]?-1:1)):o),ck=w=>{const I=new Map(S.txs.map(t=>[t.id,t]));for(const t of S.txs)if(t.mv){const u=I.get(t.mv);if(!u||u.mv!==t.id||t.cat!=='skip'||u.cat!=='skip'||t.out!==u.in)bad.push(w+': 깨진 짝')}
  for(const m of new Set(S.txs.map(t=>t.date.slice(0,7)))){let inn=0,out=0,d=0;for(const t of S.txs)if(t.date.startsWith(m)){if(t.cat==='sale')inn+=t.in-t.out;if(['pur','buy','cost','ins'].includes(t.cat))out+=t.out-t.in;if(S.accs.find(a=>a.id===t.acc).type==='bank')d+=t.in-t.out}
   const a=month(m),f=flow(m);if(a.net!==inn-out)bad.push(w+': 순수익 '+a.net+'/'+(inn-out));if(f.delta!==d||f.inn-f.co-f.card-f.priv-f.tithe-f.debt-f.un-f.etc!==d)bad.push(w+': 늘어난 돈 '+f.delta+'/'+d);if(f.co+f.cco+(f.hco||0)!==out)bad.push(w+': 회사에 쓴 돈')}
  {const z=clean(JSON.parse(JSON.stringify(S)));if(nz(z)!==nz(S)){const i=S.txs.findIndex((t,i)=>nz(t)!==nz(z.txs[i]));bad.push(w+': 껐다 켜면 달라짐 '+(i<0?'':nz(S.txs[i])+' > '+nz(z.txs[i])))}}};
 const run=async()=>{for(let i=0;i<n&&S.txs.length>4;i++){const b=JSON.stringify(S),k=rnd(8),t=pickT(),c=['sale','pur','buy','cost','priv','skip','debt',''][rnd(8)];log.push(k);
  if(k<3){const u=t.in?c:c==='sale'?'pur':c;pk.clear();pk.add(t.id);if(u)await pkCat(u,t.in>0?'i':'o');else commit(()=>{t.cat=''},'비움')}
  else if(k===3)commit(()=>{S.txs=S.txs.filter(x=>x.id!==t.id)},'지움');
  else if(k===4){const D=dups();if(D.length){dupDlg();document.querySelectorAll('dialog [data-n]').forEach(e=>{e.checked=rnd(2)===1});document.querySelector('dialog [data-y]').click()}}
  else if(k===5){txDlg(t.id);const v=Math.floor((t.in||t.out)/2);if(v>0){document.querySelector('dialog [name=p]').value=v;document.querySelector('dialog #c2').value=t.in?'priv':'pur'}document.querySelector('dialog [data-y]').click();await 0;document.querySelectorAll('dialog').forEach(d=>d.close())}
  else if(k===6){commit(()=>autoMv(),'짝')}
  else{const o=S.accs.filter(a=>a.type===S.accs.find(z=>z.id===t.acc).type&&a.id!==t.acc);if(o.length){pk.clear();pk.add(t.id);pkMove(o[0].id)}}
  await new Promise(r=>setTimeout(r));ck('동작 '+k);const now=JSON.stringify(S);if(now!==b&&UN.length&&UN.at(-1).b===b){await undo();if(JSON.stringify(S)!==b)bad.push('되돌리기 '+k);await redo();if(JSON.stringify(S)!==now)bad.push('다시 하기 '+k)}}
  return[...new Set(bad)]};return run()}'''
with sync_playwright() as p:
    b=fix(p.chromium.launch(),True);er=[]
    for q in range(a0,a1):
        g=random.Random(q)
        for c in b.contexts: c.close()
        x=b.new_context(viewport=dict(width=1366,height=768),offline=True).new_page();x.on('pageerror',lambda e:er.append(str(e)+(e.stack or '')[-700:]));x.set_default_timeout(5000);x.goto(html())
        def imp(f):
            x.click('nav [data-v=tx]')
            with x.expect_file_chooser() as fc: x.locator('main [data-a=imp]').first.click()
            fc.value.set_files(f);x.wait_for_timeout(250)
            for _ in range(8):
                if not x.locator('dialog [data-y]').count(): break
                # 이미 모두 들어 있다는 창은 [그대로 두기]
                x.locator('dialog [data-y]').last.click();x.wait_for_timeout(150)
        # 카드: 산 것, 전부 취소, 일부 취소를 섞고, 기간이 겹치는 파일로 나눠 아무 순서로나 넣는다
        E=[];T={}
        for i in range(g.randint(8,16)):
            d=g.randint(1,24);v=g.randint(5,300)*1000;ap=str(10000000+q*1000+i);nm=g.choice(['가나자재','다라문구','바사철물','OO주유소']);E.append((d,ap,nm,v,'정상'));T[ap]=v;k=g.random()
            if k<.25: E.append((g.randint(d,28),ap,nm,g.choice([1,-1])*v,'취소'));T[ap]=0
            elif k<.55:
                d2=g.randint(d,28);z=g.randint(1,v//1000-1)*1000;E.append((d2,ap,nm,g.choice([1,-1])*z,'취소'));T[ap]-=z
                if g.random()<.4: E.append((g.randint(d2,28),ap,nm,-(v-z),'취소'));T[ap]=0
        E.sort(key=lambda e:e[0])
        def cf(n,lo,hi): return save(n,[('롯데카드','카드번호 5310-****-****-1111'),('이용일자','승인번호','가맹점명','이용금액','취소여부')]+[(f'2026-11-{e[0]:02}',)+e[1:] for e in E if lo<=e[0]<=hi]+[('2026-11-28','99999999','늘있는곳',1000,'정상')])
        c1=g.randint(8,14);c2=g.randint(c1+1,22);F=[cf('m1.xlsx',1,c1+g.randint(0,3)),cf('m2.xlsx',c1,c2+g.randint(0,3)),cf('m3.xlsx',c2,28)];L=F+[g.choice(F)];g.shuffle(L)
        if g.random()<.3: L.append(cf('all.xlsx',1,28))
        for f in L: imp(f)
        G=x.evaluate("()=>{const o={};S.txs.forEach(t=>o[t.apv]=(o[t.apv]||0)+t.out);return o}");eq(f'{q} 카드 넣기 {[pathlib.Path(f).stem for f in L]}',{k:v for k,v in sorted(G.items()) if v},dict(sorted({**{k:v for k,v in T.items() if v},'99999999':1000}.items())))
        # 통장 두 개: 장사, 옮긴 돈, 카드값, 체크카드처럼 겹친 돈
        A=[];B=[]
        for i in range(12): (A if g.random()<.6 else B).append((g.randint(1,28),f'{g.randint(1,22):02}:{g.randint(0,59):02}:00',g.choice(['행복치킨','가나자재','김아무개','OO마트','롯데카드']),*g.choice([(g.randint(1,90)*1000,0),(0,g.randint(1,90)*1000)])))
        for i in range(5):
            d,h,v=g.randint(1,28),g.randint(1,22),g.randint(1,90)*1000;P=[A,B];g.shuffle(P);P[0].append((d,f'{h:02}:10:00','홍길동',v,0));P[1].append((d,f'{h:02}:1{g.choice([0,0,3])}:00',g.choice(['홍길동','사업자이체']),0,v))
        for f,no,Q in(('ba.xlsx','국민은행 123-45-671111',A),('bb.xlsx','우리은행 110-22-332222',B)):
            bal=9000000;r=[('계좌번호',no),('거래일시','적요','기재내용','출금금액','입금금액','거래후잔액')]
            for d,h,n,o,i in sorted(Q): bal+=i-o;r.append((f'2026-11-{d:02} {h}','이체',n,o,i,bal))
            imp(save(f,r))
        eq(f'{q} 통장 넣기',x.evaluate("S.txs.filter(t=>S.accs.find(a=>a.id===t.acc).type==='bank').reduce((s,t)=>[s[0]+t.in,s[1]+t.out],[0,0])"),[sum(r[4] for r in A+B),sum(r[3] for r in A+B)])
        eq(f'{q} 마구 바꾸기',x.evaluate(OPS,[q,45]),[]);nz="JSON.stringify(S.txs.map(t=>Object.entries(t).sort()))";s=x.evaluate(nz);x.reload();eq(f'{q} 껐다 켜기',x.evaluate(nz)==s,True)
    eq('화면 오류',er[:3],[]);b.close()
print('통과',R[0],'실패',R[1]);sys.exit(1 if R[1] else 0)
