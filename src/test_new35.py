"""35판: 사업·개인·카드내역 왼쪽을 단순하게. 순수익(붉은색, %), 수입 먼저, 고르는 칸 하나. 이름과 금액은 모두 지어낸 것"""
import json,random,sys
from playwright.sync_api import sync_playwright
from util_test import *
R=[0,0]
def eq(n,a,b):
    R[0 if a==b else 1]+=1
    if a!=b: print('실패',n,'|',a,'|',b)
N=lambda s:int(''.join(c for c in s.replace('−','-') if c.isdigit() or c=='-') or 0)
AC=[dict(id='a1',name='사업자',bank='국민은행',last4='1111',type='bank'),dict(id='a2',name='생활비',bank='우리은행',last4='2222',type='bank'),dict(id='c1',name='롯데카드',bank='롯데카드',last4='4444',type='card'),dict(id='c2',name='우리카드',bank='우리카드',last4='5555',type='card'),dict(id='h1',name='현금',bank='직접 추가',last4='',type='cash')]
def T(i,acc,d,n,a,o,c,**k): return dict(id=i,acc=acc,date=d,time='10:00',desc=n,memo='',**{'in':a},out=o,key='',apv='',cat=c,job='',nox=0,**k)
CO=('pur','buy','cost','ins');ty={a['id']:a['type'] for a in AC}
def truth(X,p): # p: 날짜 앞부분
    L=[t for t in X if t['date'].startswith(p)];o=lambda q:sum(t['out']-t['in'] for t in L if q(t));cd=lambda t:ty[t['acc']]=='card'
    return dict(bi=-o(lambda t:t['cat']=='sale'),bo=o(lambda t:t['cat'] in CO),po=o(lambda t:t['cat']=='priv' and (cd(t) or t['in']<=0)),pi=-o(lambda t:t['cat']=='priv' and not cd(t) and t['in']>0),
        call=o(cd),cco=o(lambda t:cd(t) and t['cat'] in CO),cpr=o(lambda t:cd(t) and t['cat']=='priv'))
man=lambda v:f'{(-1 if v<0 else 1)*((abs(v)+5000)//10000):,}'
with sync_playwright() as p:
    b=fix(p.chromium.launch(),True);er=[]
    def page(X,A=AC,**k):
        for c in b.contexts:c.close()
        x=b.new_context(viewport=dict(width=1366,height=768),offline=True,accept_downloads=True).new_page();x.on('pageerror',lambda e:er.append(str(e)));x.set_default_timeout(5000);x.goto(html());x.evaluate("d=>{localStorage.setItem('job-ledger-data',JSON.stringify(d));localStorage.setItem('job-ledger-meta',JSON.stringify({mvd:1,rev:0,backRev:0,backAt:''}))}",dict(v=1,jobs=k.get('jobs',[]),accs=A,txs=X,rules={},fmts={},set={}));x.reload();return x
    nav=lambda x,k:(x.click(f'nav [data-v={k}]'),x.wait_for_timeout(60));box=lambda x,k:N(x.inner_text(f'.net [data-m={k}]')) if x.locator(f'.net [data-m={k}]').count() else 0;kst=lambda x,m:(x.evaluate("m=>{mon=m;render()}",m))
    fl=lambda s:' '.join(s.split());net=lambda x:fl(x.inner_text('.net')).split('= ')[1].replace(' (모두 정리했습니다)','');rgb=lambda x,q:x.evaluate("q=>getComputedStyle(document.querySelector(q)).color",q)
    S1=lambda i,o:[T('1','a1','2026-11-03','행복치킨',i,0,'sale')]*(i>0)+[T('2','a1','2026-11-06','가나자재',0,o,'pur')]*(o>0)+[T('9','a1','2026-11-07','시장',0,5,'priv')]
    # 1 순수익 줄: 이익, 적자, 0원, 수입 없음. 늘 첫 화면의 순수익과 같다
    for i,o,w in((3000000,1000000,'순수익 2,000,000원 수입의 67%'),(1000000,1500000,'순수익 -500,000원 적자'),(500000,500000,'순수익 0원'),(0,70000,'순수익 -70,000원 적자'),(900000,0,'순수익 900,000원 수입의 100%')):
        x=page(S1(i,o));kst(x,'2026-11');nav(x,'home');h=N(x.inner_text('.net [data-m=net]'));nav(x,'biz');eq('순수익 '+w,net(x),w);eq('첫 화면과 같음',N(x.inner_text('.net [data-m=net]')),h);r,g,bl=[int(v) for v in rgb(x,'.net [data-m=net]')[4:-1].split(',')];eq('적자만 붉은색',r>150 and g<110 and bl<130,i<o)
    # 2 순서: 수입 먼저, 지출 다음. 처음에는 지출 내역
    X=S1(3000000,1000000)+[T('3','c1','2026-11-08','OO주유소',0,40000,'cost'),T('4','c1','2026-11-09','OO주유소',10000,0,'cost'),T('5','a2','2026-11-10','OO마트',0,8000,'priv'),T('6','a2','2026-11-11','어머니',9000,0,'priv'),T('7','c1','2026-11-12','OO마트',0,3000,'priv'),T('8','c2','2026-11-13','문구',0,2000,'')]
    tb=lambda x:x.locator('.tl .tbs button').all_inner_texts();on=lambda x:x.inner_text('.tl .tbs [aria-pressed=true]');rr=lambda x:x.locator('.q6l .rows tbody tr').count()
    x=page(X);kst(x,'2026-11');nav(x,'biz');eq('사업 순서',tb(x),['수입 1','지출 3']);eq('처음은 지출',on(x),'지출 3');nav(x,'prv');eq('개인 순서',tb(x),['수입 1','지출 3']);nav(x,'crd');eq('카드는 전체부터',[tb(x),on(x),box(x,'all'),box(x,'co'),box(x,'pr')],[['전체 4','사업 2','개인 1','모름 1'],'전체 4',35000,30000,3000])
    # 3 구분 칸은 섞인 [전체]에만. 환불은 메모 칸에
    eq('전체에는 구분',sorted(x.locator('.q6l .rows tbody td b').all_inner_texts()),['개인','모름','사업','사업']);x.click('.tl [data-v=co]');eq('사업만은 메모 칸, 환불 표시',[x.locator('.q6l th').all_inner_texts(),'환불' in x.inner_text('.q6l tbody')],[['날짜','이름','메모','카드','금액'],True]);nav(x,'biz');eq('사업내역도','환불' in x.inner_text('.q6l tbody'),True)
    # 4 고르는 칸: 고르면 그 통장만, 다른 칸에 없으면 풀림
    V='[data-s=va]';eq('고르는 칸 글',x.locator(V+' option').all_inner_texts(),['모든 통장·카드','사업자','롯데카드']);x.select_option(V,'c1');x.wait_for_timeout(50);eq('카드만',[rr(x),x.inner_text('.sum').split(),box(x,'o'),N(x.inner_text('.net [data-m=net]'))],[2,['2건','합계','30,000'],1030000,1970000])
    eq('고른 값이 보임',x.input_value(V),'c1');x.click('.tl [data-v=i]');eq('수입으로 가면 풀림',[x.evaluate('va'),rr(x)],['',1])
    x.click('.tl [data-v=o]');x.select_option(V,'a1');nav(x,'prv');eq('다른 화면에서는 모두',x.evaluate('va'),'')
    # 5 긴 이름, 큰 금액, 좁은 창, 어두운 색에서 넘침과 겹침
    LA=[dict(a,name='아주아주아주긴통장이름입니다 '+a['id']) for a in AC];Y=[dict(t,**{'in':t['in']*3000,'out':t['out']*3000,'memo':'긴메모'*20,'desc':t['desc']+'긴이름'*12}) for t in X]
    for w,hh in((1024,768),(1280,720),(1366,768),(1920,1080)):
        for dk in('light','dark'):
            x=page(Y,LA);x.set_viewport_size(dict(width=w,height=hh));x.evaluate("v=>{S.set.dark=v;render()}",int(dk=='dark'));kst(x,'2026-11')
            for k in('biz','prv','crd'):
                nav(x,k);eq(f'넘침 {w} {dk} {k}',x.evaluate("""()=>{const L=document.querySelector('.q6l').getBoundingClientRect();return[document.documentElement.scrollWidth>innerWidth,[...document.querySelectorAll('.net *,.tl *,.br *,.q6l td.r')].filter(e=>e.tagName!=='OPTION'&&e.getBoundingClientRect().right>L.right+1).map(e=>e.textContent.slice(0,12)),false]}"""),[False,[],False])
            if w==1366:nav(x,'biz');x.screenshot(path=str(SHOTS/f'35_긴글_{dk}.png'))
    # 6 인쇄 표는 그대로
    x=page(X);kst(x,'2026-11');nav(x,'biz');eq('인쇄 표',x.evaluate("(d=>[d.querySelectorAll('tbody tr').length,d.querySelector('.pb').textContent])(new DOMParser().parseFromString(pSheet(),'text/html'))"),[3,'거래3건합계1,030,000원'])
    eq('화면 오류',er,[]);b.close()
print('통과',R[0],'실패',R[1]);sys.exit(1 if R[1] else 0)
