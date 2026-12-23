"""28판: 입금·출금 탭, 매입 하나로, 계산 안 함, 고른 것만 바뀌는지, 창 줄이기. 금액은 파이썬으로 따로 계산해 맞춘다"""
import random
from playwright.sync_api import sync_playwright
from util_test import *
R=[0,0]
def eq(n,a,b):
    ok=a==b;R[0 if ok else 1]+=1
    if not ok: print('실패',n,'| 결과',a,'| 기대',b)
A=[dict(id='a',name='농협',bank='',last4='',type='bank'),dict(id='c',name='회사 카드',bank='신한카드',last4='9012',type='card')]
def T(i,name,inn=0,out=0,cat='',d='2026-12-10',acc='a'): return {'id':i,'acc':acc,'date':d,'time':'','desc':name,'memo':'','in':inn,'out':out,'key':'','apv':'','cat':cat,'job':'','nox':0}
def D(txs,**k): return dict(dict(v=1,jobs=[],accs=A,txs=txs,rules={},fmts={},mine=[],set={}),**k)
W=lambda n:f'{n:,}'
with sync_playwright() as p:
    b=fix(p.chromium.launch(),True);er=[]
    def page(d,w=1500,h=850,**k):
        for c in b.contexts: c.close()
        x=b.new_context(viewport=dict(width=w,height=h),offline=True,**k).new_page();x.on('pageerror',lambda e:er.append(str(e)));x.set_default_timeout(4000);x.goto(html());x.evaluate("d=>localStorage.setItem('job-ledger-data',JSON.stringify(d))",d);x.reload();x.click('nav [data-v=tx]');return x
    cat=lambda x:x.evaluate("Object.fromEntries(S.txs.map(t=>[t.id,t.cat]))");w=lambda x:x.wait_for_timeout(60)
    ts=lambda x,v:(x.click(f'[data-a=ts][data-v="{v}"]'),w(x));tf=lambda x,v:(x.click(f'[data-a=tf][data-v={v}]'),w(x))
    pills=lambda x:x.locator('main [data-a=tf]').all_inner_texts()
    # 1. 탭: 입금부터, 단추는 탭에 맞는 것만, 안 맞는 금액 칸은 없음
    X=[T('A','가나',50000),T('B','다라',70000),T('E','엄마',30000,0,'priv'),T('o','마트',0,3000),T('o2','자재상',0,40000,'buy'),T('o3','주유소',0,5000,'cost')]
    x=page(D(X));eq('입금부터',[pills(x),x.locator('.rows tbody tr').count(),x.locator('.rows thead th:visible').count()],[['입금 전체','미분류 2','매출','환불','개인','계산 안 함'],3,6])
    eq('탭 금액',[t.replace('\n',' ') for t in x.locator('.tst button').all_inner_texts()],['입금 150,000 미분류 2','출금 48,000 미분류 1','전체 6건'])
    ts(x,'o');eq('출금 탭',[pills(x),x.locator('.rows tbody tr').count(),x.locator('.rows tfoot td:visible').all_inner_texts()[:2]],[['출금 전체','미분류 1','매입','개인','계산 안 함'],3,['합계 3건','48,000']])
    tf(x,'co');eq('매입 안에서',[x.locator('.sks button').all_inner_texts(),x.locator('.pkm button').all_inner_texts()],[['모두','자재·외주 40,000','경비 5,000'],['자재·외주','경비','개인','계산 안 함']])
    x.click('.sks [data-v=cost]');w(x);eq('경비만',x.locator('.rows tbody .who').all_inner_texts(),['주유소']);ts(x,'i');eq('탭을 바꾸면 처음부터',x.evaluate('[TS,tf,sk]'),['i','all',''])
    ts(x,'');eq('전체 탭',[x.locator('.rows tbody tr').count(),pills(x)],[6,['전체','미분류 3','매출','매입','개인','계산 안 함']]);tf(x,'todo');eq('전체에서 미분류를 누르면 입금 탭',x.evaluate('[TS,tf]'),['i','todo'])
    eq('미분류도 한쪽만',[x.locator('table.ci').count(),x.locator('table.co').count()],[1,0])
    x.locator('table.ci .act [data-c=sale][data-v=A]').click();w(x);x.locator('table.ci .act [data-c=skip][data-v=B]').click();w(x);eq('다 하면 출금 안내',x.inner_text('.ndn').replace('\n',' '),'입금은 모두 나눴습니다. 출금 1건 나누기');x.click('.ndn button');w(x);x.locator('table.co .act [data-c=pur]').click();w(x);eq('모두 나누면 전체',[x.evaluate('tf'),x.locator('[data-a=tf][data-v=todo]').count()],['all',0]);eq('계산',x.evaluate("(a=>[a.inn,a.out,a.net,a.base])(month('2026-12'))"),[50000,48000,2000,2000])
    # 2. 고른 것만 바뀜
    for nm in(('가나','다라','마바'),('가나','가나','가나'),('','','')):
        for how in range(4):
            x=page(D([T('A',nm[0],50000),T('B',nm[1],70000),T('C',nm[2],90000,0,'','2026-11-12'),T('o','마트',0,3000)]));tf(x,'todo');q=lambda i:x.locator(f'table.ci .pk input[data-v={i}]')
            if how==0: q('A').click();x.click('.pkb [data-c=priv]')
            if how==1: x.locator('table.ci .act [data-c=priv][data-v=A]').click()
            if how==2: q('A').click();x.locator('table.ci .act [data-c=priv][data-v=A]').click()
            if how==3: x.locator('table.ci .who[data-v=A]').click();x.locator('#rt [data-c=priv]').click()
            w(x);eq(f'하나만 {nm} {how}',[cat(x),x.evaluate('S.rules'),x.inner_text('.pkn')],[dict(A='priv',B='',C='',o=''),{},'0건 고름'])
            q('B').click();eq('다음도 1건만',x.inner_text('.pkn'),'1건 고름');x.click('.pkb [data-c=sale]');w(x);eq(f'앞의 것은 그대로 {nm} {how}',cat(x),dict(A='priv',B='sale',C='',o=''))
    # 오른쪽에서 체크하면 같은 이름도 함께
    x=page(D([T('A','엄마',50000),T('B','엄마',70000)]));tf(x,'todo');x.locator('.who[data-v=A]').click();eq('같이 바꾸기는 꺼져 있음',x.is_checked('#allS'),False);x.check('#allS');x.locator('#rt [data-c=priv]').click();w(x);eq('체크하면 함께',[cat(x),x.evaluate('S.rules')],[dict(A='priv',B='priv'),{'in|엄마':'priv'}])
    # 다른 창에서 지워진 거래가 고른 채 남지 않음
    x=page(D([T('A','가',1),T('B','나',2)]));x.locator('.rows tbody .pk input').first.click();x.evaluate("()=>{S.txs=S.txs.slice(0,1);render()}");eq('없는 것은 안 고름',x.evaluate('pk.size')<=1,True)
    # 통장의 카드값을 개인에 뒀다가 한꺼번에 계산 안 함으로
    x=page(D([T('k1','신한카드',0,300000,'priv'),T('k2','신한카드',0,200000,'priv'),T('m','마트',0,7000,'priv'),T('s','손님',900000,0,'sale'),T('u','쿠팡',0,9000,'priv',acc='c')]));n0=x.evaluate("month('2026-12').net");sp="()=>sum(spend('2026-12'),spv)";s0=x.evaluate(sp);ts(x,'o');tf(x,'priv')
    for i in('k1','k2'): x.locator(f'.rows .pk input[data-v={i}]').click()
    x.click('.pkb [data-c=skip]');w(x);eq('카드값 옮기기',[cat(x)['k1'],cat(x)['k2'],cat(x)['m'],x.evaluate("month('2026-12').net")-n0,s0,x.evaluate(sp)],['skip','skip','priv',0,516000,16000])
    # 5. 전에 나눈 자료와 새 매입을 섞어도 합계와 십일조가 같음 (무작위, 파이썬 검산)
    r=random.Random(28)
    for k in range(8):
        X=[T(f't{i}',f'곳{i}',*( (r.randint(1,900)*1000,0,r.choice(['sale','pur','buy','cost','priv','skip',''])) if r.random()<.4 else (0,r.randint(1,500)*1000,r.choice(['pur','buy','cost','ins','tithe','priv','skip',''])) )) for i in range(40)]
        g=lambda *c:sum(t['out']-t['in'] for t in X if t['cat'] in c);inn=-g('sale');co=g('pur','buy','cost');out=co+g('ins');x=page(D(X))
        num=lambda s:int(''.join(c for c in s if c.isdigit() or c in '-−').replace('−','-') or 0)
        eq(f'무작위 {k}',[num(x.inner_text('.bd '+q)) for q in('.bi>b','.bo>b','.bn>b')]+[x.evaluate("month('2026-12').tithe")],[inn,out,inn-out,max(0,(inn-co)//10)])
        for v,side in(('i','in'),('o','out')):
            ts(x,v)
            for f,cs in((('all',None),('sale',['sale']),('ref',['pur','buy','cost']),('skip',['skip'])) if v=='i' else (('all',None),('co',['pur','buy','cost','ins']),('priv',['priv']),('skip',['skip']))):
                tf(x,f);L=[t for t in X if t[side] and (cs is None or t['cat'] in cs)];eq(f'목록 {k} {v} {f}',x.locator('.rows tfoot td:visible').all_inner_texts()[:2],[f'합계 {len(L)}건',W(sum(t[side] for t in L))])
        x.click('nav [data-v=ti]');w(x);eq(f'십일조 화면 {k}',num(x.inner_text('#rt .t2 b')),max(0,(inn-co)//10))
        x.reload();eq('다시 열어도 같음',cat(x),{t['id']:t['cat'] for t in X})
    # 3. 창 줄이기: 창이 작아질 때 글씨가 커지지 않고, 넘치지 않음
    F="()=>parseFloat(getComputedStyle(document.documentElement).fontSize)"
    X=[T(f't{i}',f'거래처이름{i}',*((880000000+i,0) if i%2 else (0,770000000+i)),['','sale','pur','priv','cost','skip'][i%6]) for i in range(30)]
    x=page(D(X),1920,950);last=99
    for wd in(1920,1700,1500,1300,1299,1200,1100,1000,900,800,760,740,650,560):
        x.set_viewport_size(dict(width=wd,height=800));w(x);f=x.evaluate(F);eq(f'글씨 {wd}',f<=last and f>=11,True);last=f
        for v in('i','o',''):
            ts(x,v);eq(f'넘침 {wd} {v}',x.evaluate("()=>[document.documentElement.scrollWidth>innerWidth,[...document.querySelectorAll('.tst button,.bd b,.act button,.pkb button')].filter(e=>e.scrollWidth>e.clientWidth+1||e.closest('td')&&e.getBoundingClientRect().right>e.closest('td').getBoundingClientRect().right+1).map(e=>e.textContent)]"),[False,[]])
        if wd>=760: eq(f'표가 다 보임 {wd}',x.evaluate("()=>(e=>e.scrollWidth-e.clientWidth)(document.querySelector('.rows'))")<=1,True)
        x.click('[data-a=ts][data-v=i]')
        if x.locator('[data-a=tf][data-v=todo]').count(): tf(x,'todo')
        if wd in(1500,1000,800): x.screenshot(path=str(SHOTS/f'탭_{wd}.png'))
        tf(x,'all')
    # 폰은 글씨 크기 그대로, 큰 글씨에서도 안 넘침
    for z in(1,1.3,1.5):
        x=page(D(X,set=dict(size=z)),360,740,has_touch=True,is_mobile=True);eq(f'폰 글씨 {z}',round(x.evaluate(F),1),round(14*z,1))
        for v in('i','o',''):
            ts(x,v);eq(f'폰 {z} {v}',x.evaluate("document.documentElement.scrollWidth<=innerWidth"),True)
            if x.locator('[data-a=tf][data-v=todo]').count(): tf(x,'todo');eq(f'폰 미분류 {z} {v}',x.evaluate("document.documentElement.scrollWidth<=innerWidth"),True)
            x.screenshot(path=str(SHOTS/f'탭_폰_{z}_{v or "all"}.png'))
    x=page(D(X),768,1024,has_touch=True,is_mobile=True);eq('태블릿 글씨',x.evaluate(F),14)
    eq('화면 오류',er,[])
print('통과',R[0],'실패',R[1])
