"""33판: 사업내역·개인내역·카드내역, 월별·연도별 비교, 카드값 줄, 새 이름. 이름과 금액은 모두 지어낸 것. 맞는 금액은 파이썬이 따로 계산"""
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
    nav=lambda x,k:(x.click(f'nav [data-v={k}]'),x.wait_for_timeout(60));box=lambda x,k:N(x.inner_text(f'.vk [data-m={k}]'));kst=lambda x,m:(x.evaluate("m=>{mon=m;render()}",m))
    # 1 손계산: 수입 300만+50만-환불 없음 / 사업 지출 100만+20만(카드)-3만(환불)+5만(보험) = 122만
    X=[T('1','a1','2026-11-03','행복치킨',3000000,0,'sale'),T('2','a1','2026-11-05','새봄약국',500000,0,'sale'),T('3','a1','2026-11-06','가나자재',0,1000000,'pur'),T('4','c1','2026-11-07','OO주유소',0,200000,'cost'),T('5','a1','2026-11-08','가나자재',30000,0,'pur'),T('6','a1','2026-11-09','건강보험',0,50000,'ins'),
       T('7','a2','2026-11-10','OO마트',0,80000,'priv'),T('8','c2','2026-11-11','OO마트',0,40000,'priv'),T('9','c2','2026-11-12','OO마트',10000,0,'priv'),T('10','a2','2026-11-13','김아무개',70000,0,'priv'),T('11','a1','2026-11-14','롯데카드',0,240000,'skip'),T('12','a1','2026-11-15','홍길동',0,500000,'skip',mv='13',mc=''),T('13','a2','2026-11-15','홍길동',500000,0,'skip',mv='12',mc=''),
       T('14','c2','2026-11-20','바다문구',0,15000,''),T('15','a1','2026-11-21','교회',0,100000,'tithe'),T('16','h1','2026-11-22','동전',9000,0,'priv'),T('17','h1','2026-11-22','시장',0,6000,'priv')]
    x=page(X);nav(x,'home');eq('첫 화면 순수익',N(x.inner_text('.net [data-m=net] b')),2280000)
    nav(x,'biz');eq('사업',[box(x,'o'),box(x,'i')],[1220000,3500000]);eq('안내 줄',x.inner_text('.guide'),'사업 수입 3,500,000 − 사업 지출 1,220,000 = 순수익 2,280,000원');eq('건수',[q.split('건')[0] for q in x.locator('.vk button').all_inner_texts()],['4','2']);eq('환불은 빼기',[N(q) for q in x.locator('.rr>b:last-child').all_inner_texts()],[50000,-30000,200000,1000000])
    nav(x,'prv');eq('개인',[box(x,'o'),box(x,'i')],[116000,79000]);eq('십일조는 따로','십일조 100,000원은 따로' in x.inner_text('.guide'),True);nav(x,'home');eq('첫 화면 개인 지출과 같음',N(x.locator('.h2c h3 small').nth(1).inner_text()),116000)
    nav(x,'crd');eq('카드',[box(x,'all'),box(x,'co'),box(x,'pr')],[245000,200000,30000]);eq('안 나눈 카드 거래 알림','안 나눈 거래 1건은 [전체]에만' in x.inner_text('.q6l .nt'),True)
    x.click('.vk [data-v=pr]');eq('개인만',[x.locator('.rr').count(),x.inner_text('.q8 h3')],[2,'11월 개인 지출 내역 2건'])
    x.click('.vk [data-v=""]');x.locator('.q8 .ach button:text-is("우리카드")').click();eq('카드 하나만',[x.locator('.rr').count(),x.inner_text('.q8 h3')],[3,'11월 카드 내역 3건45,000원']);eq('큰 칸은 그대로',box(x,'all'),245000)
    x.click('[data-a=va][data-v=c2]');x.click('.vk [data-v=co]');eq('고른 카드가 없는 칸이면 풀림',[x.evaluate('va'),x.locator('.rr').count()],['',1])
    # 2 거래로 가기
    nav(x,'crd');x.click('.vk [data-v=""]');x.locator('.rr:has-text("바다문구")').click();x.wait_for_timeout(80);eq('줄을 누르면 거래내역의 그 거래',[x.evaluate('tab+TS+mon'),x.inner_text('tr.hit .who'),x.evaluate("(r=>r.top>0&&r.bottom<innerHeight)(document.querySelector('tr.hit').getBoundingClientRect())")],['txo2026-11','바다문구',True])
    put(x,'바다문구','pur');nav(x,'crd');eq('나누면 바로 바뀜',[box(x,'co'),x.locator('.q6l .nt').count()],[215000,0])
    # 3 거래내역: 합계 없이 건수만, 카드값은 네모 없음, 이름
    nav(x,'tx');x.click('[data-a=ts][data-v=o]');t=x.inner_text('main');eq('금액 합계 없음',[x.locator('.bd').count(),x.inner_text('.rows tfoot').strip()==f"{sum(t['out']>0 for t in X)}건",[q.split()[-1] for q in x.locator('.tst>button').all_inner_texts()]],[0,True,[f"{sum(t['in']>0 for t in X)}건",f"{sum(t['out']>0 for t in X)}건",f'{len(X)}건']])
    ca=lambda n:x.locator(f'.rows tbody tr:has(.who:text-is("{n}")) .ca b').first.inner_text()
    eq('카드값 줄',[ca('롯데카드'),x.locator('tr:has(.who:text-is("롯데카드")) .pk').count(),x.locator('tr:has(.who:text-is("홍길동")) .pk').count()],['카드값',0,1]);eq('옮긴 돈',ca('홍길동'),'내 통장으로 옮김');eq('단추 이름',[q.split('\n')[-1] for q in x.locator('.pkm button').all_inner_texts()],['사업 지출','개인 지출','내 통장으로 옮김','빌리고 갚은 돈'])
    x.click('.pkb>.pk input');eq('모두 고르기에 카드값은 안 들어감',x.evaluate("pk.has('11')"),False);x.click('.pkb>.pk input');x.locator('.who:text-is("롯데카드")').click();eq('이름을 누르면 고칠 수 있음',x.locator('dialog #c').input_value(),'skip');x.locator('dialog #c').select_option('priv');x.click('dialog [data-y]');x.wait_for_timeout(80);eq('카드값을 고치면 네모가 돌아옴',x.locator('tr:has(.who:text-is("롯데카드")) .pk').count(),1)
    pick(x,'롯데카드');eq('카드값만 고르면 단추도 카드값',x.inner_text('.pkm [data-c=skip]').split('\n')[-1],'카드값');bar(x,'skip');eq('다시 카드값',ca('롯데카드'),'카드값')
    x.click('[data-a=ts][data-v=i]');eq('입금 이름',[ca('김아무개'),ca('행복치킨'),ca('가나자재')],['개인 수입','사업 수입','환불'])
    x.locator('.ach [data-v=a2]').click();eq('통장 단추',[x.evaluate('ta'),x.locator('.rows tbody tr').count()],['a2',2]);x.locator('.ach [data-v=""]').click();eq('모두',x.evaluate('ta'),'')
    # 4 자료 없는 달은 빈칸, 모자란 달 알림, 연도별은 두 해에 다 있는 달만
    Y=X+[T('y1','a1','2026-08-03','하나상사',4000000,0,'sale'),T('y2','a1','2025-11-03','행복치킨',2000000,0,'sale'),T('y3','a1','2025-11-04','가나자재',0,500000,'pur'),T('y4','a1','2025-03-04','가나자재',0,700000,'pur')]
    x=page(Y);nav(x,'biz');kst(x,'2026-11');rows=lambda:[[c.strip() for c in q.split('\t')] for q in x.locator('.vt tr').all_inner_texts()]
    eq('월별 표',rows()[1:],[['8월','400','0','400'],['11월','350','122','228'],['합계','750','122','628']]);eq('없는 달 단추',x.locator('.vc button:disabled').count(),10);eq('모자란 달','8월은 엑셀을 안 넣은' in x.inner_text('.vn'),True)
    x.click('.vc [data-v="2026-08"]');eq('도표를 누르면 그 달',[x.evaluate('mon'),box(x,'i')],['2026-08',4000000]);kst(x,'2026-11');x.click('[data-a=vy][data-v=y]')
    eq('같은 달만 비교','만원, 11월만' in x.inner_text('.vh'),True);eq('작년과 올해',[q for q in x.locator('.vy strong').all_inner_texts()],['200','350','50','122','150','228']);eq('늘고 줄고',x.locator('.vy small').all_inner_texts(),['150 늘었음','72 늘었음','78 늘었음']);eq('빈 달은 빈칸',rows()[1:],[['3월','-70',''],['8월','','400'],['11월','150','228']])
    kst(x,'2025-11');eq('작년 자료가 없으면 알려 줌','2024년 엑셀도 넣으면' in x.inner_text('.vn'),True);x.click('[data-a=vy][data-v=m]')
    # 5 엑셀 저장과 인쇄
    kst(x,'2026-11');nav(x,'biz');x.click('.mo summary')
    with x.expect_download() as d: x.click('[data-a=xview]')
    import openpyxl;d.value.save_as(TMP/'see.xlsx');w=openpyxl.load_workbook(TMP/'see.xlsx');v=[[c.value for c in r] for r in w['사업내역'].iter_rows()];eq('엑셀',[len(v),v[-1][-1],v[1][1]],[6,1220000,'건강보험']);s=x.evaluate('pSheet()');eq('인쇄','사업내역 2026년 11월 사업 지출' in s and '1,220,000원' in s,True)
    # 6 업무일지에 적은 입금
    x=page(X,jobs=[dict(id='j1',client='소담카페',work='',amount=900000,memo='',payer='',stage=0,site='',due='',created='2026-11-01',pays=[dict(id='p1',date='2026-11-02',amt=300000,tx='')])]);nav(x,'biz');eq('손으로 적은 입금도 수입',[box(x,'i'),x.evaluate("month('2026-11').inn")],[3800000,3800000])
    # 7 무작위: 세 화면과 월별 표가 파이썬 계산, month(), 첫 화면과 같음
    for sd in range(*map(int,sys.argv[1:3] or (0,12))):
        r=random.Random(sd);Z=[]
        for i in range(r.randint(20,160)):
            a=r.choice(AC);inn=r.random()<.3;v=r.randint(1,900)*r.choice([10,1000,10000]);c=r.choice(['sale','priv','skip','debt','','pur'] if inn else ['pur','buy','cost','ins','tithe','priv','skip','debt',''])
            if inn and a['type']=='card' and c=='sale': c='priv'
            Z.append(T(f't{i}',a['id'],f'{r.choice([2025,2026])}-{r.randint(1,12):02d}-{r.randint(1,28):02d}',r.choice(['가나자재','OO마트','롯데카드','홍길동','한빛 상가']),v if inn else 0,0 if inn else v,c))
        x=page(Z)
        for m in r.sample([f'2026-{k:02d}' for k in range(1,13)],4):
            g=truth(Z,m);nav(x,'biz');kst(x,m);A=[box(x,'i'),box(x,'o')];M=x.evaluate("m=>(a=>[a.inn,a.out])(month(m))",m);nav(x,'prv');kst(x,m);A+=[box(x,'i'),box(x,'o')];nav(x,'crd');kst(x,m);A+=[box(x,k) for k in('all','co','pr')]
            eq(f'무작위 {sd} {m}',A,[g[k] for k in('bi','bo','pi','po','call','cco','cpr')]);eq(f'month와 같음 {sd} {m}',M,[g['bi'],g['bo']])
            f=x.evaluate("m=>(f=>[f.co+f.cco+f.hco,f.priv+f.cpr+f.hpr])(flow(m))",m);eq(f'첫 화면과 같음 {sd} {m}',f,[g['bo'],g['po']])
            for k,q in(('biz','o'),('prv','o'),('prv','i'),('crd','')):
                nav(x,k);kst(x,m);x.click(f'.vk [data-v="{q}"]');x.evaluate("limit=1e6;render()");eq(f'목록 합 = 큰 칸 {sd} {m} {k}{q}',sum(N(z) for z in x.locator('.rr>b:last-child').all_inner_texts()),box(x,q or 'all'))
        nav(x,'biz');kst(x,'2026-12' if any(t['date'].startswith('2026-12') for t in Z) else max(t['date'] for t in Z)[:7]);y=x.evaluate("mon.slice(0,4)");ms=sorted({t['date'][5:7] for t in Z if t['date'].startswith(y)});rr=[[c.strip() for c in q.split('\t')] for q in x.locator('.vt tr').all_inner_texts()][1:]
        want=[(f"{int(k)}월",truth(Z,f'{y}-{k}')) for k in ms]+[('합계',truth(Z,y))];eq(f'월별 표 {sd}',rr,[[n,man(g['bi']),man(g['bo']),man(g['bi']-g['bo'])] for n,g in want])
    # 8 이자는 개인 수입으로 추천, 체크카드로 겹친 것은 카드에 적힌 돈
    x=page([T('1','a1','2026-11-03','예금이자',120,0,''),T('2','a1','2026-11-04','OO주유소',0,50000,''),T('3','c1','2026-11-04','OO주유소',0,50000,'cost')]);eq('이자',x.evaluate("hint(S.txs[0]).c"),'priv');nav(x,'tx');x.click('[data-a=dup]');eq('빼기 단추',x.inner_text('dialog [data-y]'),'1건 빼기');x.click('dialog [data-y]');x.click('[data-a=ts][data-v=o]');eq('카드에 적힌 돈',x.locator('.ca b').all_inner_texts().count('카드에 적힌 돈'),1);x.reload();eq('껐다 켜도',x.evaluate("S.txs[1].ck"),1)
    eq('화면 오류',er,[]);b.close()
print('통과',R[0],'실패',R[1]);sys.exit(1 if R[1] else 0)
