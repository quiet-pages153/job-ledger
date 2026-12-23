"""구분을 바꿔도 보던 줄이 사라지거나 밀리지 않는지: 화면 너비, 거르기, 정렬, 바꾸는 방법을 모두 엮어 본다"""
import sys,json
from playwright.sync_api import sync_playwright
from util_test import *
R=[0,0]
def eq(n,a,b):
    ok=a==b;R[0 if ok else 1]+=1
    if not ok: print('실패',n,'| 결과',a,'| 기대',b)
A=[dict(id='a',name='농협',bank='',last4='',type='bank'),dict(id='b',name='국민',bank='',last4='',type='bank')]
N=['쿠팡','마트','네이버페이','주유소','대성자재','약국','편의점','통신비']
X=[]
for i in range(60):
    o=i%4!=0;X.append(dict(id=f't{i}',acc='ab'[i%2],date='2026-12-%02d'%(28-i%28),time='',desc=(N[i%8] if o else f'손님{i%7}'),memo='',out=1000*(i+1) if o else 0,key='',apv='',cat='' if i%3==0 else (['priv','cost','pur'][i%5%3] if o else 'sale'),job='',nox=0,**{'in':0 if o else 5000*(i+1)}))
D=dict(v=1,jobs=[],accs=A,txs=X,rules={},fmts={},mine=[],set={})
ROWS="()=>[...document.querySelectorAll('#main .tf tbody tr')].map(r=>[(r.dataset.v?'v'+r.dataset.v:'g'+r.dataset.g),Math.round(r.getBoundingClientRect().top)])"
FOOT="()=>[...document.querySelectorAll('.rows tfoot td')].slice(0,3).map(e=>e.textContent)"
want=lambda x,cs:x.evaluate("cs=>{const L=S.txs.filter(t=>t.date.startsWith('2026-12')&&(!cs||cs.includes(t.cat)));return['합계 '+L.length+'건',sum(L,t=>t.in).toLocaleString(),sum(L,t=>t.out).toLocaleString()]}",cs)
W=[int(sys.argv[1])] if len(sys.argv)>1 else [1366,1024,390]
with sync_playwright() as p:
    b=fix(p.chromium.launch());er=[]
    def page(w):
        for c in b.contexts: c.close()
        x=b.new_context(viewport=dict(width=w,height=800),offline=True).new_page();x.on('pageerror',lambda e:er.append(str(e)));x.set_default_timeout(5000);x.goto(html());x.evaluate("d=>localStorage.setItem('job-ledger-data',JSON.stringify(d))",D);x.reload();x.click('nav [data-v=tx]');return x
    for w in W:
        for tf,cs in(('all',None),('co',['pur','buy','cost','ins']),('priv',['priv'])):
            for sk in('date','desc','cat'):
                x=page(w);x.evaluate("([t,k])=>{tf=t;so={k,d:k==='date'?-1:1};render()}",[tf,sk]);x.wait_for_timeout(60)
                if sk=='desc':
                    for g in x.locator('.gp .who').all()[:40]: pass
                    x.evaluate("()=>{document.querySelectorAll('.gp').forEach(g=>openG.add(g.dataset.g));render()}")
                Q=x.locator('#main tr[data-v]:has(.g) .pk input');n=min(9,Q.count()-3);ids=[]
                for i in(n,n+1):
                    e=Q.nth(i);e.scroll_into_view_if_needed();ids.append(e.get_attribute('data-v'));e.click()
                if x.locator('.pkm [data-a=pkI]').count(): x.click('.pkm [data-a=pkI][data-v=o]')
                n1=f'{w} {tf} {sk}';r0=x.evaluate(ROWS);nw='pur' if tf=='priv' else 'priv';x.click(f'.pkm [data-c={nw}]');x.wait_for_timeout(120);r1=x.evaluate(ROWS)
                eq(n1+' 줄이 그대로',[a[0] for a in r1],[a[0] for a in r0]);at=min([i for i,a in enumerate(r0) if a[0][1:] in ids],default=0);d=[abs(q[1]-a[1]) for i,(q,a) in enumerate(zip(r1,r0)) if 0<a[1]<800 and (i<=at or tf!='all')]
                eq(n1+' 안 밀림',max(d,default=0)<=2,True);eq(n1+' 합계는 지금 구분대로',x.evaluate(FOOT),want(x,cs))
                if tf!='all': eq(n1+' 바꿨다고 표시',('매입으로 바꿈' if nw=='pur' else '개인으로 바꿈') in x.inner_text('.rows'),True)
                if w==1366 and tf=='priv' and sk=='desc': x.screenshot(path=str(SHOTS/'자리지킴.png'))
                x.locator('main [data-a=undo]').click();x.wait_for_timeout(80);eq(n1+' 되돌리기',x.evaluate(FOOT),want(x,cs))
                if tf!='all':
                    x.click(f'.pkm [data-c={nw}]') if x.locator(f'.pkm [data-c={nw}]:not(:disabled)').count() else None
                    x.click(f'[data-a=tf][data-v={tf}]');x.wait_for_timeout(60);eq(n1+' 다시 누르면 정리',[x.locator('.rows >> text=바꿈').count(),x.evaluate("()=>document.querySelectorAll('.rows tr[data-v]').length")>0],[0,True])
        # 전체에서 한 줄 단추로 바꾸기
        x=page(w);
        if w==390: x.screenshot(path=str(SHOTS/'stay_390.png'))
        Q=x.locator('.rows .act [data-c=priv]');Q.nth(5).scroll_into_view_if_needed();r0=x.evaluate(ROWS);Q.nth(5).click();x.wait_for_timeout(120);r1=x.evaluate(ROWS);eq(f'{w} 한 줄 바꾸기',[a[0] for a in r1],[a[0] for a in r0])
        # 미분류: 고르는 순간 아무것도 덮거나 움직이지 않음
        x=page(w);x.click('[data-a=tf][data-v=todo]');Q=x.locator('table.co tbody .pk input');n=Q.count()-2;Q.nth(n).scroll_into_view_if_needed();x.wait_for_timeout(60)
        TOP="()=>{const b=[...document.querySelectorAll('.pkb')].pop().getBoundingClientRect();return[...document.querySelectorAll('#main .tf tr')].map(r=>{const c=r.cells[0].getBoundingClientRect(),e=document.elementFromPoint(c.left+c.width-6,c.top+c.height/2);return[r.innerText.slice(0,9),Math.round(c.top),!!(e&&r.contains(e))]})}"
        t0=x.evaluate(TOP);Q.nth(n).click();x.wait_for_timeout(60);t1=x.evaluate(TOP)
        if w>999: eq(f'{w} 미분류 고를 때 안 덮임',t1,t0)
        else: eq(f'{w} 미분류 고를 때 안 밀림',[a[1] for a in t1],[a[1] for a in t0])
        r0=x.evaluate(ROWS);k0={a[0]:a[1] for a in r0 if 160<a[1]<700};x.locator('.pkb').last.locator('[data-c=pur]').click();x.wait_for_timeout(120)
        x.screenshot(path=str(SHOTS/f'미분류뒤_{w}.png'))
        # 위에서부터 쭉 나눠도 끝까지 됨
        c0=x.evaluate("S.txs.filter(t=>!t.cat).length");k=0
        while x.locator('table.co .act [data-c=priv]').count() and k<20: x.locator('table.co .act [data-c=priv]').first.click();x.wait_for_timeout(50);k+=1
        eq(f'{w} 출금 끝까지 나누기',x.evaluate("S.txs.filter(t=>!t.cat&&t.out>0).length"),0)
        while x.locator('table.ci .act [data-c=priv]').count() and k<60: x.locator('table.ci .act [data-c=priv]').first.click();x.wait_for_timeout(50);k+=1
        eq(f'{w} 모두 나누면 전체로',[x.evaluate("S.txs.filter(t=>!t.cat).length"),x.evaluate('tf')],[0,'all']);eq(f'{w} 넘침 없음',x.evaluate("document.documentElement.scrollWidth<=innerWidth"),True)
    eq('화면 오류',er,[])
print('통과',R[0],'실패',R[1])
