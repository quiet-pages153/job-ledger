"""고른 것만 바뀌는지, 같은 이름 함께 고르기, 통장의 카드값, 옛 구분이 섞여도 합계와 십일조가 맞는지. 금액은 파이썬으로 따로 계산해 맞춘다"""
import random
from playwright.sync_api import sync_playwright
from util_test import *
R=[0,0]
def eq(n,a,b):
    ok=a==b;R[0 if ok else 1]+=1
    if not ok: print('실패',n,'| 결과',a,'| 기대',b)
A=[dict(id='a',name='새마을금고',bank='',last4='',type='bank'),dict(id='c',name='회사 카드',bank='우리카드',last4='9012',type='card')]
def T(i,name,inn=0,out=0,cat='',d='2026-12-10',acc='a'): return {'id':i,'acc':acc,'date':d,'time':'','desc':name,'memo':'','in':inn,'out':out,'key':'','apv':'','cat':cat,'job':'','nox':0}
def D(txs,**k): return dict(dict(v=1,jobs=[],accs=A,txs=txs,rules={},fmts={},mine=[],set={}),**k)
W=lambda n:f'{n:,}'
with sync_playwright() as p:
    b=fix(p.chromium.launch(),False,True);er=[]
    def page(d,w=1500,h=850,**k):
        for c in b.contexts: c.close()
        x=b.new_context(viewport=dict(width=w,height=h),offline=True,**k).new_page();x.on('pageerror',lambda e:er.append(str(e)));x.set_default_timeout(4000);x.goto(html());x.evaluate("d=>localStorage.setItem('job-ledger-data',JSON.stringify(d))",d);x.reload();x.click('nav [data-v=tx]');return x
    cat=lambda x:x.evaluate("Object.fromEntries(S.txs.map(t=>[t.id,t.cat]))");w=lambda x:x.wait_for_timeout(60)
    ts=lambda x,v:(x.evaluate("v=>{window.sd=v;render()}",v),w(x));tf=only
    # 2. 고른 것만 바뀜
    for nm in(('가나','다라','마바'),('가나','가나','가나'),('','','')):
        for how in range(2):
            x=page(D([T('A',nm[0],50000),T('B',nm[1],70000),T('C',nm[2],90000,0,'','2026-11-12'),T('o','마트',0,3000)]));ts(x,'i');tf(x,'todo');q=lambda i:x.locator(f'.rows .pk input[data-v={i}]')
            if how==0: q('A').click()
            if how==1: x.locator('tr[data-v=A] td.r').first.click()
            bar(x,'priv');eq(f'하나만 {nm} {how}',[cat(x),x.evaluate('S.rules'),x.locator('.pkb.on').count()],[dict(A='priv',B='',C='',o=''),{},0])
            q('B').click();eq('다음도 1건만',x.inner_text('.pkn b'),'1건 고름');bar(x,'sale');eq(f'앞의 것은 그대로 {nm} {how}',cat(x),dict(A='priv',B='sale',C='',o=''))
    # 같은 이름 더 고르기
    x=page(D([T('A','엄마',50000),T('B','엄마',70000),T('C','아빠',10)]));tf(x,'todo');x.locator('.rows .pk input[data-v=A]').click();eq('같은 이름 몇 건',x.inner_text('[data-a=pkN]'),'이름이 같은 1건 더');x.click('[data-a=pkN]');bar(x,'priv');eq('누르면 함께',cat(x),dict(A='priv',B='priv',C=''))
    # 다른 창에서 지워진 거래가 고른 채 남지 않음
    x=page(D([T('A','가',1),T('B','나',2)]));x.locator('.rows tbody .pk input').first.click();x.evaluate("()=>{S.txs=S.txs.slice(0,1);render()}");eq('없는 것은 안 고름',x.evaluate('pk.size')<=1,True)
    # 통장의 카드값을 개인에 뒀다가 한꺼번에 계산 안 함으로
    x=page(D([T('k1','우리카드',0,300000,'priv'),T('k2','우리카드',0,200000,'priv'),T('m','마트',0,7000,'priv'),T('s','손님',900000,0,'sale'),T('u','쿠팡',0,9000,'priv',acc='c')]));n0=x.evaluate("month('2026-12').net");sp="()=>sum(spend('2026-12'),spv)";s0=x.evaluate(sp);ts(x,'o');tf(x,'priv')
    for i in('k1','k2'): x.locator(f'.rows .pk input[data-v={i}]').click()
    bar(x,'skip');eq('카드값 옮기기',[cat(x)['k1'],cat(x)['k2'],cat(x)['m'],x.evaluate("month('2026-12').net")-n0,s0,x.evaluate(sp)],['skip','skip','priv',0,516000,16000])
    # 5. 전에 나눈 자료와 새 매입을 섞어도 합계와 십일조가 같음 (무작위, 파이썬 검산)
    r=random.Random(28)
    for k in range(8):
        X=[T(f't{i}',f'곳{i}',*( (r.randint(1,900)*1000,0,r.choice(['sale','pur','buy','cost','priv','skip',''])) if r.random()<.4 else (0,r.randint(1,500)*1000,r.choice(['pur','buy','cost','ins','tithe','priv','skip',''])) )) for i in range(40)]
        g=lambda *c:sum(t['out']-t['in'] for t in X if t['cat'] in c);inn=-g('sale');co=g('pur','buy','cost');out=co+g('ins');x=page(D(X))
        num=lambda s:int(''.join(c for c in s if c.isdigit() or c in '-−').replace('−','-') or 0)
        eq(f'무작위 {k}',x.evaluate("(a=>[a.inn,a.out,a.net])(month('2026-12'))")+[x.evaluate("month('2026-12').tithe")],[inn,out,inn-out,max(0,(inn-co)//10)])
        for v,side in(('i','in'),('o','out')):
            ts(x,v)
            for f,cs in(('all',None),):
                tf(x,f);L=[t for t in X if t[side] and (cs is None or t['cat'] in cs)];eq(f'목록 {k} {v} {f}',[x.locator('.rows tfoot').inner_text().split('건')[0].strip()+'건',sum(num(q) for q in x.locator('.rows tbody tr[data-v] td.r').all_inner_texts())],[f'{len(L)}건',sum(t[side] for t in L)])
        x.click('nav [data-v=ti]');w(x);eq(f'십일조 화면 {k}',num(x.inner_text('#rt .t2 b')),max(0,(inn-co)//10))
        x.reload();eq('다시 열어도 같음',cat(x),{t['id']:t['cat'] for t in X})
    eq('화면 오류',er,[])
print('통과',R[0],'실패',R[1])
