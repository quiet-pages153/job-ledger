"""구분을 바꿔도 보던 줄이 사라지거나 밀리지 않는지: 창 너비, 정렬, 바꾸는 방법(줄에서 바로, 여러 건 골라서)을 엮어 본다. 앱을 있는 그대로 쓴다"""
import sys
from playwright.sync_api import sync_playwright
from util_test import *
R=[0,0]
def eq(n,a,b):
    ok=a==b;R[0 if ok else 1]+=1
    if not ok: print('실패',n,'| 결과',a,'| 기대',b)
A=[dict(id='a',name='새마을금고',bank='',last4='',type='bank'),dict(id='b',name='국민',bank='',last4='',type='bank')]
N=['쿠팡','마트','네이버페이','주유소','대성자재','약국','편의점','통신비'];X=[]
for i in range(120):
    o=i%4!=0;X.append(dict(id=f't{i}',acc='ab'[i%2],date='2026-12-%02d'%(28-i%28),time='',desc=(N[i%8] if o else f'손님{i%7}'),memo='',out=1000*(i+1) if o else 0,key='',apv='',cat='' if i%3==0 else (['priv','cost','pur'][i%5%3] if o else 'sale'),job='',nox=0,**{'in':0 if o else 5000*(i+1)}))
D=dict(v=1,jobs=[],accs=A,txs=X,rules={},fmts={},mine=[],set={})
ROWS="()=>[...document.querySelectorAll('.rows tbody tr[data-v]')].map(r=>[r.dataset.v,Math.round(r.getBoundingClientRect().top)])"
with sync_playwright() as p:
    b=fix(p.chromium.launch(),True);er=[]
    def page(w):
        for c in b.contexts: c.close()
        x=b.new_context(viewport=dict(width=w,height=760),offline=True).new_page();x.on('pageerror',lambda e:er.append(str(e)));x.set_default_timeout(5000);x.goto(html());x.evaluate("d=>localStorage.setItem('job-ledger-data',JSON.stringify(d))",D);x.reload();x.click('nav [data-v=tx]');x.evaluate("()=>{ta='b';TS='o';render()}");return x
    for w in(1440,1024):
        for sk in('date','desc','amt','cat'):
            for how in('줄','골라'):
                x=page(w);n=f'{w} {sk} {how}';x.click(f'.so[data-v={sk}]');x.wait_for_timeout(60);V=x.evaluate("()=>[...document.querySelectorAll('.rows tbody tr[data-v]')].map(r=>r.dataset.v)");ids=V[14:17]
                eq(n+' 줄 수',len(V)>25,True);x.locator(f'tr[data-v={ids[1]}]').scroll_into_view_if_needed()
                if how=='골라':
                    x.click('[data-a=pm]');[x.locator(f'tr[data-v={i}] .pk input').click() for i in ids];r0=x.evaluate(ROWS);c0=x.evaluate("i=>S.txs.find(t=>t.id===i).cat",ids[0]);nw='priv' if c0!='priv' else 'pur';bar(x,nw)
                else:
                    ids=ids[:1];r0=x.evaluate(ROWS);c0=x.evaluate("i=>S.txs.find(t=>t.id===i).cat",ids[0]);nw='priv' if c0!='priv' else 'pur';x.locator(f'tr[data-v={ids[0]}] [data-s=rc]').select_option(nw);x.wait_for_timeout(80)
                r1=x.evaluate(ROWS);eq(n+' 줄 순서 그대로',[q[0] for q in r1],[q[0] for q in r0]);eq(n+' 안 밀림',max(abs(a[1]-c[1]) for a,c in zip(r1,r0))<=2,True)
                eq(n+' 고른 것만 바뀜',x.evaluate("()=>S.txs.map(t=>t.cat)")!=[t['cat'] for t in X] and all(x.evaluate("i=>S.txs.find(t=>t.id===i).cat",i)==nw for i in ids),True)
                x.locator('main [data-a=undo]').click();x.wait_for_timeout(80);r2=x.evaluate(ROWS);eq(n+' 되돌려도 그대로',[[q[0] for q in r2],x.evaluate("i=>S.txs.find(t=>t.id===i).cat",ids[0])],[[q[0] for q in r0],c0])
        # 위에서부터 쭉 나눠도 끝까지 됨: 모름이 없어질 때까지 줄에서 바로 고른다
        x=page(w);k=0
        while x.locator('.rows tr.u0').count() and k<60: x.locator('.rows tr.u0 [data-s=rc]').first.select_option('priv');x.wait_for_timeout(30);k+=1
        eq(f'{w} 모름이 없어질 때까지',[x.locator('.rows tr.u0').count(),k>0],[0,True]);eq(f'{w} 넘침 없음',x.evaluate("document.documentElement.scrollWidth<=innerWidth"),True)
    eq('화면 오류',er,[])
print('통과',R[0],'실패',R[1])
